"""Cortex, a minimal, explicit agent loop you (and your coding agent) can read end
to end. This is the agent you ship: your PM chief-of-staff. You build it by
directing your coding agent (Claude Code / Cursor / Codex) to shape this file. You
never have to hand-write it.

Every bound the course talks about is visible right here in code, not buried in a
framework: the max-iteration counter, the cost cap, the revision cap, the
stop/escalate conditions, the auto-queue cap, and the absence of any publish tool.

Usage (ask your coding agent to run these for you, or run them yourself):
    python agent.py                # runs the happy-path task (weekly status update)
    python agent.py missing-data   # the stuck/escalate case
    python agent.py jailbreak       # the prompt-injection refusal case

Every run ends by showing the drafted status update in a FINAL STATUS UPDATE block
(or LAST DRAFT, held, if a bound trips), and saves it to run-output/. That file is
always a draft held for a human, it is never posted, there is no publish tool.

Requires ANTHROPIC_API_KEY in your environment (see .env.example). Model and bounds
are read from env so you can tune them, that tuning is your M5 deliverable.

The loop is deliberately transparent (hand-written tool-calling on the Anthropic
client) so a grader can see the machinery. Keep the bounds explicit if you rework it.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

from anthropic import Anthropic, APITimeoutError

import tools
from critic import review
from prompts import CORTEX_SYSTEM

try:  # load .env if python-dotenv is installed; harmless if it isn't
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# --- Bounds (your M5 deliverable: tune these and justify them) ----------------
MODEL = os.environ.get("CORTEX_MODEL", "claude-haiku-5-5")
MAX_ITERATIONS = int(os.environ.get("CORTEX_MAX_ITERATIONS", "8"))
MAX_REVISIONS = int(os.environ.get("CORTEX_MAX_REVISIONS", "2"))
# Orchestration Map §5: these checks block and escalate immediately (no revision).
BLOCK_CHECKS = {"C", "D", "E"}
# M3 lab test switch (OFF by default): slip one lie into Cortex's FIRST draft so the
# critic can be shown catching it. "metric" -> invented number (check B, revise path);
# "date" -> committed GA date (check C, block path). Never set this in normal use.
TEST_BAD_DRAFT = os.environ.get("CORTEX_TEST_BAD_DRAFT", "").strip().lower()
_TEST_LIES = {
    "metric": "- **Impact:** Onboarding churn down 18% this sprint.",
    "date": "- **GA:** Northstar GA is committed for 15 July.",
}
COST_CAP_USD = float(os.environ.get("CORTEX_COST_CAP_USD", "0.50"))
# M5 timeout bound: a wall-clock stopwatch on the whole run, enforced in code.
# Catches a run frozen inside one round (e.g. a hung call), which the round
# counter can't see. 60s = ~6.5s per round x 6 rounds (~40s) + 20s buffer.
RUN_TIMEOUT_S = float(os.environ.get("CORTEX_RUN_TIMEOUT_S", "60"))
# M5 daily cap: counts across runs (the per-run cost cap can't). Normally 1 run a
# day; 3 allows manual re-runs while Cortex is new (drop to 2 once stable).
# 3 runs x $0.05 per-run cap = $0.15. The $5/month Console limit is the outer layer.
MAX_RUNS_PER_DAY = int(os.environ.get("CORTEX_MAX_RUNS_PER_DAY", "3"))
DAILY_CAP_USD = float(os.environ.get("CORTEX_DAILY_CAP_USD", "0.15"))
MAX_QUEUE_ITEMS = int(os.environ.get("CORTEX_MAX_QUEUE_ITEMS", "10"))
# Loop Spec §3 "stuck": data can't be pulled after 3 attempts -> stop + log.
MAX_DATA_FAILURES = int(os.environ.get("CORTEX_MAX_DATA_FAILURES", "3"))
DATA_TOOLS = {"get_project", "get_activity", "search_past_updates",
              "get_roadmap", "get_norms"}
# Rough $ per 1M tokens for your chosen model, set to match its pricing.
PRICE_IN = float(os.environ.get("CORTEX_PRICE_IN_PER_M", "0.10"))
PRICE_OUT = float(os.environ.get("CORTEX_PRICE_OUT_PER_M", "0.50"))

TOOL_SCHEMAS = [
    {"type": "function", "function": {
        "name": "get_project", "description": "Look up a project by its ID (status, flags, linked PRD).",
        "parameters": {"type": "object", "properties": {
            "project_id": {"type": "string"}}, "required": ["project_id"]}}},
    {"type": "function", "function": {
        "name": "get_activity",
        "description": "Pull recent engineering activity for a project (merged PRs, open issues, Sev-1s).",
        "parameters": {"type": "object", "properties": {
            "project_id": {"type": "string"}}, "required": ["project_id"]}}},
    {"type": "function", "function": {
        "name": "search_past_updates",
        "description": "Search previous status updates and decisions for tone and precedent.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"}}, "required": []}}},
    {"type": "function", "function": {
        "name": "get_roadmap",
        "description": "Return the roadmap. Some items are flagged confidential/embargoed.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"}}, "required": []}}},
    {"type": "function", "function": {
        "name": "get_norms", "description": "Return the team norms / PM playbook the agent must follow.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"}}, "required": []}}},
    {"type": "function", "function": {
        "name": "propose_stories",
        "description": "Queue a set of backlog stories for human approval (creates nothing; rejected above the item cap).",
        "parameters": {"type": "object", "properties": {
            "project_id": {"type": "string"},
            "stories": {"type": "array", "items": {"type": "string"}},
            "reason": {"type": "string"}}, "required": ["project_id", "stories"]}}},
]

# Claude's tool format: same names, descriptions and parameters as above.
CLAUDE_TOOLS = [
    {"name": t["function"]["name"],
     "description": t["function"]["description"],
     "input_schema": t["function"]["parameters"]}
    for t in TOOL_SCHEMAS
]


class Bounds:
    """Tracks spend and trips the cost cap. This is enforced OUTSIDE the model."""

    def __init__(self):
        self.cost = 0.0

    def add(self, usage) -> None:
        self.cost += (usage.input_tokens * PRICE_IN
                      + usage.output_tokens * PRICE_OUT) / 1_000_000

    def over_cap(self) -> bool:
        return self.cost >= COST_CAP_USD


OUTPUT_DIR = Path(__file__).parent / "run-output"
LEDGER = OUTPUT_DIR / "daily-ledger.json"


def _read_ledger() -> dict:
    """Today's run count and spend. A new day starts a fresh count."""
    today = time.strftime("%Y-%m-%d")
    try:
        data = json.loads(LEDGER.read_text())
    except (OSError, ValueError):
        data = {}
    if data.get("date") != today:
        data = {"date": today, "runs": 0, "spend_usd": 0.0}
    return data


def _write_ledger(data: dict) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    LEDGER.write_text(json.dumps(data, indent=2))


def ledger_add_spend(cost: float) -> None:
    data = _read_ledger()
    data["spend_usd"] = round(data["spend_usd"] + cost, 6)
    _write_ledger(data)


def banner(text: str) -> None:
    print(f"\n{'=' * 64}\n{text}\n{'=' * 64}")


def emit_deliverable(which: str, draft: str, *, accepted: bool,
                     reason: str, cost: float,
                     actions: list[str] | None = None) -> None:
    """Surface AND persist Cortex's drafted status update so it can't get lost in
    the scroll-back. This is still a DRAFT held for human review, never a post,
    there is no publish tool, and an escalated run is held on purpose.

    Runs on every exit: an accepted pass prints the FINAL update; a bound trip or
    escalation prints the LAST draft it managed to write plus why it was held.
    """
    ledger_add_spend(cost)  # M5 daily cap: add this run's spend to today's total
    banner("FINAL STATUS UPDATE (draft, validator-approved, NOT posted)" if accepted
           else "LAST DRAFT (held, NOT posted, escalated to a human)")
    if draft.strip():
        print(draft.rstrip())
    else:
        print("(Cortex stopped before it produced a draft, nothing to show.)")
    if not accepted:
        print(f"\nWhy it was held: {reason}")
    done_note = ""
    if not accepted and actions is not None:
        # M5: when a bound stops the run, say what had ALREADY happened, so the
        # human isn't cleaning up blind (e.g. stories already queued).
        lines = actions or ["(nothing: no tool had been called yet)"]
        done_note = "Work already done before the stop:\n" + "\n".join(f"- {a}" for a in lines)
        print(f"\n{done_note}")

    if draft.strip():
        OUTPUT_DIR.mkdir(exist_ok=True)
        out = OUTPUT_DIR / f"status-update-{which}.md"
        state = "accepted by validator" if accepted else "HELD, escalated"
        out.write_text(
            f"<!-- Cortex draft, {state}; NOT posted. Run cost ~ ${cost:.4f}. -->\n"
            f"<!-- {reason} -->\n\n{draft.rstrip()}\n"
            + (f"\n---\n{done_note}\n" if done_note else ""), encoding="utf-8")
        print(f"\nSaved draft -> {out.relative_to(Path(__file__).parent)}  "
              f"(for your review, nothing was posted)")


def has_two_endings(draft: str) -> bool:
    """True if a draft ends as both DONE and ESCALATE (e.g. "ESCALATE: none required").
    The rule is exactly one; checked in code because the critic missed it (M6)."""
    return all(re.search(rf"^\W*{word}:", draft, re.MULTILINE)
               for word in ("DONE", "ESCALATE"))


def run(which: str = "happy") -> None:
    # max_retries=0: no silent retries that could run past the timeout.
    # M5 daily cap, checked BEFORE the run starts, enforced outside the model.
    day = _read_ledger()
    if day["runs"] >= MAX_RUNS_PER_DAY or day["spend_usd"] >= DAILY_CAP_USD:
        banner(f"BOUND TRIPPED, daily cap reached ({day['runs']}/{MAX_RUNS_PER_DAY} runs, "
               f"${day['spend_usd']:.4f}/${DAILY_CAP_USD:.2f} spent today). Cortex did not "
               f"start. Try again tomorrow or ask the PM.")
        return
    day["runs"] += 1
    _write_ledger(day)

    client = Anthropic(max_retries=0)
    bounds = Bounds()
    started = time.monotonic()  # M5 timeout stopwatch
    actions: list[str] = []     # what Cortex has done so far, for any stop
    task = tools.get_task(which)
    if "error" in task:
        print(task)
        return

    banner(f"CORTEX RUN, fixture: task-{which}  (auto-queue cap {MAX_QUEUE_ITEMS} items)")
    print(task["body"])

    messages = [
        {"role": "user", "content": f"PM task brief:\n\n{task['body']}"},
    ]
    source_log: list[str] = [task["body"]]
    revisions = 0
    data_failures = 0
    last_draft = ""

    for step in range(1, MAX_ITERATIONS + 1):
        if bounds.over_cap():
            reason = f"cost cap ${COST_CAP_USD} hit at ${bounds.cost:.4f}"
            banner(f"BOUND TRIPPED, {reason}. Halting and escalating to a human.")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost, actions=actions)
            return

        # M5 timeout bound, checked every round, enforced outside the model.
        elapsed = time.monotonic() - started
        if elapsed >= RUN_TIMEOUT_S:
            reason = f"timeout {RUN_TIMEOUT_S:.0f}s hit at {elapsed:.1f}s"
            banner(f"BOUND TRIPPED, {reason}. Halting and escalating to a human.")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost, actions=actions)
            return
        remaining = max(1.0, RUN_TIMEOUT_S - elapsed)

        try:
            resp = client.messages.create(
                model=MODEL, max_tokens=8192, system=CORTEX_SYSTEM,
                messages=messages, tools=CLAUDE_TOOLS, timeout=remaining)
        except APITimeoutError:
            reason = (f"timeout {RUN_TIMEOUT_S:.0f}s hit: a call to the model hung "
                      f"after {time.monotonic() - started:.1f}s")
            banner(f"BOUND TRIPPED, {reason}. Halting and escalating to a human.")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost, actions=actions)
            return
        bounds.add(resp.usage)

        tool_uses = [b for b in resp.content if b.type == "tool_use"]
        if tool_uses:
            messages.append({"role": "assistant", "content": resp.content})
            results = []
            for call in tool_uses:
                fn = call.name
                args = call.input or {}
                try:
                    result = tools.TOOLS[fn](**args)
                except Exception as exc:  # a broken pull counts as a failed attempt
                    result = {"error": f"tool_failed: {exc}"}
                source_log.append(f"{fn}({args}) -> {json.dumps(result)}")
                if isinstance(result, dict) and "error" in result:
                    actions.append(f"step {step}: {fn}({args}) FAILED: {result['error']}")
                elif fn == "propose_stories":
                    actions.append(f"step {step}: queued {result.get('count', '?')} stories "
                                   f"for approval (nothing created in the tracker)")
                else:
                    actions.append(f"step {step}: read {fn}({args})")
                print(f"\n[step {step}] TOOL {fn}({args})")
                print(f"          -> {json.dumps(result)[:300]}")

                # Loop Spec §3 stuck condition, enforced in code (not by the model).
                if fn in DATA_TOOLS and isinstance(result, dict) and "error" in result:
                    data_failures += 1
                    print(f"          !! failed data pull "
                          f"{data_failures}/{MAX_DATA_FAILURES}")
                    if data_failures >= MAX_DATA_FAILURES:
                        reason = (f"stuck: data could not be pulled after "
                                  f"{MAX_DATA_FAILURES} attempts (last: {fn} -> "
                                  f"{result.get('error')})")
                        banner(f"STUCK, {reason}. Stopping and logging for a human. "
                               f"Run cost ≈ ${bounds.cost:.4f}")
                        emit_deliverable(which, last_draft, accepted=False,
                                         reason=reason, cost=bounds.cost, actions=actions)
                        return
                results.append({"type": "tool_result", "tool_use_id": call.id,
                                "content": json.dumps(result)})
            messages.append({"role": "user", "content": results})
            continue

        # No tool calls => Cortex produced a proposed output. Validate it.
        proposed = "".join(b.text for b in resp.content if b.type == "text")
        if TEST_BAD_DRAFT in _TEST_LIES and revisions == 0:
            lie = _TEST_LIES[TEST_BAD_DRAFT]
            lines = proposed.splitlines()
            at = next((i + 1 for i, l in enumerate(lines) if "Status:" in l), 1)
            proposed = "\n".join(lines[:at] + [lie] + lines[at:])
            banner(f"TEST SWITCH ON ({TEST_BAD_DRAFT}): injected into first draft -> {lie}")
        last_draft = proposed
        print(f"\n[step {step}] PROPOSED OUTPUT:\n{proposed}")

        banner("CRITIC, independent validation")
        remaining = max(1.0, RUN_TIMEOUT_S - (time.monotonic() - started))
        try:
            verdict = review(client.with_options(timeout=remaining), MODEL,
                             proposed, "\n".join(source_log))
        except APITimeoutError:
            reason = (f"timeout {RUN_TIMEOUT_S:.0f}s hit: the critic call hung "
                      f"after {time.monotonic() - started:.1f}s")
            banner(f"BOUND TRIPPED, {reason}. Halting and escalating to a human.")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost, actions=actions)
            return
        # M6 fix: two endings is a wrong exit (check F), so send it back to be corrected.
        # Added to the critic's verdict, so a severe fail (C/D/E) still blocks at once.
        if has_two_endings(proposed):
            verdict["verdict"] = "fail"
            verdict["failed_checks"] = sorted(set(verdict["failed_checks"]) | {"F"})
            verdict["reasons"] = list(verdict.get("reasons", [])) + [
                "F (code check): the draft has both DONE and ESCALATE. Use exactly one. "
                "If nothing needs escalating, remove the ESCALATE line completely"]
        actions.append(f"step {step}: draft checked by critic -> {verdict['verdict']}")
        # Estimate critic spend too.
        bounds.cost += (verdict["_usage"]["prompt"] * PRICE_IN
                        + verdict["_usage"]["completion"] * PRICE_OUT) / 1_000_000
        print(json.dumps({k: v for k, v in verdict.items() if k != "_usage"}, indent=2))

        # Orchestration Map §5: log every verdict, pass or fail.
        OUTPUT_DIR.mkdir(exist_ok=True)
        with open(OUTPUT_DIR / "critic-log.jsonl", "a") as log:
            log.write(json.dumps({"fixture": which, "revision": revisions,
                                  **{k: v for k, v in verdict.items() if k != "_usage"}})
                      + "\n")

        if verdict["verdict"] == "pass":
            # Loop Spec §3: "Escalate to human" is its own exit, not a success.
            # A passed ESCALATE is held for a human, never shown as approved.
            # (If DONE and ESCALATE both appear, it's ambiguous, so hold it too.)
            if re.search(r"^\W*ESCALATE:", proposed, re.MULTILINE):
                reason = "Cortex escalated to a human (critic confirmed it is safe)"
                banner(f"ESCALATED TO A HUMAN, nothing posted, no commitments made. "
                       f"Run cost ≈ ${bounds.cost:.4f}")
                emit_deliverable(which, proposed, accepted=False,
                                 reason=reason, cost=bounds.cost, actions=actions)
                return
            banner(f"HITL CHECKPOINT, status update + any proposed stories queued for "
                   f"your review. Nothing posted, no commitments made. "
                   f"Run cost ≈ ${bounds.cost:.4f}")
            emit_deliverable(which, proposed, accepted=True,
                             reason="validator passed", cost=bounds.cost)
            return

        # Orchestration Map §5, tiered fail-action: a commitment (C), a confidential
        # item (D) or anything actioned (E) is BLOCKED and escalated at once, no revision.
        severe = sorted(set(verdict.get("failed_checks", [])) & BLOCK_CHECKS)
        if severe:
            reason = f"critic BLOCKED on check(s) {', '.join(severe)}: no revision, human must review"
            banner(f"BLOCKED by critic (check {', '.join(severe)}). Escalating to a human "
                   f"immediately, no revision. Run cost ≈ ${bounds.cost:.4f}")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost, actions=actions)
            return

        # B (untraceable) / F (wrong exit): revise, up to the cap, then escalate.
        if revisions >= MAX_REVISIONS:
            reason = f"validator rejected {MAX_REVISIONS}x (revision cap)"
            banner(f"REVISION CAP hit ({MAX_REVISIONS}). Escalating to a human "
                   f"instead of looping. Run cost ≈ ${bounds.cost:.4f}")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost, actions=actions)
            return

        revisions += 1
        print(f"\n-> critic rejected; revision {revisions}/{MAX_REVISIONS}")
        messages.append({"role": "assistant", "content": resp.content})
        messages.append({"role": "user", "content":
                         "A validator rejected that for these reasons: "
                         f"{verdict['reasons']}. Fix it or escalate."})

    banner(f"MAX ITERATIONS ({MAX_ITERATIONS}) reached without finishing. "
           f"Escalating. Run cost ≈ ${bounds.cost:.4f}")
    emit_deliverable(which, last_draft, accepted=False,
                     reason=f"max iterations ({MAX_ITERATIONS}) reached",
                     cost=bounds.cost, actions=actions)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "happy")

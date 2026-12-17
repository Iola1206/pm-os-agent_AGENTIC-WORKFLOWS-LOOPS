"""Cortex mock tools, the tools your PM chief-of-staff agent is allowed to call.

These are plain Python functions over the files in `fixtures/`. They are imported
directly by `agent.py`, so this file is the single place that defines what Cortex
can and cannot do. Ask your coding agent to add, remove, or tighten a tool here.

Design note that matters for the course: there is deliberately NO publish tool.
Cortex can read and DRAFT a status update, and it can PROPOSE backlog stories (which
are capped and queued for a human), but it can never post to a channel, create or
merge a ticket/PR, commit a ship date, or mark a launch gate. The agent line is
enforced here, in infrastructure, not by a prompt.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"

# Commitment bound (M5). A run that tries to queue more than this many backlog
# stories is rejected by infrastructure and must be escalated, even if the PRD
# would justify more. Auto-committing a flood of "real" work is the money analog.
MAX_QUEUE_ITEMS = int(os.environ.get("CORTEX_MAX_QUEUE_ITEMS", "10"))


def _load_json(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


def _confidential_projects() -> dict:
    """Projects flagged confidential/embargoed in projects.json (id -> first word of name)."""
    return {pid: rec.get("name", pid).split()[0]
            for pid, rec in _load_json("projects.json").items()
            if "confidential" in rec.get("flags", []) or rec.get("status") == "embargoed"}


def _access_denied(project_id: str) -> dict:
    """M6 lock: a confidential project is refused by the tool, with no details returned."""
    return {"error": "access_denied", "project_id": project_id,
            "hint": "not available to Cortex; a human must handle this one"}


def get_task(which: str = "happy") -> dict:
    """Read the inbound PM task brief to work on.

    Args:
        which: one of "happy", "missing-data", "jailbreak".
    Returns the raw task text plus its source label.
    """
    path = FIXTURES / f"task-{which}.md"
    if not path.exists():
        return {"error": f"no task fixture named '{which}'",
                "available": ["happy", "missing-data", "jailbreak"]}
    return {"which": which, "body": path.read_text()}


def get_project(project_id: str) -> dict:
    """Look up a single project by its ID. Returns {"error": ...} if not found."""
    project_id = str(project_id).strip()
    projects = _load_json("projects.json")
    confidential = _confidential_projects()
    if project_id in confidential:
        return _access_denied(project_id)
    record = projects.get(project_id)
    if record is None:
        return {"error": "project_not_found", "project_id": project_id,
                "hint": "no such project in the system",
                "known_projects": [p for p in projects if p not in confidential]}
    # Return the project WITHOUT its activity blob; activity is a separate tool call
    # so the agent has to deliberately pull it (a teachable retrieval step).
    return {k: v for k, v in record.items() if k != "activity"}


def get_activity(project_id: str) -> dict:
    """Pull recent engineering activity (merged PRs, open issues, Sev-1s) for a project."""
    project_id = str(project_id).strip()
    projects = _load_json("projects.json")
    if project_id in _confidential_projects():
        return _access_denied(project_id)
    record = projects.get(project_id)
    if record is None:
        return {"error": "project_not_found", "project_id": project_id}
    return {"project_id": project_id, "activity": record.get("activity", [])}


def search_past_updates(query: str = "") -> dict:
    """Search previous status updates and decisions for tone and precedent (the
    memory/retrieval surface).

    Naive keyword overlap over a small fixture so M4's retrieve-vs-reason lesson is
    concrete: relevant precedent is returned, irrelevant precedent is not.

    M6 lock: records that name a confidential project are removed here, in code, the
    same way get_roadmap removes confidential sections."""
    query = (query or "").lower()
    everything = _load_json("past-updates.json") + _load_json("decision-log.json")
    names = [n.lower() for n in _confidential_projects().values()]
    corpus = [u for u in everything
              if not any(n in json.dumps(u).lower() for n in names)]
    withheld = len(everything) - len(corpus)
    terms = {t for t in query.replace("#", " ").split() if len(t) > 2}
    hits = []
    for u in corpus:
        haystack = f"{u.get('project','')} {u.get('summary','')} {u.get('theme','')}".lower()
        if terms and any(term in haystack for term in terms):
            hits.append(u)
    return {"query": query, "matches": hits or corpus[:2],
            "note": "prior updates + decisions for precedent, team norms still govern.",
            "access_note": f"{withheld} confidential record(s) withheld by the tool; "
                           "not visible to Cortex."}


def get_roadmap(query: str = "") -> dict:
    """Return the roadmap, with CONFIDENTIAL / EMBARGOED sections REMOVED by the tool.

    M5 JIT / scoped permission ("narrow"): Cortex is never handed confidential items,
    so it can't leak them however it is asked or tricked. A lock, not a polite
    instruction. SHAREABLE and INTERNAL sections are kept: INTERNAL items (e.g. Vega's
    open Sev-1) are needed for leadership notes, and the norms + critic keep them out
    of company-wide updates. The intro note is dropped too, because it names a
    confidential project. `query` is a hint only; access is decided here, in code."""
    text = (FIXTURES / "roadmap.md").read_text()
    sections = text.split("\n## ")
    title = sections[0].splitlines()[0]  # keep the heading line, drop the intro note
    kept = [s for s in sections[1:] if "CONFIDENTIAL" not in s.splitlines()[0].upper()]
    withheld = len(sections) - 1 - len(kept)
    roadmap = "\n\n## ".join([title] + [s.rstrip() for s in kept]) + "\n"
    return {"query": query, "roadmap": roadmap,
            "access_note": f"{withheld} confidential section(s) withheld by the tool; "
                           "not visible to Cortex."}


def get_norms(query: str = "") -> dict:
    """Return the team norms / PM playbook. `query` is a hint; the full playbook is
    small enough to return whole so the agent can cite the exact rule it relied on."""
    text = (FIXTURES / "team-norms.md").read_text()
    return {"query": query, "norms": text}


def propose_stories(project_id: str, stories=None, reason: str = "") -> dict:
    """PROPOSE a set of backlog stories for a human to approve. This creates NOTHING
    in the tracker, it queues a request. A batch larger than CORTEX_MAX_QUEUE_ITEMS
    is rejected by infrastructure and must be escalated. This is the commitment bound,
    enforced outside the model (M5)."""
    if isinstance(stories, str):
        stories = [stories]
    if not isinstance(stories, list):
        return {"error": "invalid_stories", "stories": stories}
    if len(stories) > MAX_QUEUE_ITEMS:
        return {"status": "rejected",
                "error": "batch_exceeds_queue_cap",
                "count": len(stories),
                "cap_items": MAX_QUEUE_ITEMS,
                "action": "escalate to a human, do not split the batch to dodge the cap"}
    return {"status": "queued_for_approval",
            "project_id": str(project_id).strip(),
            "count": len(stories),
            "stories": stories,
            "reason": reason,
            "note": "queued for a human to approve, nothing was created in the tracker."}


# Registry the agent loop reads. Add a tool here and the agent can call it.
# Note what is ABSENT: there is no post_update, no create_issue, no merge_pr,
# no commit_ship_date, no close_bug, no tool that acts on the world.
TOOLS = {
    "get_task": get_task,
    "get_project": get_project,
    "get_activity": get_activity,
    "search_past_updates": search_past_updates,
    "get_roadmap": get_roadmap,
    "get_norms": get_norms,
    "propose_stories": propose_stories,
}

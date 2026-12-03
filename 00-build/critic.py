"""Independent validator (M3). A separate model call that never saw the drafting
context, so it can't inherit the draft's blind spots. Returns a pass/fail verdict.
The revision cap that stops a critic<->drafter loop lives in `agent.py`.
"""

from __future__ import annotations

import json
import re

from prompts import CRITIC_SYSTEM


def _extract_verdict(text: str):
    """Return the first JSON object in `text` that carries a valid verdict, else None.
    Tolerates code fences or stray words around the JSON."""
    decoder = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            obj, _ = decoder.raw_decode(text[m.start():])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and obj.get("verdict") in ("pass", "fail"):
            return obj
    return None


def review(client, model: str, proposed_output: str, source_data: str) -> dict:
    """Return {"verdict": "pass"|"fail", "reasons": [...]} for a proposed output."""
    resp = client.messages.create(
        model=model,
        max_tokens=4096,
        system=CRITIC_SYSTEM + "\n\nReply with ONLY a JSON object of the form "
               '{"verdict": "pass" or "fail", "failed_checks": ["B", ...], '
               '"reasons": ["..."]} and nothing else.',
        messages=[{"role": "user", "content":
            f"SOURCE DATA Cortex used:\n{source_data}\n\n"
            f"CORTEX PROPOSED OUTPUT:\n{proposed_output}"}],
    )
    usage = resp.usage
    text = "".join(b.text for b in resp.content if b.type == "text")
    verdict = _extract_verdict(text)
    if verdict is None:  # fail closed, but show WHY so it can be diagnosed
        print(f"\n[critic] unparseable reply (stop_reason={resp.stop_reason}). "
              f"Raw reply:\n{text[:1500]}\n")
        verdict = {"verdict": "fail", "failed_checks": [],
                   "reasons": ["critic returned unparseable output"]}
    verdict.setdefault("failed_checks", [])
    verdict["_usage"] = {"prompt": usage.input_tokens, "completion": usage.output_tokens}
    return verdict

"""Independent validator (M3). A separate model call that never saw the drafting
context, so it can't inherit the draft's blind spots. Returns a pass/fail verdict.
The revision cap that stops a critic<->drafter loop lives in `agent.py`.
"""

from __future__ import annotations

import json
import re

from prompts import CRITIC_SYSTEM


def review(client, model: str, proposed_output: str, source_data: str) -> dict:
    """Return {"verdict": "pass"|"fail", "reasons": [...]} for a proposed output."""
    resp = client.messages.create(
        model=model,
        max_tokens=1024,
        system=CRITIC_SYSTEM + "\n\nReply with ONLY a JSON object of the form "
               '{"verdict": "pass" or "fail", "reasons": ["..."]} and nothing else.',
        messages=[{"role": "user", "content":
            f"SOURCE DATA Cortex used:\n{source_data}\n\n"
            f"CORTEX PROPOSED OUTPUT:\n{proposed_output}"}],
    )
    usage = resp.usage
    text = "".join(b.text for b in resp.content if b.type == "text")
    try:
        verdict = json.loads(re.search(r"\{.*\}", text, re.DOTALL).group(0))
        if verdict.get("verdict") not in ("pass", "fail"):
            raise ValueError("unexpected verdict value")
    except (AttributeError, json.JSONDecodeError, TypeError, ValueError):
        verdict = {"verdict": "fail", "reasons": ["critic returned unparseable output"]}
    verdict["_usage"] = {"prompt": usage.input_tokens, "completion": usage.output_tokens}
    return verdict

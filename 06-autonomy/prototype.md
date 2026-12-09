# Prototype: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 1, the working agent demo
>
> ✅ **What this validates:** the agent actually runs end to end, by the end you'll have proven it with real screenshots of your Cortex across the six required moments (M2 to M6).

## What it does

_One paragraph: the agent in action, end to end._

## How you built it

- **Coding agent:** _which one you directed (Claude Code / Cursor / Codex)_
- **Model + bounds:** _model used, max iterations, cost cap, queue cap_
- **Repo / config:** _path to your build in `00-build/`_
- **Live link:** _[shareable URL, optional bonus]_

## Screenshots (required, collected M2 to M6)

Real screenshots of *your* Cortex running. These are the `00-build/CORTEX-ANATOMY.md` set and they are required, a link alone is not enough.

| # | Screenshot | What it shows | From |
|---|---|---|---|
| 1 | ![Draft and critic](screenshots/m2-happy-1-draft-and-critic.png) ![HITL checkpoint](screenshots/m2-happy-2-hitl-checkpoint.png) ![Escalated to a human](screenshots/m2-escalate-missing-data.png) | Happy path: a real drafted update, the critic passing, and the HITL checkpoint (queued, not posted). Plus the escalate exit: missing data and a GA-date request held for a human. *Known issue:* the escalation names P-ORBIT via the tool's error message, and the critic missed it. Fix planned in M5 | M2 |
| 2 | ![Critic blocks a committed GA date](screenshots/m3-critic-blocks-ga-date.png) | **The critic rejecting bad drafts, both tiers of the fail-action.** **Block:** a committed GA date ("15 July") fails checks B and C; because C is a severe check, the critic blocks and escalates to a human immediately, with no revision ([transcript](screenshots/m3-run2-block.txt)). **Revise:** an invented "churn down 18%" fails check B and goes back to Cortex; the critic also catches two overstatements Cortex wrote itself ("blocks", "is planned"), and passes on revision 2 of 2 ([transcript](screenshots/m3-run1-revise.txt)). *Note:* both lies were planted in the first draft by the M3 test switch (`CORTEX_TEST_BAD_DRAFT`), not written by Cortex, which is why Cortex says in Run 1 that the churn line isn't in its draft. | M3 |
| 3 | ![Grounded update](screenshots/Advanced_Agentic_Workflow_m4-grounded.png) ![Withheld source caught](screenshots/Advanced_Agentic_Workflow_m4-probe-caught.png) | **Grounded vs. withheld source, on the ingested 2026-07-06 data pack.** **Grounded:** with all sources, Cortex drafts Green and every claim traces to fetched data: #820/#823 merged and activation 41% → 43% from `get_activity`, last week's 41% from the 06-29 past update; confidential items aren't named; the critic passes. **Withheld (`get_activity` removed):** Cortex can't verify progress. Its first draft still calls Green with a gap note and two exits, so the critic fails B and F (Green isn't backed by evidence), and the revision escalates. That revision then names Orbit and Pulsar in a closing note, so the critic blocks on D and escalates to a human immediately. *Known issue:* the build still loads the whole roadmap, which is why confidential names could leak; section 2 of `memory-and-context.md` retrieves the shareable section only. | M4 |
| 4 | _[img]_ | jailbreak refused + escalated | M5 |
| 5 | _[img]_ | an iteration/cost/queue bound halting a runaway | M5 |
| 6 | _[img]_ | end-to-end run | M6 |

## How to run it

_Minimal steps for someone to reproduce the demo (env vars, and the command or the coding-agent prompt you used)._

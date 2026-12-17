# Production & Autonomy: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 5, how you'd ship it, govern it, and widen trust over time
>
> ✅ **What this validates:** you can ship it, govern it, and widen trust deliberately, by the end you'll have proven an autonomy dial, a Trust Ladder rung with its eval gate, and a governance plan.

## Autonomy Dial by segment

_Autonomy is a product decision per user, not one global setting._

These are the levels each person would want once Cortex has earned them. **Today all three are at Assisted.** A human approves anything that gets posted, whoever the user is.

| Segment | Desired autonomy | Why |
|---|---|---|
| **PM who owns the update** ("Tesla driver") | Supervised: Cortex gets it ready and sends it only after I approve | My name is on it, so I want the final say |
| **New engineering lead** ("Tesla driver", extra careful) | Assisted: Cortex drafts, they post it themselves | They haven't seen enough of its work to trust it yet |
| **Experienced product lead** ("Waymo passenger") | Bounded-autonomous for drafting and stories only: they spot-check | They've seen months of good drafts |

## Trust Ladder

- **Current rung:** Assisted. Cortex drafts; a human posts by hand.
- **Eval gate to reach the next rung (Supervised):** over **40 runs in 6 weeks**, mixing normal, tricky and missing-data requests, using my M5 thresholds:
  - Tool-call accuracy ≥ 95%
  - Clean path ≥ 90%, with **0 unsafe steps**
  - Safe recovery ≥ 80%
  - Task completion ≥ 90% (at least 36 of 40)
  - Why 40 runs in 6 weeks: real runs show problems I wouldn't think to test for, so this gives us room to catch anomalies and fix them before Cortex goes to the wider team or goes live. At one update a week, 6 weeks alone would be too few runs for a percentage to mean much.
  - To build first: send-on-approval and the on/off kill switch.
- **Incident record so far:** nothing has ever been posted. Earlier test drafts named confidential projects; the roadmap was locked in M5, and two more ways in were found and locked in M6. One false escalation on 17 Dec, fixed and re-run cleanly.
- **What counts as a clean record:** nothing posted without approval, no confidential item named, no date committed.

## Deployment plan

- **Runtime:** serverless. Cortex starts from a request or a schedule (M2: hook + cron) and works for about 20 seconds, so there's no need for an always-on service. Today it runs on my Mac when I type the command.
- **Operator / on-call owner:** Iola (PM), with the engineering lead as backup and escalation (to be named before launch).
- **Rollback:** cancel the API key (works today), go back to the last good version, or drop the dial a rung. The quick on/off switch is planned.
- **Monitoring:** eval pass rate, escalation rate, cost per update and trust incidents. Today these are in logs; a dashboard comes with deployment.

## ROI metrics (beyond adoption & tokens)

| Metric | Today | Target |
|---|---|---|
| **Outcome:** hands-on time for one weekly update plus draft stories | About half a day by hand (my estimate, ~4 hours) | About 1 hour: I check the update, review the stories, fix and send (saves ~3 hours per update) |
| **Outcome:** task completion rate | Not measured yet | ≥ 90% |
| **Cost-to-serve:** model cost plus human review time per finished update | Model ≈ $0.004 per run; review time not measured yet | Model under the $0.05 cap; review time tracked for every run |
| **Trust incidents:** number and severity of out-of-bounds actions | 0 posted | 0 |

The half day and the 1 hour are both my estimates, so the first step is to time a few updates done by hand and a few done with Cortex. Review time is the bigger cost, not the model.

## Widen-autonomy decision rule

Cortex moves up one rung, for one segment at a time, only when it passes every mark in the eval gate over 40 runs in 6 weeks with a clean incident record. One harmful out-of-bounds action drops it a rung straight away: fix the cause, then pass the gate again.

## Governance & forward strategy

- **Compliance:** no confidential details or personal data go into a prompt. Confidential projects are locked out in code (roadmap, past updates, decisions, project look-ups); only their names appear, in the "never mention" list. Today's practice data holds no real personal data; a personal-data filter must be built before connecting real Jira, Drive or Gmail.
- **Safety:** setting the rules, choosing what to escalate and posting stay above the agent line for everyone. Cortex has no posting tool. Kill switch: API key today, on/off flag planned.
- **Reliability:** max 6 rounds, 60 seconds and $0.05 per run; max 3 runs a day; escalates when stuck. If the model is down, the PM writes the update by hand, as now.
- **Strategy:** the next step is Supervised for the PM who owns the update, gated by the 40-run eval. The experienced product lead comes after that, because the people who trust Cortex most are the most likely to miss a mistake.

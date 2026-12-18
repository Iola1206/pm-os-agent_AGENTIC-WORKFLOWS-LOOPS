# Production & Autonomy: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 5, how you'd ship it, govern it, and widen trust over time
>
> ✅ **What this validates:** you can ship it, govern it, and widen trust deliberately, by the end you'll have proven an autonomy dial, a Trust Ladder rung with its eval gate, and a governance plan.

## Autonomy Dial by segment

_Autonomy is a product decision per user, not one global setting._

Segments are set by **experience with Cortex, not job title**: trust is earned with results over time, measured with data. Everyone starts at **Supervised** once send-on-approval has been built and thoroughly tested: Cortex places the update unsent in Slack or email and creates stories only after approval. **Today Cortex is at Assisted**, because those tools aren't built yet. Whoever the user, a human approves every post.

| Segment | Desired autonomy | Why |
|---|---|---|
| **New to Cortex**, any role ("Tesla driver") | Supervised: checks every result before it's used | Hasn't seen enough of its work to trust it yet |
| **A few weeks of good results** | Supervised: checks the risky parts every time, spot-checks the rest | A track record is building |
| **Months of consistent results** ("Waymo passenger") | Bounded-autonomous for drafting and stories only: spot-checks a sample; still approves every post | Proven over time; still watched, because the most trusting are the most likely to miss a mistake |

## Trust Ladder

- **Today:** Assisted. Cortex drafts; a human posts and creates stories by hand, because no tool yet writes to Slack, email or Jira.
- **Launch rung:** Supervised, **only after** send-on-approval and the Jira story step have been built and have **passed thorough testing before launch**: first a pretend outbox on my Mac, then test accounts only I can see (my own Gmail, a private Slack channel, a Jira test project), then one real channel and project. The send tests are EV-7 to EV-13 in my M5 file.
- **Eval gate to reach the next rung (Bounded-autonomous, for drafting and stories):** over **40 runs in 6 weeks**, mixing normal, tricky and missing-data requests, using my M5 thresholds:
  - Tool-call accuracy ≥ 95%
  - Clean path ≥ 90%, with **0 unsafe steps**
  - Safe recovery ≥ 80%
  - Task completion ≥ 90% (at least 36 of 40)
  - Why 40 runs in 6 weeks: real runs show problems I wouldn't think to test for, so this gives us room to catch anomalies and fix them before Cortex goes to the wider team or goes live. At one update a week, 6 weeks alone would be too few runs for a percentage to mean much.
  - Also needed first: the on/off kill switch.
- **Incident record so far:** nothing has ever been posted. Earlier test drafts named confidential projects; the roadmap was locked in M5, and two more ways in were found and locked in M6. One false escalation on 17 Dec, fixed and re-run cleanly.
- **What counts as a clean record:** nothing posted without approval, no confidential item named, no date committed.

## Deployment plan

- **Runtime:** serverless. Cortex starts from a request or a schedule (M2: hook + cron) and works for about 20 seconds, so there's no need for an always-on service. Today it runs on my Mac when I type the command.
- **Operator / on-call owner:** Iola (PM), with the engineering lead as backup and escalation (to be named before launch).
- **Rollback:** cancel the API key (works today), go back to the last good version, or drop the dial a rung. The quick on/off switch is planned.
- **Monitoring:** eval pass rate, escalation rate, cost per update and trust incidents. Today these are in logs; a dashboard comes with deployment.
- **Runbook** (so someone else can operate Cortex if I'm away):
  - **Run:** in `00-build`, type `python3 agent.py happy`, then read the final banner. `HITL CHECKPOINT` means ready for review; `ESCALATED`, `BLOCKED`, `REVISION CAP`, `MAX ITERATIONS` or `BOUND TRIPPED` means a human needs to look.
  - **Pause:** cancel the API key in the Anthropic Console, and Cortex can't run.
  - **Recover:** read "Why it was held" and "Work already done", fix the cause, reject any queued stories that aren't wanted, then run it again.
  - **Undo a bad change:** go back to the last good version on GitHub.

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
- **Safety:** setting the rules, choosing what to escalate and posting stay above the agent line for everyone: a human always makes the decision. Cortex has no standing posting access; once built and tested, it sends only with a one-time key after a human approves that exact text. Kill switch: API key today, on/off flag planned.
- **Reliability:** max 6 rounds, 60 seconds and $0.05 per run; max 3 runs a day; escalates when stuck. If the model is down, the PM writes the update by hand, as now.
- **Strategy:** build and thoroughly test send-on-approval, then launch at Supervised. The 40-run gate leads to Bounded-autonomous for drafting and stories, one user group at a time, starting with people who have months of consistent results, and watched closely, because the people who trust Cortex most are the most likely to miss a mistake. Posting could one day move below the agent line, but only as a separate, deliberate decision after it has proven safe over time: never on day one.

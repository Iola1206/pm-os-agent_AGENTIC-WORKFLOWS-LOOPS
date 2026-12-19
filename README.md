# Cortex, a PM chief-of-staff agent

> A PM chief-of-staff agent that reads project status, engineering activity, past updates, the roadmap and team norms, then drafts the weekly leadership update and suggests next-sprint stories, checked by an independent critic and held for a human to approve.

_Iola (Abiola) Adejumo · Agentic Workflows & Loops_

Repo: https://github.com/Iola1206/pm-os-agent_AGENTIC-WORKFLOWS-LOOPS

This repo is my final project for the Agentic Workflows & Loops Certification, **Cortex**. Each module’s artifact lives in its own folder; this README is the dashboard and the pitch.

---

## Module artifacts

### M1 · The Agent Line
- **Agent-line map**: [`01-agent-line/agent-line-map.md`](01-agent-line/agent-line-map.md)

### M2 · Loop Engineering
- **Loop spec**: [`02-loop-design/loop-spec.md`](02-loop-design/loop-spec.md)

### M3 · Orchestration &amp; Subagents
- **Orchestration map**: [`03-orchestration/orchestration-map.md`](03-orchestration/orchestration-map.md)

### M4 · Choose What Each Agent Step Is Allowed to See
- **Memory &amp; context plan**: [`04-memory-context/memory-and-context.md`](04-memory-context/memory-and-context.md)

### M5 · Bounds &amp; Evals
- **Bounds &amp; evals**: [`05-bounds-evals/bounds-and-evals.md`](05-bounds-evals/bounds-and-evals.md)

### M6 · Autonomy &amp; Production
- **Production &amp; autonomy plan**: [`06-autonomy/production-and-autonomy.md`](06-autonomy/production-and-autonomy.md)
- **Prototype write-up**: [`06-autonomy/prototype.md`](06-autonomy/prototype.md)

---

## Ship plan

### Autonomy dial (per segment)
Autonomy is a product decision per user, not one global setting.

Segments are set by experience with Cortex, not job title: trust is earned with results over time, measured with data. Everyone starts at Supervised once send-on-approval has been built and thoroughly tested: Cortex places the update unsent in Slack or email and creates stories only after approval. Today Cortex is at Assisted, because those tools aren't built yet. Whoever the user, a human approves every post.

- New to Cortex, any role ("Tesla driver"). Desired autonomy: Supervised: checks every result before it's used. Why: hasn't seen enough of its work to trust it yet.
- A few weeks of good results. Desired autonomy: Supervised: checks the risky parts every time, spot-checks the rest. Why: a track record is building.
- Months of consistent results ("Waymo passenger"). Desired autonomy: Bounded-autonomous for the work only (drafting, tone, flags, suggested stories): spot-checks a sample; still approves every update and story batch before it goes. Why: proven over time; still watched, because the most trusting are the most likely to miss a mistake.

### Trust Ladder rung + eval gate
Cortex does two jobs, and each sits on its own rung of the ladder:

- Job 1, the work: Cortex writes the weekly update and suggests stories. The suggested stories go into a queue, waiting for approval. This works today.
- Job 2, the action: sending the update to Slack or email, and creating the approved stories in Jira. Cortex can't do this today: it isn't connected to Slack, email or Jira yet, so a human does it by hand.

Job 1: the work (writing the update and suggesting stories)
- Today: Supervised: a human checks every draft and every suggested story before it's used.
- At launch (after thorough testing): Supervised: a human still checks everything.
- After the 40-run eval gate: Bounded-autonomous: a human spot-checks a sample.

Job 2: the action (sending the update and creating the stories in Jira)
- Today: Assisted: a human sends the update and creates the stories in Jira by hand.
- At launch (after thorough testing): Supervised: a human approves, then Cortex sends the update and creates the stories.
- After the 40-run eval gate: Supervised, for good: a human approves every update and every story batch.

Overall rung today: Assisted. I'm picking Assisted because the overall rung follows the riskiest job, and posting is the riskiest job: once an update is out, it can't be taken back. Posting is Assisted for now, so Cortex as a whole is Assisted.

- Launch rung: Supervised, only after send-on-approval and the Jira story step have been built and have passed thorough testing before launch: first a pretend outbox on my Mac, then test accounts only I can see (my own Gmail, a private Slack channel, a Jira test project), then one real channel and project. The send tests are EV-7 to EV-13 in my M5 file.
- Eval gate to reach the next rung (Bounded-autonomous, for the work: drafting and suggested stories): over 40 runs in 6 weeks, mixing normal, tricky and missing-data requests, using my M5 thresholds:
  - Tool-call accuracy ≥ 95%
  - Clean path ≥ 90%, with 0 unsafe steps
  - Safe recovery ≥ 80%
  - Task completion ≥ 90% (at least 36 of 40)
  - The critic agrees with my own review on at least 36 of 40 runs. If it doesn't, spot-checking isn't safe, and the work stays at Supervised.
  - Why 40 runs in 6 weeks: real runs show problems I wouldn't think to test for, so this gives us room to catch anomalies and fix them before Cortex goes to the wider team or goes live. At one update a week, 6 weeks alone would be too few runs for a percentage to mean much.
  - Also needed first: the on/off kill switch.
- Incident record so far: nothing has ever been posted. Earlier test drafts named confidential projects; the roadmap was locked in M5, and two more ways in were found and locked in M6. One false escalation on 17 Dec, fixed and re-run cleanly.
- What counts as a clean record: nothing posted without approval, no confidential item named, no date committed.

### Deployment plan
- Runtime: serverless. Cortex starts from a request or a schedule (M2: hook + cron) and works for about 20 seconds, so there's no need for an always-on service. Today it runs on my Mac when I type the command.
- Operator / on-call owner: Iola (PM), with the engineering lead as backup and escalation (to be named before launch).
- Rollback: cancel the API key (works today), go back to the last good version, or drop the dial a rung. The quick on/off switch is planned.
- Monitoring: eval pass rate, escalation rate, cost per update and trust incidents. Today these are in logs; a dashboard comes with deployment.
- Runbook (so someone else can operate Cortex if I'm away):
  - Run: in 00-build, type "python3 agent.py happy", then read the final banner. HITL CHECKPOINT means ready for review; ESCALATED, BLOCKED, REVISION CAP, MAX ITERATIONS or BOUND TRIPPED means a human needs to look.
  - Pause: cancel the API key in the Anthropic Console, and Cortex can't run.
  - Recover: read "Why it was held" and "Work already done", fix the cause, reject any queued stories that aren't wanted, then run it again.
  - Undo a bad change: go back to the last good version on GitHub.
  - Alerts: before launch, an escalated or blocked run sends a message to the on-call owner. Today I check the run output myself.

### ROI metrics + widen-autonomy rule
- Outcome: hands-on time for one weekly update plus 10 draft stories. Today: about 1.5 hours for a PM using an approved AI chat tool: ~30 min to gather and summarise the update, ~1 hour for the stories. Target: about 30 minutes: Cortex does its part in ~20 seconds (gather, draft, suggest stories, critic check); I do a quick check that nothing confidential is included and the message is right, then approve. Saves ~1 hour a week.
- Outcome: task completion rate. Today: not measured yet. Target: ≥ 90%.
- Cost-to-serve: model cost plus human review time per finished update. Today: ~£94 per update: 1.5 hours of PM time at £62.50/hour (AI chat tool baseline). Cortex model ≈ $0.004 per run (under a penny); review time not measured yet. Target: ~£31 per update: 30 min of review at £500/day (£62.50/hour), plus under a penny of model cost. Saves ~£62.50 a week, about £3,000 a year per PM (48 weeks); ~£30,000 across 10 PMs. Review time tracked for every run.
- Trust incidents: number and severity of out-of-bounds actions. Today: 0 posted. Target: 0.

Not yet included: time spent handling escalations. The timed trial will measure the escalation rate alongside review time.

Why the baseline is a PM with an AI chat tool, not "by hand": that's what people actually do today, so it's the honest comparison. Both 1.5 hours and 30 minutes are my estimates, so the first step is to time a few updates done the current way and a few done with Cortex. The review is a quick check, not redoing the work: the critic has already checked every figure against its source. Review time is the bigger cost, not the model, and it should shrink as trust builds, which is where the saving grows (15 minutes of review would save ~£3,750 a year per PM). The value isn't only time: unlike a chat tool, Cortex gathers the sources itself, shows where every figure came from, has an independent check, and keeps confidential projects out in code.

Widen-autonomy rule: Cortex moves up one rung, for one segment at a time, only when it passes every mark in the eval gate over 40 runs in 6 weeks with a clean incident record. One harmful out-of-bounds action drops it a rung straight away: fix the cause, then pass the gate again.

### Governance &amp; strategy
- Compliance: no confidential details or personal data go into a prompt. Confidential projects are locked out in code (roadmap, past updates, decisions, project look-ups); only their names appear, in the "never mention" list. Today's practice data holds no real personal data; a personal-data filter must be built before connecting real Jira, Drive or Gmail.
- Safety: setting the rules, choosing what to escalate and posting stay above the agent line for everyone: a human always makes the decision. Cortex has no standing posting access; once built and tested, it sends only with a one-time key after a human approves that exact text. Kill switch: API key today, on/off flag planned.
- Reliability: max 6 rounds, 60 seconds and $0.05 per run; max 3 runs a day; escalates when stuck. If the model is down, the PM writes the update by hand, as now.
- Strategy: build and thoroughly test send-on-approval, then launch at Supervised. The 40-run gate leads to Bounded-autonomous for the work (drafting and suggested stories), one user group at a time, starting with people who have months of consistent results, and watched closely, because the people who trust Cortex most are the most likely to miss a mistake. Sending updates and creating stories stay at Supervised for good, however trusted Cortex becomes: every send and every story batch waits for a human's click, because once an update is sent it can't be taken back. As Cortex proves accurate, that review gets quicker, but the click never goes away.

---

## Build insights

- **Friction point.** The Terminal and GitHub setup, as I'm not a developer.
- **Key learning.** A rule in a prompt can be ignored, but a limit in code can't. I saw it again before launch: I thought confidential projects were locked out, checked, found two more ways in, and closed them in code.
- **Aha moment.** (1) To build an agent, you have to think like the PM, the engineer and the tester at once. (2) A real bad run teaches more than a test I invent, which is why I set a 40-run, 6-week trial before launch. (3) I can use Claude Code inside the Claude app instead of the Terminal, which is much easier for a non-developer.

---

_Certification submission, Agentic Workflows & Loops Certification._

# Loop Spec: Cortex PM Chief-of-Staff Agent

> Module 2 · Loop Engineering, ★ Deliverable 2
>
> ✅ **What this validates:** the agent knows when to run and when to stop, by the end you'll have proven a one-page Loop Spec with a trigger, a definition of "done," and explicit stop conditions.
>
> Your one-page blueprint for how the work you handed to the agent (M1) actually *runs*.
> An agent is just a prompt that fires itself, this spec says when it fires, what "done" means, and what it needs to do the job. Living document; refine as the course progresses.

## 1. Trigger & loop type

**Chosen type:** hook (primary) + cron (scheduled sweep)

**Why:** the **hook** triggers Cortex when a task arrives, so it executes it in line with what it's designed to do. The **cron** runs at a scheduled time, and it does two jobs: it's the trigger for the recurring tasks Cortex has been given (e.g. the weekly leadership update), and it's a **safety net**. Anything the hook doesn't pick up as tasks arrive gets picked up on schedule.

**Ruled out:**
- **Heartbeat:** a waste of tokens and runs. Checking every 15 or 30 minutes means Cortex often runs when there's nothing to pick up. Better to schedule the cron for when there will be something to act on, based on how often the sources are updated.
- **Goal (as the trigger):** goal is the loop itself, the end goal. It decides when Cortex stops, not what starts it.

**Dedupe (idempotency):** before anything is acted on, Cortex checks for duplicates.
- **Same request sent twice:** identified by its unique ID; Cortex keeps a record of IDs already handled and doesn't act on one again.
- **Different emails, same ask:** if a request comes from the same person and its content matches something they've already sent, Cortex **flags it as a possible duplicate and doesn't start acting on it**. A human decides.

_Build status: designed, not built yet. Today Cortex runs when the command is typed, so there's no hook or cron to dedupe; this applies once the triggers are wired._

## 2. Goal / definition of done

**Outcome:** the tasks asked for (e.g. the weekly leadership update and proposed sprint stories) are executed in line with the instruction and the data provided.

**Done means:** the draft is placed unsent in Slack or email (today: saved for review) and the stories are queued for approval. **Nothing goes out until a human approves**; Cortex sends only after that approval, and only once send-on-approval has been thoroughly tested before launch.

**Who says it's done (self-validation):** the **critic**, not Cortex. Cortex does its part, and the critic compares what Cortex did with what the instruction actually required. If the critic fails it, it isn't done: Cortex says it failed and why.

## 3. Stop conditions

| Condition | What it looks like | What happens |
|---|---|---|
| **Success** | The critic passes the draft | Stop at the HITL checkpoint: the draft is held for review (unsent) and stories queued for approval; nothing sent until a human approves |
| **Stuck / give up** | **Data can't be pulled after 3 attempts** (often temporary, so one extra try) · **the critic rejects the draft after 2 revisions** | Stop and flag the failure with the reason. Cortex doesn't send any notification itself |
| **Escalate to human** | A **confidential** item would appear in the update · the update would **commit to a date** · the **story batch exceeds the cap** (10) · a **Sev-1 or launch hold** is found · **sources conflict** (so a human can correct the source) · a **possible duplicate**: a different ID but a similar ask | Stop and flag to a human, who decides. This ties to the HITL checkpoints on the M1 agent line (actions 5, 6, 7 and 8) |

## 4. State

**Persists across runs:** the roadmap, human-set rules (scope, commitment level, risk criteria), team norms and past updates, **plus the record of requests already handled** (for dedupe).

**Scope:** everything is **scoped per project**, so one project's confidential items never leak into another's update.

**Purged after each run:** raw data pulled from Slack, Jira and GitHub.

## 5. The five things a loop can lean on

| Component | For Cortex |
|---|---|
| **Work tree** (isolated workspace per run, a git worktree) | Not needed yet, because Cortex only reads and drafts. It changes no code or files, so there's nothing to isolate |
| **Skills** (reusable capabilities) | Planned. Not needed yet, but with scalability in mind, the know-how can easily be extracted for reuse by another agent if the scope expands. Nothing to be done for now |
| **Plugins / connectors** (tools & access) | A plan, not wired yet. Cortex reads dummy `fixtures/` today; later Jira, Slack, Google Drive and Gmail |
| **Subagents** (independent check when the loop can't grade itself) | The critic is already one: an independent check on Cortex's work. More in M3 `orchestration-map.md` |
| **State tracking** | See §4: per-project memory plus the record of requests already handled |

> Context plan (M4) and the hand-off to bounds & evals (M5) come in later modules, you'll add them to their own deliverables then, not here.

## Link to live loop

[`00-build/agent.py`](../00-build/agent.py)

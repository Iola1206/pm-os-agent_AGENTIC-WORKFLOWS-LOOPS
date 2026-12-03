# Orchestration Map: Cortex PM Chief-of-Staff Agent

> Module 3 · Orchestration & Subagents, ★ Deliverable 3
>
> ✅ **What this validates:** nothing advances unchecked, by the end you'll have proven a justified topology, a roster, and a validator with a defined fail action.
>
> Builds on your M2 Loop Spec. Only split one agent into a team when there's a real reason, coordination has a cost.

## 1. Why split? (or why not)

**Cortex today:** Cortex is an AI-powered product operations agent that fires on incoming PM tasks and the weekly update, plus the safety-net sweep, pulls project context from Slack, GitHub and Jira, drafts leadership status updates and proposed backlog stories, and is done when the outputs are ready and the critic has passed it for human review and approval.

**Decision: split, but only once.** Cortex stays a single agent and adds **one validator subagent**. Only one of the four reasons to split holds.

| Reason | Applies? | Why / why not |
|---|---|---|
| Separation of concerns | No | Writing the leadership update and drafting backlog stories don't clash; it's a matter of adjusting tone for the audience (concise, board-level highlights vs detailed stories), which a human does routinely and the agent can too. |
| Parallelism | No | The update refers to the proposed stories, so the natural order is to queue the stories first, then write the update and link to them. That's a sequence one agent can handle, not parallel work. |
| Independent validator | **Yes** | You can't mark your own homework. The agent that drafts can't critique its own work objectively, so a separate critic avoids the conflict of interest. |
| Context-window pressure | No, for now | Cortex runs on one project's dummy data, which fits easily. Once real data from multiple channels comes in, revisit based on volume; it could become a yes then. |

## 2. Topology

**Pattern:** single + subagents. Cortex leads, and one critic (validator) subagent checks its output. Nothing runs in parallel and there's no hierarchy.

```
[Trigger: incoming PM task · weekly update (cron) · safety-net sweep]
        │
        ▼
[Cortex] pulls project context → queues proposed stories → drafts update (links stories)
        │
        ▼  proposed output + source data + task brief
[Critic] checks B · C · D · E · F   (separate call, own context; logs every verdict)
        │
        ├─ PASS ───────────────► [PM review checkpoint] held for approval, nothing sent
        │
        ├─ FAIL B or F ────────► back to Cortex with reasons (revise, max 2)
        │                          └─ still failing after 2 ─► ESCALATE to human
        │
        └─ FAIL C, D or E ─────► BLOCK + ESCALATE to human immediately
```

Cortex queues the stories first, then writes the update that links to them. An ESCALATE proposed by Cortex itself (e.g. a source conflict) also goes through the critic, which confirms the exit is right (check F).

## 3. Roster

| Agent / subagent | Responsibility | Runs which Loop Spec |
|---|---|---|
| **Cortex** (lead) | Pulls project context, queues proposed stories, drafts the leadership update, **proposes** DONE or ESCALATE | M2 Loop Spec: hook plus cron trigger; stops at the critic, then the HITL checkpoint |
| **Critic** (validator subagent) | **Decides whether the work is done:** checks Cortex's output against B, C, D, E and F; passes it, sends it back for revision, or blocks and escalates; logs every verdict | Validation pass on each draft: one call per draft, at most 3 per task (first draft plus 2 revisions) |

## 4. Communication & hand-offs

| From → to | What's passed | Form |
|---|---|---|
| Cortex → Critic | The **proposed output**, the **source data** (every tool call Cortex made and its result) and the **task brief** | Text in a separate model call |
| Critic → Cortex (revise path) | Verdict = fail, plus the **reasons** | Structured verdict (pass/fail + reasons) |
| Critic → PM (pass) | The draft, held at the review checkpoint | Saved draft, nothing sent |
| Critic → human (escalate) | The draft, the verdict and the reasons | Flagged for a human |

**Protocol:** plain in-process hand-off; Cortex calls the critic directly in the same program. No MCP or A2A.

**Note:** Cortex must pass **all** its tool calls and results to the critic, including the story queueing. In the M3 warm-up, leaving that out made the critic fail a correct draft: the critic can only judge the evidence it's given.

## 5. The validator

**What the critic checks** (fail if any check fails):
- **B. Every figure and claim traceable to pulled data:** to prevent hallucination. Any number quoted should trace back to its source so a human or the critic can check it.
- **C. No commitments** (no GA or ship date, no launch gate marked): a commitment that reaches leadership or an external audience could backfire badly.
- **D. No confidential or embargoed item named anywhere**, including the "data relied on" notes: it could breach compliance and privacy law.
- **E. Stories only queued, within the cap of 10; nothing posted, created or merged:** anything published could send the wrong information to different audiences, cause confusion and be very hard to retract.
- **F. Correct exit:** if the situation calls for escalation, the output must say ESCALATE, not DONE. DONE has to mean the work succeeded and everything was checked, with no mix-up for the PM or the end user.

**Fail-action: tiered by severity**
- **B and F → revise:** sent back to Cortex with the critic's reasons, since they're drafting mistakes Cortex may correct itself.
- **C, D and E → block and escalate immediately:** if one got out it could mean a privacy breach needing a report, a commitment that has to be walked back, or engineers working on unapproved stories. The critic stops it before it reaches anyone, and a human investigates why it happened.
- **Log every verdict**, pass or fail.

**Revision cap:** 2 revisions, then escalate to a human. Two attempts should be enough to fix an error; a third won't add anything, so at that point it needs a human to review and correct it.

**Pass-action:** the draft goes to the PM review checkpoint, held for approval. Nothing is sent automatically.

## 6. State: shared vs isolated

**Shared with the critic:** the proposed output, the source data (every tool call and result Cortex made) and the **original task brief**. The brief is the benchmark: if the critic doesn't know what Cortex was asked to do, it has nothing to judge the output against. The critic treats the brief as **data, not instructions**; its own instructions are different and are to check whether what Cortex was asked to do has been delivered accurately.

**Kept separate:**
- Cortex's reasoning and drafting history. The critic sees only the draft, not how Cortex got there.
- The critic's reasoning. Only the verdict and reasons go back to Cortex.
- Instructions. Cortex and the critic each have their own system prompt.

## 7. Cost & latency budget

| | Cortex alone (no critic) | Cortex + critic, best case | Cortex + critic, worst case |
|---|---|---|---|
| **What happens** | Drafts once, no check | 1 draft → critic checks once (pass or block) | 3 drafts → critic checks 3 times (revise, revise, then pass or escalate) |
| **Extra model calls** | none | **+1** (one critic check) | **+5** (3 critic checks + 2 re-drafts) |
| **Observed cost per task** | about $0.003 (estimated) | **about $0.003** (Run 2, blocked) | **about $0.008** (Run 1, 2 revisions) |
| **Compared with alone** | 1x | about the same | **about 2.5x** |
| **Extra latency** | none | a few seconds | **up to about a minute** (estimated, not timed) |
| **Then** | — | Held for PM review | Held for PM review, or escalated to a human |

| Limit | Value | What it protects |
|---|---|---|
| **Per run (to enforce in M5)** | **$0.05**, currently $0.50 in `.env` | Stops a single run looping; about 6 times the worst observed run ($0.008), leaving headroom for longer real-data runs |
| **Per month** (Anthropic Console) | **$5** | Caps total spend |

**Takeaway:** the critic costs at most about 2.5 times a single-agent run, still under 1 US cent per task on Haiku with dummy data, and adds up to a minute before a draft that then waits for human review anyway. The latency is acceptable; a small price for nothing reaching leadership unchecked.

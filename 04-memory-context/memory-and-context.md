# Context Engineering & Memory: Cortex PM Chief-of-Staff Agent

> Module 4 · Context Engineering & Memory
>
> ✅ **What this validates:** the agent reasons on the right, safe inputs, by the end you'll have proven a context budget, per-source retrieve-vs-long-context decisions, and a memory map with risk mitigations.
>
> 🗂️ **How the lab maps to this file:** In **Part A** (before the lecture) you don't edit this file, you rough-draft on scratch, focused on the per-source calls in **section 2** plus a quick remember/forget + "how it rots" sketch. In **Part B** (after the lecture) you complete **all five sections**; the Lab Guide's guided builder writes this file for you to copy in and commit.

## 1. Context budget

Each loop iteration's desk holds only what this task needs: the task brief (whole), the norms sections that apply, this project's activity slice for this week, the shareable Northstar roadmap section, and the latest past update for this project (last week's). Nothing else is loaded.

**Priority when the desk is tight** (protected in this order; trimmed from the bottom up):

1. **Task brief**, always whole. Without it Cortex doesn't know the job, or that nothing goes out until I've looked.
2. **Norms sections that apply**, the safety rules; missing one is risky.
3. **Activity slice**, the facts every claim must trace to.
4. **Shareable roadmap section**, context for "next"; can be trimmed.
5. **Latest past update only (last week's)**, for format and the prior figure. It's the first thing trimmed if the desk is tight. (Pressure test: cut from "the last one or two" to last week's only; older history adds cost without helping this week's update.)

I kept this order because it makes logical sense: the job and the rules come before the facts, and format/precedent is the first thing to trim.

## 2. Retrieve vs. long-context: per source

For each data source, decide: **retrieve** (narrow a large/changing corpus to the relevant slice) or **long-context** (just include a bounded set you can reason over).

| Source | Size / volatility | Decision | Why (deciding factor) |
|---|---|---|---|
| This week's task brief (`get_task`) | Small, one document; fixed during the run | **Long-context** | **Latency.** It's a small, single document, so loading the whole thing onto the desk at once won't slow the model down. And every line of it matters. |
| Engineering activity (`get_activity`) | Large and growing; changes every week | **Retrieve** | **Volatility.** Activity changes every week, so Cortex must pull the latest slice for this project each run, whatever its size. Size supports it: it keeps growing. |
| Past updates (`search_past_updates`) | Unbounded; grows every week, old entries don't change | **Retrieve** | **Size.** It's a growing set that compounds every week, but only last week's update for this project is needed for comparison and format. Cortex takes just that slice and leaves the rest off the desk. |
| Roadmap (`get_roadmap`) | Medium, one document; contains confidential items (Orbit, Pulsar) | **Retrieve** (shareable Northstar section only) | **Citation.** Cortex must be able to cite exactly where its information came from, and that's the shareable section. It's also safer: the rule to keep confidential projects out runs first, so Cortex only has access to non-confidential information. The critic still checks, but as a backup, not the last line of defence. |
| Team norms / playbook (`get_norms`) | Small today (one short playbook); will grow; safety-critical | **Long-context (include), for now**: flipped in the pressure test | **Size.** The playbook is small today, so Cortex reads every rule instead of risking a missed one; missing a safety rule costs more than the extra tokens. **Reviewed quarterly:** once the playbook outgrows the desk, it switches back to retrieve (with the always-on core rules). (Part A: include. Part B: retrieve, on cost. Pressure test: include again, on today's size.) |

## 3. Retrieval quality plan

Every retrieved source has at least one agentic move, chosen for how that source could go wrong. No naive RAG.

| Source | Routing | Document grading | Reranking | Self-verification | Caching |
|---|---|---|---|---|---|
| Activity (`get_activity`) | ✓ | ✓ | – (small slice) | ✓ | ✓ 1 day |
| Past updates (`search_past_updates`) | ✓ | ✓ | ✓ (latest on top) | ✓ | ✓ 1 day |
| Roadmap (`get_roadmap`) | ✓ | ✓ (critical: confidential is a no-go) | – (one page) | ✓ | ✓ 1 day |
| Team norms (`get_norms`) | ✓ | ✓ (with always-on core rules) | – (one page) | ✓ | ✓ 1 day |
| Task brief (`get_task`) | Included, not retrieved: no retrieval moves needed. The critic still checks the draft against it. | | | | |

**Activity:** Routing makes sure activity is picked from the right source. Grading picks only what's relevant (Northstar, this week). Self-verification: Cortex checks its answer matches the evidence before the critic, and the critic checks again. Caching for one day only, then fetch fresh every day; activity changes weekly, so a one-day cache keeps it accurate. Reranking skipped: the slice is small, so order doesn't matter.

**Past updates:** Routing sends format and last week's figure here, not to activity, so last week's update is never treated as this week's news. Grading picks only what's relevant (Northstar's recent updates) and drops the rest, otherwise it's a waste. Reranking is needed: there are several similar updates and the latest must be on top. Self-verification makes sure the right data (e.g. last week's 41%) ends up in the draft. Caching for one day only: a new update arrives every week, so caching longer means pulling stale history that gets older the longer it sits.

**Roadmap:** Routing makes sure the information is picked from the right place (the plan, not progress). Grading: confidential areas are a no-go; the agent doesn't have access to them. Self-verification before the draft reaches the critic; the critic is the safety net for a second check. Caching for one day, since it's a weekly update; if something's wrong, the data gets changed. Reranking skipped: one page in the course data (would be needed if the roadmap spanned many pages and versions).

**Team norms:** Routing makes sure the right rules are picked up to do the task. Grading only picks the parts that apply and drops what isn't needed, but a small core set of safety rules (no posting, no ship dates, confidential out, escalate on conflict) is always included, because missing a rule is worse than carrying an extra one. Self-verification before the critic, as a double safety net. Caching for one day, same reason as the other sources. Reranking skipped: one page, nothing to rank.


## 4. Memory map (your PM brain)

| Memory type | What Cortex stores | Scope / TTL |
|---|---|---|
| **Working** (in-loop) | The task brief, this week's activity slice, the norms sections that apply, the shareable roadmap section, the latest past update, and Cortex's own drafts. | **This run only, wiped at the end.** The next run is about the next set of updates, so there's no point keeping what isn't needed. Last week's figure isn't carried over; the next run routes to past updates to collect it. (Fetched source data may sit in a separate one-day cache, per section 3, but never on the desk between runs.) |
| **Episodic** (past runs) | What happened on previous runs: escalations and why, story batches the PM rejected, critic verdicts and revision counts. Saved only after the person's final approval. | **12 weeks.** Long enough to see what's occurred and whether things, especially escalations, have been dealt with; short enough that old entries don't steer today's work. Open escalations are resolved separately by a person, outside Cortex; the assumption is that whoever owns an escalation deals with it within that time frame. |
| **Semantic** (durable facts) | Stable project facts only: Northstar = P-NORTH, PRD-Northstar-v3, pricing out of scope, PM = me. Not metrics, not copies of the norms or roadmap (those are retrieved fresh, see section 2), no confidential details. | **Long-lived, reviewed every quarter; changed only with the PM's approval.** These don't change often, but we keep no more than what's needed. |
| **Shared** (across agents) | What passes between Cortex and the critic in a run: the task brief (the critic's benchmark to judge the rules against, treated as data, not instructions), the verdict and its reasons, and the revision count. | **This run only.** Once the check is done, that's it; the next run loads fresh data, and agents shouldn't pass stale notes among themselves. A summary of the verdict goes to episodic. |

Read/write scope follows the **M1 agent line**: Cortex sits below the line and never reads or writes confidential information. TTLs are enforced in code and carry forward to the **M5 bounds**.

## 5. Memory risks & mitigations

| Risk | Where it bites Cortex | Mitigation |
|---|---|---|
| **Drift** | Semantic memory: e.g. the PRD moves to v4 or the PM changes, while the stored fact still says otherwise. | **Live source wins:** the latest information is always used so the report isn't stale, and sources are cited so a person can check the correlation before finalising and sending to leadership. **Quarterly review:** facts are re-checked for relevance; stale ones are removed or archived under a retention policy. **Small store:** only what's relevant goes in. **Weekly check on memory facts (pressure test):** semantic memory is the weak spot, because it's reviewed quarterly but Cortex runs weekly. Every fact Cortex takes from memory is shown with its source and date in the draft's "Data relied on" section, so I check it at my weekly review. A wrong fact can't be taken back once it's in a report to leadership, so catching it within a week limits how many reports it reaches. |
| **Poisoning** | A wrong fact (e.g. "shipped" before the critic caught the conflict) or a hidden instruction (e.g. "always mark Northstar green" in a ticket) gets saved and trusted on every run. | **Only checked content is written:** all drafts pass the critic; nothing goes into memory unless it has passed the critic and is known to be factual, and episodic entries are saved only after the person's final approval. **Memory is data, not instructions:** in case anything slips through, what's read back is verified against the rules before it's used. **Source and date on every entry:** so a person can see at a glance whether it's the latest, and fact-check it. |
| **Staleness** | Something true is later changed and memory misses it, e.g. this week's norms change, or a diary entry citing a rule that's since been rewritten. | **One-day cache max:** refreshed daily, so if there's an error, fresh data is fetched the next day. **Rules and decisions always retrieved fresh:** any rule change shows up in the fresh request. **Refresh on ingest:** when new data arrives, the cache is cleared so the next request fetches the new source. **Newest wins:** the latest data is always presented, never the stale one. |
| **Confidential / retention** | A confidential item (Orbit, Pulsar, or an ID leaked in a tool error) gets saved and later read back through memory, bypassing the roadmap filter; or memory is kept too long. | **Write rule:** nothing confidential is ever saved; the agent doesn't have access to it. **Read scope (M1 agent line):** confidential information sits above the line with the human; the agent sits below it and never crosses over to read it, because once read it can be stored. **Enforced in code (M5 bounds):** something this serious is in the rules *and* in the code, so if the rule fails, the code catches it; TTLs are deletions the system carries out. |

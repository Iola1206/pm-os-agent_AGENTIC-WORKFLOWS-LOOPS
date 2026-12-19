# Agent Line Map: Cortex PM Chief-of-Staff Agent

> Module 1 · The Agent Line
>
> ✅ **What this validates:** every risky action has a clear owner, by the end you'll have proven an above/below-the-line map with HITL checkpoints, scored on reversibility, blast radius, and measurability.

## The workflow, decision by decision

List every discrete decision or action in your agent's workflow, then score each one and place it **above** the line (a human owns it) or **below** (the agent owns it). Borderline calls get an HITL checkpoint.

| Decision / action | Reversibility (H/M/L) | Blast radius (H/M/L) | Measurability (H/M/L) | Above / Below | HITL? |
|---|---|---|---|---|---|
| Pull project state + activity (read-only, allow-list) | M | L | H | Below | Yes: a human checks a log of what was pulled |
| Set ground rules (scope, commitment level, risk criteria) + review Cortex's sorting | H | L | M | Above (rules) | Yes: a human approves Cortex's sorting |
| Draft the update (every claim sourced) | H | L | H | Below | Yes: a human spot-checks it before it goes out |
| Tone and wording | H | M | M | Below | Yes: checked against the commitment level (same pass as the draft) |
| Flag at-risk items and propose the status colour (against human-set criteria) | H | M | M | Below | Yes: a human does the final check for misses |
| Choose what to escalate (Cortex prepares, human decides) | M | M | M | Above | Human owns the decision; Cortex prepares the ranked list |
| Propose a story batch (capped; human clears) | H | L | H | Below | Yes: a human clears each story before it enters the backlog |
| Post an update / approve a company-wide one | L | H | H | Above | Human owns the decision; Cortex sends only after a human approves the exact text |

> *Dependency: before action 1, a human must have given Cortex its task and its relevant sources. The ground rules in action 2 are set first.*

> *Note: the starter `get_roadmap` returned the whole roadmap, confidential items included. Fixed in M5: the tool now removes confidential sections before Cortex sees them. The rest of the allow-list (limiting which projects Cortex can read) is still a design target.*

## Agent anatomy (sketch)

- **Model:** a fast, lower-cost model by default ("don't use a sledgehammer to kill an ant"). Escalate to a frontier model when a draft fails the critic twice, or when sources are ambiguous or conflicting.
- **Tools:** read-only project and activity lookup, limited to a human-set allow-list · past-update search · roadmap and team norms (read-only) · story proposal into a capped queue. No escalation tool, and no standing posting or Jira access. At launch, Cortex places drafts unsent, and sends an update or creates approved stories only with a one-time key after a human approves. That send-on-approval step must be built and **thoroughly tested before launch**: first a pretend outbox on my Mac, then test accounts only I can see (my own Gmail, a private Slack channel, a Jira test project); today Cortex has no posting tool at all.
- **Memory:** persists across runs: the roadmap, human-set rules (scope, commitment level, risk criteria), team norms, past updates. Purged after each run: raw data pulled from Slack, Jira and GitHub.
- **Loop:** designed to start from a request (hook) or a schedule (cron); today it runs when the command is typed. It stops on success, when stuck, or when a human must take over. Full spec: [M2 loop-spec.md](../02-loop-design/loop-spec.md)
- **Bounds:** max 6 rounds, 60 s and $0.05 per run; max 3 runs / $0.15 per day; max 10 queued stories; no posting tool today; once built, sending needs a human's approval every time. Full table: [M5 bounds-and-evals.md](../05-bounds-evals/bounds-and-evals.md)
- **Evals:** 13 cases across tool-call accuracy, path quality, recovery and task completion: EV-1 to EV-6 for today's build (EV-1 to EV-5 passed; EV-6 waits until Cortex saves to memory), and EV-7 to EV-13 for sending the update and creating stories in Jira, which must pass before launch. Full suite: [M5 bounds-and-evals.md](../05-bounds-evals/bounds-and-evals.md)

## The golden rule, applied

One sentence per decision, naming the deciding axis.

1. Pulling project state sits below the line, with a human check, because it has a low blast radius and is highly measurable through a log of what was pulled. It's only moderately reversible (a read can't be un-read), which is why a human checks it. Deciding factor: blast radius.
2. Setting the ground rules sits above the line, with a human approving Cortex's sorting, because it's highly reversible, has a low blast radius, and is only moderately measurable (an item missed in the sort is hard to see). A human always sets the rules; Cortex only applies them. Deciding factor: measurability.
3. Drafting the update sits below the line, with a human spot-check, because it's highly reversible (it's only a draft), has a low blast radius (nothing is distributed externally), and is highly measurable (every claim can be checked against its source). Deciding factor: blast radius.
4. Tone and wording sits below the line, with a human check, because it's highly reversible, has a medium blast radius (wording can soften a problem or overstate good news), and is only moderately measurable (tone is subjective, so it can only be checked against the commitment level and the rules). Deciding factor: measurability.
5. Flagging at-risk items and proposing the status colour sits below the line, with a human final check, because it's highly reversible, has a medium blast radius (a missed risk can leave the update showing Green when it shouldn't), and is only moderately measurable (you can't see what was never flagged). Deciding factor: measurability.
6. Choosing what to escalate sits above the line, with Cortex preparing the ranked list, because it's only moderately reversible (once someone senior has been told it can't be taken back), has a medium blast radius, and is only moderately measurable (ranking can need human judgment, and a missed item is hard to see). Deciding factor: reversibility.
7. Proposing a story batch sits below the line, with a human clearing each story, because it's highly reversible (proposals sit in a separate queue and can be edited, deleted or rejected), has a low blast radius (Cortex can't add to the backlog, assign work or exceed the cap), and is highly measurable (every story can be evaluated before it goes live). Deciding factor: blast radius.
8. Posting an update sits above the line because it's hard to reverse (once it's out, people have read it and may spread it), has a high blast radius (a company-wide audience means a big impact), and is highly measurable before it goes out (every claim can be checked against its source). Measurability can't rescue it: being able to check it doesn't make it undoable. Deciding factor: reversibility.

## Hardest call

**Where the commitment level and risk criteria get set.** I went back and forth on whether the commitment level (what an update may promise) should be its own human decision at the tone step, or be set up front. I moved it into action 2, so a human defines the commitment level and the risk criteria before Cortex starts, and Cortex then applies them when it writes tone and wording. The trade-off is that action 2 became busier, doing two jobs, but it keeps the map to eight actions and puts the decision with a human before Cortex gets near the update. The axis that settled it was **blast radius**: a wrong commitment going out across the board is high-stakes, so it has to be set by a human first.
<img width="2844" height="890" alt="image" src="https://github.com/user-attachments/assets/f7530a6f-d51f-4f3e-a3b9-b4dcf89df4f6" />
<img width="1497" height="707" alt="image" src="https://github.com/user-attachments/assets/530f7d15-5efe-4338-967e-70448971ea47" /><img width="2830" height="420" alt="image" src="https://github.com/user-attachments/assets/6fe93f2e-cfe2-419f-a725-93a05c136b37" />



# M2 Part A draft: Cortex's loop, by instinct

## A1: What I saw in the starter run

> Parked draft from Hands-on A1 (run the starter Cortex once, before any theory).
> Written in my own words after watching the `task-happy` run. The graded spec in
> `loop-spec.md` upgrades this; the difference between the two is the learning.

**1. What set it off:** a human instruction.

**2. What it did between start and finish:** broke the ask down into tasks and executed them one by one, using the sources provided as the basis. It produced the leadership update as a draft for review, plus the top stories, as per the instruction. It flagged risks it found, cited the source of its data, and gave caveats, such as working from the PRD summary, not the full PRD.

**3. How it decided it was done:** when all the tasks asked for are executed in line with the instruction and the data provided. If the check fails, Cortex shouldn't mark it done. It should say it failed and why, because its work needs fixing.

**4. Where it stopped:** just before posting, with everything already executed. It saved the draft "for your review", and nothing was posted, so it followed the instruction not to post.

## A2: The loop I'd want, from instinct

**1. What should make Cortex start?** A human instruction: Cortex fires when a request arrives. It could also be **scheduled**: it doesn't need to wait for someone to ask. A schedule a human has put in place (e.g. every Monday, do this) can be the trigger.

**2. What does "done" mean for one run?** All the tasks asked for are executed in line with the instruction and the data provided. If the check fails, it isn't done: Cortex says it failed and why. The **critic** decides, not Cortex: Cortex does its part, and the critic looks at what it did versus what was actually required by the instruction.

**3. When should it stop or hand off to a human?**
- Before posting: the draft is held for my review, and nothing is posted.
- When the check fails: it stops and says why, instead of marking it done.
- When a human evaluation is a dependency for its next task: it waits for the human to do their part before it proceeds.
- After 2 failed loops: it **stops and flags the failure**. It doesn't send a notification itself.

**4. What does Cortex need to do the job?**
- **Data:** Slack, Jira and every source of data that has been provided.
- **Rules:** the guardrails for its execution, including the commitment level.
- **Trigger:** an instruction to start a task.
- **Tools** (the actions it can take): look up the project (`get_project`), pull engineering activity (`get_activity`), find past updates to match the format (`search_past_updates`), read the roadmap (`get_roadmap`), read the team rules (`get_norms`), and put stories into the approval queue (`propose_stories`).
- **Helper:** the critic, which independently checks Cortex's work before it reaches me.
- **A human reviewer** wherever there's a human evaluation in the flow.

## A3: The one thing I'm least sure about

What types of failure can happen (e.g. data can't be pulled vs the critic rejects the draft), and how should each be treated across the whole architecture: how many tries, and who gets told?

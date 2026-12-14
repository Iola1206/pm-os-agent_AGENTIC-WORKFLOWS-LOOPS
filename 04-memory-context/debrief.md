# Module 4 debrief

I had two tricky retrieve-vs-long-context calls, each settled by a different factor.

## 1. The roadmap: settled by citation

It's a medium-sized single document, so including it whole looked fine. But it contains confidential items (Orbit, Pulsar). I chose to **retrieve only the shareable Northstar section**.

**Deciding factor: citation.** Cortex must be able to point to exactly where each fact came from, and that's the shareable section. Filtering out the confidential items before Cortex sees them also makes the critic a backup, not the last line of defence.

## 2. The team norms (rulebook): settled by size

I changed this call twice:

- **Part A:** include it whole, because it's one small document.
- **Part B:** retrieve only the rules needed, on **cost**, because a real playbook grows far bigger than the sample.
- **Pressure test:** include it whole again, on **size**. The playbook is small today, so Cortex reads every rule instead of risking a missed safety rule. I'll revisit it at the quarterly review and switch to retrieve once it outgrows the desk.

**Deciding factor: size.** Today's size makes include the safer choice, and the quarterly review is the point to switch.

## Other pressure-test changes

- **Past updates cut to last week's only.** Older history adds cost without helping this week's update.
- **Semantic memory is the weak spot for rot.** It's reviewed quarterly, but Cortex runs weekly, so a wrong fact could feed weeks of reports to leadership that can't be taken back. Fix: every fact taken from memory is shown with its source and date in "Data relied on", so I check it at my weekly review.

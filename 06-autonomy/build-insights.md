# Build Insights: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 4, what you learned building it
>
> ✅ **What this validates:** you can reflect on what building it taught you, by the end you'll have proven the friction, the learning, and the aha that changes how you'd design your next agent.

## Friction

The Terminal and GitHub setup, as I'm not a developer.

## Learning

A rule in a prompt can be ignored, but a limit in code can't. I saw it again before launch: I thought confidential projects were locked out, checked, found two more ways in, and closed them in code.

## Aha moment

1. **To build an agent, you have to think like the PM, the engineer and the tester at once.**
2. **A real bad run teaches more than a test I invent.** A bad run has actually been through something, so it carries a lesson. It's like people: once you've been through something, you can see it coming next time. That's why I set the trial at 40 runs over 6 weeks: it gives us room to catch anomalies and fix them before Cortex goes to the wider team or goes live.
3. **I don't have to run the Terminal separately.** I can use Claude Code inside the Claude app instead, which is much more user-friendly for a non-developer. Going forward, that's how I'll work.

## What you'd do differently

I'd try to break my own rules much earlier. I can set rules at the start, but without seeing what goes wrong, it's very hard to know what limits to set. You have to break the rules on purpose to see whether they're working. So next time: set a first version of the rules, try to break them straight away, then fix the limits from what I see.

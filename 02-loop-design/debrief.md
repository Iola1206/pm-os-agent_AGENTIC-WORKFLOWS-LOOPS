# Module 2 debrief

**Which stop condition does the heavy lifting to keep Cortex's commitments safe?**
The **HITL checkpoint**. It ensures human evaluation is done before anything reaches leadership or the public, and it's another level of check that the right information is being passed across.

**How would that change if the agent line moved and Cortex could send?**
The **critic check** would have to be stricter, because it would become the last check before anything goes out.

*Evidence from my runs:* the critic wasn't consistent. It failed a hint about the embargoed item in one run, then passed a draft naming P-ORBIT in another. That's acceptable while a human reviews everything, but not if Cortex could send. Fix planned in M5.

*Update:* fixed. The roadmap was locked in code in M5, and two more ways in were locked in M6. In M6 I also decided Cortex sends only after a human approves each update, so the human, not the critic, stays the last check.

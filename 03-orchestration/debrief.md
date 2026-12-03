# Module 3 debrief

**What is the critic's fail-action, and what is its revision cap?**
The fail-action is **tiered by severity**. An untraceable figure (check B) or the wrong exit (check F) is sent **back to Cortex to revise**, because those are drafting mistakes it may be able to correct itself. A committed date (C), a confidential item (D) or anything posted, created or merged (E) is **blocked and escalated to a human immediately**, with no revision. If one of those got out, it could mean a privacy breach, a commitment that has to be walked back, or engineers working on unapproved stories, so a human needs to see it straight away. Every verdict is logged, pass or fail.

The revision cap is **2, then escalate**. Two attempts should be enough to fix an error; a third won't add anything, so at that point a human needs to review and correct it.

**How it's built:** `BLOCK_CHECKS = {"C", "D", "E"}` in `agent.py`; the critic returns `failed_checks`, and if any of those is a block check the run escalates immediately; otherwise it revises up to `CORTEX_MAX_REVISIONS=2`. Verdicts go to `run-output/critic-log.jsonl`.

*Evidence from my runs:* a committed GA date failed B and C and was **blocked** with no revision. An invented churn figure failed B and was **revised**; the critic also caught two overstatements Cortex wrote itself ("blocks", "is planned") and passed on revision 2 of 2. One gap to fix in M5: in the blocked run, the critic described an F failure in its reasons but didn't list F in `failed_checks`.

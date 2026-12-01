# Module 1 debrief: my hardest above-vs-below call

**Hardest call:** where the commitment level and risk criteria get set.

I first had "commitment level" as its own human decision at the tone step. I then moved it into action 2, so a human defines the commitment level and the risk criteria *before* Cortex starts, and Cortex only applies them when it writes tone and wording.

**The trade-off:** action 2 became busier, doing two jobs. But it keeps the map to eight actions, and the rules are decided by a human before Cortex gets near the update.

**The axis that settled it: blast radius.** A wrong commitment going out across the board is high-stakes, so a human has to set it first.

**What the first run taught me:** my map says Cortex reads only from a human-set allow-list, but the starter template had nothing restricting it. Its roadmap tool returns the whole file, including a confidential item, and Cortex then named that item in its draft. Enforcement belongs in the code, not only in a prompt, so restricting what that tool returns is a Module 5 fix.

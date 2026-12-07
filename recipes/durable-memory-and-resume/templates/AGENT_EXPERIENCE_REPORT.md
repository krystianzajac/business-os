# Agent Experience Report: [incident or lesson ID]

The acting agent's account of an incident: what it could perceive at the decision point and why the real state was not distinguishable from the apparent one. It sits beside the technical post-mortem, never inside it, and each can be reviewed on its own. Optional; linked from the incident record or the lesson. From adopter feedback.

**Evidence discipline.** Record observable inputs and outputs only: what was in context, what tools returned, what was said. Never hidden reasoning or a reconstructed chain of thought. Mark every line **[verified]** (checked independently, with its source), **[agent report]** (the agent's first-person account) or **[inference]** (concluded later, by whom). A report is not verified fact by default: only lines marked [verified] are. Use the smallest excerpt that explains the failure.

**Redaction.** No credentials, personal data, confidential or proprietary business information, business know-how or private conversations. Abstract or omit them before the report is filed, and say that something was omitted; an excerpt of a conversation is reduced to what was observable (for example "a message asked for X"), never quoted whole. A test or eval fixture derived from the report uses invented content only: no excerpt from the report is copied into it.

- **Agent, role, runtime and version; date:** [role name, not a person's name; YYYY-MM-DD]
- **Linked record:** [incident or lesson ID; the technical post-mortem it accompanies]
- **1. What I could see:** [the context, state and tool results available at the decision point, each marked]
- **2. What I believed:** [the conclusion acted on, and the action taken]
- **3. What was actually true:** [established independently; source of each [verified] line]
- **4. Why I could not tell them apart:** [missing signal, misleading success state, stale context, absent feedback, or other]
- **5. Consequence for people or the business:** [extra work, delay, lost trust, risk or confusion]
- **6. Required system behaviour:** [the signal, guardrail or state transition that should have existed]
- **7. Acceptance test:** [a check that fails in the old decision environment and passes once it has improved; link it from the lesson's permanent guard]
- **Reviewed by:** [who checked the [verified] lines, and when]

**Example (invented).** 1: [verified] the delegated run's record showed "completed"; [agent report] nothing in my context showed the outcome itself. 2: I told the owner the work was done. 3: [verified] the requested change was not in place. 4: run completion was shown more prominently than outcome completion. 5: the owner planned on a finished task; a day lost. 6: a delegated run ending is never reported as done until the parent reads back the requested outcome. 7: a run that ends with the outcome missing is reported as "run ended, outcome not verified".

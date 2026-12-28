# Sources

Summaries in our own words of the practice each part of this recipe borrows. Nothing is quoted. Read on 7 December 2026; where a page was not reachable by our tools, the publication is named so a reader can find it.

## The common core

- **David Allen, *Getting Things Done* (revised edition, 2015), and [the GTD podcast episode on the Natural Planning Model](https://gettingthingsdone.com/2024/11/the-natural-planning-model/).** Planning anything follows five steps people already use without noticing: know why you are doing it and what standards you hold to; picture the result as already done; get every idea out without judging; sort the ideas into parts, order and priorities; decide the next physical action for each part. A project is any outcome that needs more than one action, and it is planned enough once each moving part has a next action. Our core asks the requester for the first two and the last; the agent does the brainstorming and organising and shows it back.

## Coding: PRD, user stories, acceptance criteria, quality requirements

- **ISO/IEC/IEEE 29148, requirements engineering.** A good requirement is needed, says one thing, can be read only one way, and can be checked; a set of requirements is complete and consistent. Our spec table asks for exactly that.
- **Ron Jeffries, [Card, Conversation, Confirmation](https://ronjeffries.com/xprog/articles/expcardconversationconfirmation/).** A user story is a short reminder card, the conversation that fills in detail, and the tests that confirm it is done. Our interview is the conversation; the acceptance criteria are the confirmation.
- **Bill Wake, "INVEST in good stories, and SMART tasks" (xp123.com, 2003).** Good stories stand alone, can be negotiated, carry value, can be estimated, are small and can be tested.
- **Dan North, [Introducing BDD](https://dannorth.net/introducing-bdd/), and Martin Fowler, [GivenWhenThen](https://martinfowler.com/bliki/GivenWhenThen.html).** Write acceptance as a starting situation, an action, and the expected result, so the person asking and the person building read the same example.
- **ISO/IEC 25010:2023, product quality model.** Quality beyond function (for example performance, compatibility, ease of use and accessibility, reliability, security, maintainability, flexibility and, since 2023, safety) can be specified and checked as requirements. We ask only for those that apply.
- **This repository's Coding playbook, `PLAYBOOK.md` section 5.** Separate what and why from how; choose the lightest specification that removes the uncertainty; the depth follows uncertainty, not risk. We reuse its task card, product brief and feature spec rather than adding a format.

## Project: charter

- **Project Management Institute, *A Guide to the Project Management Body of Knowledge* (PMBOK Guide, sixth edition, 2017), "develop project charter".** A charter is issued by the sponsor, gives the project its existence and the manager authority to use resources, and states, directly or by reference, the purpose, measurable objectives, high-level requirements and scope, deliverables, key stakeholders, assumptions and constraints, high-level risks, summary milestones and the budget. Its form can be as light as a memo.
- **This repository's Project management playbook, `templates/PROJECT_CHARTER.md`.** Already covers options including doing nothing, acceptance owners, a frozen baseline and Finance's figure; the project variant feeds it and adds nothing.

## Product design: problem, users and jobs, success metrics, assumptions

- **Clayton Christensen, Taddy Hall, Karen Dillon and David Duncan, ["Know Your Customers' 'Jobs to Be Done'"](https://hbr.org/2016/09/know-your-customers-jobs-to-be-done), Harvard Business Review, September 2016.** People take a product on to make progress in a particular situation; the job has practical, social and emotional sides; the real competition is whatever they do about it today, often a workaround.
- **Kerry Rodden, Hilary Hutchinson and Xin Fu, ["Measuring the user experience on a large scale"](https://research.google/pubs/measuring-the-user-experience-on-a-large-scale-user-centered-metrics-for-web-applications/), CHI 2010 (the HEART framework).** Choose success metrics by starting from goals, then the signals that show them, then the metrics; the usual families are happiness, engagement, adoption, retention and task success. Our D4 offers these as choices.
- **Teresa Torres, [Assumption testing](https://www.producttalk.org/2023/10/assumption-testing/).** Before building, list what must be true for an idea to work, pick the riskiest, and test each with the smallest experiment that could prove it wrong.

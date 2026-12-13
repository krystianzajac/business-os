# Design and UX cookbook v0.1.0-rc.1

Seven recipes for websites, apps, devices, packaging and service journeys. Run the one the task needs. Each names its output and its check. [Core rules](../CORE_RULES.md) apply throughout, above all rule 13: the person who drew a design never signs it off.

| Need | Recipe |
|---|---|
| Give design a place and time in the plan | D1 |
| Learn from users before or after building | D2 |
| Draw, maintain or approve a journey | D3 |
| Design a screen, flow or prototype | D4 |
| Review and sign off a design, then the build | D5 |
| Handle design feedback, files, tools and assets | D6 |
| Design a physical product or its packaging | D7 |

## D1 Put design in the plan

**When:** an item that changes what a user sees, hears or touches is estimated in R6.

1. The design contact reads the item before it is scored and states the design stages it needs: research, journey, prototype, user test, sign-off. "None" needs a reason.
2. Add those days to the estimate and the stages to the roadmap as dated work with dependencies.
3. Keep one named design contact per department in the [design register](../templates/DESIGN_REGISTER.md), and tell each department who theirs is.

**Check:** no user-facing item on the roadmap lacks design stages or a reason, and design days appear in the capacity sum.

## D2 Research and test with users

**When:** a design choice rests on an assumption about users, and on the cadence the owner sets for live products.

1. Choose the method by the question. Interviews and observation for what people need ([discovery plan](../templates/DISCOVERY_PLAN.md)); task tests for whether a design works ([user test](../templates/USER_TEST.md)); buying, using and taking apart a competitor's product for how others solved it. Lawful purchase and use only; Legal clears anything the licence or terms restrict.
2. Get consent, purpose, recording, retention and withdrawal confirmed by their owners before contact. Include people who use assistive technology where the product is for the public.
3. Set the tasks and the pass rule before the first session. Do not lead or help. Count failures as well as opinions.
4. Turn each finding into a change, a request in R2 or a recorded decision to leave it.

**Check:** every finding has a disposition and owner, and the report states who was not tested.

## D3 Keep and approve journeys

**When:** a product or website gains or changes a journey, and at the quarterly review.

1. Draw the journey from evidence with the [user journey](../templates/USER_JOURNEY.md): customer journeys across the whole relationship, user journeys inside the product. For marketing stages link GTM's journey map; do not redraw it.
2. Mark each step observed or assumed. Add failure and recovery steps, hand-offs between functions and where terms, warranty or consent must appear.
3. The owners of the affected steps review it. The approver named in the register approves the exact revision. Website journeys go to the website owner and product journeys to the Product owner unless the business decides otherwise.

**Check:** one current approved revision per journey, with no step lacking an owner.

## D4 Design the interface

**When:** a requirement is ready for design.

1. Write the [design brief](../templates/DESIGN_BRIEF_AND_SIGN_OFF.md): user, job, requirement cases, constraints, devices.
2. Start from the interface standards in the design register: type, colour, spacing, components, wording, motion and platform conventions. If a new component is needed, add it to the standard, not only to the screen.
3. Sketch at least two ways to solve it. Prototype at the lowest fidelity that answers the open question, and label it a prototype.
4. Cover every state: first use, empty, loading, success, error, offline, refused permission, long text and small screen. Meet the accessibility level the owner set (for example a named WCAG version and level).
5. Test it (D2) when the choice is uncertain or costly to reverse.

**Check:** each requirement case maps to a screen and state, and each departure from the standard has a reason.

## D5 Review, sign off and check the build

**When:** a design is ready to build, and again when the build is ready to release.

1. Before build, an eligible second person scores the design against the checks in the [design brief and sign-off](../templates/DESIGN_BRIEF_AND_SIGN_OFF.md) and the sign-off owner accepts, accepts with listed changes, or rejects the exact revision.
2. After build, compare the real product with the signed-off design on the supported devices, browsers and screen sizes in the register. For software, Coding's ux-reviewer role supplies the rendered evidence; do not repeat its work.
3. Each difference is fixed, or accepted by the sign-off owner with a reason. A failed task, accessibility or data-exposure check blocks release. A taste difference does not.

**Check:** two records, design sign-off and build check, each naming revision, person and date. The designer is neither.

## D6 Run the design desk

**When:** feedback arrives, and monthly for files, tools and assets.

1. **Feedback:** collect comments from users and colleagues in one place against a design revision. Answer each: changed, declined with reason, or sent to R2. Batch changes into a new revision.
2. **Files:** one index of design files and prototypes with owner, status and current revision. Archive superseded files; never delete the signed-off one.
3. **Assets:** source, licence, allowed uses, expiry and where used, for every font, image, icon, sound and model. An asset with no licence record is not used.
4. **Tools:** list paid tools, seats used, file formats and who depends on them. Before a tool update or change, open a copy of a live file in it. Propose removing unused seats through IT and Finance.
5. **Partners:** list outside designers, what each is responsible for, and who owns the work they produce.
6. **Brand:** check the brand files work on screen and in print, and that simple templates exist for people who do not design. GTM owns the brand book.

**Check:** the [design register](../templates/DESIGN_REGISTER.md) is current, with an owner and next date on every gap.

## D7 Design a physical product or its packaging

**When:** an industrial design, enclosure, label, box or insert is new or changes.

1. Use the physical section of the [design brief](../templates/DESIGN_BRIEF_AND_SIGN_OFF.md): use environment, handling, safety, materials, colour and finish, cost target, expected field life, repair and disposal.
2. Agree limits with Hardware engineering, Operations and the manufacturer before styling: tolerances, tooling, lead time, pack size and shipping weight.
3. Make appearance and handling models; test grip, reach, assembly and opening with users (D2).
4. For packaging, the owner sets the drop, stack, vibration, humidity and label-durability tests, with a pass rule and the standard used. Test packed production-like units on the real shipping route or an equivalent method. Compliance marks, warnings and recycling text come from their qualified owners.
5. Before the design is shown outside the business, ask Legal whether to register it and, for a change, whether existing registrations still cover it.

**Check:** sign-off names the drawing and artwork revisions, the packaging test result for that revision and Legal's answer. Operations holds the print and carton stock affected.

# Hardware and firmware routes v0.1.0-rc.1

Choose by the next decision. If someone may be hurt or devices are failing in the field, use [DEPLOYMENT.md](DEPLOYMENT.md) first. Use one route per decision and link earlier evidence. New work starts only when the owner has marked it do.

| Need | Route |
|---|---|
| Turn requirements into an engineering specification | H1 |
| Design a circuit, choose parts, control cost | H2 |
| Build and bring up a prototype | H3 |
| Write, debug or optimise firmware | H4 |
| Build, look after or repair a test rig | H5 |
| Prove a hardware revision | H6 |
| Release firmware: the flash gate | H7 |
| Update devices in the field | H8 |
| Prepare certification and keep certificates valid | H9 |
| Change a revision and tell manufacturing | H10 |
| Keep and spread engineering knowledge | H11 |

## H1 Specify the engineering work

Output: [engineering specification](templates/ENGINEERING_SPECIFICATION.md).

1. Read the frozen product requirements. Turn each into a measurable engineering requirement with limits, conditions and the test that will prove it.
2. List target markets with the compliance owner, and from them the standards and certificates, before design starts. Add field life, environment, power, cost target, repair and update needs.
3. State what is uncertain. Each high-risk unknown gets a prototype question (H3).
4. A verifier checks that every product requirement is covered and testable. Freeze the revision. Later changes use H10.

Done when Product accepts the specification revision and no requirement lacks a test.

## H2 Design hardware and choose parts

Output: design files in the archive and a [component and BOM review](templates/COMPONENT_AND_BOM_REVIEW.md).

1. Reuse proven blocks first. Keep schematics, layout, models and simulations under version control, with the assumptions and inputs of each simulation.
2. For each part record lifecycle status, second source, lead time, operating margin, compliance declarations and price at the planned volume. Avoid parts marked end of life or not for new designs; an exception needs a reason, a last-buy plan and an owner.
3. Hold a design review with someone who did not draw it. Check margins, protection, test points, programming access, manufacture and repair.
4. Compare the cost with the target. For a cost-down on a live product, list each change with its saving, requalification cost and risk. A cheaper part is a change and uses H10.

Done when review findings are closed or accepted by a named owner, and the parts list matches the released files.

## H3 Build and bring up a prototype

Output: [prototype and bring-up record](templates/PROTOTYPE_AND_BRING_UP.md).

1. Write the questions the prototype must answer and what result means go on, change or stop, before ordering it.
2. Check the build against the files and mark each unit with a serial and revision. Bring up in order: visual check, resistance to ground, current-limited power, rails, clocks, programming, then each interface.
3. Integrate with firmware on one unit first. Log every modification; a modified unit is no longer the drawn revision.
4. Where users judge it, run the user test with Product. Report each question as answered, not answered or changed.

Done when each question has evidence and a decision, and units are stored, reused or scrapped on record.

## H4 Write, debug and optimise firmware

Output: [firmware change record](templates/FIRMWARE_CHANGE_RECORD.md) and a reviewed change under the Coding playbook.

1. Link the requirement or fault. Write the test that fails today, on the rig where the behaviour depends on hardware.
2. **Debug:** reproduce before changing anything. Record revision, power, temperature, timing and logs. Change one thing at a time. If it cannot be reproduced, add logging and say so; do not ship a guess as a fix.
3. **Optimise:** measure first. Set the target for size, speed or energy, change, measure again in the same way. Keep the change only if the target is met and nothing else got worse.
4. Check memory and stack limits, watchdog, fault handling, time-outs, safe state on lost connection, the component inventory and known vulnerabilities.
5. Pass to H7 for verification. A protocol change also needs the consumers' tests.

Done when the cause or requirement is closed by a test that now passes on the real board.

## H5 Build and look after test rigs

Output: [test rig record](templates/TEST_RIG_RECORD.md).

1. Write what the rig must detect. List boards, fixtures, instruments, power control, sensors, network and the physical stop.
2. Qualify it before use: it passes a known good unit, fails a known bad unit for each fault it claims to detect, and gives the same verdict on repeat runs.
3. Register each board that agents may flash. Keep the rig apart from production networks, production keys and customer data.
4. Check health before each run. Calibration follows Quality. If the rig is broken, mark it offline, tell those waiting and repair it. Never loosen a test to get a run through.
5. Version the rig's own software and fixtures. After any change, qualify again.

Done when the register shows state, last qualification, owner and next check.

## H6 Prove a hardware revision

Output: [verification plan and report](templates/VERIFICATION_PLAN_AND_REPORT.md).

1. From the specification and the failure analysis (Quality R02) list the tests: function, temperature, humidity, vibration, drop, ingress, electrical stress, life, battery, abuse and destructive. Mark any not applicable with a reason.
2. Set method, sample size, limits and pass rule before testing. The compliance owner names the standard's edition.
3. Decide in-house or outside for each test: accreditation needed, equipment, cost, lead time, repeat use and independence. Keep a list of outside laboratories and what each is accredited for.
4. Test production-equivalent units of the exact revision. Report every unit, including failures and excluded units. A failure goes to Quality as a non-conformance.

Done when the verifier has read the raw data and each requirement reads pass, fail or NOT CHECKED for that revision.

## H7 Release firmware through the flash gate

Output: the gate section of the [firmware change record](templates/FIRMWARE_CHANGE_RECORD.md).

1. Build twice from a clean checkout and compare digests. Freeze the image digest.
2. On a qualified rig, for every supported hardware revision, run the eight hardware-in-the-loop checks: reproducible build; flash; start; the change's own tests; power cut during update; over-the-air update and return to the last good image; image below the security floor refused; recovery from a bad image. Record PASS, FAIL or NOT CHECKED with raw logs.
3. The verifier decides on that digest. Any FAIL or NOT CHECKED means no release.
4. The release identity signs the same digest. Then repeat start and update on the rig with the signed image.
5. Choose the gate by target. Rig board: proceed and log. Any other device: obtain the owner's recorded decision, or cite the written delegation. Check target, image, hardware revision, expiry and any halt again at the moment of action.
6. Claim the authorisation, flash once, then read the version back from the device.

Done when the read-back matches the authorised digest, or the target is marked Unknown and held.

## H8 Update devices in the field

Output: [OTA rollout plan](templates/OTA_ROLLOUT_PLAN.md).

1. Enter only with an H7 pass. List eligible devices by hardware revision, present version, power and connection. Exclude what the rig did not cover.
2. Set the stages, waiting time, stop rule and cover hours. Start with our own devices, then a small field group that includes each hardware revision. Tell CX before the first stage. Do not update a device in active safety duty or on low battery.
3. The owner approves the plan and its exact image. Each stage gets its own authorisation within that plan.
4. After the waiting time count confirmed, failed, stranded and silent devices. Continue, hold or stop by the rule set beforehand. Never shorten the wait because it looks good.
5. On stop, halt new updates, protect devices already updated, open an incident and tell CX. Sending an older or repaired image is a new release through H7.

Done when all targeted devices are confirmed or listed by name with an owner, and the revision map is updated.

## H9 Prepare certification and keep it valid

Output: [certification file](templates/CERTIFICATION_FILE.md).

1. The compliance owner confirms standards, editions, markets and the certification route from H1. Estimate cost, samples and lead time; Finance approves spend.
2. Run pre-compliance tests early on a prototype: emissions, immunity, safety spacing, radio and battery as they apply. Keep set-up photographs, limits, margins and failures in the lab log. A pre-compliance pass is guidance, not a certificate.
3. Assemble the technical file for the exact revision: description, drawings, parts list, risk assessment, test reports, instructions, label artwork and declarations. A qualified person signs; an agent prepares.
4. Book the laboratory, send the frozen units and answer questions from evidence. Treat a failure as a change (H10).
5. Keep the certificate list. Start renewals early enough for the laboratory's lead time. Check standards changes monthly with the legal or compliance owner.

Done when each market has a certificate for the shipped revision, or shipment there is held.

## H10 Change a revision and tell manufacturing

Output: [revision and change notice](templates/REVISION_AND_CHANGE_NOTICE.md).

1. Describe the change, reason, affected parts, drawings, firmware, rigs, spares, manuals, packaging and certificates. Quality leads the risk assessment (its route R02).
2. Decide the new revision and whether old and new parts are interchangeable. List the tests to repeat in H6.
3. Agree the effective date, lot or serial, stock to use up, rework or scrap, tooling and lead time with Operations and the manufacturer. Send one controlled notice and obtain written acknowledgement of the files and revision.
4. Inspect the first units of the new revision against the drawings before the line continues. The same steps apply to a new production technology or machine: trial, compare with the present method, train, then change over with a way back.
5. Update the revision map and tell CX how to recognise the new revision.

Done when the first-article result passes, the old files are withdrawn from use and the map shows where each revision is.

## H11 Keep engineering knowledge

Output: short notes beside the design they concern, and an entry in the People training matrix.

1. After each bring-up, field fault or failed test, write one note: what happened, cause, evidence, what to do next time. Put it where the next designer will look.
2. For each product name two people who can build, flash and debug it from the records. Once a year the second person does so without help; gaps in the notes are fixed.
3. Choose learning by the next product's risks, with the budget and time the owner sets. Share a ten-minute summary after any course, show or supplier visit.

Done when the second person succeeds, or the gap has an owner and date.

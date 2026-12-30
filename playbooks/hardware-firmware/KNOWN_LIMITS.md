# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It does not decide what a device should do (Product management), write or release code (Coding), release a lot or lift a hold (Quality), buy parts (Operations) or hold keys (IT).
- It does not interpret standards, choose a certification route, sign, or say that a product is compliant or safe. A qualified person does.
- It does not run a fleet or over-the-air update. Its gate stops at the first unit, a small batch of at most five and a person's decision.
- It gives no way round a safety function, lock, signature check or copy protection.

## What is not proven

Everything. No agent test or independent review has been run, so each control is SPECIFIED at most, apart from the offline model, TESTED LOCALLY on invented values ([VALIDATION.md](VALIDATION.md)). The model checks numbers and names, not that a reading came from an instrument, that a consent record is true, that a person is who the name says, or that the way back works on a real board. The limit of five devices and the other starting points are not measured.

The comparison with the shared contract is the author's reading of texts. It does not show that running teams follow the rules or work with each other. The Blueprint for this function was written against an earlier revision of the playbook: its start texts do not carry what this version added from the shared contract, and where they differ the playbook wins.

## What must be in place before live use

A named owner and deputy; a decider and a bench person who did not write the change; a tested way back for each device type and revision; instruments that read supply and temperature; a programmer that accepts only an approved file for the named devices; a power stop and a halt that work without the agent; qualified people for each hazard, the certificate question and any customer device; IT for keys and signing. This playbook supplies none of them.

## Open proposals

- The shared recipe `weekly-retro` and its check are specified and tested offline only. Owner: the repository maintainers.
- A tool that enforces the flash approval at the programmer: owner, the repository maintainers.

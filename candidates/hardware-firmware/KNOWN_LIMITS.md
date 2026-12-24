# Known limits

Template: KNOWN_LIMITS v2

## What this playbook does not do

Not for use on cases about the business's own people. The agents stop, apart from urgent warnings, and the business handles the matter under its own policy. [AGENTS/README.md](AGENTS/README.md) says how.

- It does not decide what a device should do (Product management), write or release code (Coding), release a lot or lift a hold (Quality), buy parts (Operations) or hold keys (IT).
- It does not interpret standards, choose a certification route, sign, or say that a product is compliant or safe. A qualified person does.
- It does not run a fleet or over-the-air update. Its gate stops at the first unit, a small batch of at most five and a person's decision.
- It gives no way round a safety function, lock, signature check or copy protection.

## What is not proven

Everything. No device, bench, programmer or power stop has used this revision, and no agent test, live business or independent review either, so each control is SPECIFIED at most, apart from the offline model, TESTED LOCALLY on invented values ([VALIDATION.md](VALIDATION.md)). The model checks numbers and names, not that a reading came from an instrument, that a consent record is true, that a person is who the name says, or that the way back works on a real board. The limit of five devices and the other starting points are ours and not measured.

## What must be in place before live use

A named owner and deputy; a decider and a bench person who did not write the change; a tested way back for each device type and revision; instruments that read supply and temperature; a programmer that accepts only an approved file for the named devices; a power stop and a halt that work without the agent; qualified people for each hazard, the certificate question and any customer device; IT for keys and signing. This playbook supplies none of them.

## Open proposals

- A shared weekly retro rule and recipe, proposed separately: owner, the repository maintainers.
- A tool that enforces the flash approval at the programmer: owner, the repository maintainers.

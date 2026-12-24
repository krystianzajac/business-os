# R04 Route-it lane

A finding that changes behaviour becomes a dated task for the project that owns the code. Inherits [CORE_RULES.md](../CORE_RULES.md) and the rules for every route in [ROUTES.md](../ROUTES.md).

## Trigger

A finding triaged as route or owner action, a fix-lane change found to change behaviour, or an edit to a test file or test gate (R03 defines the gate, including a scanner's configuration file).

## Inputs

The finding and its evidence; for a vulnerability, the security owner's disposition and deadline; for other findings the severity deadlines (*owner decides*; our starting point, not measured, is critical 2 working days, high 10, medium 30, low next planned change or quarter); the owning project (for a host setting, the human owner).

## Steps

1. Write a [routed task](../FORMS/ROUTED_TASK.md): the problem, evidence, severity, the due date (the security owner's for a vulnerability, otherwise from the profile) and the read-back that will close it. Add it to the project's own tracker, not a second tracker. For a host setting the task goes to the human owner and names the setting, the wanted value, the due date and the read-back.
2. Tell the owning project agent and its human (for a host setting, the human owner), and record that the task was received.
3. Follow up daily against the due date. A reminder before the date; on a missed date, tell the Foreman the same day with the task and what has changed.
4. When the project says it is fixed, run the read-back (a rescan, the named test or the setting read again from the host) and, for a vulnerability that affects a deployed version, check the deployed version in the project's release record. Close the finding only on those results.
5. If the project disagrees about the priority of a non-security finding, the Foreman decides; a dispute about a vulnerability's severity or deadline goes to the security owner. If the project wants to leave a finding open, the route is an accepted risk (R02), with the challenge and the human owner's dated approval.

## Accepted when

The finding is closed on a read-back, or accepted by the human owner until a date.

## Stops when

The owning project is unknown (a finding for the human owner), or the task would need production, money or customer data decisions (the human owner).

## Needs a person

An accepted risk, and a missed critical date.

## Next owner

The owning project agent (for a host setting, the human owner), due on the task's date; a missed date goes to the Foreman.

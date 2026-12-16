# Human and other-function roles

Cards for the people and functions this playbook depends on. None is installed as an agent of this team. Names go in the private profile ([FORMS/PRIVATE_PROFILE.md](../FORMS/PRIVATE_PROFILE.md)), never here. A decision reserved to a person cannot be converted into an agent decision, even with an exact approval.

| Role | Decides | Receives | Cannot do |
|---|---|---|---|
| Human owner, with a deputy | Every accepted risk and security exception; anything touching production, money or customer data; the three items marked *owner decides* (fix-lane merge scope, severity deadlines, accepted-risk length); what the steward may start | Accepted-risk requests, urgent warnings, the monthly health report, missed critical dates | Delegate a decision to silence, or to an agent |
| Foreman (engineering head) | When maintenance and new features compete for the same time; the order of routed work | Every missed severity date, the debt register summary, the monthly health report | Accept a risk, or approve production, money, customer data or security exceptions |
| Project agents (Coding playbook) | How a behaviour-changing fix is made in their project, under that playbook's own review and release gates | Routed tasks with severity, due date and evidence | Close a routed task without a read-back, or set their own severity |
| IT and cybersecurity (the security owner) | The disposition and deadline of each repository vulnerability; secret rotation, access, incident response | Vulnerability findings with evidence, and an exposed secret or exploited finding at once, with the first step | Be replaced by the steward on severity, deadline or containment |
| Quality | Nonconformities and audits that a code finding triggers | A finding that is also a nonconformity | Change the steward's records |
| Platform and infrastructure (when that playbook exists; until then a named person) | Servers, pipelines, scanners' hosts | Findings about images and pipelines | Not applicable until named |

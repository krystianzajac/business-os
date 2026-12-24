# Deployment and recovery

Template: DEPLOYMENT v1

## First week

1. Do the first-week setup of GOALS, LOOPS and GRAPHS in MASTER_PLAYBOOK.md.
2. Name the human owner, the deputy, the fix reviewer and the independent fallback, and write the private profile ([FORMS/PRIVATE_PROFILE.md](FORMS/PRIVATE_PROFILE.md)).
3. Run the first inventory (R01) and the first scan (R02) in SHADOW, and publish the first baseline measures, with Unknown where a source could not be read.
4. Take the dry-run item through triage, pull request and fix review and stop before merge.

## Capability register

For each system and route record: the identity in use (the steward's own, never a person's); what it can read and write on the repository host, the scanners and the trackers; proof of what it cannot do (merge to a protected branch, change settings, read secrets), observed from the identity's permissions and the repository's protection, and with a denied attempt once the owner supervises it; the scheduler or NOT AUTOMATED; time and cost limits, including the daily number of fix-lane merges by the merger identity; how to stop it; its owner; and the fallback. Missing branch protection on a repository is itself a finding, and the fix lane stays off for that repository.

## Phased enablement

1. **Phase 0, SHADOW:** read-only inventory and scans; findings drafted, nothing issued.
2. **Phase 1, SHADOW:** triage and routed tasks drafted for the owner to read.
3. **Phase 2, SUPERVISED:** routed tasks are issued after a person confirms each, and missed dates go to the Foreman. Needs: owners named for the repositories concerned and the severity deadlines confirmed.
4. **Phase 3, SUPERVISED:** the steward opens fix-lane pull requests and the fix reviewer checks them; a person or the owning project merges, never the steward. Needs: a passed denied-merge test, three reviewed pull requests with no behaviour change found, and the fix reviewer's independence recorded.
5. **Phase 4, CONTROLLED_AUTONOMOUS (fix lane only):** a separate merger identity named in `fix_lane_merge_scope`, not the steward's, merges within that scope. Needs the owner's recorded decision and a recorded denied attempt by the steward's own identity to merge. Any fix-lane change that turns out to change behaviour sends the route back to phase 3. R07 starts only when a second model is available.
A change of role, system or provider means qualifying it again.

## Emergency stop

The human owner and the deputy can stop the steward by removing its repository and tracker permissions at the host, which does not depend on the agent. They can pause only the fix lane by clearing `fix_lane_merge_scope` or disabling the merger identity. Test the stop once in the first week and then monthly. After a stop: open pull requests stay open, routed tasks already issued stay with their projects, and the code steward reconciles the registers from the host before anything restarts.

## Recovery and resume

After a crash, restart, restore or outage: check the steward's identity and permissions are unchanged; list open pull requests and compare their commits with the fix log; compare routed tasks with the projects' trackers; check the last successful scan date and treat everything since as Unknown; reconcile any merge or task whose result is unknown from the host, never by retrying. A resume note is a hint, never authority.

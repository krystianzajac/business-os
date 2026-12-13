# Every project keeps its own secret guard (Coding v6.13 candidate)

**Candidate: not released, not certified.** Published for review only. The released Coding playbook in [playbooks/coding](../../playbooks/coding/START_HERE.md) is unchanged and keeps its pin in `releases.json`. This page grants no authority. At release the text below goes into the files it names, with the changelog, manifest and version bump.

Source: a member's report. One project had installed its secret guard for the whole user account, so it also protected other projects on the same machine. When its owner rightly narrowed it to their own repositories, the other projects would have been left with no guard in their sessions, and some had no secret scan in CI either. Nothing would have reported the gap.

## The rule

For `SECURITY/CONTINUOUS_SECURITY.md`, after the coverage table:

- **Each project has two checks of its own:** a secret guard in the agent's session, and a secret scan in CI. The guard stops a key before it is written or posted. The scan catches what the guard cannot see.
- **Both are scoped to the project's own repositories.** Install the guard in project-level settings, not in the user-level settings that every project on the machine reads.
- **Never rely on another project's hook.** A machine-wide hook that happens to cover you is not your control: its owner can change, narrow or remove it without knowing that you depend on it.
- **If you find that you do rely on one,** build and prove your own first. Ask the owner to narrow theirs only after yours is live.

## What both checks must do

- **Fail closed.** An error, a timeout, a missing tool that the check requires or input it cannot read is a refusal, never a pass. Check what the scanner does when its own inputs fail: one widely used scanner exits 0 when the version-control command it calls has failed.
- **Never show the match.** Report the rule, the file and the line, not the value.
- **Use exact allowances only.** An allowance names one exact text, with its reason and who approved it. It never uses a path or pattern wildcard. Show by test that the same name with any other value is still refused. Turn off the scanner's other ways to allow a finding, such as inline comments, so that there is one list to review.
- **Treat a change to either check, or to its allowances, as a T1 change:** it is security policy.

The session guard also follows the fail-closed hook settings proposed separately (business-os pull request 41).

## Prove it with a realistic fake

A check that has never refused anything is not proven. Use a made-up key in a real provider's format, which opens nothing. Put it together when the test runs, so that no file in the repository holds it. An obvious dummy such as `password123` proves little, because scanners skip low-entropy values on purpose. A random value can also be missed by a general rule, so use a provider format where the test must never fail by chance.

## Bootstrap checklist

For `BOOTSTRAP/FIRST_HOUR.md`, day-one minimum:

- [ ] This project's own secret guard is installed in project-level settings. In a real session it refused a realistic fake and allowed one ordinary call.
- [ ] This project's own CI secret scan is a required check. It failed on a realistic fake in a throwaway branch, the log did not show the value, and the branch was deleted.
- [ ] Neither check depends on a hook, setting or file that belongs to another project.

Plant the fake on a separate throwaway branch, not on the branch under review: a scan that reads history keeps failing after the key is removed. If the host refuses the push because it recognises the format, use a format it does not block. Never bypass that refusal.

If the session tool has no hook that can block a call, record the gap and treat the CI scan as the only check.

## Limits

- A session guard reads literal text. It does not see a value that a command builds or fetches as it runs, and it is not a security boundary.
- A CI scan finds a key after it was pushed. A real key found there is exposed: revoke it first, then remove it.

## Success and rollback

Success: every adopting project can show both refusals from its own checks, and narrowing one project's guard leaves no other project uncovered. Rollback: remove this page. Nothing else depends on it.

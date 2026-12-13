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

The session guard also sets its hook to block when the hook itself fails or times out. At release, this line links to the released fail-closed hook rules.

## Prove it with a realistic fake

A check that has never refused anything is not proven. Use a made-up key in a real provider's format, which opens nothing. Put it together when the test runs, so that no file in the repository holds it. An obvious dummy such as `password123` proves little, because scanners skip low-entropy values on purpose. A random value can also be missed by a general rule, so use a provider format where the test must never fail by chance.

**Prove the CI scan in two steps, without pushing a key-shaped text:**

1. **The scanner finds a key.** Inside the CI job, make the fake in a temporary folder, scan it with the project's own settings and fail the job if it is not found. Do this on every run.
2. **The check blocks a merge.** On a throwaway branch, make the required check fail with a harmless change, such as a missing scanner settings file. Confirm that the host refuses the merge, then delete the branch.

If the host refuses a push because it recognises a key, that refusal stands. Do not bypass it or try another format.

**Prove that failures refuse too.** For each check, at the settings really in force, cause each of these once and confirm a refusal: the scanner is missing, the check times out, and an input cannot be read. Do it for every entry point the check covers, for example the shell, file writes and file edits. Repeat it after an upgrade of the agent tool, the scanner or the check.

## Bootstrap checklist

For `BOOTSTRAP/FIRST_HOUR.md`, day-one minimum:

- [ ] This project's own secret guard is installed in project-level settings. In a real session it refused a realistic fake at every entry point it covers, and allowed one ordinary call.
- [ ] This project's own CI secret scan is a required check. It finds a fake made inside the job on every run, and the host refused to merge a change that failed it.
- [ ] Both checks refused when the scanner was missing, when the check timed out and when an input could not be read. The record names the versions tested.
- [ ] Neither check depends on a hook, setting or file that belongs to another project.

## If the session cannot be guarded

Some agent tools have no hook that can block a call. The CI scan does not make up for that: it never sees a post, a message or a file outside version control. Until an equivalent check before each write is proven:

- record the session route as **not qualified**, with the tools and entry points that are uncovered;
- work in **restricted mode**: the agent has no access to real credentials, and a person checks any text before it leaves the machine, including posts, messages and pushes.

## Limits

- A session guard reads literal text. It does not see a value that a command builds or fetches as it runs, and it is not a security boundary.
- A CI scan finds a key after it was pushed. A real key found there is exposed: revoke it first, then remove it.

## Success and rollback

Success: every adopting project can show both refusals from its own checks, and narrowing one project's guard leaves no other project uncovered. Rollback: remove this page. Nothing else depends on it.

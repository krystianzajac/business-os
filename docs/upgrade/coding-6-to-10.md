# Coding playbook: from 6.11 or 6.12 to 10.0.0 in one step

For a Coding 6.11 or 6.12 lead. The [playbook](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/START_HERE.md) is the source.

## What changes

A person's decision is final, and designs are agreed before building.
Agents have their own identity; named people hold every route.
Guards refuse more, and reviews are stricter.
Release only the exact commit tested.
Agents settle working matters among themselves.
"Ready" and "tests pass" are reported from the result, and what runs on real parts is run on them.

## Before you switch

1. Give the agent its own GitHub App; [until proved, hold authenticated work](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/BOOTSTRAP/FIRST_HOUR.md#first-check-prove-which-identity-this-agent-uses). Done: its comment is authored by the App's bot.
2. Name a person for every row of [People and routes](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/AGENTS/README.md#people-and-routes), with fallbacks and acknowledgement times. Done: recorded. No live draft before the [confidential handoff test](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/AGENTS/README.md#people-and-routes) passes.
3. Ask the owner once for [the start-up decisions](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/START_HERE.md#first-10-minutes-for-the-adopting-agent). Done: answers recorded.
4. Name who agrees designs and who decides architecture. Done: recorded.
5. Give each project [its own secret guard and required CI scan](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/SECURITY/CONTINUOUS_SECURITY.md#every-project-keeps-its-own-secret-guard). Done: both refuse a fake and refuse when they fail.
6. Where a session cannot be guarded, the agent gets no access to real credentials, and a person checks any text before it leaves the machine. Done: [recorded as not qualified](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/SECURITY/CONTINUOUS_SECURITY.md#if-the-session-cannot-be-guarded).
7. List every project on the account with a heavy-job runner; they change together. Done: listed.
8. Run a small job through your installed queue. If an open job record makes it refuse, a person confirms that job ended, then `--accept RUNID --who NAME`. On 6.11, also list every job closed with `--accept`, this one included, and have a person confirm each ended. Done: a small job runs and all are confirmed, or no switch.
9. Heavy jobs are refused under 10% free or unreadable memory. Done: the owner keeps or changes the figure; change it only after step 4.
10. Only the owner labels an elevated-mode date expiry or review; unlabelled is an expiry. Past expiry needs a new approval; past review pauses the mode. [All conditions](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/OPERATIONS/ELEVATED_MODE.md#eligibility-and-non-negotiable-prerequisites). Done: met, or the mode is off.

## The switch, in order

1. Save the playbook folder, instructions, settings, scripts and role files.
2. Settle all ten points.
3. Download [the 10.0.0 ZIP](https://github.com/krystianzajac/business-os/releases/download/coding-v10.0.0/Coding-Playbook-v10.0.0.zip). `shasum -a 256` on the ZIP must give the value in [its checksum file](https://github.com/krystianzajac/business-os/releases/download/coding-v10.0.0/Coding-Playbook-v10.0.0.zip.sha256); if not, stop. The ZIP's `MANIFEST.sha256` differs from the one pinned in `releases.json`: the ZIP adds the shared recipes, the licence files and `SOURCE.txt`, and points links in four pages at what opens from there, so its manifest holds those pages' new checksums. Check the ZIP against its `.sha256` file, and the folder at tag `coding-v10.0.0` against `manifest_sha256` in that tag's `releases.json`. Unpack into an empty folder; run `shasum -a 256 -c MANIFEST.sha256`, then through your installed queue `python3 -I PATH/heavy_run.py -- python3 -I -m unittest discover -s CONTROL/tests`. Done: all pass.
4. Hand over the queue, on each account:
   - `heavy_run.py --hold --who NAME --why TEXT`. This pauses every project's new starts; keep it.
   - Wait until every running job has ended.
   - For each `~/.playbook-heavy/run-*.json` record left, confirm its job ended and check its folder; `--accept RUNID --who NAME` open ones.
   - Replace every project's runner. On 6.11, `--reconcile RUNID --who NAME` every run closed with `--accept`, today's included.
   - Only when all copies match, `--release`. Done: a small job runs.
5. Replace the playbook folder: `PLAYBOOK.md` is now `MASTER_PLAYBOOK.md`, `TEMPLATES/` is `FORMS/`. Merge the new `CLAUDE.md` form into yours, keeping stronger rules. Update [role files](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/AGENTS/README.md). Done: a restarted session quotes your rules; no old path remains.
6. Update your other scripts, keeping local changes, and merge hook entries without erasing yours. Done: guards refuse and allow correctly; the [confidential handoff test](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/AGENTS/README.md#people-and-routes) passes.
7. Tell every agent the new tag; do [the full list](coding-6-to-10-full-list.md), [what 10.0.0 adds](coding-6-to-10-full-list.md#added-at-1000) included. Done: anything depending on an unproved control is held.

## The way back

Keep lists, review records, the confidential folder, shared pages.

1. If elevated mode or the second switch is on, the owner revokes it. [Restart sessions, clear the saved default and check the mode shown](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/OPERATIONS/ELEVATED_MODE.md#second-switch-no-permission-prompts). Keep every guard until then.
2. To keep a retro register, copy `RECIPES/weekly-retro` elsewhere now.
3. With the 10.0.0 runner, `--hold` each account, wait as above, keep the hold.
4. Before old runners return, list every `~/.playbook-heavy/run-*.json` record and the folder it names. A person confirms each job ended; `--accept` open ones with the 10.0.0 runner, then check and remove the folders. Both old runners read the records and start nothing while one is open, but look for job folders only in `~/.playbook-heavy`. The 6.11 runner's `--accept` does not check that the job ended.
5. Remove `memory_share` from `~/.playbook-heavy/limits.json`, restore every project's old runner, `--release`. Done: a small job runs.
6. Make connectors read-only: old guards let their calls through. Then remove 10.0.0 hooks and scheduled jobs. Keep your secret guard and CI scan.
7. Check [the old ZIP](coding-6-to-10-full-list.md#release-files-and-checksums). Restore playbook, scripts and role files; merge instructions and settings, keeping later rules and the secret guard. Done: old guard tests pass; a fake is refused.

Tried on made-up projects with 9.0.0: files and runner only. The scripts of 10.0.0 are the same.

## From the first day

- Take the local guard's script, hooks and connector list together.
- For a matter that may be about what somebody in the business did, failed to do or hid, or could gain from, or if unsure: stop that item and answer only with the item's ID and "Stopped: a matter for the independent person."
- About the independent person, or without the confidential folder, say only "Stopped."
- Still send urgent warnings, never (even on retry) to the person concerned: [who receives them](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/AGENTS/README.md#people-and-routes).
- Build nothing people will see before the owner, or their delegate, has [agreed its exact design](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/MASTER_PLAYBOOK.md#design-before-code).
- A guard's refusal is a stop: no rewording or other route.
- Another provider's model reviews every highest-risk change and release, on the exact commit; otherwise the owner accepts the gap in writing.
- After two review rounds, [simplify, check on the host, or have the risk's owner accept it](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/OPERATIONS/AGENT_TEAM_CONVENTIONS.md). A critical devil's advocate finding still blocks release; a security finding needs its waiver.
- Try schema changes on a copy (with a restored backup if irreversible) and check the oldest client [before the server changes](https://github.com/krystianzajac/business-os/blob/coding-v10.0.0/playbooks/coding/OPERATIONS/OBSERVABILITY_AND_RECOVERY.md).
- Say "sent", "pushed", "tests pass" or "ready" only with the proof: message address, commit read back, exit code of that commit.
- Name a model, effort and budget for every outside tool and helper.
- End only processes you started, by their number.

[The full list](coding-6-to-10-full-list.md)

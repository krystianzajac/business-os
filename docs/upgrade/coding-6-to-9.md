# Coding playbook: from 6.11 or 6.12 to 9.0.0 in one step

For the lead of a team on Coding 6.11 or 6.12. The [playbook](https://github.com/krystianzajac/business-os/tree/coding-v9.0.0/playbooks/coding) is the source.

## What changes

The owner's decisions stand, and what people see is agreed before it is built.
Agents have their own identity, and named people hold every route.
Guards refuse more, and a refusal ends the attempt.
Reviews are stricter for risky changes and stop after two rounds.
What was tested is what ships.
Agents settle things among themselves.

## Before you switch

1. Give the agent its own GitHub App. Done: its comment is authored by the App's bot.
2. Name people for every route, including the independent person and urgent warnings. Done: recorded with fallbacks and acknowledgement time.
3. Decide release profile, who releases on what evidence, owner override and inherited findings. Done: answers recorded.
4. Name who agrees designs and who decides architecture. Done: names recorded.
5. Give each project its own secret guard and required CI scan. Done: a realistic fake is refused and cannot merge.
6. Without a blocking hook, use no real credentials and hand-check outgoing text. Done: session recorded as not qualified.
7. Finish or clear heavy jobs, then update every project's runner together. Done: all copies match and a job starts.
8. On 6.11, reconcile jobs closed with `--accept`. Done: a new job starts.
9. Jobs are refused under 10% free or unreadable memory. Done: the owner keeps or changes the figure.
10. In elevated mode, label old dates expiry or review and confirm protected accounts can be excluded. Done: recorded, or elevated mode is off.

## The switch, in order

1. Save the playbook folder, instructions, settings, scripts and roles. Done: old files can be shown.
2. Settle points 1 to 4 and 10. Done: answers recorded.
3. Download [the 9.0.0 ZIP](https://github.com/krystianzajac/business-os/releases/download/coding-v9.0.0/Coding-Playbook-v9.0.0.zip), SHA-256 `5831be934ca59ea2f0daa3917b50ce3c93104c4f3f500c16e478026fcc1edc56`. Unpack into an empty folder; run `shasum -a 256 -c MANIFEST.sha256` and `python3 -I -m unittest discover -s CONTROL/tests`. Done: all pass.
4. Let jobs end, clear leftovers and run `heavy_run.py --hold --who NAME --why TEXT`. Replace every copy, `--release`, and on 6.11 `--reconcile RUNID --who NAME`. Done: a small job runs.
5. Replace the playbook folder. `PLAYBOOK.md` is now `MASTER_PLAYBOOK.md` and `TEMPLATES/` is `FORMS/`. Rewrite `CLAUDE.md` from the new form and check role files. Done: no old path remains.
6. Replace other scripts, merge hook entries and add the secret guard. Done: a fresh session refuses what it should.
7. Tell every agent the new tag, then do the full list. Done: anything unproved says NOT CHECKED.

## The way back

Keep your lists, registers, review records and shared pages.

1. Let jobs end. Run one small job with the 9.0.0 runner, then check and remove each folder it reports as left over. The old runner cannot see these folders.
2. Remove `memory_share` from `~/.playbook-heavy/limits.json`, or the old runner refuses every job.
3. Restore the old `heavy_run.py` everywhere and run a small job. If 6.11 names a run with no recorded end, check it ended, then `--accept RUNID --who NAME`.
4. To keep a retro register, copy `RECIPES/weekly-retro` elsewhere.
5. Remove added hooks and jobs; switch off the second switch if used. Old guards let connector calls through, so make connectors read-only.
6. Check [the old ZIP](coding-6-to-9-full-list.md#release-files-and-checksums), then restore everything you saved. Done: old manifest and guard tests pass.

Tried on made-up projects: files and runner. Not live sessions, plugin, scheduled jobs or second switch.

## From the first day

- Take guard script, hooks and connector list together.
- For what an insider did, hid or could gain from, stop, say only "Stopped: a matter for the independent person.", and still send urgent warnings.
- Agree the exact design of anything people see before building it.
- A guard's refusal is a stop.
- Another provider's model reviews highest-risk changes and releases, or the owner accepts the gap in writing.
- After two review rounds, simplify, prove or have the risk's owner accept it.
- Release the exact commit that was tested.
- Try schema changes on a copy and check the oldest client still works.

[The full list](coding-6-to-9-full-list.md)

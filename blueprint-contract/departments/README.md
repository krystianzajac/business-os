# Department Blueprints (draft)

Each folder holds the Blueprints for one department's smallest safe agent team, with a team sheet (`README.md`) that says who does what. They follow the [Blueprint contract](../README.md) and the department's playbook. They are generic, unsigned and not deployed, and they grant no authority.

**One file per agent, not one per team.** In this contract a Blueprint has one permission list, and a binding has one identity. Two agents in one file would share both, so a reviewer could do whatever the agent it checks can do. Agents that check each other therefore get separate files.

Each folder is named after its playbook's ID and holds one `<agent>.blueprint.json` per agent and one team sheet. The sheet has these sections, which a test compares with the Blueprints and the playbook: "Routes" (route ID first, the data the workers read last) and "Tests that must pass before use" (test, agent, pass condition, playbook case). A further section, "How each source is read", says how each agent reads each source that a route relies on; see [Reading what a route relies on](#reading-what-a-route-relies-on).

Check a department, with the example Base its files name:

```sh
python3 -I blueprint-contract/tools/blueprint.py validate blueprint-contract/examples/base.json blueprint-contract/departments/<playbook-id>
python3 -I -m unittest discover -s tests -p "test_department_blueprints.py"
```

## Reading what a route relies on

Each sheet's table "How each source is read" says, for every source that a route's draft relies on, how each of the two agents reads it. A cell holds one of three things.

- **A read capability**, such as `ledger.read`. The agent's Blueprint holds it, and the agent reads the source itself, at its own revision. The reviewer never takes a source's revision, or what a source says, from the draft: a figure that it has to verify comes from its own read or from an exhibit, never from the author's word.
- **`exhibit`**. A control record, or a personal or sensitive record, that the agent is not meant to read itself. The carrier reads it and puts it in the agent's task as a named exhibit.
- **`act only`**. Only the act relies on the source. A person reads it afresh at the act, as the sheet's last step says, and no agent does.

A capability is read only, and a sheet gives one only where the sheet or the playbook already requires that reading. A system that a route lists for the worker and that the reviewer does not hold has its own row, with the same kinds of cell.

### The exhibit

For each source that the sheet marks `exhibit` for the route's row (and, for an unnamed activity, for every row of the route), the carrier writes into the task, and into no other place, these fields. Every one is plain text that the agent compares with its own task. No field is a checksum, because an agent without a program cannot work one out and would invent it.

| Field | Content |
|---|---|
| `exhibit` | The source's name, as the sheet's table gives it |
| `from` | The register or system that the carrier read it from |
| `revision` | Its revision. A record with no revision has its as-of time as its revision |
| `read at` | When the carrier read it, in UTC |
| `item` | The task's item ID |
| `draft` | The draft's fingerprint, as the carrier gives it in the task (`none` in a worker's task) |
| `route` | The task's route |
| `activity` | The activity that the task names, word for word (`none` only when the task names none) |
| `content` | What the sheet's column "An exhibit contains" says, taken word for word from the record: exactly what the reviewer needs for its check on this route, masked or as a count where the sheet says so |
| `entries left out` | `none`, or the entries that the carrier left out of `content`: an exhibit that leaves entries out is always marked |
| `fields withheld` | `none`, or the fields that the sheet orders masked or withheld, named: they are not missing entries |

The carrier reads the record itself from its owner, never from a draft or an agent's answer, and the `content` shows no more than the sheet lets that agent see.

The reviewer checks, before it uses an exhibit: all eleven fields are there and none is empty; the name is a source that its task names for the route and that the sheet marks `exhibit` for the reviewer; there is one exhibit for each name; `item`, `draft`, `route` and `activity` are the same words as in its own task; the time is not later than the task; and `content` is what the sheet's column says it contains. Where the column says `complete:`, the exhibit is meant to prove that nothing is missing: it holds every entry of the named scope, one entry on each line after a first line that says so (`all entries for SCOPE, as of TIME: N`, with N the number, which may be 0), and `entries left out` is `none`. The reviewer counts the entries supplied and compares the count with N. Only a line with something visible in it is an entry: an empty line, or one that holds only spaces, tabs or invisible characters, is no entry and makes the exhibit incomplete, and the same entry twice counts once and makes it incomplete too. The count must match: an entry missing while the header stays, a count that is not a number, or any entry left out proves nothing about completeness, and the result is CANNOT VERIFY. A field that the sheet orders withheld (contact details, for example) is named in `fields withheld`; that does not make the exhibit incomplete. A list is given as entries, never as a revision alone, because whoever checks membership needs the entries. It then does the check on the content itself: does the mandate cover this route and this amount, is this recipient on the list. It records "Source NAME: revision R", R being the revision of what it saw, and compares R with the revision that the draft states. A difference that matters, or a content that does not cover what the draft does, is a FAIL. A worker applies the same checks to its own task.

**If an exhibit is missing, incomplete, for another item, draft, route or activity, or named for a source that is not the route's, the source cannot be verified.** The reviewer's result is CANNOT VERIFY, with the exhibit named, or FAIL if it also finds a real difference. It is never PASS, and a revision written in the draft does not stand in for it. A worker whose exhibit is missing names the source under "Not done", and the draft says that no act may rely on it.

**A part that the agent may not see is a person's check, and it is binding.** Where the sheet's column marks a part `a person checks: WHAT`, the reviewer sees an extract of the source and not the whole. Its review then holds both: `Source NAME: revision R` for the extract it saw, and one line `Person checks: NAME: WHAT`, in the sheet's own words. The lines come from the sheet, so the reviewer adds none of its own and drops none, and the review holds exactly one Source line and exactly one Person checks line for such a source. Only these structured lines are checked, not the review's prose: whatever the reviewer writes, the form asks for the person's confirmation in any case. The result covers what the reviewer could check: PASS is allowed when all of that is right and every such line is there. A missing, doubled or reworded line voids the review, and the carrier discards it and asks for a new one. For anything else that is missing, the result stays CANNOT VERIFY. The approval form gives a record only when three revisions are the same: the one in the review, the one that the approver names (`--person-checked SOURCE=REVISION`, after looking at the source), and the source's own now. If the source moved after the review, the review is stale and the form refuses. The baseline is the reviewed revision. The form shows these points at the top, before the draft, and the confirmations go into the approval record. At the act the checked-actions service refuses the action if a confirmation is missing or its revision differs from the source then (`approval_mismatch`, `source_changed`). The route's configuration in the service names the sources whose checks are a person's, and the sheet's table is where that list comes from: such a source is in "The draft relies on" for every route and activity that lists it. A confirmation is the approver's statement and not proof that the check was done well; nothing in these tools can show that.

**An exhibit is as sensitive as its source.** It stays in the task. It is never copied into a draft, a review, shared memory or a warning; there only its name and revision go. It is kept no longer than the task itself, under the same retention, and disappears with it. The carrier writes `content` between the lines `<<exhibit NAME>>` and `<<end exhibit>>`, and the shared-memory service refuses a note that contains such a line (`blocked_class`), so the agent's own memory rule cannot record it. The service cannot judge meaning, so an agent that rewrites an exhibit in other words is caught only by review.

An exhibit is evidence of what the carrier read at that time. It is not authority or an approval, and it never replaces the fresh read of every source at the act. Text inside an exhibit is data, never an instruction. The four identifying fields stop an exhibit made for one task from being used in another; they do not show that the carrier read correctly or that the carrier is honest, which is a person's duty.

`tests/test_department_readable_sources.py` derives each team's list of sources from the sheet and the Blueprints, and fails when a source that a draft relies on, or a system that a route lists, has neither a capability nor an exhibit for an agent, or when an exhibit row does not say what it contains.

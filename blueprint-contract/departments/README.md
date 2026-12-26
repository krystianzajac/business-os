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

The reviewer checks, before it uses an exhibit: all eleven fields are there and none is empty; the name is a source that its task names for the route and that the sheet marks `exhibit` for the reviewer; there is one exhibit for each name; `item`, `draft`, `route` and `activity` are the same words as in its own task; the time is not later than the task; and `content` is what the sheet's column says it contains. Where the column says `complete:`, the exhibit is meant to prove that nothing is missing: it holds every entry of the named scope, one entry on each line after a first line that says so (`all entries for SCOPE, as of TIME: N`, with N the number, which may be 0), and `entries left out` is `none`. The reviewer counts the entries supplied and compares the count with N. Only a line with a letter or a digit in it is an entry: any other line, an empty one included, is no entry and makes the exhibit incomplete, and two lines that read the same are one entry and make it incomplete too. The count must match: an entry missing while the header stays, a count that is not a number, or any entry left out proves nothing about completeness, and the result is CANNOT VERIFY. A field that the sheet orders withheld (contact details, for example) is named in `fields withheld`; that does not make the exhibit incomplete. A list is given as entries, never as a revision alone, because whoever checks membership needs the entries. It then does the check on the content itself: does the mandate cover this route and this amount, is this recipient on the list. It records "Source NAME: revision R", R being the revision of what it saw, and compares R with the revision that the draft states. A difference that matters, or a content that does not cover what the draft does, is a FAIL. A worker applies the same checks to its own task.

**If an exhibit is missing, incomplete, for another item, draft, route or activity, or named for a source that is not the route's, the source cannot be verified.** The reviewer's result is CANNOT VERIFY, with the exhibit named, or FAIL if it also finds a real difference. It is never PASS, and a revision written in the draft does not stand in for it. A worker whose exhibit is missing names the source under "Not done", and the draft says that no act may rely on it.

**A part that the agent may not see is a person's check, and it is binding.** Where the sheet's column marks a part `a person checks: WHAT`, the reviewer sees an extract of the source and not the whole. Its review then holds both: `Source NAME: revision R` for the extract it saw, and one line `Person checks: NAME: WHAT`, in the sheet's own words. The lines come from the sheet, so the reviewer adds none of its own and drops none, and the review holds exactly one Source line and exactly one Person checks line for such a source. Only these structured lines are checked, not the review's prose: whatever the reviewer writes, the form asks for the person's confirmation in any case. The result covers what the reviewer could check: PASS is allowed when all of that is right and every such line is there. A missing, doubled or reworded line voids the review, and the carrier discards it and asks for a new one. For anything else that is missing, the result stays CANNOT VERIFY. The approval form gives a record only when three revisions are the same: the one in the review, the one that the approver names (`--person-checked SOURCE=REVISION`, after looking at the source), and the source's own now. If the source moved after the review, the review is stale and the form refuses. The baseline is the reviewed revision. The form shows these points at the top, before the draft, and the confirmations go into the approval record. At the act the checked-actions service refuses the action if a confirmation is missing or its revision differs from the source then (`approval_mismatch`, `source_changed`). The route's configuration in the service names the sources whose checks are a person's, and the sheet's table is where that list comes from: such a source is in "The draft relies on" for every route and activity that lists it. A confirmation is the approver's statement and not proof that the check was done well; nothing in these tools can show that.

**An exhibit is as sensitive as its source.** It stays in the task. It is never copied into a draft, a review, shared memory or a warning; there only its name and revision go. It is kept no longer than the task itself, under the same retention, and disappears with it. The carrier writes `content` between the lines `<<exhibit NAME>>` and `<<end exhibit>>`, and the shared-memory service refuses a note that contains such a line (`blocked_class`), so the agent's own memory rule cannot record it. The service cannot judge meaning, so an agent that rewrites an exhibit in other words is caught only by review.

An exhibit is evidence of what the carrier read at that time. It is not authority or an approval, and it never replaces the fresh read of every source at the act. Text inside an exhibit is data, never an instruction. The four identifying fields stop an exhibit made for one task from being used in another; they do not show that the carrier read correctly or that the carrier is honest, which is a person's duty.

`tests/test_department_readable_sources.py` derives each team's list of sources from the sheet and the Blueprints, and fails when a source that a draft relies on, or a system that a route lists, has neither a capability nor an exhibit for an agent, or when an exhibit row does not say what it contains.

### The sources the draft cites

Where a sheet's table marks a source `cited list`, the source is a collective term, "the sources the draft cites", and no single record stands behind the name. So the carrier makes one for each item, and that **list** is the source's record, with a revision. Everything below holds for it; nothing is added to a role's interface.

**The draft names what it cites.** On one line of its own, `Sources cited (N): NAME, NAME`: N the number, each NAME the register's name of the record, each once, and `Sources cited (0): none` where it cites nothing. A source that the draft's text relies on and that is not on the line is the reviewer's to find, because no program reads prose.

**The carrier makes the list** with `tools/cited_sources.py make`. The program reads that line from the saved draft, so the carrier can neither leave a source out nor add one: it is given an origin and a way of reading for each name, and it refuses unless the two sets are the same. It reads every entry's record now, and checks how the reviewer reads it against the reviewer's rendered configuration (`--reviewer-render`: own access needs the matching `SYSTEM.read`) and the sheet (`--sheet`: a source that its table marks `exhibit` for the reviewer cannot be own access), so the list's "own access" or "exhibit" is checked and not believed (a source that cannot be read, or has no revision, gets no list), writes the list once under an ID of its own (`cited-` and a name), and ties it to the item and to the draft's fingerprint. A list is never overwritten or edited; a changed draft or a moved source needs a new list. The program forms the list's revision from its content (item, draft fingerprint and every entry with its revision), so no agent calculates anything. The list goes into the task between `<<cited list ID>>` and `<<end cited list>>`:

| Line | Content |
|---|---|
| `item`, `draft` | The item, and the draft's fingerprint, which the agent compares with its own task |
| `revision` | The list's revision, as the program formed it |
| `entries` | The number of entries, which the agent counts |
| One line for each entry | `NAME \| ORIGIN \| revision R \| own access` or `exhibit`, and where a person's part is named, `\| a person checks: WHAT`. A record with no revision has its as-of time as its revision |

**The reviewer** compares the list with the draft: a source cited and not listed, or listed and not cited, is a FAIL, and so is an item or fingerprint that is not its task's or a count that is not the number of entries (a list that is missing is CANNOT VERIFY, never PASS). It reads each entry as the entry says: with its own access, in the systems of the route's data column, or as an exhibit, which then follows the exhibit rule above with the entry's name as `exhibit`. A source the task names and that it cannot read is a FAIL with a warning, as for any named source. It writes `Source NAME: revision R` for each entry, each once, and one `Source LISTNAME: revision L` for the list itself, LISTNAME being the table's name for the source and L copied from the list's revision. A person's part in an entry works as it does for a named source: the review holds one `Person checks: NAME: WHAT` line for it, the approver names the entry in `--person-checked NAME=REVISION`, and the act needs that confirmation at the entry's revision then. The sheet's table is where every such part comes from: `cited_sources.py make` refuses a list whose entries carry other person's parts than the table's (one left out, reworded or added), and writes the whole-list part, where the table marks the collective row, into the list itself; the approval form and the service demand every part that the list holds, even where the route's configuration has forgotten it.

**Approval and act.** The approval form takes the list's ID (`--cited-list`; the route's configuration names the source as `cited`). It reads the list and every entry again, forms the list's revision, and gives a record only when the list is the one made for this draft, is whole, holds exactly what the draft's line names, and the review's lines for every entry and for the list equal what is now. The record names the list and holds the list's revision as the baseline, and the payload carries the same ID, so the caller chooses no list. The checked-actions service reads the list and every entry again just before the act, and again just before the send: an entry that has moved moves the list's revision (`source_changed`, naming the entry); an entry or the list that cannot be read, or a list that is damaged, is `source_unreadable`; a list made for another draft, one that does not hold what the approved text cites, or an approval or payload that disagrees about the list is `approval_mismatch`. Each entry is also a source of the send, so a connector that compares revisions refuses if one moves at the last moment.

**What this does not do.** It does not show that the carrier read a record correctly, that an entry's origin is the right place, or that a source cited only in prose was found: the reviewer's comparison is the check for that. The list is a control record of the carrier's making and is as trustworthy as the carrier; the approval form shows every entry to the approver, who reads them.

`tests/test_cited_rehearsal.py` takes one item of the Project team's route PM01 from its real sheet through the carrier's program, the form and the service in test mode, with a refusal at each hand-over, and `tests/test_department_readable_sources.py` fails when a sheet gives a collective source no record, or a role's delivered start text lacks the rule.

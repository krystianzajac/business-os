# Private profile

Used by every route. Keep it in the business's private workspace, never in the installed package. It holds references and decisions, never secrets. A form grants no authority.

## Purpose

To record the owner's limits and the people named for each role, once, so that agents do not guess them.

## Template

| Field | Entry |
|---|---|
| Owner and deputy | [people] |
| Independent person (matters about the business's own people) | [person outside the daily business] |
| Where the one idea list, the goals and the decision queue live | [places] |
| *Owner decides:* who signs off a design | [person; until named, user-facing changes are held before build] |
| *Owner decides:* who decides each gate, and who is told at it | [people or roles] |
| *Owner decides:* share of time for defects and technical debt | [share] |
| *Owner decides:* the most the owner will spend on one bet, and the longest a bet may run | [amount, days] |
| Day of the weekly idea review | [day] |
| Working language and home of product documents | [language, place] |
| Urgent recipients and fallbacks, from [AGENTS/README.md](../AGENTS/README.md) | [people] |
| Who can stop the agents, and how | [person, control] |

## Quality checklist

- [ ] Every person named is a person, with a deputy where the table asks for one
- [ ] An *owner decides* field left empty means the starting point in the first hour applies, in SHADOW only
- [ ] No secret, credential or customer record is in the file

# Private profile

Used by every route. Keep it in the business's private workspace, never in the installed package. It holds references and decisions, never secrets. A form grants no authority.

## Purpose

To record the owner's limits and the people named for each role, once, so that agents do not guess them.

## Template

| Field | Entry |
|---|---|
| Owner and deputy | [people] |
| Independent person (matters about the business's own people) | [person outside the daily business] |
| Where the register of devices, the change records and the decision queue live | [places] |
| *Owner decides:* who decides each flash approval, and who covers them | [people] |
| *Owner decides:* who is at the bench, and who is qualified for each hazard | [people, hazards] |
| *Owner decides:* the supply voltage and temperature limits for each device type | [limits and instruments] |
| *Owner decides:* the longest window, and the longest gap between readings | [times] |
| The tested way back for each device type and revision | [file digest, date, where kept] |
| Day of the weekly review | [day] |
| Working language and home of hardware documents | [language, place] |
| Urgent recipients and fallbacks, from [AGENTS/README.md](../AGENTS/README.md) | [people] |
| Who can set the halt and cut the power, and how | [person, control] |

## Quality checklist

- [ ] Every person named is a person, with a deputy where the table asks for one
- [ ] An *owner decides* field left empty means no write is approved, and the starting points in the first hour apply in SHADOW only
- [ ] No secret, key, credential or customer record is in the file

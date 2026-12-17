# GTM: what v3.0.0 still lacks

GTM playbook work list, from AI Business OS, created by Krystian Zajac. https://github.com/krystianzajac/business-os. Licence: CC BY-SA 4.0 (software and scripts: Apache-2.0).

**A work list, not a release or a candidate package.** It changes nothing in the released playbook and grants no authority.

**Rule for the next version.** Extend an existing route or template before adding one. Where the owner must decide, add a field with a safe default of "hold", never a policy.

## Not covered yet

| Gap | Place | Check |
|---|---|---|
| Sales is brought into new products late | LAUNCH_PLAN | A told-at gate from Product management |
| Sales is not told when a release slips | LAUNCH_PLAN | Date told and customers affected |
| Product feedback and demand heard by Sales do not reach Product | SALES_PLAYBOOK | A request ID from Product management |
| Award and certification marks are not cleared again after a rebrand | BRAND_BOOK | Permission date per mark |
| One duty per rule, with its reason and its check; text shared by role cards lives once | CORE_RULES, role cards | No duty is lost: each old one maps to a new rule |
| A candidate template is pinned again only after someone who did not write it has read the change; otherwise the pin is labelled unreviewed | Candidate README, release notes | A new pin with neither a reviewer nor the label is refused |
| v3.0.0 says that independent review stays mandatory for a small firm. It does not yet say how such a firm meets each of the other adoption steps | START_HERE | A two-person firm can name how it meets each step |

## For the owner to decide

v3.0.0 holds each of these: nothing in it happens until the owner has decided.

| Decision | Held in v3.0.0 |
|---|---|
| Discount band, who approves above it, and what counts as fair value in return | SALES_METHODS, quotes and discounts |
| Grounds for declining a prospect | SALES_METHODS, enquiry to agreement |
| Who may speak for the company, and who approves in a crisis | MARKETING_METHODS, press and crisis |
| Event and hospitality budget and limits | SALES_METHODS, events and loyalty |
| Whether paid creators and endorsements are used at all | MARKETING_METHODS, creators |
| Whether an owner may ask for sample outbound copy before the channel is approved | OUTBOUND_SEQUENCES, step 1: not allowed |

**Not planned until decided:** a supervised rung for teams with no control plane, where a person approves every consequential action and accepts the remaining risks in writing; a stable line for adopters, separate from candidates; which recipes are checked and released first.

# What GTM v1.4.0 still lacks

**A work list, not a release.** It changes nothing in the released playbook and grants no authority. The gaps come from two private analyses and from adopters, restated in general terms.

**Rule for the next version.** Extend an existing route or template before adding one. Where the owner must decide, add a field with a safe default of "hold", never a policy.

## Not covered yet

| ID | Gap | Place | Check |
|---|---|---|---|
| SAL-11 | Sales is brought into new products late | LAUNCH_PLAN | A told-at gate from Product management |
| SAL-12 | Sales is not told when a release slips | LAUNCH_PLAN | Date told and customers affected |
| 272, SAL-15 | Product feedback and demand heard by Sales do not reach Product | SALES_PLAYBOOK | A request ID from Product management |
| MKT-01 | Award and certification marks are not cleared again after a rebrand | BRAND_BOOK | Permission date per mark |
| FF-GTM-25 | One duty per rule, with its reason and its check; text shared by role cards lives once | CORE_RULES, role cards | No duty is lost: each old one maps to a new rule |
| FF-GTM-28 | A candidate template is pinned again only after someone who did not write it has read the change; otherwise the pin is labelled unreviewed | Candidate README, release notes | A new pin with neither a reviewer nor the label is refused |
| FF-GTM-36, in part | v1.4.0 says that independent review stays mandatory for a small firm. It does not yet say how such a firm meets each of the other adoption steps | START_HERE | A two-person firm can name how it meets each step |

## For the owner to decide

v1.4.0 holds each of these: nothing in it happens until the owner has decided.

| Decision | Held in v1.4.0 |
|---|---|
| Discount band, who approves above it, and what counts as fair value in return | SALES_METHODS, quotes and discounts |
| Grounds for declining a prospect | SALES_METHODS, enquiry to agreement |
| Who may speak for the company, and who approves in a crisis | MARKETING_METHODS, press and crisis |
| Event and hospitality budget and limits | SALES_METHODS, events and loyalty |
| Whether paid creators and endorsements are used at all | MARKETING_METHODS, creators |
| Whether an owner may ask for sample outbound copy before the channel is approved | OUTBOUND_SEQUENCES, step 1: not allowed |

**Not planned until decided:** a supervised rung for teams with no control plane, where a person approves every consequential action and accepts the remaining risks in writing; a stable line for adopters, separate from candidates; which recipes are checked and released first.

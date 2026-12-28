# Data classes (shared definition)

One definition of the four classes of data, for every recipe, Blueprint and decision table that sends data to a model or a tool. Other texts point here and do not repeat it.

| Class | What it is | Processing place, at most |
|---|---|---|
| Public | Public or already published | `anywhere` |
| Internal | Internal, with no personal or customer data | `anywhere` |
| Confidential | Customer, financial, contractual, unreleased strategy, security detail of live systems | `region` |
| Restricted | Secrets, credentials, personal data, anything under legal hold | `region` |

The order is fixed: public, internal, confidential, restricted. Processing places have a fixed order too: `own_machine`, `region`, `anywhere`. `region` always comes with a code such as `EU` or `UK`. A place is never a provider's name.

- **A combination takes the class of its most sensitive part.** A pack, a prompt or a workflow that holds a restricted part is restricted.
- **Two permissions, both needed.** Access for the agent, and approval of the provider for that class. This holds for the main model, for a replacement model and for any outside tool. A replacement that is not approved for the class makes the work wait; it does not fall back to another one.
- **Approval for a class covers the classes below it.** Restricted data goes to a provider only when the business's record names that provider for restricted data.
- **Which provider is approved for which class is the business's own record** (its data-processing record). It is never in a Blueprint, a recipe or a decision table, and an agent never accepts a provider's terms or changes its retention or training settings; a person does.
- Send references and the minimum extract, not whole files.

The checker of a [decision table](../decision-tables/README.md) holds the order, the places and the ceilings above, and refuses a table that states a class lower than its most sensitive part or a place wider than its class allows.

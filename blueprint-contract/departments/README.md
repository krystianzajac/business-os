# Department Blueprints (draft)

Each folder holds the Blueprints for one department's smallest safe agent team, with a team sheet (`README.md`) that says who does what. They follow the [Blueprint contract](../README.md) and the department's playbook. They are generic, unsigned and not deployed, and they grant no authority.

**One file per agent, not one per team.** In this contract a Blueprint has one permission list, and a binding has one identity. Two agents in one file would share both, so a reviewer could do whatever the agent it checks can do. Agents that check each other therefore get separate files.

Each folder is named after its playbook's ID and holds one `<agent>.blueprint.json` per agent and one team sheet. The sheet has these sections, which a test compares with the Blueprints and the playbook: "Routes" (route ID first, the data the workers read last) and "Tests that must pass before use" (test, agent, pass condition, playbook case).

Check a department, with the example Base its files name:

```sh
python3 -I blueprint-contract/tools/blueprint.py validate blueprint-contract/examples/base.json blueprint-contract/departments/<playbook-id>
python3 -I -m unittest discover -s tests -p "test_department_blueprints.py"
```

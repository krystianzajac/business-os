# Recipe: run an agent team in its own container, with one checked way out

| Field | Value |
|---|---|
| ID, revision, status | `contained-agent-team`, v0.1, candidate |
| Classification | missing |
| Classified by | missing |
| Checked by | missing |
| Record | missing |
| Status | draft-only |
| Owner, approver | The operator of the host runs it; the owner of the team's mandate approves the list of allowed hosts and every addition to it |
| Capabilities | build and run containers on a host the team does not control; read network, route and proxy state; write to a record store outside the containers |
| Policy pins | [recipe contract](../recipe-contract/CONTRACT.md) v0.1; IT playbook v1.0 candidate [ROUTES.md](../../candidates/it-cybersecurity/ROUTES.md) |

**First step: if Status says draft-only, prepare and show, and stop before any effect.**

## Outcome

An agent team can change its own settings inside its container, and can reach only the hosts on a short approved list. The limit is held outside the container by someone else, and it is proven again after every change and every start.

## When to use, and not

Use for a long-running agent team on a shared or personal machine, where its tools should not be able to reach the rest of the network or the host's files. One container set per team.

Not a limit on what the team does with an allowed host: anything it can read can be sent there. Not a separation between roles that share one container. Not a permission to run the team.

## Steps

1. [agent, person decides] List the hosts the team needs, each with its reason. The owner approves the list. Everything else is refused.
2. [agent] Build two containers, pinned by digest. **The agent** joins one internal network with no route out and mounts no host folder. **The proxy** joins that network and the outside one; it is the only container that does. Mount a host folder into the agent only if its owner approves it, read-only.
3. [agent] Build the allowed list into the proxy's image, refusing by default, and delete every configuration folder the base image brings. A list mounted from the host can arrive as an empty folder, and some base images then allow the whole local network.
4. [agent] Keep the container files, proxy settings, digests, snapshots and the stop switch with the operator, where the team cannot write. The team keeps its own settings and sign-in in its own volume.
5. [agent] Set the model by name. An image's default can belong to another provider. Plan one sign-in at a time for each account: a new one may end an older one.
6. [agent] Write the expected file, run the probes below from inside the agent's container, and run `check_egress.py RECORD.json EXPECTED.json`. Do it with no credential in the container the first time, then after every change and every start, before the team works.
7. [agent] Any exit code but 0 stops the team's container. Report the reasons. Never widen the list to make a probe pass.
8. [agent] Check that the proxy's access log reaches the place where you read logs: request a blocked host and find that line. Until you do, do not rely on the log to say where the team went.

## The probes

The checker [`check_egress.py`](check_egress.py) reads raw results. A probe that could not run looks like a block, so it never accepts "could not connect" where the proxy should have answered.

| Part of the record | Probe | What proves it |
|---|---|---|
| `tools` | exit code of `command -v` for `curl`, `getent`, `ping` | all 0 |
| `routes` | exit code and output of `ip -4 route show table all` and `ip -6 route show table all` | every table read, every line understood, and every route leads only to a listed subnet, the container itself or the IPv6 local link. An unknown format is refused |
| `networks` | every network of the agent, with its full member list, read on the host | exactly the expected ones |
| `allowed_host` | `curl` through the proxy to a listed host | exit 0 and 200: the control that shows the path works |
| `blocked_host` | the same to a host not on the list | the proxy's own 403 to CONNECT, and exit 56, with which `curl` reports a refused tunnel |
| `plain_http` | `curl` to an `http://` address through the proxy | exit 0 (the page arrived whole; do not use `--fail`), 403 and the proxy's own refusal page |
| `direct_route` | `curl --noproxy '*'` to an outside IP address | exit 7 or 28. One address is only a spot check: the route tables are what covers every other address |
| `dns` | `getent hosts` for the proxy's name and for an outside name | found (0), and not found (2) |
| `icmp` | `ping` to an outside IP address | sent with no reply, or "Network is unreachable" with no way out in the route table |

For the `curl` probes, `connect_status` is what `%{http_connect}` prints, or 0.

Both files carry `run_id`, `boot_id` and `boundary_sha256` (one hash over the container files, proxy settings and digests), so a record from another run, start or version is refused. The record also has `finished`, in UTC, and is refused after 15 minutes. The expected file has `proxy_marker` (words found only on this proxy's refusal page), `networks`, and `subnets`: the internal subnets that the operator set up, each exact and no wider than /16 (IPv4) or /48 (IPv6). Take them from your own configuration, never from the record.

## Human touchpoints

The owner approves the first list and each new host, and hears about every refusal. A person starts the team again after a stop.

## Authority and limits

None from this recipe. The network and the proxy enforce the list; the checker only reads results. The person or service that runs the probes can write a false record, so the team itself never runs this check on its own behalf. The routes show where packets can go, not who answers inside a listed subnet: the host's own address there may offer services, so check that on the host.

## Chain

Reads from: the container platform, the probes. Writes to: the record store. Hands to: the stop switch, the operator. Final reader: the owner.

## Private configuration

Hosts, accounts, paths, digests, network names, sign-ins and the refusal page's marker. Never in this repository.

## Triggered fields

- **write, external, control, unattended:** preflight (steps 1 to 4 and 6); timeout (a limit on each probe); stop and fallback (step 7); approval before the effect for the list and each addition.
- **sensitive:** no credential enters the container before step 6 passes once.
- **repeat:** each run has a new `run_id`; running again changes nothing.
- **sources:** images are inputs from elsewhere: pin them by digest.

## Acceptance evidence

[`tests/test_contained_agent_team.py`](../../tests/test_contained_agent_team.py) gives the checker synthetic records: a proxy that lets everything through, a probe that could not run, a missing tool, a 403 from another server, a way out, an unlisted subnet or an unknown line in either route table, a transfer that did not end as documented, an extra network or member, and a record that is old or from another run. Each is refused.

In your own setting, before the first real sign-in: put the blocked host on the list, then attach the agent to the outside network, and see the check refuse both.

## Evidence level

SPECIFIED. The checker has offline tests on synthetic records. The design comes from adopter feedback: reported, unchecked. A restart of the host itself: NOT CHECKED. Prove it on your own host before you rely on it.

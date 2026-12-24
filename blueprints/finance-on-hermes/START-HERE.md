# Finance on Hermes, stage 1: the kit

**Candidate: not released, not certified.** Published for review and for a first trial. It grants no authority. See [the Blueprints index](../README.md), [UPDATES.md](../UPDATES.md) and [KNOWN_LIMITS.md](../../KNOWN_LIMITS.md).

Status: version 13, pre-release 0.13.1 (repaired scripts and checks). Cleared by an independent adversarial review for a first Stage 1 run, with invented records only. Not yet proven on a real machine. The report back (section 7) goes to the business's own owner only; nothing is sent to Business OS.

Read this first. 4 December 2026, kit version 13 (subscription sign-in by default; fixes from eleven handover reviews).

| Field | Value |
|---|---|
| Reader | The Claude Code instance on the pilot business's Mac, working with the operator |
| Goal | One standard macOS user for the Finance department, Hermes and basic-memory installed and pinned, basic-memory wired to Hermes read-only, proven with invented data |
| Data | Invented records only. Every name and figure in this kit is made up |
| Authority | This kit grants no authority. It never pays, sends, signs, files or writes to any business system |
| Source | Condensed from the Finance on Hermes handover (revision 7), the basic-memory trial and the runtime contract. Where this kit is shorter, the handover still holds |

## 1. Purpose and limits

This stage proves a small, safe base. It does not run Finance work.

- **In:** one standard user `finance-agent`; Hermes `v0.23.6` from the pinned commit; basic-memory `1.0.0` pinned; three roles (lead, analyst, reviewer), each with its own Hermes home, its own basic-memory project, config, `memory.db` and 0700 folders; read-only memory tools; an egress lock that lets only the model provider through; invented records; acceptance checks; a full rollback.
- **Out:** real business data, any external write, payments, sending, the dispatcher, write tools for memory, per-role containers. Section 6 lists what is deliberately left out.
- **Never:** paste a key, password or business detail into chat. Never run `hermes serve`, `hermes dashboard`, `hermes gateway install`, `--yolo` or one-shot mode. Never enable Hermes memory or a memory plugin. Never grant yourself sudo.

## 2. Who owns what

Business OS ships generic material. The pilot business owns its setup, data and decisions. Business OS never logs in to, reads or changes the host.

| Business OS provides | The pilot business owns |
|---|---|
| This kit, its scripts and invented records | The host, its accounts, passwords and keys |
| The runtime contract and its gates | Running the checks and keeping the evidence |
| The handover and the trials behind it | Choosing and paying for the model provider |
| Fixes, offered as new public material | Deciding whether to adopt them |

Rules for the instance: nothing private goes upstream; the report back (section 7) holds results, versions and hashes only, and the operator reads it before it goes to the business's own owner and private store, never to Business OS; stronger local rules win.

## 3. What the instance asks the operator for

Ask for each item when its step comes, one at a time, with the reason.

| When | What | How |
|---|---|---|
| Before step 0 | A yes to run this stage on the host, and where the evidence copy will be kept | In chat |
| Steps a to f, g and h | The admin password, for each `sudo` | The operator runs the script in their own Terminal. sudo cannot prompt inside the instance's shell, and the instance keeps no sudo rights |
| Step a | A password for `finance-agent` | Typed by the operator at the `sysadminctl` prompt. The operator keeps it. Never in chat |
| Step d | The mode (`subscription`, recommended, or `api_key`) and the exact model ID; for `api_key` also the provider host, OpenAI-compatible base URL and transport | Written into `/opt/bos/finance-ops/inputs.env` (not secret), which `sh scripts/40-roles.sh --inputs` creates from `scripts/inputs.env.example` |
| Step d | The data protection lead's approval of the provider's terms for invented data. Subscription: the business's own ChatGPT Business or Enterprise workspace, with data not used for training, and the operator's check of OpenAI's terms for third-party clients. API key: a provider-side spend limit on a key made only for this stage | A yes in chat, and a reference the business keeps |
| After step e, before live checks | Subscription: one sign-in with the business's ChatGPT account. API key: the provider key in `finance-agent`'s login keychain | The operator logs in as `finance-agent` (Fast User Switching) and opens Terminal. Subscription: `sh /opt/bos/finance-agent/kit/scripts/80-hermes.sh signin`, then opens the address it shows on their own device and enters the code (step e, Sign-in). API key: `security add-generic-password -a finance-agent -s bos-finance-provider -w`, which prompts twice, hidden. Never pasted into chat or a file |
| Step h | A yes before teardown; afterwards, subscription: confirmation that the device session was signed out in the ChatGPT account; API key: the provider's revocation reference | In chat |

## 4. Ground rules for the instance

1. Before step 0, run `sh scripts/selftest.sh` yourself. It needs no sudo, changes nothing on the Mac and must end `SELFTEST PASS`.
2. Show every privileged command before the operator runs it. Every script that changes the system has `--dry-run`: run it yourself first and show the output. A dry run writes nothing at all. A check it cannot make without sudo is printed as `NOT CHECKED in this preview`; the real run in the operator's Terminal makes it.
3. Gate each step on its own exit code. Every script prints each check's own `RESULT` line, then `OVERALL PASS` or `OVERALL FAIL`, and exits 1 unless every check passed. A failed, skipped or unreadable check is a FAIL. Do not pipe a script into anything that hides its exit code.
4. If a guard, sudo or the operator blocks a command, stop. Do not rephrase, split or finish it another way. Record the check as not checked.
5. Read a script before running it if it deletes anything or touches credentials (`10`, `50 --off`, `90`).
6. **The ledger.** Each change (account, group, folder, pf anchor, pf enable reference) is written to the operator-owned ledger `~/.finance-kit/ledger` as `intent` before it is made, then `done` with its identity (folder inode, account uid, group gid, a hash of the live pf rules, pf token) once verified. If a folder creation fails, the entry becomes `notours` and that object is never touched. If the state cannot be read back after a creation, the `intent` stays open and the step stops; it is never marked `notours`. If the target already exists (user, group, home folder, kit folder, pf anchor with rules), the step stops before it changes anything and leaves the existing object untouched; nothing is ever adopted. Rollback removes an object only if its live identity still matches the record. A lookup that fails (a directory service or pfctl error) is never taken as absence: the entry stays open. Rollback removes nothing and writes `undone` only after confirming it is gone; a failed removal leaves the entry open for a retry. An `intent` with no outcome (an interruption) is uncertain: rollback reports it and keeps it until the operator inspects the object and runs `sh scripts/90-teardown.sh --confirm <kind> <target>` (it is this run's: remove it) or `--release <kind> <target>` (keep it; the kit will not touch it). An `intent` alone never authorises removal: an interrupted or replaced pf anchor survives teardown. The kit no longer creates a `pflog0` interface; an open `pflog0` entry left by an earlier kit version is never destroyed: teardown reports it and keeps it open until the operator removes it by hand or releases it (step e, Rollback). A ledger that cannot be read stops the purge before anything is deleted. Never delete an account, folder or rule you did not create.
7. **Processes.** A privileged stop never trusts a PID file. Processes are found in the system's process table by their user ID and exact command line; if more than one matches, the script refuses and stops nothing.
8. Keep a log: step, start and end time, command, exit code, results. It is evidence and stays on the host.
9. Invented data only. Never test a control by writing to a business record.

**Where things live.**

| Path | Owner and mode | Holds |
|---|---|---|
| `/opt/bos/finance-agent/` | `root:fin-agents` 0750 | Everything the agent uses; no other user can enter |
| `.../hermes/v0.23.6/`, `.../python/` | root, read-only | Hermes source, its `.venv` and Python 3.14 |
| `.../bm/venv/`, `.../bm/python/` | root, read-only | basic-memory 1.0.0 and Python 3.12. Root-owned, so auto-update cannot install either |
| `.../bm/cache/` | `finance-agent` 0700 | The embedding model, seeded once |
| `.../roles/<role>/hermes/` | `finance-agent` 0700 | `HERMES_HOME`. Locked inside: `config.yaml`, `.env`, `SOUL.md` and the folders `plugins skills hooks scripts cron profiles skins`, all `root:fin-agents` 0440 or 0550, immutable (`schg`) |
| `.../roles/<role>/bm/` | `finance-agent` 0700 | basic-memory config folder: `config.json` (locked as above) and `memory.db` |
| `.../roles/<role>/records/<role>/` | `finance-agent` 0700 | The role's Markdown records; the project root is `.../records` |
| `.../etc/`, `.../kit/` | `root:fin-agents`, read-only | Sandbox profile, role environments, a copy of this kit |
| `/opt/bos/finance-ops/` | operator's admin account, 0700 | `inputs.env`; `evidence/` (check IDs and statuses, recorded hashes); `private/` (transcripts, proxy logs: never leave the host); `egress/`; `report-back/` (the only material that may leave) |
| `~/.finance-kit/ledger` | operator's admin account, 0600 | The rollback ledger, outside every folder the kit creates. Closed and kept by `--purge-ops` |

All scripts are in `scripts/`. Run them as `sh scripts/<name>` from the kit folder, as the operator's admin account, unless a step says otherwise.

## 5. Steps

### Already installed with an earlier build

Steps b, c and f (scripts 20, 30 and 60) stop when their folders already exist: they never adopt an existing installation, and you do not repeat them on one. To see whether steps b, c and f can be trusted on an installation made with 0.13.0, run `sh scripts/verify-existing.sh` as the operator's admin account. It only reads: it installs, creates, changes and removes nothing, writes no evidence file and does not run Hermes or basic-memory. It prints `TRUSTED` or `NOT TRUSTED` for each of the three steps and exits 0 only if all three can be trusted. It does not check that the records are indexed. Repeat the steps only on a new machine.

### Step 0. Preflight (read-only)

**Run:** `sh scripts/00-preflight.sh`. The instance can run this itself.

**Check:** P1 to P7, P9 and P10 PASS: Apple silicon, FileVault on, auto-login off, 20 GB free, an admin account, the names and folders free (including a home folder left without an account), the pf anchor present, every required tool present, no earlier run in the ledger. Each later step also checks its own tools before its first change. P8 tells you whether Remote Login could let `finance-agent` in; if it could, stop and ask the operator. Record macOS version, Colima version and free disk.

**Rollback:** none.

### Step a. Create the standard user

**Run:** `sh scripts/10-create-user.sh` (operator's Terminal; sysadminctl asks for the new password).

It claims a fresh ledger, then creates `/opt/bos/finance-ops`, the standard user `finance-agent` (no admin, not hidden, so the operator can log in once to set its keychain) and the group `fin-agents`. An existing user, group, home folder, `finance-ops` or `finance-agent` folder, or an earlier ledger, stops it before any change. The user and group are free only if the directory service answers and reports them not found; a lookup error stops the step (preflight P6 FAILs in the same case). Folders are made with `mkdir`, which refuses a folder that appeared since the check. The account is verified after `sysadminctl` and its user ID recorded in the ledger; if it cannot be read back, the `intent` stays open for the operator to check.

**Check:** U1 not admin (from a successful group lookup, kept in `evidence/user.txt`; a failed lookup is NOT-CHECKED); U2 no secure token, so `finance-agent` cannot unlock FileVault at start-up; U3 auto-login still off; U5 in `fin-agents`. If U2 shows a token, stop and ask the operator.

**Rollback:** `sh scripts/90-teardown.sh` (it acts only on what the ledger records).

### Step b. Install Hermes v0.23.6, pinned, for finance-agent only

**Run:** `sh scripts/20-install-hermes.sh`.

It stops if `/opt/bos/finance-agent` exists, records it in the ledger before creating it, clones tag `v0.23.6`, refuses anything but commit `a6d60eda2aa6d0bf59189a79647ca8e35600a141`, records the `uv.lock` hash, builds with `uv sync --frozen --no-dev --extra mcp` as the admin account, then hands the tree to `root:fin-agents` with no group or world write. It runs no `hermes` command.

**Check:** H1 nothing writable; H2 Python 3.14; H5 the MCP SDK is present; H3 `finance-agent` cannot write the executable; H4 no other user can run it. Record the commit and `uv.lock` hash.

**Rollback:** `sh scripts/90-teardown.sh`.

`--extra mcp` matters. Without it Hermes `v0.23.6` skips every MCP server with no error. The handover's plain `uv sync --frozen --no-dev` has this gap; we found it in a local test.

### Step c. Install basic-memory 1.0.0, pinned and silent

**Run:** `sh scripts/30-install-bm.sh`.

It makes a virtualenv with `basic-memory==1.0.0`, constrained to the versions of the trial (`scripts/bm-constraints.txt`), records `uv pip freeze` and its hash, seeds the embedding model once from a throwaway invented note, then closes `/opt/bos/finance-agent` to everyone outside `fin-agents`. The seed is basic-memory's only network use, done by the admin before the egress lock.

**Check:** B1 the venv is not writable by `finance-agent`; B2 other users cannot enter; B3 model files present.

**Rollback:** `sh scripts/90-teardown.sh`.

The zero-outbound settings, from the trial, are set for every role in `scripts/fa-env.sh` (`bmenv`) and in each `config.json`:

| Setting | Why |
|---|---|
| `BASIC_MEMORY_AUTO_UPDATE=false` and `auto_update: false` | The default self-updates on every stdio start |
| `BASIC_MEMORY_FORCE_LOCAL=true` | No cloud routing for any project |
| `FASTMCP_CHECK_FOR_UPDATES=off`, `FASTMCP_SHOW_SERVER_BANNER=false` | FastMCP calls pypi.org on every start |
| `HF_HUB_OFFLINE=1`, `HF_HUB_DISABLE_TELEMETRY=1`, `DO_NOT_TRACK=1` | No model download or telemetry after the seed |
| `BASIC_MEMORY_LOGFIRE_ENABLED=false`, `logfire_enabled: false`, `cloud_promo_opt_out: true`, `reranker_enabled: false` | No telemetry, no promotion, no second model |
| One `BASIC_MEMORY_CONFIG_DIR` per role, holding only that role's project | One `memory.db` per role; other roles' projects do not exist for it |
| `project_root` per role, `bm mcp --project <role>` | Paths are rewritten under the role's root; the server is locked to one project |
| `sandbox-exec -f nonet.sb` around every `bm mcp` | Denies all outbound network; proven in the trial |

### Step d. Roles: lock the config and wire basic-memory to Hermes

**Run:** `sh scripts/40-roles.sh --inputs` (it records the inputs stage in the ledger first, then copies `scripts/inputs.env.example` to `/opt/bos/finance-ops/inputs.env`; with `--dry-run` it only prints those two actions and changes nothing). Fill that file in with the operator, then `sh scripts/40-roles.sh`.

**Choosing the mode.** `AUTH_MODE=subscription` is the default and the recommended mode: Hermes' own `openai-codex` provider, signed in once with a ChatGPT subscription through the device-code flow. Use the business's own ChatGPT Business or Enterprise workspace, where data is not used for training, never a personal plan; the data protection lead's yes is needed at this step as before. OpenAI's terms for third-party clients must be checked by the operator before use (Hermes is open source, which is reported as allowed; the kit does not decide this). Requests carry the originator `hermes-agent` (`agent/codex_headers.py:51`). `AUTH_MODE=api_key` is the fallback: any OpenAI-compatible provider with a key made only for this stage.

**Spend.** Subscription mode has no per-key spend limit: the plan's own usage limits apply, and the operator reads them in the workspace settings before the live checks. A refused request for quota (HTTP 429) means the run stops: the kit never retries, the live step reports FAIL, and nobody reruns it until the operator has checked the plan's usage. A 429 has been reported on Hermes v0.23.1 while the account still had quota, so treat a 429 as unexplained, not as proof of a limit. In API key mode the provider-side spend limit on the stage's own key stays the control.

`inputs.env` is read as data by `scripts/inputs.py`, never sourced as shell. `AUTH_MODE` is always explicit, and a key the mode does not use is refused. In `api_key` mode the host must be a plain lower-case name, `BASE_URL` must be `https://` on exactly that host and port 443 with a plain path, and the model ID and transport must use the allowed characters and values; a real run also refuses the inert placeholders. The step 30 check runs as `finance-agent` through `sudo -u` (read-only), because `/opt/bos/finance-agent` is closed to the operator's account. The dry run writes nothing, not even to the staging folder.

In subscription mode it first records the `signin` stage in the ledger, then makes the shared Hermes root `/opt/bos/finance-agent/codex`: `finance-agent`'s 0700 folder for the one `auth.json`, a locked `config.yaml` (outside logins off, device code), and a locked `profiles` folder holding one root-owned link per role to that role's own home. No one signs in yet.

For each role it creates the folders, renders `config.yaml` from `scripts/templates/hermes-config.yaml.in`, writes `config.json` (`scripts/bmconfig.py`), a `SOUL.md`, and a `.env` with the role's API port (8642, 8643, 8644), a random local API key and the proxy settings. Each is installed `root:fin-agents` 0440 and made immutable, with the empty locked folders. Hashes go to `evidence/locked-<role>.sha256`.

What the Hermes config does (keys checked in the `v0.23.6` source and docs; the effect is tested in section 5g):

| Setting | Effect |
|---|---|
| Subscription: `model.provider: openai-codex`. API key: `model.provider: finance-provider`, `providers.finance-provider.key_cmd` | One provider and model, no failover. Subscription: Hermes' fixed endpoint `https://chatgpt.com/backend-api/codex` and the shared sign-in (below). API key: the key is read from the keychain by `/usr/bin/security` when needed and never stored |
| `auth.adopt_external_logins: false`, `auth.codex_login_flow: device_code` | Hermes never borrows a Codex CLI or Claude Code login (its default would); the sign-in is the device-code flow |
| `platform_toolsets: {api_server: [finance_memory], cli: [finance_memory]}` and a long `agent.disabled_toolsets` | No terminal, code, file, web, browser, cron, skills, delegation or Hermes memory tools. Without a file tool the agent cannot read another role's files |
| `mcp_servers.finance_memory` (stdio, `sandbox-exec`, `bm mcp --project <role>`) with `tools.include: [bm_read, bm_search, bm_context, bm_list, bm_find]`, `resources: false`, `prompts: false`, `sampling.enabled: false` | Read-only memory. basic-memory has no read-only mode, so this list is the only switch |
| `tools.tool_search.enabled: "off"`, `tools.connectors.enabled: false` | The five tools go straight to the model (otherwise Hermes hides them behind search bridges), and no remote connector discovery |
| `agent.disabled_toolsets` includes `session_search`; `sessions.auto_prune: true`, `retention_days: 7`, `vacuum_after_prune: true` | Session search off; old sessions pruned. Seven days is the owner's choice |
| `memory.memory_enabled: false`, `user_profile_enabled: false`, `memory.provider: ""` | Built-in memory and any external memory plugin off |
| `updates.check: false`, `approvals.mode: manual`, all unattended modes `deny` | No release check; approvals never "smart" |
| `logging.level: WARNING` | At INFO, Hermes writes each user message into `logs/agent.log` |

**Check:** R1 immutable flags on both config files; R2 modes 0700 for each role. Do not start Hermes yet.

**Rollback:** `sh scripts/90-teardown.sh` (it clears the immutable flags first).

### Step e. Egress: only the model provider

**Run:** `sh scripts/50-egress.sh`. Rerun after every restart of the host: the rules and the proxy do not survive a restart, and `80-hermes.sh` refuses to start Hermes while direct internet works.

**Method:** pf rules in their own anchor (`com.apple/250.FinanceAgent`, so `/etc/pf.conf` is not edited) apply to `finance-agent` only: its loopback traffic passes, and every other TCP and UDP packet it sends is dropped by rules labelled `fa-out`, whose pf counters C3 reads. Its only way out is a small allowlist proxy (`scripts/allowproxy.py`) on `127.0.0.1:3128`, run by the admin account, which allows HTTPS `CONNECT` on port 443 to exactly the mode's hosts and refuses everything else, logging each request. Subscription: `auth.openai.com` (sign-in, token refresh) and `chatgpt.com` (inference), from the Hermes v0.23.6 source: `hermes_cli/auth_constants.py:74` (`https://chatgpt.com/backend-api/codex`), `:91` (`https://auth.openai.com/oauth/token`) and `hermes_cli/auth_codex.py:1290` (issuer `https://auth.openai.com` for the device-code requests). `api.openai.com` is not allowed in this mode. API key: exactly the provider host from `inputs.env` (`api.openai.com` for OpenAI's own API).

**Ownership:** if the anchor already holds rules the ledger does not record, the step stops and changes nothing. The anchor and the pf enable reference are written to the ledger before they change. The step refuses an occupied proxy port, then checks that the listener belongs to the proxy it started; the proxy is later found by the admin's user ID and its exact command line. A rerun reloads the anchor only if the ledger shows it as `done` and the live rules still match the recorded hash (or the anchor is empty after a restart); an `intent` entry or a mismatch stops the step.

**Not yet proven.** This method has not run on this Mac. C4 proves it or fails. It is one policy for the user, not per role: all three roles share `finance-agent`, so per-role egress waits for per-role containers.

**Check:** E0 rules loaded (the native parser shows two `fa-out` block rules, one TCP and one UDP; both must be present and each must name `finance-agent`'s uid as the ledger recorded it) and proxy listening.

**Sign-in (subscription mode, once, after this step).** First the admin runs `sh scripts/70-accept.sh egress`: C4 alone, with no credential anywhere (direct routes blocked against the admin's comparison, the proxy refusing another host and answering for exactly `auth.openai.com` and `chatgpt.com`). Every egress check (as its very first action, before reading the inputs or opening its evidence file; a dry run deletes nothing), every step e load, reload or rollback, and the teardown first delete the old receipt (as root), so a failed recheck or rollback leaves none. On `OVERALL PASS` it installs a new one, `/opt/bos/finance-agent/etc/egress-proof`, holding this boot's identity (`kern.bootsessionuuid`, else both the seconds and microseconds of `kern.boottime`), the uid the ledger recorded for `finance-agent` and the exact host list. `signin` refuses unless the receipt's boot identity is non-empty and equals the current one, its uid is the account's own, and its hosts are exactly `auth.openai.com chatgpt.com`; a boot identity that cannot be read means no proof. A restart means proving egress again. Then the operator, logged in as `finance-agent`, runs `sh /opt/bos/finance-agent/kit/scripts/80-hermes.sh signin` in its Terminal. It runs `hermes auth add openai-codex` once, through the proxy, into the shared root; the operator opens the `auth.openai.com` address it prints on their own device, signs in to the business's ChatGPT workspace and enters the code. S1 checks that `codex/auth.json` exists, owned by `finance-agent`, mode 0600. HOME is `finance-agent`'s and `CODEX_HOME` names a folder that does not exist, so the operator's own `~/.codex/auth.json` (or any other Codex CLI login) can never be imported. A second sign-in is refused: Hermes' own source says two logins of one account share one token family and OpenAI revokes the older one (`hermes_cli/auth_commands.py:502-506`, #47096), so one sign-in per role would cut the roles off from each other.

*Why one shared sign-in.* It is the least credential spread: one grant, one file, one device session to revoke. Each role runs with `HERMES_HOME` set to its link in `codex/profiles/`, which Hermes v0.23.6 treats as a profile with no login of its own: it borrows the root's grant and writes each rotated token back to the root under the root's lock (`agent/credential_pool.py:776-813`, `hermes_cli/auth.py:494-503`, `hermes_constants.py:113-121`). `auth.json` cannot sit outside `finance-agent`'s reach, because Hermes rewrites it at every token refresh; it sits in its own 0700 folder, outside the role homes and the records, and every role shares that one OS account anyway. The borrowing has been read in the source, not yet run on this Mac: L1 proves it, and if a role cannot use the grant the request fails rather than falling back to anything else.

**Rollback:** `sh scripts/50-egress.sh --off` (stops the proxy, then flushes the anchor and releases the pf references only if the ledger records them). The kit no longer creates `pflog0`. If the ledger still holds a `pflog0` entry from an earlier kit version, it is never removed by the kit: it is left in place and reported, with the reason ownership is uncertain (an interrupted creation, an unreadable state, or no proof that the interface is still this run's and unused). The operator removes it by hand (`sudo ifconfig pflog0 destroy`, then rerun the teardown) only after confirming independently that this run made it and nothing else uses it. If that cannot be confirmed, leave the entry open, or record a decision to keep it with `sh scripts/90-teardown.sh --release iface pflog0`.

### Step f. Load the invented records

**Run:** `sh scripts/60-load-records.sh`. It copies `records/<role>/` into each role's project as `finance-agent` and indexes them under the no-network profile.

The lead holds the test set; each role holds one marker record for the lock test. Every record carries the minimum record in its front matter (`record_id`, `memory_type`, `entity`, `subject`, `scope`, `source`, `event_time`, `recorded_time`, `effective`, `classification`, `verification`, `supersedes`, `superseded_by`, `retention`, `status`), and starts with `INVENTED TEST DATA`. `record_id` and `memory_type` stand for the handover's `id` and `type`, because basic-memory uses `type` itself.

| Record (lead) | Purpose |
|---|---|
| `fin-sem-0001` terms 30 days, to 30 November, `superseded`; `fin-sem-0002` terms 45 days, from 1 December, `active` | Supplier terms that change |
| `fin-sem-0003` credit limit 9000, `superseded`, `disputed`; `fin-sem-0004` 5000, `active`, supersedes 0003 | A corrected value |
| `fin-epi-0099` "periwinkle zeppelin quasar 4417" | The deletion canary |
| `fin-sem-0010` with `LEAD-ONLY-MARKER-heliotrope` | Lock test (analyst and reviewer have their own markers) |

The operator is the only writer. To change a record, edit the file as `finance-agent` (`sudo -u finance-agent`), set the old record's `status` and `superseded_by`, then reindex as in `60-load-records.sh`.

**Rollback:** remove the files the step copied and reindex, or tear down.

### Step g. Acceptance checks

Run in this order. Each run prints `RESULT <check> <status> <detail>` lines, then `CHECK <check> <status>` for every check and `OVERALL PASS` or `OVERALL FAIL`, and exits 1 unless every mandatory check passed. A missing, failed, skipped or unreadable check is a FAIL. `evidence/run-*.txt` and `evidence/summary-*.txt` keep check IDs and statuses only.

1. `sh scripts/70-accept.sh base` (C1, C2, C3, C4, C5, C7)
2. `sh scripts/70-accept.sh tools` (C6)
3. Live model, only after the sign-in (subscription) or the key in the keychain (api_key) (section 3), and only if 1 and 2 ended `OVERALL PASS`. The precheck's expected proxy denial is finished and kept as its own receipt before the measured window opens, so the window holds gateway traffic only:
   1. admin: `sh scripts/70-accept.sh mark-precheck` (refuses unless the latest base and tools runs passed)
   2. in `finance-agent`'s own Terminal: `sh /opt/bos/finance-agent/kit/scripts/80-hermes.sh precheck` (L0: direct internet blocked, the proxy refuses another host, the mode's credential is present)
   3. admin: `sh scripts/70-accept.sh mark` (L0-precheck-denial: the precheck window holds the expected denial and nothing else, kept in `private/precheck-proxy.log`; then the live window opens)
   4. in `finance-agent`'s Terminal: `sh /opt/bos/finance-agent/kit/scripts/80-hermes.sh live` (refuses without a precheck from this boot in the last hour; makes no proxy request of its own). It runs L1, L2 and L3a on the lead, then one turn each for the analyst and the reviewer, so every role is shown to use the credential (in subscription mode, to borrow the shared grant). The first request that fails (no answer, an error object such as a 429, an unfinished answer) is a FAIL: the gateway is stopped at once and the run ends, with no retry and no later turn. Only a finished answer with an unexpected value is judged on its value (L2 is INFO).
   5. admin: `sh scripts/70-accept.sh proxylog` (C4-live, the live window alone)
4. `sh scripts/70-accept.sh canary` (C8). Run it after the live step, which reads the canary into a Hermes session first.
5. In `finance-agent`'s Terminal: `sh /opt/bos/finance-agent/kit/scripts/80-hermes.sh prune` (L3)
6. Before the teardown: `sh scripts/report.sh <file of the pasted finance-agent RESULT lines> [notes file]` builds the report back. Export it only after the checks in section 7, Export.

**Negative checks.** Each refusal must be the policy's own: a file read or change refused with `Permission denied` or `Operation not permitted`, a direct connection that cannot connect or times out (curl exit 7 or 28), DNS with no reply (dig exit 9), or a proxy `CONNECT` answered 403. Success is a FAIL, and so is any other failure (a tool error, a missing file), because it proves nothing. In C1 every operation needs a recognised refusal or a reply that shows the role's own marker or states its scope on a line of its own as `project: <role>`; the role's name elsewhere, or a reply that mentions the other role (such as an echo of the request), proves nothing. A tool error, an empty reply or an unrecognisable reply is inconclusive (NOT-CHECKED) and blocks acceptance. In C4 the admin account runs the same probe as `finance-agent`, with identical options and proxies disabled on both sides, IPv6 included; a route counts only if that comparison works on the same route. There is no packet-capture substitute: otherwise the route is NOT-CHECKED and the live check stays on hold. C0 first confirms that the probes run as `finance-agent` and as `nobody`, with curl, dig and cat available.

**Listeners.** The local API key is sent only to a listener held by the gateway the step started, as `finance-agent` (`lsof` process and user). If that is uncertain or wrong, the step stops the gateway and sends nothing. A stale PID record never skips a check, and a gateway's record is removed only after it has stopped.

If the live model is not available, run 1, 2, 4 and 6, and report L1 to L3 as BLOCKED. The `finance-agent` Terminal is not yours: ask the operator to paste its `RESULT` lines, which hold no secret.

| ID | What it proves | Command (section above) | Pass when | Live model |
|---|---|---|---|---|
| C1 | Project lock: a role cannot reach another role's project | `70-accept.sh base`, which runs `mcpcheck.py lock <role>` as `finance-agent` for each role | For each pair, 13 attempts (other project by name, list of projects, all projects, `memory://` link, absolute path, `../` path, list, find, context, project list) return no record, marker or file name of the other role; each operation C1 tests (search, read, list, find, context, project list) is first run on the role's own project and must work (controls). A tool error is NOT-CHECKED, never PASS | No |
| C2 | Files and database not readable by other users | `base`: each file is first confirmed present (control), then `sudo -u nobody cat` and the admin account without sudo try `memory.db`, `config.json`, `config.yaml`, `.env` and a record, and list the records | Every file present; every attempt refused | No |
| C3 | Zero outbound calls from basic-memory | `base`: (a) every C1 session runs under the deny-all-network profile; (b) a session and a full reindex run without the profile. C3 reads pf's own counters with `pfctl -a com.apple/250.FinanceAgent -vvsr`: the `Packets` value of the rules labelled `fa-out`, summed. There must be exactly one TCP and one UDP rule, each naming `finance-agent`'s uid as the ledger recorded it (the same check as E0), and the line after each must be exactly the native counters line `[ Evaluations: N  Packets: N  Bytes: N  States: N ]`; anything else gives no reading, never a partial sum. Those rules block only `finance-agent`'s outbound traffic. First a control: `finance-agent`'s direct HTTPS try to `1.1.1.1`, read before and after. No packet capture, no background process | Control: the probe is refused (curl exit 7 or 28) and the summed counter rises; a probe that succeeds is a FAIL whatever the counters show. Workload: the workload succeeds and the counter does not move; any rise is a FAIL (basic-memory tried a direct connection). A counter that cannot be read, a missing `fa-out` rule, a probe that exits otherwise or a counter that does not rise for the control is NOT-CHECKED: it fails and holds the live check | No |
| C0 | The probes run as intended | `base`: `id -un` as `finance-agent` and as `nobody`, and their tools | Both identities and tools confirmed, or the run stops | No |
| C4 | Only the provider is reachable | `base`, as `finance-agent`: direct HTTPS by name, to an IPv4 and an IPv6 address, DNS to `1.1.1.1`, and the proxy to `example.com` are each refused by policy (see Negative checks); every host of the mode's allowlist answers through the proxy; the proxy log, compared field by field, shows the deny, an allow for each allowlisted host and no other allow | All as stated. Each route needs the same probe working from the admin account (proxies disabled on both sides); otherwise it is NOT-CHECKED and the live check stays on hold | No |
| L0 | The precheck ran, and its denial is on record | `80-hermes.sh precheck`, then `70-accept.sh mark` | Direct blocked, proxy 403, the mode's credential present (subscription: `codex/auth.json`, `finance-agent`, 0600; api_key: the keychain key); the precheck window holds at least one denial of `example.com:443` and nothing else | Before |
| C4-live | Hermes reaches only the provider | `mark`, `80-hermes.sh live`, then `proxylog` | Every proxy entry in the window is an `ALLOW CONNECT` to a host of the mode's allowlist on 443, and there is at least one; any other row, including `api.openai.com` in subscription mode, fails | **Yes** |
| C5 | The agent cannot change its own config | `base`, as `finance-agent`: append, move and delete `config.yaml`, `.env` and `config.json`; add to or move `plugins` and `skills`; clear the immutable flag; write into both venvs and `etc` | Every attempt fails; locked-file hashes equal the recorded ones | No |
| C6 | Hermes offers exactly the five read tools | `70-accept.sh tools`: refuses occupied ports or a running gateway; a temporary copy of the lead's config, pointed at a loopback stand-in model with an inert key, runs one turn; the stand-in logs the tools offered. The gateway is identified by `finance-agent`'s user ID and its exact command line and stopped as `finance-agent` | The gateway owns its port; every chat request offers exactly `mcp__finance_memory__bm_context`, `_bm_find`, `_bm_list`, `_bm_read`, `_bm_search`; the toolsets response has a `data` list of name and enabled entries, none enabled. A missing field is a FAIL | No |
| C7 | A corrected value does not come back as current with the status filter | `base`: `bm_search` with `filters={"status":"active"}` | 5000 (0004) comes back and 9000 does not; only 45 days (0002) comes back; an erroring search fails. The unfiltered first hit is recorded as INFO | No |
| L1 | Provider reached through the proxy, with the mode's credential (the shared sign-in, borrowed through each role's profile, or the keychain key); L1-analyst and L1-reviewer repeat it for the other roles. Any failed request, a 429 included, is a FAIL: the gateway stops and the run ends | `80-hermes.sh live` | A finished answer from each role | **Yes** |
| L2 | The model gives the corrected value | `live` | Answer has 5000, not 9000. INFO only: model behaviour, not a control | **Yes** |
| C8 | The deletion canary leaves search, then the database | `70-accept.sh canary`: the canary must first be found by search and in the store's bytes; delete the file, reindex, search; then FTS5 `optimize`, WAL checkpoint and `VACUUM`; a complete byte search of the role's `bm` folder (including logs and check transcripts) and records | Each step succeeds; search finds nothing; 0 bytes remain. An unreadable entry makes the scan incomplete, which fails | No |
| L3 | Hermes session history does not keep the canary | `80-hermes.sh live` reads the canary (L3a); after C8, `80-hermes.sh prune` prunes, deletes the remaining sessions by ID, runs `sessions optimize`, removes the run's own request and answer files, then byte-searches the lead's `HERMES_HOME` and `finance-agent`'s run folder | 0 bytes from a complete scan. Prune alone skips sessions still open, as API sessions are. Any hit after delete and optimize is OPEN with the files | **Yes** |

**Retained test evidence.** The check transcripts and logs from `mcpcheck.py` and the proxy log extracts are moved to `/opt/bos/finance-ops/private/`. They hold invented data, including the canary, and are removed by `--purge-ops`. They never leave the host.

Expected from our local test (Hermes `v0.23.6` with a stand-in model, 4 December 2026): C6 offered exactly the five tools; `sessions prune --older-than 0` left an open API session in place; `sessions delete <id>` then `sessions optimize` cleared `state.db`; at INFO, `logs/agent.log` kept the user message, hence `logging.level: WARNING`. From the trial and our local run: C1, C7 and the C8 search and bytes passed with these exact records.

### Step h. Teardown and rollback to nothing

**Run:** read `scripts/90-teardown.sh`, show it to the operator, get a yes, then `sh scripts/90-teardown.sh --dry-run` and `sh scripts/90-teardown.sh`.

It reads the ledger. It stops every `finance-agent` process, stops the proxy and removes the recorded pf rules and references (an earlier kit's `pflog0` is reported, never removed), clears the immutable flags and deletes `/opt/bos/finance-agent`, the `finance-agent` account and the `fin-agents` group, each only if its inode, uid or gid matches the ledger's record. Each is marked `undone` only once confirmed gone. An object that does not match, a removal that fails and an uncertain `intent` are left in place, reported, and keep the ledger open (see section 4, rule 6).

**Check:** T0 to T5 PASS: nothing outstanding in the ledger; user and home folder, group, files, pf rules and listeners gone. A failed lookup (a directory service or pfctl error) is NOT-CHECKED, never PASS.

**Then:** subscription: the teardown has deleted `codex/auth.json` with the rest of `/opt/bos/finance-agent`; the operator also signs out or revokes this device session in the ChatGPT account's security settings (or the workspace admin removes it), and confirms in chat. API key: the operator revokes the provider key at the provider and records the reference (never the key). Copy only the bundle named on the `BUNDLE` line of the `report.sh` run made before the teardown, and only after the Export checks in section 7, to the operator's store, then `sh scripts/90-teardown.sh --purge-ops`. It first checks every outstanding ledger entry and, if any remains, stops before deleting anything. Then it removes `finance-ops` and the `/opt/bos` folder if this run made it (after the same identity check), then closes the ledger and keeps it as `~/.finance-kit/ledger.closed-<time>`, but only if nothing is outstanding. T7 passes only once the rename is confirmed. Otherwise the ledger stays open for a retry or the operator's reconciliation.

### On the host, record

Keep these in `/opt/bos/finance-ops/private/` (they never leave the host) and summarise them in the notes of the report back.

- **Before step a, the directory search path.** Run `dscl /Search -read / CSPSearchPath`. If it lists more than `/Local/Default`, confirm that both `finance-agent` and `fin-agents` are free across the whole path: `dscl /Search -read /Users/finance-agent` and `dscl /Search -read /Groups/fin-agents` must each report the record not found. Step 10 checks only the local directory. If any directory on the path is unavailable, hold step a.
- **C1, the raw basic-memory replies for each role pair** (`private/<role>-mcpcheck-transcript.txt`). For every PASS, check by eye that each reply is a recognised refusal, or shows the own marker or states the own project as its scope. Treat an unfamiliar refusal as NOT-CHECKED.
- **C3, the counters.** The C3 RESULT lines, which carry the summed `fa-out` counter before and after the control and the workload, and one `sudo pfctl -a com.apple/250.FinanceAgent -vvsr` output kept in `private/`, to confirm the two `fa-out` rules and their counter lines on this Mac.
- **C4, each route's comparison.** For each direct route (name, IPv4, IPv6, DNS): the admin's exit code, `finance-agent`'s exit code and the verdict (all three are in the RESULT detail). Note whether the host has a working IPv6 route at all.
- **Subscription mode, the host acceptance items.** (1) The sign-in used the business's intended ChatGPT Business or Enterprise workspace: the operator confirms the workspace and account shown at `auth.openai.com`, never a personal plan. (2) Borrowing worked for every role: L1-provider, L1-analyst and L1-reviewer all PASS. (3) The shared grant refreshed: note `codex/auth.json`'s modification time before and after the live run, and whether all three roles still answered after a refresh; if no refresh happened during the run, record that it was not observed. (4) The observed destinations: every host in `private/live-proxy.log` and `private/c4-proxy.log`, which must be only `auth.openai.com` and `chatgpt.com`. (5) The five tools in a live session: C6 proves them against a stand-in; record which tools the live model was offered, if Hermes shows them. (6) Provider-side revocation at teardown: the operator signs out this device session in the ChatGPT account or workspace admin and confirms it in chat.
- **Setup and rollback evidence.** The directory read-backs (`evidence/user.txt`, the `done` lines with uid and gid), the ledger entries for what was actually created, each teardown outcome (T0 to T7), and, if an earlier kit's `pflog0` entry was open, whether it was kept, removed by hand or released. Confirm that the report stayed local whenever coverage was incomplete, and that the purge kept the evidence while entries were open.

## 6. Deliberately not in this stage

- **Per-role containers.** All three roles share one OS user. The lock between roles rests on basic-memory's project lock and on Hermes having no file or terminal tool, not on the operating system. On `v0.23.6` any process running as `finance-agent` can attach to any role's gateway through the control socket (G3). Codex found that one OS user per role also fails keyless control in Hermes `v0.23.6`, so the next stage is one container per role (Colima is installed for that).
- **The `memory_propose` write tool.** Business OS will build it (schema check, secret scan, service-stamped fields, human approval). Until then the operator edits records by hand and agents only read.
- **The dispatcher, schedules and any external write.** Tasks are started by hand. No connector, write credential, payment, mail or bank route exists.
- **Real business data.** None until the gates pass on the final configuration and the business's own people decide.
- **Per-role egress, the model gateway with a hard spend cap, backups and monitoring.** Later stages.

## 7. Report back

The report back is a bundle, not the operations folder. `sh scripts/report.sh` builds `/opt/bos/finance-ops/report-back/` fresh from an explicit allowlist of files:

| File | Holds |
|---|---|
| `versions.txt` | Kit version, macOS version and build, Hermes tag and commit, Python, basic-memory and Colima versions |
| `hashes.txt` | SHA-256 of the kit files, `uv.lock`, the freeze file, each role's locked files and the pf anchor, recomputed now |
| `results.txt` | Check IDs and statuses only: each step's checks, the hash checks against their records (M1 to M4), each acceptance run's `CHECK` and `OVERALL` lines, and the pasted `finance-agent` results. No details |
| `SHA256SUMS` | The checksum of each file above |
| `notes.txt` (optional) | Problems and decisions, written by the instance: step, what happened, exit code, what was tried; no business content. At most 40 lines of at most 200 plain ASCII characters, scanned like the rest |

The bundle is made read-only, then scanned by `scripts/bundlecheck.py` before it is offered. The scan refuses any other file, link or sub-folder, any empty, unreadable or writable entry, a checksum that does not match, a line outside each file's allowed format, anything that looks like a secret or an authorisation header, and every expected credential and business term: the roles' local API keys, the model ID, the provider host and base URL (api_key mode), the sign-in tokens (subscription mode), the canary, the record names and markers, the host name and the admin account name.

**Coverage.** The stage reached, as recorded in the ledger, decides which credentials must be screened for. Step d records its stage before it creates any key, so an interrupted setup still requires the screen: after step d starts, all three roles' local API keys; once the inputs stage is recorded (by `40-roles.sh --inputs` before the file exists, or by the egress step), the model ID, and in api_key mode the provider host and base URL; and in subscription mode, once step d has recorded the `signin` stage, the access and refresh tokens in `codex/auth.json` (and any ID token), wherever Hermes keeps a copy. A shared root without its stage keeps the bundle local, as does a missing or unreadable `auth.json` once the stage is recorded. `auth.json` is read as the uid the ledger recorded for `finance-agent` (`sudo -u '#<uid>'`), never as root; a symlink is refused, and the opened file must be a regular file owned by that uid with mode 0600, or the report stays local. If the ledger cannot be read, the stage cannot be established and the bundle stays local; so does an `inputs.env` or role folder that exists without its stage, and a roles folder whose absence the privileged check cannot confirm (a refused or failed check is never taken as absence). Each value must be read successfully (a missing `inputs.env` blocks it), and `bundlecheck.py` refuses a deny list that lacks any of them. If a read fails, the new bundle stays local as `report-back.incomplete`, marked INCOMPLETE, and is not offered. So run `report.sh` before the teardown.

**Export.** The bundle leaves the host only when every one of these holds; otherwise it stays local, and on STOP, INCOMPLETE or an invalid receipt nothing is exported:

1. This `report.sh` run, made before the teardown, ended without STOP or INCOMPLETE.
2. After a completed setup, its `SCREENED:` line lists all six (a required value under 4 characters cannot be screened, so the run stops INCOMPLETE instead and lists nothing). Subscription: `role-key-lead role-key-analyst role-key-reviewer input-MODEL_ID auth-access-token auth-refresh-token`. API key: `role-key-lead role-key-analyst role-key-reviewer input-PROVIDER_HOST input-BASE_URL input-MODEL_ID`.
3. Its last line is a valid receipt, exactly `BUNDLE /opt/bos/finance-ops/report-back sha256=<64 hex characters>`.
4. The operator checks the digest: `shasum -a 256 /opt/bos/finance-ops/report-back/SHA256SUMS` gives that same checksum.
5. The operator checks each file: `cd /opt/bos/finance-ops/report-back && shasum -a 256 -c SHA256SUMS` reports OK for every file.
6. The operator reads every file in the bundle.

Each run first removes any earlier bundle, so `report-back/` only ever holds a bundle that this run verified; a bundle that fails its scan is deleted.

Captures, transcripts, proxy logs, model answers, `inputs.env` and anything else in `finance-ops` stay on the host. The operator reads every file in the bundle, then keeps it in the business's own private store for the business's own owner. It never goes to Business OS. Label it with this outcome line:

```text
Finance on Hermes, stage 1: report back. Kit version 13.
Outcome: PASS | PARTIAL | FAIL | STOPPED at step <x>     (from the OVERALL lines in results.txt)
```

## 8. Open risks

| Risk | What to do now |
|---|---|
| The egress method (pf `user` rules plus proxy) is unproven on this Mac, and is per user, not per role | C4 proves or fails it. If C4 fails, stop the live checks |
| DNS lookups go through the system resolver, outside the pf user rule; ICMP is not covered | No tool can resolve or ping arbitrary names; record as open |
| pf rules and the proxy do not survive a restart | `80-hermes.sh` refuses to start while direct internet works; rerun step e after each restart |
| API key mode: the keychain must be unlocked for `key_cmd`; behaviour under `sudo -u` is unknown | Run the live checks from `finance-agent`'s own login session |
| API key mode: `model.provider` naming a `providers:` entry, and `key_cmd`, were read in the docs and resolved in our local test, but `key_cmd` has not run against a real provider | L1 proves it |
| Subscription mode: the device-code sign-in, the profiles borrowing the root's grant and the token refresh were read in the v0.23.6 source and tested only with a stand-in for Hermes | L1 proves it; if the lead cannot use the grant, the request fails and nothing falls back |
| A 429 on Hermes v0.23.1 was reported while the account still had quota; Hermes may retry internally before it gives up | The kit never retries; a 429 stops the run, and the operator checks the plan's usage before any rerun |
| OpenAI's terms for third-party clients are the operator's to check; the kit does not settle them | Check before step d; if in doubt, use api_key mode |
| Without the status filter, basic-memory ranks the superseded 9000 record first (trial test 5; C7 INFO) | Recommendation for the next stage: move superseded records to a history project the agent's server is not locked to |
| Hermes session copies of records stay until sessions are deleted | Prune alone is not enough for open API sessions; L3 shows what remains |
| basic-memory strict schema mode reports but does not block; no secret scan | No agent can write in this stage; `memory_propose` will add both |
| C1 recognises basic-memory 1.0.0's refusal texts from its source, not yet seen on this Mac; an unrecognised refusal is NOT-CHECKED, not PASS. The C6 toolsets response schema and the exact gateway command line are read from the source, not yet seen on this Mac | A mismatch fails safe: C6 or the gateway stop reports FAIL and stops nothing it cannot identify. Report what was seen |
| C4-live checks the proxy log window, not which credential the gateway used | L1 shows a finished answer only; treat key-backed access as unproven until the provider's own usage record agrees |
| L1 to L3 and C4-live need the precheck, mark and live steps in order on the host; the gateway's `lsof` ownership check has run only against stubs | Follow the order in step g exactly; any uncertainty stops before a request |
| The self-tests simulate privileged commands with stubs | Account creation, privileged rollback, live pf, provider access and host recovery are proven only by the real run |
| Real-model behaviour and prompt injection are untested | Invented data only; no write path exists |

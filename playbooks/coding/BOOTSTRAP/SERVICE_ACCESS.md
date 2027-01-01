# Company-owned service access and secret provisioning

Complete only the relevant service rows. Record **credential location and scope, never the value**. Service identity and billing must belong to the correct company or an explicitly approved shared-service arrangement. A coding agent's regular GitHub OAuth/login must not silently confer production/deployment authority.

## Cross-service checklist

- [ ] Account/organisation belongs to the correct legal entity, billing owner and data controller. Establish GDPR region/subprocessor constraints before provisioning customer data.
- [ ] Delegate the least-privileged role using an organisation app/service account, deploy key or short-lived OIDC federation where supported. Separate **coding**, **CI test**, **deploy** and **billing read-only** identities. Map the whole set of permissions each integration needs before the first request, and ask the owner for it once.
- [ ] Create credentials in the trusted provider UI/vault. Record name, secret-store reference, issuer, exact resources/actions, environment, expiry/rotation, audit path and revocation owner. Never paste tokens into instructions, tickets or chat.
- [ ] Test **positive** authorised access and **negative** denied cross-project/production access, with a disposable canary. Use separate secrets and databases for staging and production.
- [ ] Configure actual budget hard stops/notifications, webhook/usage observer, disabled unneeded preview environments and data egress/retention limits.
- [ ] **Re-probe every consumer after a credential change:** the access record lists each consumer of the credential (the main app, every server-side relay, scheduled jobs). After a key rotation or auth change, probe each one, not just the main app, and record a dated result per consumer after the change. The rotation is not complete while any probe is missing or failed, and the record shows which. A blank checklist with a consumer list and a probe step is not proof; the dated results are.
- [ ] **A dated cut-off ships with its client change:** a server-side sunset or credential cut-off is in the same release plan as the change to every client of it. Each integration, and each access that CI depends on (a deploy key, a private dependency), has a standing daily call through the real path, even when real traffic is zero; it turns red the day the access is lost.
- [ ] **One token per purpose:** a monitor and a release step never share a provider token, and a token that reaches every project of an account is not a monitor's token. The access record lists the projects each token reaches. Design advice, for projects that share one account at a provider: each has its own key, for sending only and for its own domain, where the provider offers that. To replace a shared key, first list every place it sits (functions, sign-in mail settings, test environments), move and probe each, delete the old key last, and not in the days before a release; a leaked key is revoked at once (`SECURITY/CONTINUOUS_SECURITY.md`). Check: each place works with its new key, the old key is refused, and project A's key cannot read what project B sent; if it can, the check fails.
- [ ] **A bulk edit of a shared system has a named owner and a change note first:** what changes, how many records, and how to undo it.
- [ ] Demonstrate API/CLI operation without a person clicking Deploy each time. Production still requires protected CI checks and a distinct release identity.

## Provider-by-provider provisioning reference

| Provider | Typical one-time setup | Autonomous proof | Key risks |
|---|---|---|---|
| **GitHub** | Company organisation + repo/team; appropriately scoped GitHub App or deploy key; branch ruleset; required PR and merge-group checks; environment protection; Actions permissions, runner choice and billing budget | Coding identity can open PR; cannot bypass rules, set its own trusted statuses or read deploy keys; protected CI merges/releases a harmless exact-tree change | PAT shared across entities; default workflow write permissions; PR code executing with CI secrets; untrusted branches on persistent self-hosted runners |
| **Render** | Company workspace and Git integration; service/environment and repository mapping; scoped API key or protected deploy-hook; secrets; budget/alerts | Protected merge to designated branch triggers a deployment; read back release SHA and smoke endpoint; rollback tested | Deploy-hook URL **is a secret**. 'After CI Checks Pass' may accept skipped/neutral statuses; do not assume it is the entire release gate. |
| **Supabase** | Company organisation/project, dev/staging/prod separation; scoped management PAT or supported integration; RLS/schema migrations; DB secrets, backups and region | Local migration up/down or safe forward migration, RLS cross-tenant negative test, protected staging release, restore drill on a throwaway DB | Legacy PAT can inherit broad personal permissions; service-role key never exposed to Flutter/web; RLS denial must be tested; backups may require plan/activation |
| **Fly.io** | Company organisation/app, scoped Fly tokens per app/organisation, secrets, machines/volumes, budget and regions | Protected CI deploys exact image/revision to staging, checks health/rollback, logs observable without admin session | Broad org tokens, mutating shared volumes, secret leakage in logs or build stages, runtime charges/egress |
| **DNS/domains** | Company registrar account with 2FA/renewal, DNS zone ownership and scoped API credentials | Staging domain configured from IaC; production zone change under an authenticated standing delegated zone/record scope or separate authority, with before/after read-back and rollback | Losing registrar or DNS authority strands product; wildcard admin tokens |
| **Monitoring/billing** | Sentry/uptime/logs/payment alerts, independent read-only cost/run collector and vendor hard cap | Alerts fired and received from an intentional test; weekly actual bill vs budget; billing collector failure flagged | A prompt that says 'monitor costs' is not a monitoring service; vendor caps can halt required CI |
| **Mobile providers** | Apple Developer/App Store Connect, Google Play Console, certificates/keystores, API roles, team IDs | See `MOBILE_DELIVERY.md`: clean, unattended signed distribution to TestFlight/internal test | Apple developer agreements and store reviews may require a human authorised account holder |

## Existing shared-code credentials

For approved private or cross-organisation packages, use **read-only, repo-scoped** access granted with authorisation from the source owner and the destination company. Prefer a GitHub App installation or organisation-scoped integration to an individual's personal PAT. Test that the consuming organisation's CI can install the *pinned revision* without read access to unrelated repositories. Revoke this access if the licence or source relationship ends; retain a lawful recovery/build plan for the dependent product.

## Ownership and expiry register (no secret values)

| Service/env | Legal entity and owner | Identity / permitted scope | Secret-store reference | Renewal / revocation owner | Tested evidence | Monthly spending authority |
|---|---|---|---|---|---|---|
| [hosting / staging] | [entity] | [service role, exact resources] | [vault path/variable name only] | [role] | [test run] | [protected budget ref] |

**Never** store key material, `.p8` contents, passwords, refresh tokens, signing private keys, raw database URLs or recovery codes in this register. Provider APIs and plans evolve; verify scope, account terms and documented deployment behaviour when configuring the real service.

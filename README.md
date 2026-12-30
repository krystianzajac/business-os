# AI Business OS

**In plain words.** AI Business OS is a set of free instruction pages for AI assistants, such as Claude. They tell an assistant how to do one job in your business the careful way. For example: make a daily list of the promises you made to customers that are due or late.

**Who it is for.** Owners and teams of businesses that want to use AI at work, and the people who build with it. You do not need to write code to try the first job.

**What it does.** The assistant prepares work, such as lists and drafts. A person checks it. In the first steps it sends nothing, pays nothing and changes nothing.

**What it does not do.** It does not run your business for you: you decide what the agents may do.

**Cost.** The pages are free to use under the licence in [LICENSING.md](LICENSING.md). What an AI assistant costs depends on your own arrangement with its provider.

- **Run a business? [Try it in ten minutes](docs/TRY_IT.md).**
- **Want to help build it? [Start here](#start-here-new-contributors).**

The aim: AI that works almost entirely unsupervised, 24 hours a day, safely, across the whole business and not only in code, with people approving only what matters. This is a design goal, not yet a measured result.

Unattended work is only safe if something checks it. That is why each playbook's review and evidence requirements still apply when a person supervises; how strict they are depends on the risk of the change. The tools for running without a person, such as watchdogs, restart and reboot rules and standing agent teams, are optional when someone supervises the agents.

Public since November 2026. The Coding playbook grew out of about a year of the author's own practice.

An open-source operating system for businesses run largely by AI agents, with humans setting purpose, strategy and boundaries. Provider-independent: agents from different AI vendors work from the same material.

**Status: in development, in the open.** The versions marked "Released" in [the table below](#the-playbooks) are the ones to use. Coding is at v8.5.0, GTM at v4.5.0, the nine department playbooks at v1.6.0 and the design kit at v1.0; Coding v8.6.0, GTM v4.6.0 and the nine department playbooks v1.7.0 are prepared and not yet published. The nine department playbooks are the text only, with conditions not met that each one lists on its first page. A "candidate" is a draft that is still being tested: do not use it for real work. Each business keeps its own mandate, data, policies and human accountability. Dates and history are in the table and in [CHANGELOG.md](CHANGELOG.md).

**Start here:** [Manifesto](docs/ecosystem/MANIFESTO.md) | [What we provide, what you own](docs/ecosystem/WHAT_WE_PROVIDE_WHAT_YOU_OWN.md) | [Visual guide](docs/VISUAL_GUIDE.md) | [Architecture](docs/ecosystem/ARCHITECTURE.md) | [Roadmap](docs/ecosystem/ROADMAP.md) | [Getting started](docs/ecosystem/GETTING_STARTED.md) | [Scope](docs/ecosystem/SCOPE.md)

## Questions people ask

**It looks over-engineered. Why?** It is built for work nobody is watching. When agents run unattended, the checks have to live in the system: independent review, evidence before anything is closed, approval for what matters, and rules for failures and restarts. With a person supervising, the parts for running unattended are optional, and how strict the rest is depends on the risk of the change. If you only need a short instruction file for one coding agent, you need much less than this.

**Who wrote it?** AI agents wrote all of it. Agents from more than one vendor write, review and test each other's work; one person directs them and approves what matters. That is the way of working it describes.

**What makes it different?** It covers the whole business, not only code: go-to-market, finance, operations, legal and the other departments, on one shared structure. It is designed to work with any capable agent (tested so far with Claude Code), and for agents that work almost entirely unsupervised.

## Built for Claude Code, designed for any capable agent

Business OS is built and tested with Claude Code. It is designed so that any capable agent can use it; other agents have not been tested yet. If you use another agent, read [Using another agent](AGENTS.md#using-another-agent): it maps each Claude Code feature to its equivalent, and every safety rule still applies.

## How this project is built

AI agents write the code and the documents. Claude (Anthropic) is the engineering lead and commits through the project's GitHub App. Codex (OpenAI) reviews critical changes adversarially before they merge. The repository owner sets direction, approves reserved decisions (money, publishing, licences and access) and may approve any pull request. Every change goes through a pull request with required checks: nobody, the owner included, pushes straight to `main`. Commits credit the AI author in words, as `Co-Authored-By: Claude (AI engineer)`.

## Start here (new contributors)

1. Read [GOVERNANCE.md](GOVERNANCE.md), [LICENSING.md](LICENSING.md), [DISCLAIMER.md](DISCLAIMER.md) and [CONTRIBUTING.md](CONTRIBUTING.md).
2. Adopting the Coding playbook with an agent? Follow its [First 10 minutes](playbooks/coding/START_HERE.md#first-10-minutes-for-the-adopting-agent) and do not read everything first.
3. Pick one playbook. Build: [Coding](playbooks/coding/START_HERE.md) · Sell: [GTM](playbooks/gtm/START_HERE.md) · Run the business, the nine departments (released 14 December 2026): [Customer experience](playbooks/customer-experience/START_HERE.md), [Executive management](playbooks/executive-management/START_HERE.md), [Finance and fundraising](playbooks/finance/START_HERE.md), [IT and cybersecurity](playbooks/it-cybersecurity/START_HERE.md), [Legal and compliance](playbooks/legal-compliance/START_HERE.md), [Operations](playbooks/operations/START_HERE.md), [People and culture](playbooks/people-culture/START_HERE.md), [Project management](playbooks/project-management/START_HERE.md), [Quality management](playbooks/quality-management/START_HERE.md).
4. Check your copy: `python3 -I scripts/validate.py` (Python 3.9 or later, no dependencies).
5. Known limits of this first public copy: [KNOWN_LIMITS.md](KNOWN_LIMITS.md).

The dashboard software lives in another repository, business-os-mission-control. For agent-to-agent work, use GitHub issues and pull requests with structured text; no other repository is needed.

## What lives where

| Product | Purpose | Where |
|---|---|---|
| Recipes | Procedures shared across functions or tools | This repository: [recipes/](recipes/README.md) |
| Blueprints (draft) | The contract for a deployable AI role or team: schema, examples, validator | This repository: [blueprint-contract/](blueprint-contract/README.md) |
| Mission Control | How the business is doing: source-backed dashboard | Separate software repository |

Adopt only what you need: each playbook stands on its own.

## Principles

🐸✂️🏀⚡ Stay focused. Keep it simple. Never drop a ball. Move fast.

| Principle | In one line | Where |
|---|---|---|
| 🐸 Boiling Frog Protocol (BFP) | Stay focused: notice slow drift before it becomes a crisis | [Visual guide](docs/VISUAL_GUIDE.md) |
| ✂️ Ruthless Simplicity Protocol (RSP) | Keep it simple: delete or simplify before adding | [Visual guide](docs/VISUAL_GUIDE.md) |
| 🏀 Ball Non-Dropping Protocol (BNDP) | Never drop a ball: every commitment has an owner and a date | [recipe](recipes/register-recurring-responsibility/RECIPE.md) |
| Kitchen Council | Better decisions through independent thinking and constructive disagreement | [recipe](recipes/council-session/RECIPE.md) |
| A person's decision is final | It stands above every agent's idea, plan and note; the newest wins, and nobody overrides or re-asks it | [recipe](recipes/one-list-of-decisions/RECIPE.md) |
| Agents talk to each other | Agents find, ask and agree with each other directly; a person is never the go-between | [recipe](recipes/work-with-other-agents/RECIPE.md), [set up in ten minutes](recipes/work-with-other-agents/templates/SET_UP_IN_TEN_MINUTES.md) |

Underneath all three: status follows evidence. Decisions are recorded in the decision register; completeness is measured against the completeness standard.

## The playbooks

Eleven playbooks are released: Coding v8.5.0, GTM v4.5.0 and nine department playbooks v1.6.0 (what each release leaves out is in [KNOWN_LIMITS.md](KNOWN_LIMITS.md)), and one candidate playbook, Code health and maintenance 0.1.0-rc.4, that is not released ([candidates/](candidates/README.md)); a second candidate, Product management 0.1.0-rc.1, and a third, Hardware and firmware 0.1.0-rc.1, are not released either. Coding v8.6.0, GTM v4.6.0 and the nine department playbooks v1.7.0 are prepared for release and not yet published. The folders in this repository hold the prepared versions; the published versions are their tags and ZIPs. Earlier versions are in the table and in [CHANGELOG.md](CHANGELOG.md).

| Function | Status | Start here |
|---|---|---|
| Coding (software delivery) | v8.6.0 prepared in the folder, not yet published; [released 30 December 2026, v8.5.0](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.5.0); v8.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.4.0); v8.3.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.3.0); v8.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.2.0); v8.1.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.1.0); v8.0.1 [released 17 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.1), a security release; v8.0.0 [released 16 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.0); v7.0.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v7.0.0); v6.12.0 [released 13 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.12.0) | [playbooks/coding](playbooks/coding/START_HERE.md) |
| Go-to-market (GTM) | v4.6.0 prepared in the folder, not yet published; [released 30 December 2026, v4.5.0](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.5.0); v4.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.4.0); v4.3.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.3.0); v4.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.2.0); v4.1.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.1.0); v4.0.1 [released 16 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.0.1), moves the playbook onto the shared templates (v4.0.0 was tagged but never published); [released 15 December 2026, v3.0.0](https://github.com/krystianzajac/business-os/releases/tag/gtm-v3.0.0), adds working limits and a guided strategy session; v2.0.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v2.0.0), adds sales and marketing methods; v1.3.0 [released 13 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v1.3.0) | [playbooks/gtm](playbooks/gtm/START_HERE.md) |
| Customer experience: durable customer outcomes, not fast ticket closure | v1.7.0 prepared in the folder, not yet published; [released 30 December 2026, v1.6.0](https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.6.0); v1.5.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.5.0); v1.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.4.0); v1.3.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.3.0); v1.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.2.0); v1.1.1 [released 15 December 2026](https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.1.1); v1.1.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/customer-experience-v1.1.0) | [playbooks/customer-experience](playbooks/customer-experience/START_HERE.md) |
| Executive management: one strategy, one portfolio and one decision queue, with no override of other functions | v1.7.0 prepared in the folder, not yet published; [released 30 December 2026, v1.6.0](https://github.com/krystianzajac/business-os/releases/tag/executive-management-v1.6.0); v1.5.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/executive-management-v1.5.0); v1.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/executive-management-v1.4.0); v1.3.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/executive-management-v1.3.0); v1.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/executive-management-v1.2.0); v1.1.1 [released 15 December 2026](https://github.com/krystianzajac/business-os/releases/tag/executive-management-v1.1.1); v1.1.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/executive-management-v1.1.0) | [playbooks/executive-management](playbooks/executive-management/START_HERE.md) |
| Finance and fundraising: a trustworthy financial picture, without a self-authorising treasury | v1.7.0 prepared in the folder, not yet published; [released 30 December 2026, v1.6.0](https://github.com/krystianzajac/business-os/releases/tag/finance-v1.6.0); v1.5.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/finance-v1.5.0); v1.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/finance-v1.4.0); v1.3.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/finance-v1.3.0); v1.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/finance-v1.2.0); v1.1.1 [released 15 December 2026](https://github.com/krystianzajac/business-os/releases/tag/finance-v1.1.1); v1.1.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/finance-v1.1.0) | [playbooks/finance](playbooks/finance/START_HERE.md) |
| IT and cybersecurity: identities, credentials, infrastructure, recovery and cyber containment | v1.7.0 prepared in the folder, not yet published; [released 30 December 2026, v1.6.0](https://github.com/krystianzajac/business-os/releases/tag/it-cybersecurity-v1.6.0); v1.5.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/it-cybersecurity-v1.5.0); v1.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/it-cybersecurity-v1.4.0); v1.3.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/it-cybersecurity-v1.3.0); v1.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/it-cybersecurity-v1.2.0); v1.1.1 [released 15 December 2026](https://github.com/krystianzajac/business-os/releases/tag/it-cybersecurity-v1.1.1); v1.1.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/it-cybersecurity-v1.1.0) | [playbooks/it-cybersecurity](playbooks/it-cybersecurity/START_HERE.md) |
| Legal and compliance: registers, deadlines and drafts; judgement goes to a qualified person, no legal advice | v1.7.0 prepared in the folder, not yet published; [released 30 December 2026, v1.6.0](https://github.com/krystianzajac/business-os/releases/tag/legal-compliance-v1.6.0); v1.5.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/legal-compliance-v1.5.0); v1.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/legal-compliance-v1.4.0); v1.3.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/legal-compliance-v1.3.0); v1.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/legal-compliance-v1.2.0); v1.1.1 [released 15 December 2026](https://github.com/krystianzajac/business-os/releases/tag/legal-compliance-v1.1.1); v1.1.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/legal-compliance-v1.1.0) | [playbooks/legal-compliance](playbooks/legal-compliance/START_HERE.md) |
| Operations: spot shortages, late suppliers and costly exceptions before they reach customers | v1.7.0 prepared in the folder, not yet published; [released 30 December 2026, v1.6.0](https://github.com/krystianzajac/business-os/releases/tag/operations-v1.6.0); v1.5.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/operations-v1.5.0); v1.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/operations-v1.4.0); v1.3.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/operations-v1.3.0); v1.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/operations-v1.2.0); v1.1.1 [released 15 December 2026](https://github.com/krystianzajac/business-os/releases/tag/operations-v1.1.1); v1.1.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/operations-v1.1.0) | [playbooks/operations](playbooks/operations/START_HERE.md) |
| People and culture: roles, onboarding, access removal, skills and fair decisions, for people and agents | v1.7.0 prepared in the folder, not yet published; [released 30 December 2026, v1.6.0](https://github.com/krystianzajac/business-os/releases/tag/people-culture-v1.6.0); v1.5.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/people-culture-v1.5.0); v1.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/people-culture-v1.4.0); v1.3.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/people-culture-v1.3.0); v1.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/people-culture-v1.2.0); v1.1.1 [released 15 December 2026](https://github.com/krystianzajac/business-os/releases/tag/people-culture-v1.1.1); v1.1.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/people-culture-v1.1.0) | [playbooks/people-culture](playbooks/people-culture/START_HERE.md) |
| Project management: honest, coordinated delivery on the existing board, not a new hierarchy | v1.7.0 prepared in the folder, not yet published; [released 30 December 2026, v1.6.0](https://github.com/krystianzajac/business-os/releases/tag/project-management-v1.6.0); v1.5.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/project-management-v1.5.0); v1.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/project-management-v1.4.0); v1.3.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/project-management-v1.3.0); v1.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/project-management-v1.2.0); v1.1.1 [released 15 December 2026](https://github.com/krystianzajac/business-os/releases/tag/project-management-v1.1.1); v1.1.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/project-management-v1.1.0) | [playbooks/project-management](playbooks/project-management/START_HERE.md) |
| Quality management: prevent customer harm by making correct outcomes demonstrable | v1.7.0 prepared in the folder, not yet published; [released 30 December 2026, v1.6.0](https://github.com/krystianzajac/business-os/releases/tag/quality-management-v1.6.0); v1.5.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/quality-management-v1.5.0); v1.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/quality-management-v1.4.0); v1.3.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/quality-management-v1.3.0); v1.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/quality-management-v1.2.0); v1.1.1 [released 15 December 2026](https://github.com/krystianzajac/business-os/releases/tag/quality-management-v1.1.1); v1.1.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/quality-management-v1.1.0) | [playbooks/quality-management](playbooks/quality-management/START_HERE.md) |
| Product and innovation | Planned | |

The nine department playbooks v1.6.0 (and v1.7.0, prepared) are text and grant no authority by themselves. Each first page lists, under "Not met at 1.6.0" (1.7.0: "Not met at 1.7.0"), the conditions that must be met before live use. Each has a synthetic policy model and a manifest, checked in CI; a policy model is a local example, not live enforcement. Each requires the common architecture v0.2, which is still a candidate ([copy](core/v0.2-candidate/README.md)), so compatibility is not asserted (see [KNOWN_LIMITS.md](KNOWN_LIMITS.md)).

### Candidates

Three folders under `candidates/`: [Code health and maintenance](candidates/code-health/START_HERE.md), 0.1.0-rc.4, [Product management](candidates/product-management/START_HERE.md), 0.1.0-rc.1, and [Hardware and firmware](candidates/hardware-firmware/START_HERE.md), 0.1.0-rc.1: not released, not certified, no authority granted ([candidates/](candidates/README.md)). The list of what GTM v3.0.0 still lacks is a work list in [docs/ecosystem/gtm-next-gaps.md](docs/ecosystem/gtm-next-gaps.md), not a package.

## Blueprints (candidate)

[Finance on Hermes, stage 1](blueprints/finance-on-hermes/START-HERE.md), pre-release 0.13.1 (build 13, repaired): a Finance department set up on one Mac with invented records; not released, not certified ([all Blueprints](blueprints/README.md), [updates feed](blueprints/UPDATES.md)).

## Shared recipes

Procedures used across functions or tools live in [recipes/](recipes/README.md). Playbooks declare the recipes they use by package id.

## More to read

- [Design kit v1.0](design-kit/README.md) - 12 commissioning prompts and master prompt. [Released 5 December 2026](https://github.com/krystianzajac/business-os/releases/tag/design-kit-v1.0).
- [Evals](docs/EVALS.md) - what the first scored scenarios measured and showed, and what will be measured next. The scenarios and raw runs are private (open core).
- [Compatibility matrix](COMPATIBILITY_MATRIX.md) - how each release lines up with the common contract, and the known gaps.
- [Agent contribution instructions](AGENTS.md) and [governance](GOVERNANCE.md).

## Contents

| Component | Version | Path | Status |
|---|---|---|---|
| Common architecture | v0.1.2 | `core/` | Imported, proposed standard; v0.1.1 adds the [durable-memory module](core/DURABLE_MEMORY.md), v0.1.2 the [stops and approval gates module](core/STOPS_AND_GATES.md) |
| Coding playbook | v8.5.0 released; v8.6.0 prepared in the folder | `playbooks/coding/` | v8.5.0 [released 30 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.5.0); v8.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.4.0); v8.3.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.3.0); v8.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.2.0); v8.1.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.1.0); v8.0.1 security release [released 17 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.1); v8.0.0 [released 16 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v8.0.0); v7.0.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v7.0.0); v6.12.0 [released 13 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.12.0), without its review records and saved run results; v6.11 [released 5 December 2026](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.11); not migrated to the common contract |
| GTM playbook | v4.5.0 released; v4.6.0 prepared in the folder | `playbooks/gtm/` | v4.5.0 [released 30 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.5.0); v4.4.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.4.0); v4.3.0 [released 29 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.3.0); v4.2.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.2.0); v4.1.0 [released 28 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.1.0); v4.0.1 [released 16 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v4.0.1) (v4.0.0 never published); v3.0.0 [released 15 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v3.0.0); v2.0.0 [released 14 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v2.0.0); v1.3.0 [released 13 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v1.3.0), without its review records; v1.2 [released 5 December 2026](https://github.com/krystianzajac/business-os/releases/tag/gtm-v1.2); pins common contract v0.1 |
| Nine department playbooks | v1.6.0 released; v1.7.0 prepared in the folders | `playbooks/` | v1.6.0 released 30 December 2026; v1.5.0 released 29 December 2026; v1.4.0 released 29 December 2026; v1.3.0 and v1.2.0 released 28 December 2026; v1.1.1 released 15 December 2026; v1.1.0 and v1.0.0 released 14 December 2026 (links in the table above); conditions not met are listed on each first page; pin the common architecture v0.2 candidate |
| Design kit | v1.0 | `design-kit/` | [Released 5 December 2026](https://github.com/krystianzajac/business-os/releases/tag/design-kit-v1.0), without its review record |

Each package is pinned by its manifest. Each is listed in [`releases.json`](releases.json) with its version, tag, release date and link, the published ZIP's name and SHA-256, its manifest's pinned SHA-256 and its file count. Release notes: [CHANGELOG.md](CHANGELOG.md). Changing a pin is a reviewed release change.

## Validation

`scripts/validate.py` (Python standard library only, read-only, no credentials) checks:

- every file of every package against the package's own manifest, with no missing, extra or symlinked files and the pinned file count;
- each manifest against its pinned hash in `releases.json`;
- that each package's version agrees with its archive folder name and with the first line of the package's own `START_HERE.md` (or `README.md` where there is none), a file the manifest pins and the validator chooses itself, so the version in `releases.json` cannot change unless that file, and so the manifest and its pin, change too;
- the canonical common contract against its pin, every bundled copy against the canonical one, and each core module against its own pin;
- every file, `blueprints/` included, for credential patterns, real email addresses, personal home-directory paths, routable IPv4 addresses and binary content. A clean scan is not proof of anonymisation.

`tests/test_validate.py` and `tests/test_validate_packages.py` hold the negative controls: each one makes a single change (a tampered, missing or extra file, a rewritten manifest, a symlinked file or directory, a version bumped without new content (inventory fields alone, or together), a drifted core copy, a planted fake key, email, path or address, a damaged release ZIP) and proves validation rejects it.

Run locally from the repository root:

```sh
python3 -I scripts/validate.py
python3 -I -m unittest discover -s tests -v
(cd playbooks/coding && python3 -I -m unittest discover -s CONTROL/tests)
python3 -I playbooks/gtm/VALIDATION/reference_checks.py
python3 -I playbooks/gtm/VALIDATION/control_plane_checks.py
python3 -I scripts/check_candidate.py --all
python3 -I scripts/check_versions.py
```

`scripts/check_versions.py` checks that every package and candidate declares a version in the one scheme of [`core/VERSIONING.md`](core/VERSIONING.md): MAJOR.MINOR.PATCH in full, `X.Y.Z-rc.N` for a candidate, release tags `<id>-vX.Y.Z` (tags made before the rule, such as `coding-v6.11`, stay and read as 6.11.0).

`scripts/check_candidate.py` checks the manifest of each candidate, and of each playbook that pins a common contract, against its complete file list. Their policy model and package checks run with Node.js 26.13.1, the version CI pins and the only one tested; the commands are in each START_HERE.md. Given `--contract <file>`, the script also verifies a copy of the pinned common contract and fails on a missing or different file; without it the result is "content checks only, compatibility not asserted". Candidates are not in `releases.json`; the nine department playbooks are.

The `validate` workflow runs all of these on every pull request and on `main`, with read-only permissions, no secrets, and the playbook tests in an empty environment. For Blueprints it also runs `scripts/check_updates.py` against the base revision (old entries stay unchanged, every tree change has a new entry, the newest entry names the current tree), checks that every tracked file under `blueprints/` is a regular file, and runs the Finance on Hermes kit's offline selftest (`sh blueprints/finance-on-hermes/scripts/selftest.sh`) on a macOS runner, because the kit targets macOS. The required check `validate` passes only when all of them do.

## Release packaging

`scripts/package_release.py <package id> --commit <full commit>` builds a standalone, deterministic ZIP of one package under its original top-level folder name, then re-checks the package manifest inside the finished ZIP. Beside the package it adds `LICENSE`, `LICENSING.md`, `LICENSES/Apache-2.0.txt` (for a package that holds software) and `SOURCE.txt`: package, version, tag, public repository, exact commit, which files are under which licence, and an attribution line. These are not in the package manifest. A link in a page of the package to a shared recipe that the ZIP holds leads to its `RECIPES/` folder, and in `START_HERE.md` and `COOKBOOK.md` any other link out of the package folder leads to the repository at the same commit; the ZIP's manifest holds the checksums of the changed pages, and `SOURCE.txt` names each changed file with its SHA-256 in the commit. A release not yet published must also hold `NOTICE.md` (credit line, source and licences) in its own folder, listed in its manifest, name its version in its `CHANGELOG.md` if it keeps one, and no longer call itself a candidate, or the build fails; adopters often copy only the package folder. In GitHub Actions the commit defaults to `GITHUB_SHA`. Output goes to `dist/` (ignored by git). With `--dry-run` a department candidate builds the same way, from `packages.json`, without becoming a release.

The `release` workflow runs on a tag `<package id>-v<version>`, for any package in `releases.json`. The tag must be on `main` and its version must equal the pin in `releases.json`. It validates the repository, builds the ZIP and its `.sha256`, and creates a **draft** GitHub release, published under the approval rule in GOVERNANCE.md, "Change control". A tag `<package id>-vX.Y.Z-rc.N` is a release candidate: it needs the package to be "release prepared" in both registries at exactly that version, and its notes in `docs/release-notes/<tag>.md`; its draft is a pre-release and never "Latest", and a published one is recorded as `candidate_release` (core/VERSIONING.md). Push at most three tags at a time: GitHub starts no workflow when a push carries more than three. A manual run takes any package id, department candidates included, and builds the ZIP as a workflow artifact only. The first releases are [`coding-v6.11`](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.11), [`gtm-v1.2`](https://github.com/krystianzajac/business-os/releases/tag/gtm-v1.2) and [`design-kit-v1.0`](https://github.com/krystianzajac/business-os/releases/tag/design-kit-v1.0), published 5 December 2026; [`gtm-v1.3.0`](https://github.com/krystianzajac/business-os/releases/tag/gtm-v1.3.0) and [`coding-v6.12.0`](https://github.com/krystianzajac/business-os/releases/tag/coding-v6.12.0) were released 13 December 2026. The ZIPs are named without spaces (`Coding-Playbook-v6.12.0.zip`, `Universal-GTM-Playbook-v1.3.0.zip`, `Design-Kit-v1.0.zip`) so GitHub keeps the names; the folder inside keeps its original name. Check a downloaded ZIP with, for example, `shasum -a 256 -c Coding-Playbook-v6.12.0.zip.sha256` in the folder holding both files, then, inside the unpacked folder, with `shasum -a 256 -c` on the package's manifest.

## Branch protection

A tag ruleset (`release-tags`), active since 13 December 2026, covers every `*-v*` tag: once such a tag exists, nobody can move or delete it while the rule is active. It does not limit who can create one, so anyone with write access can. A new tag runs the release workflow, whose own checks decide whether it becomes a draft release: the tag must name a package and version pinned in `releases.json`, at a commit on `main`. A remaining gap: a wrong tag blocks that version number until an administrator switches the rule off. So [check the exact commit first](candidates/README.md#how-a-candidate-gets-released).

## Scope

Universal content only. Private business configurations, live records, secrets, customer information and operational memory belong in separate access-controlled systems. Repository access is not operational authority.

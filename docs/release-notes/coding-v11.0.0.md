# Coding playbook v11.0.0

A change is released as fast as possible, in production at a pre-agreed time. It builds on 10.0.0. There is no plugin for this version: read the pages from this release.

## What is new
- **Release as fast as possible** (core rule 10, master playbook section 6). Not in production yet: a change goes live the moment its own required checks are green. In production, meaning people use it for their work: at a time agreed beforehand with the product's owner, asked for as soon as the release is in sight, with a way back and care for unsaved or unsent work. One standing agreement covers many releases. A date later than the next day names what it waits for. Work that becomes ready early goes at the next agreed time, or earlier if the owner agrees. Estimates are in hours.
- **Start-up question** (`START_HERE.md`): is it in production, and if so, which times suit for releases?
- **Lead** (`AGENTS/lead.md`): ready work that is not live has a named thing it waits for; time from ready to live is measured.

**What you do differently:** release each ready change on its own, agree release times for a product in production, name what a later date waits for, and replace your copy of the lead role file. Nothing to migrate. Scripts and example files that changed: 1, listed below.

## What changed in scripts and example files
| File | SHA-256 | What changed |
|---|---|---|
| `CONTROL/tests/test_v69_consistency.py` | `6fbdd682f7b99ee9c3e7aa4096cddce083637bab7b5991d02fc9407f553e3ce7` | a test; only the version number changed |

## How to go back
Go back to 10.0.0: download `Coding-Playbook-v10.0.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/coding-v10.0.0, check it against SHA-256 `ee445182f9bca5929533c6b37b3e2c1bb4828576a574eb531bcfc28bcd879e57`, and replace the folder and your copies of the role files. Keep your own records and lists, with their history; never remove them.

Published on 1 January 2027 (UTC). The changelog inside the ZIP was written before that and gives 2 January.

# Universal GTM playbook v6.4.1

Erasing a person now finds their name however it was written: across a line break, with extra spaces or accents typed another way.
A name that matches nothing is no longer reported as forgotten; you see the closest names and choose.
If you have erased somebody before, run `record erase` for them again with `--yes`; it builds on 6.4.0.

## What is new
- **Fixed:** `record erase` could say a person was forgotten and leave their line or their name, where it was stored in another form or inside escaped text. Earlier releases have the same fault.
- **Fixed:** the list "These files still name them" left out closed runs' files that wrote the name with escapes or quotation marks.
- **Nothing matched:** it says so, changes nothing and shows the closest names. Where something matched, it says in how many places, and says if the name still stands anywhere in the file.

**What you have to do:** for anybody you erased with an earlier version, run `record erase "their name" --yes` once more and read what it lists. "Found nowhere" is good news: nothing of the name was left.

## What changed in scripts and example files
Scripts and example files that changed: 4, listed below, each with its SHA-256.

| File | SHA-256 |
|---|---|
| `TRACK/records.py` | `23429b0294de870443d0f8ea0a9a908e4f13b5106cd05aa4377bffc98307d497` |
| `TRACK/rules.py` | `635b6705b9e4ff779061d2b50ee7e562f72b409bcc98dd4f4086ce1ec96b71f2` |
| `TRACK/runs.py` | `b5ab0f5c7b432c1ea003bc40ccdcde5dca02df582fc787867ebd35b32bbcb4b7` |
| `TRACK/track.py` | `318018e5f462f611ac7d9dc278102a697df7023d2b7aaf98a4d33e32592d47ce` |

## How to go back
Go back to 6.4.0: download `Universal-GTM-Playbook-v6.4.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v6.4.0, check it against SHA-256 `a07c616f67512f6a3888ad083645d6cc32bdd8bd92a8274223f237ef54b01881`, and replace the folder. 6.4.0 may not read an answers file this version has written: use the copy you kept. Keep your own records and any pages you started, with their history; never remove them.

# Universal GTM playbook v6.4.1

Erasing a person now finds their name however it was written: across a line break, with extra spaces or accents typed another way.
A name that matches nothing is no longer reported as forgotten; you see the closest names and choose.
If you have erased somebody before, run `record erase` for them again with `--yes`; it builds on 6.4.0.

## What is new
- **Fixed:** `record erase` could say a person was forgotten and leave their line or their name, where it was stored in another form or inside escaped text. Earlier releases have the same fault.
- **Fixed:** the list "These files still name them" left out closed runs' files that wrote the name with escapes or quotation marks.
- **Nothing matched:** it says so, changes nothing and shows the closest names. Where something matched, it says in how many places, and says if the name still stands anywhere in the file.

**What you have to do:** for anybody you erased with an earlier version, run `record erase "their name" --yes` once more and read what it lists.

## What changed in scripts and example files
Scripts and example files that changed: 3, listed below, each with its SHA-256.

| File | SHA-256 |
|---|---|
| `TRACK/records.py` | `328d1e69e61b71f4a2361c04814cb8cca5eb7efb780a7a0fbf64eafb8a3c638e` |
| `TRACK/rules.py` | `0be46ae794a577d8e30565fab3328d86454661b05870033b16abebbe7ee303e8` |
| `TRACK/track.py` | `2c971522c5e76658b87e481ab1f078e1ff5c88d3e50df414f60c629c312567d2` |

## How to go back
Go back to 6.4.0: download `Universal-GTM-Playbook-v6.4.0.zip` from https://github.com/krystianzajac/business-os/releases/tag/gtm-v6.4.0, check it against SHA-256 `a07c616f67512f6a3888ad083645d6cc32bdd8bd92a8274223f237ef54b01881`, and replace the folder. 6.4.0 may not read an answers file this version has written: use the copy you kept. Keep your own records and any pages you started, with their history; never remove them.

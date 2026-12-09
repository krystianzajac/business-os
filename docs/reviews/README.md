# Review records

Review and evidence records live here, outside the packages they review ([`core/VERSIONING.md`](../../core/VERSIONING.md)). Each record states, in its title or first lines, the package id, the exact version it reviewed (for example `finance 1.0.0-rc.1`) and the date (UTC). A package never ships a review of a different version; `scripts/check_versions.py` and `scripts/package_release.py` fail when a `*REVIEW*.md` file in a package names another version.

# Review records

Review and evidence records live here, outside the packages they review ([`core/VERSIONING.md`](../../core/VERSIONING.md)). Each record states, in its title or first lines, the package id, the exact version it reviewed (for example `finance 1.0.0-rc.1`) and the date (UTC). A package never ships a review or evidence record of a different version: a record carried inside a package declares `Reviewed: <package id> <version>` for that package. `scripts/check_versions.py` and `scripts/package_release.py` fail otherwise.

#!/usr/bin/env python3
"""Check a report-back bundle before it is offered.
usage: bundlecheck.py <bundle folder> <deny list file> <required tags, comma separated, may be empty>
The deny list holds one "tag<TAB>value" per line. Every required tag (the credentials the stage reached
should have, for example role-key-lead or input-BASE_URL) must be present with a value, or the check refuses:
a scan with incomplete inputs proves nothing.
Allowlist: versions.txt, hashes.txt, results.txt and SHA256SUMS, and optionally notes.txt. Refuses any other
name, any link, sub-folder (empty or not), empty, unreadable or writable entry (the bundle must be a read-only
snapshot), a checksum that does not match, any expected credential or business term from the deny list (in
names and contents), and anything that looks like a secret or an HTTP authorisation header. Findings never
echo the matched text. notes.txt is bounded: at most 40 lines of at most 200 printable ASCII characters.
A clean check also prints "DIGEST <sha256 of SHA256SUMS as read>": the hand-off rechecks the bundle against it.
Read-only means mode bits: they stop other accounts, not the folder's owner, so what is offered is rehashed then.
Exit 0 clean, 1 refused, 2 could not read."""
import hashlib, os, re, stat, sys

REQUIRED = {"versions.txt", "hashes.txt", "results.txt", "SHA256SUMS"}
OPTIONAL = {"notes.txt"}
ST = r"(PASS|FAIL|OPEN|INFO|BLOCKED|NOT-CHECKED)"
LINE = {
    "versions.txt": re.compile(r"^[a-z_]+=[A-Za-z0-9 ._()+-]*$"),
    "hashes.txt": re.compile(r"^[0-9a-f]{64}  [A-Za-z0-9._/-]+$"),
    "results.txt": re.compile(r"^(\[[a-z0-9-]+\]|(RESULT|CHECK) [A-Za-z0-9._-]+ %s|OVERALL (PASS|FAIL))$" % ST),
    "SHA256SUMS": re.compile(r"^[0-9a-f]{64}  (versions|hashes|results|notes)\.txt$"),
    "notes.txt": re.compile(r"^[ -~]{0,200}$"),
}
NOTES_MAX_LINES = 40
SECRET = [re.compile(p, re.I) for p in (
    r"authori[sz]ation\s*:", r"\bbearer\s+\S", r"(api[_-]?key|secret|passw(or)?d|token)\s*[=:]",
    r"-----BEGIN [A-Z ]*PRIVATE KEY", r"\bsk-[A-Za-z0-9_-]{12,}")]
LONGHEX = re.compile(r"\b[0-9a-fA-F]{32,}\b")     # a random key; allowed only where a hash belongs

found = []


def refuse(msg):
    found.append(msg)


def main(folder, denyfile, required):
    try:
        tagged = [l.rstrip("\n").split("\t", 1) for l in open(denyfile) if l.strip()]
        d = os.lstat(folder)
        names = sorted(os.listdir(folder))
    except OSError as e:
        print("UNREADABLE: %s" % e.strerror)
        return 2
    if any(len(t) != 2 for t in tagged):
        refuse("the deny list is not in tag<TAB>value form")
        tagged = [t for t in tagged if len(t) == 2]
    have = {t for t, v in tagged if len(v.strip()) >= 4}   # shorter values are not scanned for, so they never count
    for t in sorted(set(required) - have):
        refuse("expected credential %s is missing from the deny list or shorter than 4 characters: the scan would be incomplete" % t)
    deny = [v.strip() for t, v in tagged if len(v.strip()) >= 4]
    if not stat.S_ISDIR(d.st_mode) or stat.S_ISLNK(d.st_mode):
        refuse("the bundle is not a plain folder")
    if d.st_mode & 0o222:
        refuse("the bundle folder is writable: not a read-only snapshot")
    for m in REQUIRED - set(names):
        refuse("missing %s" % m)
    text = {}
    for n in names:
        p = os.path.join(folder, n)
        s = os.lstat(p)
        low = n.lower()
        if any(t.lower() in low for t in deny):
            refuse("an entry name holds a denied term")
        if stat.S_ISLNK(s.st_mode):
            refuse("%s is a link" % n); continue
        if stat.S_ISDIR(s.st_mode):
            refuse("%s is a sub-folder" % n); continue
        if not stat.S_ISREG(s.st_mode):
            refuse("%s is not a regular file" % n); continue
        if n not in REQUIRED | OPTIONAL:
            refuse("%s is not on the allowlist" % n); continue
        if s.st_mode & 0o222:
            refuse("%s is writable: not a read-only snapshot" % n)
        if s.st_size == 0:
            refuse("%s is empty" % n)
        try:
            raw = open(p, "rb").read()
        except OSError as e:
            print("UNREADABLE: %s: %s" % (n, e.strerror))
            return 2
        try:
            text[n] = (raw, raw.decode("utf-8"))
        except UnicodeDecodeError:
            refuse("%s is not plain UTF-8 text" % n)
    for n, (raw, t) in text.items():
        if n == "notes.txt" and len(t.splitlines()) > NOTES_MAX_LINES:
            refuse("notes.txt has more than %d lines" % NOTES_MAX_LINES)
        for i, line in enumerate(t.splitlines(), 1):
            if n in LINE and not LINE[n].match(line):
                refuse("%s line %d is outside the allowed format" % (n, i))
            if any(r.search(line) for r in SECRET):
                refuse("%s line %d looks like a secret or an authorisation header" % (n, i))
            if n not in ("hashes.txt", "SHA256SUMS") and LONGHEX.search(line) and not line.startswith("hermes_commit="):
                refuse("%s line %d holds a long hex string" % (n, i))
            if any(x.lower() in line.lower() for x in deny):
                refuse("%s line %d holds an expected credential or business term" % (n, i))
    if "SHA256SUMS" in text:
        listed = {}
        for line in text["SHA256SUMS"][1].splitlines():
            h, _, f = line.partition("  ")
            listed[f] = h
        for n, (raw, _) in text.items():
            if n == "SHA256SUMS":
                continue
            if listed.get(n) != hashlib.sha256(raw).hexdigest():
                refuse("%s does not match SHA256SUMS" % n)
    for f in found:
        print("REFUSED: %s" % f)
    if not found:
        print("DIGEST %s" % hashlib.sha256(text["SHA256SUMS"][0]).hexdigest())
    print("bundle check: %s (%d entries)" % ("CLEAN" if not found else "REFUSED", len(names)))
    return 1 if found else 0


if len(sys.argv) != 4:
    sys.exit(__doc__)
sys.exit(main(sys.argv[1], sys.argv[2], [x for x in sys.argv[3].split(",") if x]))

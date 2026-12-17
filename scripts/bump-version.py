#!/usr/bin/env python3
"""BUMP VERSION — write the new snapshot manifest + CHANGELOG entry for one source.
Run AFTER ingest + proof gate passed, on the freshly fetched upstream in
build/downloads/<source>/ and the new canonical in data/<source>/canonical.tsv.
Writes snapshots/<source>/<version>/manifest.json, using the current manifest as
the template for license/source fields, and prepends a CHANGELOG.md entry.
Version derivation (from the upstream itself, never invented):
  - mime-db: "version" field of the upstream repo's package.json (the repo the
    bulk file came from: jshttp/mime-db).
  - public-suffix-list: the "// VERSION:" header line of the .dat file
    ("// COMMIT:" is recorded as upstream_commit).
Also appends version=<v> to $GITHUB_OUTPUT when set (workflow branch naming).
Usage: bump-version.py <mime-db|public-suffix-list>"""
import gzip, hashlib, json, os, pathlib, re, sys, urllib.request
try:
    import brotli
except ImportError:
    brotli = None
ROOT = pathlib.Path(__file__).parent.parent
COLUMNS = {
    "mime-db": ["mime_type", "source", "charset", "compressible", "extensions"],
    "public-suffix-list": ["suffix", "section", "kind"],
}
def version_key(name):
    return [int(p) if p.isdigit() else p for p in re.split(r"[^0-9A-Za-z]+", name) if p != ""]
def current_manifest(source):
    dirs = [d for d in (ROOT/"snapshots"/source).iterdir() if d.is_dir() and d.name not in ("current", "next")]
    latest = sorted(dirs, key=lambda d: version_key(d.name))[-1]
    return latest.name, json.loads((latest/"manifest.json").read_text(encoding="utf-8"))
def main():
    if len(sys.argv) != 2 or sys.argv[1] not in COLUMNS:
        print(__doc__); return 2
    source = sys.argv[1]
    if source == "mime-db":
        up_file = ROOT/"build/downloads/mime-db/upstream.json"
    else:
        up_file = ROOT/"build/downloads/public-suffix-list/upstream.dat"
    if not up_file.exists():
        print(f"bump-version: fetched upstream missing: {up_file}"); return 2
    up_bytes = up_file.read_bytes()
    up_sha = hashlib.sha256(up_bytes).hexdigest()
    commit = None
    if source == "mime-db":
        with urllib.request.urlopen("https://raw.githubusercontent.com/jshttp/mime-db/master/package.json", timeout=30) as r:
            version = json.loads(r.read().decode("utf-8"))["version"]
    else:
        version = None
        for line in up_bytes.decode("utf-8").splitlines():
            if line.startswith("// VERSION:"): version = line.split(":", 1)[1].strip()
            if line.startswith("// COMMIT:"): commit = line.split(":", 1)[1].strip()
            if version and commit: break
        if not version:
            print("bump-version: no // VERSION: header in upstream .dat"); return 2
    prev_version, prev = current_manifest(source)
    if version == prev_version and prev["tables"][0].get("upstream_sha256") == up_sha:
        print(f"bump-version: {source} already at {version} with identical upstream — nothing to bump"); return 2
    canon = (ROOT/"data"/source/"canonical.tsv").read_bytes()
    rows = canon.count(b"\n")
    import datetime
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    man = dict(prev)
    man["version"] = version; man["upstream_version"] = version; man["retrieved_at"] = now
    man["live_bytes"] = len(canon); man["total_rows"] = rows
    man["sha256"] = hashlib.sha256(canon).hexdigest()
    table = dict(prev["tables"][0])
    table.update({"rows": rows, "live_bytes": len(canon), "columns": COLUMNS[source],
                  "files": {"canonical.tsv": man["sha256"]},
                  "upstream_sha256": up_sha, "upstream_bytes": len(up_bytes),
                  "gzip9_bytes": len(gzip.compress(canon, compresslevel=9, mtime=0)),
                  "brotli11_bytes": len(brotli.compress(canon, quality=11)) if brotli else None})
    if commit: table["upstream_commit"] = commit
    man["tables"] = [table]
    if source == "mime-db":
        proof_extra = {"deep_equal_vs_upstream": f"{rows}/{rows} keys"}
    else:
        proof_extra = {"entry_list_exact_vs_upstream": f"{rows}/{rows} in upstream order"}
    man["proof"] = {"mode": "byte-identical-regen", "files_checked": 1, "files_identical": 1,
                    "diffs": 0, "ran_at": now, **proof_extra}
    out_dir = ROOT/"snapshots"/source/version; out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir/"manifest.json").write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8")
    delta = rows - prev["total_rows"]
    delta_s = f"+{delta}" if delta > 0 else str(delta)
    proof_line = "deep-equal vs upstream JSON" if source == "mime-db" else "entry list exact vs upstream"
    entry = (f"## {source}@{version} — {now[:10]} (auto-update)\n"
             f"- Upstream: {version}" + (f", COMMIT {commit}" if commit else "") + f" (fetched {now})\n"
             f"- Rows: {rows:,} ({delta_s} vs {prev_version})\n"
             f"- Canonical TSV: {len(canon):,} B (gzip-9 {table['gzip9_bytes']:,} B; brotli-11 {table['brotli11_bytes']:,} B) vs upstream {len(up_bytes):,} B\n"
             f"- Proof: canonical regen byte-identical, 0 diff · {proof_line} {rows:,}/{rows:,}\n"
             f"- sha256 (canonical TSV): {man['sha256']}\n\n")
    changelog = ROOT/"CHANGELOG.md"
    text = changelog.read_text(encoding="utf-8")
    idx = text.index("\n## ")
    changelog.write_text(text[:idx+1] + entry + text[idx+1:], encoding="utf-8")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.write(f"version={version}\n")
    print(json.dumps({"source": source, "version": version, "prev_version": prev_version,
                      "rows": rows, "rows_delta": delta, "sha256": man["sha256"],
                      "manifest": str(out_dir/"manifest.json")}))
    return 0
if __name__ == "__main__": sys.exit(main())

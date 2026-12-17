#!/usr/bin/env python3
"""SCHEMA DIFF GATE (UPGRADE_MONTHLY step 2) — minimal and real.
Compares the freshly ingested canonical TSV (data/<source>/canonical.tsv) against
the schema of the CURRENT snapshot (latest versioned dir under snapshots/<source>/):
  - expected columns: tables[0].columns of the current manifest when recorded
    (bump-version.py writes it into every new manifest), else the per-source
    schema below, which mirrors the ingest scripts' documented columns.
STOP (exit 1) when any row's column count deviates from the schema (for the
header-less canonical TSV, a column add/remove/rename changes the row shape),
or when rows are non-uniform.
FLAG (warning, exit stays 0) when the row-count delta vs the current manifest
exceeds 5% (UPGRADE_MONTHLY: row-delta >5% flag).
Usage: schema-diff.py <mime-db|public-suffix-list>"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).parent.parent
SCHEMAS = {
    "mime-db": ["mime_type", "source", "charset", "compressible", "extensions"],
    "public-suffix-list": ["suffix", "section", "kind"],
}
def version_key(name):
    return [int(p) if p.isdigit() else p for p in re.split(r"[^0-9A-Za-z]+", name) if p != ""]
def current_manifest(source):
    dirs = [d for d in (ROOT/"snapshots"/source).iterdir() if d.is_dir() and d.name not in ("current", "next")]
    if not dirs: return None
    latest = sorted(dirs, key=lambda d: version_key(d.name))[-1]
    return json.loads((latest/"manifest.json").read_text(encoding="utf-8"))
def main():
    if len(sys.argv) != 2 or sys.argv[1] not in SCHEMAS:
        print(__doc__); return 2
    source = sys.argv[1]
    man = current_manifest(source)
    if man is None:
        print(f"schema-diff: no current snapshot manifest for {source}"); return 2
    expected = man["tables"][0].get("columns") or SCHEMAS[source]
    prev_rows = man["total_rows"]
    lines = (ROOT/"data"/source/"canonical.tsv").read_text(encoding="utf-8").splitlines()
    bad = [i+1 for i, ln in enumerate(lines) if len(ln.split("\t")) != len(expected)]
    out = {"source": source, "expected_columns": expected, "rows": len(lines),
           "prev_rows": prev_rows, "bad_column_rows": bad[:10], "bad_column_row_count": len(bad)}
    if bad:
        out["verdict"] = "STOP — column shape deviates from current schema"
        print(json.dumps(out, indent=2)); return 1
    delta = (len(lines) - prev_rows) / prev_rows if prev_rows else 0.0
    out["row_delta_pct"] = round(delta * 100, 2)
    out["verdict"] = "PASS"
    if abs(delta) > 0.05:
        out["verdict"] = "PASS with FLAG — row delta > 5% vs current snapshot, investigate before merging the update PR"
    print(json.dumps(out, indent=2)); return 0
if __name__ == "__main__": sys.exit(main())

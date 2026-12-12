#!/usr/bin/env python3
"""Ingest mime-db: upstream db.json -> canonical TSV (trio-probe proof_gate.py logic, verbatim semantics).
Usage: ingest-mime-db.py [path-to-db.json]  (default: build/downloads/mime-db/upstream.json)
Writes data/mime-db/canonical.tsv — rows sorted by MIME type; columns:
mime_type, source, charset, compressible (true/false/empty), extensions (comma-joined)."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).parent.parent
def esc(s): return s.replace("\\","\\\\").replace("\t","\\t").replace("\n","\\n").replace("\r","\\r")
def main():
    src = pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"build/downloads/mime-db/upstream.json"
    data = json.loads(src.read_text(encoding="utf-8"))
    rows = [[m, e.get("source",""), e.get("charset",""), "" if "compressible" not in e else str(e["compressible"]).lower(), ",".join(e.get("extensions",[]))] for m, e in sorted(data.items())]
    out = ROOT/"data/mime-db/canonical.tsv"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join("\t".join(esc(c) for c in r)+"\n" for r in rows), encoding="utf-8")
    print(json.dumps({"source":"mime-db","rows":len(rows),"out":str(out)}))
if __name__ == "__main__": main()

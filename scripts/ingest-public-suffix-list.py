#!/usr/bin/env python3
"""Ingest Public Suffix List: upstream .dat -> canonical TSV (trio-probe proof_gate.py logic).
Fetch ONLY from https://publicsuffix.org/list/public_suffix_list.dat (the file's own header rule).
Usage: ingest-public-suffix-list.py [path-to-.dat]  (default: build/downloads/public-suffix-list/upstream.dat)
Writes data/public-suffix-list/canonical.tsv — entries in upstream order; columns: suffix, section, kind."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).parent.parent
def esc(s): return s.replace("\\","\\\\").replace("\t","\\t").replace("\n","\\n").replace("\r","\\r")
def main():
    src = pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"build/downloads/public-suffix-list/upstream.dat"
    section=""; entries=[]
    for line in src.read_text(encoding="utf-8").splitlines():
        s=line.strip()
        if "===BEGIN ICANN DOMAINS===" in s: section="ICANN"; continue
        if "===BEGIN PRIVATE DOMAINS===" in s: section="PRIVATE"; continue
        if not s or s.startswith("//"): continue
        kind = "exception" if s.startswith("!") else ("wildcard" if s.startswith("*.") else "plain")
        entries.append([s, section, kind])
    out = ROOT/"data/public-suffix-list/canonical.tsv"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join("\t".join(esc(c) for c in r)+"\n" for r in entries), encoding="utf-8")
    print(json.dumps({"source":"public-suffix-list","rows":len(entries),"out":str(out)}))
if __name__ == "__main__": main()

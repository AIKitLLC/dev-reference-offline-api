#!/usr/bin/env python3
"""PROOF GATE for dev-reference (plan §4) — exact-equality, never adjust numbers.
Gate A (always, per selected source): canonical TSV -> parsed model -> re-normalised
canonical TSV must be BYTE-IDENTICAL (0 diff).
Gate B (with --upstream-dir <dir>): the canonical model must match the RAW upstream
file that fetch-source.sh just downloaded, using the downloads layout:
    <dir>/mime-db/upstream.json
    <dir>/public-suffix-list/upstream.dat
Usage:
  verify-proof.py                                  # Gate A, both sources (CI parity)
  verify-proof.py <source> --upstream-dir <dir>    # Gate A + Gate B for one source
Any real data diff = exit 1."""
import hashlib, json, pathlib, sys
ROOT = pathlib.Path(__file__).parent.parent
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def unesc(s): return s.replace("\\r","\r").replace("\\n","\n").replace("\\t","\t").replace("\\\\","\\")
def esc(s): return s.replace("\\","\\\\").replace("\t","\\t").replace("\n","\\n").replace("\r","\\r")
def emit(rows): return "".join("\t".join(esc(c) for c in r)+"\n" for r in rows)
def load_tsv(p): return [[unesc(c) for c in ln.split("\t")] for ln in pathlib.Path(p).read_text(encoding="utf-8").splitlines()]

args = [a for a in sys.argv[1:] if not a.startswith("--")]
upstream_dir = None
if "--upstream-dir" in sys.argv:
    upstream_dir = pathlib.Path(sys.argv[sys.argv.index("--upstream-dir")+1])
selected = args[0] if args else None
SOURCES = ["mime-db", "public-suffix-list"]
if selected and selected not in SOURCES:
    print(f"unknown source: {selected} (expected one of {SOURCES})"); sys.exit(2)

results = {}
# mime-db
if selected in (None, "mime-db"):
    p = ROOT/"data/mime-db/canonical.tsv"; rows = load_tsv(p)
    model = {}
    for mime, source, charset, comp, exts in rows:
        e = {}
        if source: e["source"]=source
        if charset: e["charset"]=charset
        if comp!="": e["compressible"]=(comp=="true")
        if exts: e["extensions"]=exts.split(",")
        model[mime]=e
    rows2 = [[m, e.get("source",""), e.get("charset",""), "" if "compressible" not in e else str(e["compressible"]).lower(), ",".join(e.get("extensions",[]))] for m, e in sorted(model.items())]
    results["mime-db"] = {"rows": len(rows), "canonical_sha256": sha(p), "regen_byte_identical": emit(rows2).encode()==p.read_bytes()}
    if upstream_dir is not None:
        up_file = upstream_dir/"mime-db/upstream.json"
        if not up_file.exists():
            print(f"Gate B: upstream file missing: {up_file}"); sys.exit(1)
        data = json.loads(up_file.read_text(encoding="utf-8"))
        results["mime-db"]["deep_equal_vs_upstream"] = (data == model)
# public-suffix-list
if selected in (None, "public-suffix-list"):
    p = ROOT/"data/public-suffix-list/canonical.tsv"; rows = load_tsv(p)
    results["public-suffix-list"] = {"rows": len(rows), "canonical_sha256": sha(p), "regen_byte_identical": emit(rows).encode()==p.read_bytes()}
    if upstream_dir is not None:
        up_file = upstream_dir/"public-suffix-list/upstream.dat"
        if not up_file.exists():
            print(f"Gate B: upstream file missing: {up_file}"); sys.exit(1)
        entries=[]; section=""
        for line in up_file.read_text(encoding="utf-8").splitlines():
            s=line.strip()
            if "===BEGIN ICANN DOMAINS===" in s: section="ICANN"; continue
            if "===BEGIN PRIVATE DOMAINS===" in s: section="PRIVATE"; continue
            if not s or s.startswith("//"): continue
            kind = "exception" if s.startswith("!") else ("wildcard" if s.startswith("*.") else "plain")
            entries.append([s, section, kind])
        results["public-suffix-list"]["entry_list_exact_vs_upstream"] = (entries == rows)
ok = all(v.get("regen_byte_identical") for v in results.values()) \
     and results.get("mime-db", {}).get("deep_equal_vs_upstream", True) \
     and results.get("public-suffix-list", {}).get("entry_list_exact_vs_upstream", True)
print(json.dumps(results, indent=2)); print("PROOF:", "PASS 0 diff" if ok else "FAIL")
sys.exit(0 if ok else 1)

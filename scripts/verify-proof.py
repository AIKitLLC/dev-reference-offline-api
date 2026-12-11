#!/usr/bin/env python3
"""PROOF GATE for dev-reference (plan §4) — re-runs the trio-probe proof logic for the 2 sources in this pack.
Gate A (always): canonical TSV -> parsed model -> re-normalised canonical TSV must be BYTE-IDENTICAL (0 diff).
Gate B (with --upstream-dir <trio-probe or a downloads dir containing the raw upstream files>):
parsed upstream vs parsed canonical model must be deep-equal / entry-list exact.
Any real data diff = exit 1. Numbers are never adjusted to pass."""
import hashlib, json, pathlib, sys
ROOT = pathlib.Path(__file__).parent.parent
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def unesc(s): return s.replace("\\r","\r").replace("\\n","\n").replace("\\t","\t").replace("\\\\","\\")
def esc(s): return s.replace("\\","\\\\").replace("\t","\\t").replace("\n","\\n").replace("\r","\\r")
def emit(rows): return "".join("\t".join(esc(c) for c in r)+"\n" for r in rows)
def load_tsv(p): return [[unesc(c) for c in ln.split("\t")] for ln in pathlib.Path(p).read_text(encoding="utf-8").splitlines()]
results = {}
# mime-db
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
# public-suffix-list
p = ROOT/"data/public-suffix-list/canonical.tsv"; rows = load_tsv(p)
results["public-suffix-list"] = {"rows": len(rows), "canonical_sha256": sha(p), "regen_byte_identical": emit(rows).encode()==p.read_bytes(), "entry_list": [r[0] for r in rows]}
if "--upstream-dir" in sys.argv:
    up = pathlib.Path(sys.argv[sys.argv.index("--upstream-dir")+1])
    data = json.loads((up/"mime-db/upstream-db.json").read_text(encoding="utf-8"))
    results["mime-db"]["deep_equal_vs_upstream"] = (data == model)
    entries=[]; section=""
    for line in (up/"public-suffix-list/upstream-public_suffix_list.dat").read_text(encoding="utf-8").splitlines():
        s=line.strip()
        if "===BEGIN ICANN DOMAINS===" in s: section="ICANN"; continue
        if "===BEGIN PRIVATE DOMAINS===" in s: section="PRIVATE"; continue
        if not s or s.startswith("//"): continue
        entries.append(s)
    results["public-suffix-list"]["entry_list_exact_vs_upstream"] = (entries == results["public-suffix-list"].pop("entry_list"))
else:
    results["public-suffix-list"].pop("entry_list")
ok = all(v.get("regen_byte_identical") for v in results.values()) and results["mime-db"].get("deep_equal_vs_upstream", True) and results.get("public-suffix-list",{}).get("entry_list_exact_vs_upstream", True)
print(json.dumps(results, indent=2)); print("PROOF:", "PASS 0 diff" if ok else "FAIL")
sys.exit(0 if ok else 1)

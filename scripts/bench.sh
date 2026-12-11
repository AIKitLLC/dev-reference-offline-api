#!/usr/bin/env bash
# BENCH — measured sizes only (python gzip-9 mtime=0 / brotli-11, same method as trio-probe). One JSON object out.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import brotli, gzip, hashlib, json, pathlib
out={}
for src in ["mime-db","public-suffix-list"]:
    raw = pathlib.Path(f"data/{src}/canonical.tsv").read_bytes()
    out[src]={"canonical_bytes":len(raw),"gzip9_bytes":len(gzip.compress(raw,compresslevel=9,mtime=0)),
              "brotli11_bytes":len(brotli.compress(raw,quality=11)),"sha256":hashlib.sha256(raw).hexdigest(),
              "rows":raw.count(b"\n"),"note":"query p50/p95 + snapshot open: not measured yet (Q4)"}
print(json.dumps(out,indent=2))
PY

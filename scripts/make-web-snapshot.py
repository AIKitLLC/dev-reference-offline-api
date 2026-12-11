#!/usr/bin/env python3
"""ADAPTED VERBATIM-IN-SPIRIT from nhtsa rulite/scripts/make-web-snapshot.py (PR #77 branch).
Package live-only subsets from a built rulite snapshot: read MANIFEST, copy only
referenced files, optionally keep only --tables ids, write filtered MANIFEST +
files.json (the list the web demo fetches). Changes vs nhtsa original: none to the
algorithm; header wording generalised. NHTSA anchor: web subset = tables
1,2,3,4,5,12,13,17 -> 8/17 tables, 4,461,804 live bytes.
Usage: make-web-snapshot.py SRC DST [--tables 1,2,3]
"""
import argparse, json, os, shutil, sys
def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--tables", default="", help="comma-separated table ids to keep (default: all)")
    args = ap.parse_args()
    keep = {int(x) for x in args.tables.split(",") if x} or None
    lines = open(os.path.join(args.src, "MANIFEST")).read().splitlines()
    os.makedirs(args.dst, exist_ok=True)
    out_lines, files = [], []
    for ln in lines:
        parts = ln.split()
        if not parts: continue
        kind = parts[0]
        if kind in ("RULITE-MANIFEST", "epoch", "end"): out_lines.append(ln); continue
        try: tid = int(parts[1])
        except (IndexError, ValueError): continue
        if keep is not None and tid not in keep: continue
        out_lines.append(ln)
        if kind == "col":
            files.append(parts[4])
            if parts[5] != "-": files.append(parts[5])
        if kind == "aggstate": files.append(parts[3])
    total = 0
    for name in sorted(set(files)):
        shutil.copy2(os.path.join(args.src, name), os.path.join(args.dst, name)); total += os.path.getsize(os.path.join(args.dst, name))
    with open(os.path.join(args.dst, "MANIFEST"), "w") as fh: fh.write("\n".join(out_lines) + "\n")
    total += os.path.getsize(os.path.join(args.dst, "MANIFEST"))
    with open(os.path.join(args.dst, "files.json"), "w") as fh: json.dump({"files": sorted(set(files))}, fh, indent=1)
    print(f"{args.dst}: {len(set(files))} files, {total} bytes live"); return 0
if __name__ == "__main__": sys.exit(main())

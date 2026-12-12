# Dev Reference — offline data at the edge

**13,191 entries across 2 sources · canonical TSV 101,891 B (mime-db) + 285,913 B (Public Suffix List) = 387,804 B ·
gzip-9 canonical: 20,967 B + 48,667 B · brotli-11 canonical: 18,746 B + 39,148 B ·
proof: canonical regen 2/2 sources byte-identical, 0 diff (mime-db deep-equal 2,601/2,601 keys; PSL entry list exact 10,590/10,590) ·
rulite compressed snapshot: not measured yet — the canonical TSV is the proven artifact in this PR (see Honest limits)**

## WHY
MIME-type and public-suffix lookups sit inside almost every HTTP stack, file-upload handler,
cookie/domain check and URL parser — yet the usual access pattern is a live dependency or a
stale copy vendored years ago. This pack turns both reference datasets into offline,
in-browser (WASM) data APIs: fetch the snapshot once as a static asset, then every lookup
runs locally — no API call, no per-query latency, no data leaving the device. The pattern is
proven by AIKitLLC/nhtsa-edge-api (rulite snapshot 31,630,023 live bytes vs 143,330,807 B of
JSON assets; regen 5,345/5,345 files byte-identical).

## WHAT
One snapshot per source; each source is an isolated module: own snapshot dir, own version tag
`<source>@<version>`, own MCP namespace `dev-reference.<source>.*`, own file in `LICENSES/`.
The upstream bulk download stays the source of truth; snapshots are rebuildable artifacts.

| Source | Upstream version | Entries | Upstream bytes | Canonical TSV bytes | gzip-9 canonical | Cadence | License |
|---|---|---:|---:|---:|---:|---|---|
| mime-db | 1.54.0 | 2,601 MIME types (1,302 extensions) | 209,696 | 101,891 | 20,967 | irregular (weekly poll) | MIT |
| public-suffix-list | 2026-12-11_12-59-20_UTC (commit c8a571a2926a4f3c2d414b901c65e97a4fa4ad15) | 10,590 (ICANN 6,953 + PRIVATE 3,637; wildcard 326; exception 8) | 351,718 | 285,913 | 48,667 | weekly | MPL-2.0 |

## HOW
```sh
./scripts/fetch-source.sh mime-db              # official upstream only (see sources/*/source.yaml)
./scripts/fetch-source.sh public-suffix-list   # publicsuffix.org ONLY — per the list's own header
python3 scripts/verify-proof.py                # PROOF GATE — canonical regen, must print 0 diff
./scripts/bench.sh                             # measured sizes (JSON out) that fill the header above
cargo run --release --manifest-path crates/dev-reference-rulite/Cargo.toml -- catalog --search "suffix"
```
Web demo (100% in-browser, no API call): https://aikitllc.github.io/dev-reference-offline-api/ (after first release)
Channels: GitHub Release · npm `@aikitstudio/dev-reference-offline-api` · MCP (see `packages/mcp/server.json`) · GitHub Pages.

Per-source WHY/WHAT/HOW: `docs/mime-db.md`, `docs/public-suffix-list.md` · Machine catalog: `catalog.json`.

## Honest limits
- The rulite (.ccol) snapshot build is not yet run for these two sources: at 101,891 B and
  285,913 B canonical, the NHTSA snapshot-open cost pattern (3.2 s / ~222 MB RSS, rul-sqlite #111)
  must be re-measured before assuming the compressed-store + web-subset approach pays off on
  tiny sources (template open question Q4). This PR therefore ships the *proven canonical TSV*
  + manifests; the .ccol build is the release step, gated on that measurement.
- MCP registration is manifest-only until the rulite-mcp external-snapshot loader lands in
  AIKitLLC/rul-sqlite (template open question Q3) — the catalog in this repo already uses the
  rulite-mcp catalog-entry shape, so registration needs no rework here.
- mime-db `extensions` is a comma-joined list in canonical form; a type with no extensions has an empty field.

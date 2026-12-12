# Dev Reference as offline snapshots
Status: first pack PR — local, unpublished (no repo/release/live HTTP yet, so no AFTER score is claimed).

## WHY
Developer reference data (MIME types, public suffixes, and the 7 Dev sources that follow in
later PRs) is lookup-shaped, tiny, and needed inside other programs — the ideal offline/WASM
shape proven by nhtsa-edge-api.

## WHAT
This PR: 2 sources, 2 flat tables, 13,191 rows, 387,804 B canonical TSV vs 561,414 B combined
upstream. Compressed columns (.ccol) are the program's standard format, but for these two tiny
sources the .ccol build is deliberately the release step (Q4 re-measurement first) — this PR
ships the proven canonical TSV + manifests. Upstreams stay the source of truth; snapshots are
rebuildable. Per-table WHY/WHAT/HOW: `docs/mime-db.md`, `docs/public-suffix-list.md` (human) +
`catalog.json` (machine, rulite-mcp shape).

## HOW
See README quickstart. Build = one ingest script per source; proof = `python3 scripts/verify-proof.py`.

## MCP
Namespaces `dev-reference.mime-db.*` and `dev-reference.public-suffix-list.*`, search/execute
meta-tools over `catalog.json`. Registration status: manifest-only until the rulite-mcp
external-snapshot loader lands in AIKitLLC/rul-sqlite (Q3) — stated honestly everywhere.

## Limits and blockers
- Q3 rulite-mcp loader (rul-sqlite side) blocks MCP Registry submission for every pack.
- Q4 tiny-source snapshot/WASM cost unmeasured — gates the .ccol release step for this pack.
- Remaining Dev Pack sources (Emojibase, IANA ports, uap-core, Lichess, SCOWL, SSA, Surnames) are later PRs, one source per PR scope.

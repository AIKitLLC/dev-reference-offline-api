# mime-db — WHY / WHAT / HOW

## WHY (system)
Every upload handler, static server and content-negotiation path needs extension ↔ MIME-type
answers. Depending on a live registry or a years-old vendored copy is the failure mode; an
exact, proven offline copy is not: canonical TSV is **101,891 B** (gzip-9 **20,967 B**, brotli-11
**18,746 B**) vs **209,696 B** upstream JSON, and the proof gate regenerates it byte-identical.

## The flow the tables serve
```
extension ──► mime_types.extensions (invert) ──► mime_type ──► charset / compressible / source
mime_type ──► mime_types (exact key) ──► extensions + metadata
```

## Tables (upstream 1.54.0, fetched 2026-12-11)
| Table | Rows | WHY (role) |
|---|---:|---|
| `mime_types` | 2,601 | The whole registry: one row per MIME type (1,302 extensions in total) |

## Per-table WHY / WHAT / HOW
### `mime_types`
- **WHY:** single entry point for both lookup directions.
- **WHAT:** source = upstream `db.json` (https://raw.githubusercontent.com/jshttp/mime-db/master/db.json, sha256 `63217b4e…d42`); rows = 2,601;
  columns: `mime_type` (text: row key, sorted), `source` (text: iana 2,215 / apache 275 / nginx 13 / empty 98), `charset` (text: default charset or empty), `compressible` (text: `true`/`false` or empty), `extensions` (text: comma-joined, no dots, or empty).
- **HOW:** exact-key lookup, or scan `extensions` for the extension→type direction · CLI: `dev-reference-rulite lookup-mime-type application/json` · MCP: `rulite.execute {"op": "lookup_mime_type", "arguments": {"mime_type": "application/json"}}` (namespace `dev-reference.mime-db.*`)
- **Caveats:** empty field = upstream declares nothing (not a default); extensions are denormalised comma-joined exactly as upstream; a few extensions appear under multiple types upstream — preserved verbatim.

## Worked example (all three surfaces agree)
Search `json` → operation `lookup_extension` → CLI `dev-reference-rulite lookup-extension json` → `application/json` (source `iana`, charset `UTF-8`).

## Honest limits
- No rulite .ccol snapshot measured yet for this source (template Q4 — tiny-source WASM/open cost must be re-measured first).
- MCP is catalog/manifest-ready only until the rulite-mcp external-snapshot loader lands (template Q3).

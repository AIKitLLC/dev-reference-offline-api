# LICENSES — license gate (plan §5)
- One file per source, tier recorded identically in `sources/<source>/source.yaml`, the source's snapshot `manifest.json`, and `catalog.json`.
- CLEAN tier (ship together): `clean/mime-db.txt` — mime-db data, MIT.
- SHARE-ALIKE tier (separate release assets, never bundled into a clean-tier tarball/npm package; license text travels with the asset): `share-alike/public-suffix-list.txt` — Public Suffix List data, MPL-2.0 (file-level copyleft).
- ISO 4217 is NOT in this pack (it belongs to the Finance Pack; its ⚠️-lite license note lives with the trio probe until that build).
- Code license (MIT, repo root `LICENSE`) is separate from DATA licenses above.

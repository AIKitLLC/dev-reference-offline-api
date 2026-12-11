//! dev-reference-rulite — the Dev Reference pack as native rulite snapshots.
//! WHY: MIME-type and public-suffix lookups belong inside the program, not behind a live
//! registry call — see docs/dev-reference.md. WHAT: 2 sources in this PR, one table each:
//! mime_types (2,601 rows, mime-db 1.54.0) and public_suffixes (10,590 rows, PSL
//! 2026-12-11_12-59-20_UTC). Per-source `TABLES` below is the single source of truth shared
//! by builder, queries and parity tests (nhtsa lib.rs pattern: tspec!, ColKind::Text =
//! dictionary + f64 codes; empty text = absent upstream value).
//! HOW: build_snapshot(...) writes the compressed store (raw store never used);
//! Snapshot::open(dir) answers lookups.
//! Honest limits: the .ccol build has NOT been run for these tiny sources yet — snapshot
//! open cost must be re-measured before the NHTSA web-subset pattern is assumed (Q4);
//! the proven artifact in this PR is the canonical TSV (see snapshots/*/manifest.json).
use rulite_store::{ColKind, Store};
pub struct TableSpec { pub id: u32, pub source: &'static str, pub name: &'static str, pub columns: &'static [(&'static str, ColKind)] }
pub const TABLES: &[TableSpec] = &[
    TableSpec { id: 1, source: "mime-db", name: "mime_types", columns: &[
        ("mime_type", ColKind::Text), ("source", ColKind::Text), ("charset", ColKind::Text),
        ("compressible", ColKind::Text), ("extensions", ColKind::Text)] },
    TableSpec { id: 2, source: "public-suffix-list", name: "public_suffixes", columns: &[
        ("suffix", ColKind::Text), ("section", ColKind::Text), ("kind", ColKind::Text)] },
];
pub fn live_size(_snapshot_dir: &std::path::Path) -> std::io::Result<u64> { todo!("sum MANIFEST-referenced files only") }

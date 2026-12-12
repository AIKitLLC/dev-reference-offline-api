// Parity gates — port of nhtsa rulite/tests/parity.rs (PR #69), adapted to this pack:
//  1. rebuild the snapshot from data/<source>/canonical.tsv,
//  2. check row counts: mime_types = 2,601; public_suffixes = 10,590,
//  3. sample >=20 keys per lookup (mime types, extensions, suffix hostnames incl. one
//     wildcard and one exception case) and compare against the canonical TSV,
//  4. smoke-test the CLI (one JSON object per command).
// Skips cleanly when assets are absent. Skeleton until the .ccol build lands (Q4);
// the Python proof gate (scripts/verify-proof.py) is the enforced gate in this PR.

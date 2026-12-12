//! dev-reference-rulite CLI — build and query pack snapshots (nhtsa-rulite contract, PR #69):
//!   dev-reference-rulite build --source <mime-db|public-suffix-list> --assets <dir> --out <dir>
//!   dev-reference-rulite lookup-mime-type <mime> [--snapshot <dir>]
//!   dev-reference-rulite lookup-extension <ext> [--snapshot <dir>]
//!   dev-reference-rulite public-suffix <hostname> [--snapshot <dir>]
//!   dev-reference-rulite is-public-suffix <domain> [--snapshot <dir>]
//!   dev-reference-rulite catalog [--search <query>]   (no snapshot needed; reads catalog.json)
//! Every command prints ONE JSON object; errors are {"error": msg} + exit 1; usage exit 2.
//! Snapshot dir defaults to $DEV_REFERENCE_RULITE_SNAPSHOT or ./snapshot.
//! STATUS: skeleton — operations are wired when the .ccol snapshot build lands (Q4 gate);
//! until then scripts/verify-proof.py + the web demo answer from the canonical TSV.
fn main() { eprintln!("skeleton — see header: catalog/build wiring lands with the .ccol snapshot build (Q4)"); std::process::exit(2); }

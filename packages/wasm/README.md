# WASM client package

Built from `crates/dev-reference-rulite/wasm/` by release.yml (cargo build --target wasm32-unknown-unknown + wasm-bindgen --target web). The browser fetches only static files: pkg/*, snapshot/MANIFEST, and the files in snapshot/files.json — then computes locally (verify in DevTools > Network: no API calls; nhtsa DISTRIBUTION.md verification pattern). Outputs must be tested against the native CLI on the same snapshot before deploy (nhtsa did: 3 worked examples).


For this pack the demo (web/) currently answers from the canonical TSV while the .ccol/WASM reader cost is re-measured on tiny sources (Q4) — the no-API-call contract is identical.

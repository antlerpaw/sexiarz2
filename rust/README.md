# Rust/WASM
`cargo build --release --target wasm32-unknown-unknown` -> `rizz.wasm` (511 B).
Exports: demot_index(seed,len), rizz_score(hits,season), checksum_byte(acc,b).
Player uses WASM when available, identical-purpose JS fallback otherwise.

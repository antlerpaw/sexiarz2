# Rust/WASM
`cargo build --release --target wasm32-unknown-unknown` -> `rizz.wasm` (587 B, demot_index+rizz_score+checksum_byte+radio_pick).
Exports: demot_index(seed,len), rizz_score(hits,season), checksum_byte(acc,b).
Player uses WASM when available, identical-purpose JS fallback otherwise.

# Rust/WASM core

`cargo build --release --target wasm32-unknown-unknown` -> `rizz.wasm` (~24KB, opt-z).

47 exports: ALL pure logic of Sexiarz2. JS keeps only DOM/WebAudio/localStorage glue + identical fallback.

- picks/nav: demot_index, radio_pick, shuffle_avoid, wrap/clamp/cycle, swipe_dir, progress
- search/filter: buf_ptr/buf_cap/search_match (UTF-8 buffer), demot_match, kind_match
- stamps: stamp_add/has/count (13-bit Music Pass mask), tier_code, plural_code, face_code, bloom, remaining
- cloud/tools: cloud_phase/done, hold_active, fit_scale_milli, center_offset
- radio: viz_bar/gold, elapsed_pct, drum_voice, tom_freq, root_index, step/track timing, vol_gain
- XM: row_dur, rate_milli, gain_milli, vol_column, break_row, note_off, loop_on, delta8

Loader (shared glue in build.py): plain fetch then `?v=7` cache-reload, magic-byte check,
diag codes in engine line, honest JS fallback. Phone WASM unverified until Lena retest.

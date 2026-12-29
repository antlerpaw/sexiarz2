// Rizzrywka Rust/WASM core: deterministic demot pick + rizz score. No deps.
#[no_mangle] pub extern "C" fn demot_index(seed:u32,len:u32)->u32{
 if len==0{return 0} let mut x=seed^0x9e3779b9; x^=x<<13; x^=x>>17; x^=x<<5; x%len }
#[no_mangle] pub extern "C" fn rizz_score(hits:u32,season:u32)->u32{
 let base=hits.saturating_mul(12).saturating_add(season*7); if base>100{100}else{base} }
#[no_mangle] pub extern "C" fn checksum_byte(acc:u32,b:u32)->u32{ acc.rotate_left(5)^b.wrapping_mul(16777619) }
#[no_mangle] pub extern "C" fn radio_pick(seed:u32,len:u32)->u32{
 if len==0{return 0} let mut x=seed^0x85ebca6b; x^=x<<13; x^=x>>17; x^=x<<5; x%len }

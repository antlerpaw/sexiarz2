// Sexiarz2 Rust/WASM core: ALL pure logic (no DOM). JS = DOM/WebAudio glue + identical fallback.
// Search/filter via static buffer: JS writes UTF-8 haystack then needle, calls search_match.
static mut BUF:[u8;8192]=[0;8192];
#[no_mangle] pub extern "C" fn buf_ptr()->*mut u8{unsafe{BUF.as_mut_ptr()}}
#[no_mangle] pub extern "C" fn buf_cap()->u32{8192}
fn xorshift(mut x:u32)->u32{x^=x<<13;x^=x>>17;x^=x<<5;x}
#[no_mangle] pub extern "C" fn demot_index(seed:u32,len:u32)->u32{if len==0{0}else{xorshift(seed^0x9e3779b9)%len}}
#[no_mangle] pub extern "C" fn radio_pick(seed:u32,len:u32)->u32{if len==0{0}else{xorshift(seed^0x85ebca6b)%len}}
#[no_mangle] pub extern "C" fn shuffle_avoid(seed:u32,len:u32,cur:u32)->u32{if len<=1{0}else{let j=radio_pick(seed,len);if j==cur{(j+1)%len}else{j}}}
#[no_mangle] pub extern "C" fn rizz_score(hits:u32,season:u32)->u32{let b=hits.saturating_mul(12).saturating_add(season*7);if b>100{100}else{b}}
#[no_mangle] pub extern "C" fn checksum_byte(acc:u32,b:u32)->u32{acc.rotate_left(5)^b.wrapping_mul(16777619)}
#[no_mangle] pub extern "C" fn wrap_index(cur:i32,delta:i32,len:u32)->u32{if len==0{0}else{(cur+delta).rem_euclid(len as i32) as u32}}
#[no_mangle] pub extern "C" fn clamp_index(cur:u32,len:u32)->u32{if len==0{0}else if cur>=len{len-1}else{cur}}
#[no_mangle] pub extern "C" fn cycle_next(cur:u32,len:u32)->u32{if len==0{0}else{(cur+1)%len}}
#[no_mangle] pub extern "C" fn swipe_dir(dx:i32)->i32{if dx>40{-1}else if dx< -40{1}else{0}}
#[no_mangle] pub extern "C" fn progress_pct(pos:u32,len:u32)->u32{if len==0{0}else{((pos as u64*100)/(len as u64)) as u32}}
#[no_mangle] pub extern "C" fn progress_value(pos:u32)->u32{pos+1}
// substring search in BUF: haystack[0..hlen], needle[hlen..hlen+nlen]; both pre-lowercased by JS glue
#[no_mangle] pub extern "C" fn search_match(hlen:u32,nlen:u32)->u32{
 if nlen==0{return 1} if hlen+nlen>8192||nlen>hlen{return 0}
 unsafe{let h=&BUF[..hlen as usize];let n=&BUF[hlen as usize..(hlen+nlen) as usize];
 for i in 0..=(hlen-nlen)as usize{if &h[i..i+nlen as usize]==n{return 1}}0}}
#[no_mangle] pub extern "C" fn demot_match(season:u32,want:u32,search_ok:u32)->u32{if (want==0||season==want)&&search_ok>0{1}else{0}}
#[no_mangle] pub extern "C" fn kind_match(filter:u32,kind:u32)->u32{if filter==0||filter==kind{1}else{0}} // 0 all 1 drum 2 ogg 3 synth 4 xm
// Music Pass: stamp mask over 13 tracks
#[no_mangle] pub extern "C" fn stamp_add(mask:u32,idx:u32)->u32{if idx<32{mask|(1u32<<idx)}else{mask}}
#[no_mangle] pub extern "C" fn stamp_has(mask:u32,idx:u32)->u32{if idx<32&&(mask>>idx)&1==1{1}else{0}}
#[no_mangle] pub extern "C" fn stamp_count(mask:u32)->u32{mask.count_ones()}
#[no_mangle] pub extern "C" fn tier_code(n:u32)->u32{if n>=13{3}else if n>=7{2}else if n>=3{1}else{0}}
#[no_mangle] pub extern "C" fn plural_code(n:u32)->u32{if n==1{0}else if (2..=4).contains(&(n%10))&&!(12..=14).contains(&(n%100)){1}else{2}} // uderzenie/uderzenia/uderzen
#[no_mangle] pub extern "C" fn face_code(hits:u32)->u32{if hits>=8{3}else if hits>=4{2}else if hits>=1{1}else{0}}
#[no_mangle] pub extern "C" fn bloom_count(hits:u32)->u32{if hits>12{12}else{hits}}
#[no_mangle] pub extern "C" fn remaining(hits:u32,goal:u32)->u32{goal.saturating_sub(hits)}
#[no_mangle] pub extern "C" fn cloud_phase(n:u32)->u32{if n>=10{3}else if n>=7{2}else if n>=4{1}else{0}}
#[no_mangle] pub extern "C" fn cloud_done(n:u32)->u32{if n>=10{1}else{0}}
#[no_mangle] pub extern "C" fn hold_active(now_ms:u32,hold_until_ms:u32)->u32{if now_ms>=hold_until_ms{1}else{0}}
// radio viz bars (deterministic, mirrors former JS sine-ish shape with integer wave)
#[no_mangle] pub extern "C" fn viz_bar(t_ms:u32,n:u32,playing:u32)->u32{
 if playing==0{return 18+(n*13)%22}
 let ph=((t_ms/28+n*57)%628) as f32/100.0;let s=ph.sin().abs();
 30+(s*(90+((n*37)%50))as f32)as u32}
#[no_mangle] pub extern "C" fn viz_is_gold(n:u32)->u32{if n%3==0{1}else{0}}
#[no_mangle] pub extern "C" fn elapsed_pct(now_ms:u32,start_ms:u32,dur_ms:u32)->u32{if dur_ms==0{0}else{let e=now_ms.saturating_sub(start_ms)as u64;let p=e*100/dur_ms as u64;if p>100{100}else{p as u32}}}
// drum synth pattern logic: char codes k/s/h/O/t/T/. -> voice bitmask kick1 snare2 hat4 openhat8 tom16 bigtom32
#[no_mangle] pub extern "C" fn drum_voice(code:u32)->u32{match code{107=>1,115=>2,104=>4,79=>12,116=>16,84=>48,_=>0}}
#[no_mangle] pub extern "C" fn tom_freq(step:u32,big:u32)->u32{let base=[196,165,131,98][((step/16)%4)as usize];if big>0{base*3/2}else{base}}
#[no_mangle] pub extern "C" fn root_index(step:u32)->u32{(step/16)%4}
#[no_mangle] pub extern "C" fn step_time_ms(step:u32,step_ms:u32)->u32{step*step_ms}
#[no_mangle] pub extern "C" fn track_dur_ms(steps:u32,step_ms:u32)->u32{steps*step_ms}
#[no_mangle] pub extern "C" fn vol_gain_milli(vol:u32,div:u32)->u32{if div==0{0}else{vol*1000/div}}
// XM tracker pure math
#[no_mangle] pub extern "C" fn xm_row_dur_ms(tempo:u32,bpm:u32)->u32{if bpm==0{0}else{tempo*2500/bpm}}
#[no_mangle] pub extern "C" fn xm_rate_milli(note:i32,rel:i32,ft:i32)->u32{let semis=(note-49+rel)as f32+ft as f32/128.0;(1000.0*(2f32).powf(semis/12.0))as u32}
#[no_mangle] pub extern "C" fn xm_gain_milli(chan_vol:u32,smp_vol:u32)->u32{chan_vol*smp_vol*2400/(64*64)}
#[no_mangle] pub extern "C" fn xm_vol_column(v:u32)->i32{if (0x10..=0x50).contains(&v){(v-0x10)as i32}else{-1}}
#[no_mangle] pub extern "C" fn xm_break_row(fxp:u32)->u32{(fxp>>4)*10+(fxp&15)}
#[no_mangle] pub extern "C" fn xm_is_note_off(note:u32)->u32{if note==97{1}else{0}}
#[no_mangle] pub extern "C" fn xm_loop_on(typ:u32)->u32{if typ&3>0{1}else{0}}
// in-place 8-bit delta decode over BUF[0..len], returns checksum-ish sum for proof
#[no_mangle] pub extern "C" fn xm_delta8(len:u32)->u32{let mut acc:u8=0;let mut sum:u32=0;unsafe{for i in 0..(len.min(8192)as usize){acc=acc.wrapping_add(BUF[i]);BUF[i]=acc;sum=sum.wrapping_add(acc as u32)}}sum}
// kintsugi geometry
#[no_mangle] pub extern "C" fn fit_scale_milli(w:u32,h:u32,max_w:u32,max_h:u32)->u32{if w==0||h==0{0}else{let a=max_w*1000/w;let b=max_h*1000/h;if a<b{a}else{b}}}
#[no_mangle] pub extern "C" fn center_offset(canvas:u32,scaled:u32)->i32{(canvas as i32-scaled as i32)/2}

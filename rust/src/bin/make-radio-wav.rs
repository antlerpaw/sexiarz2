// Eryksiu original Sex Radio drum tracks, generated in Rust (zero deps).
// Visual-kei drummer style: double kick, tom fills, roses. Original patterns,
// not a copy of any band. Writes 22050Hz mono 16-bit WAV into radio/.
use std::fs::File;
use std::io::Write;
const SR: u32 = 22050;
struct Track { file: &'static str, bpm: f32, kick: &'static str, snare: &'static str, hat: &'static str, tom: &'static str, roots: [f32; 4] }
fn add(buf: &mut [f32], start: usize, dur: f32, mut f: impl FnMut(f32) -> f32) {
    let n = (dur * SR as f32) as usize;
    for i in 0..n { if start + i < buf.len() { buf[start + i] += f(i as f32 / SR as f32); } }
}
fn noise(seed: &mut u32) -> f32 { *seed = seed.wrapping_mul(1103515245).wrapping_add(12345); ((*seed >> 16) & 0x7fff) as f32 / 16384.0 - 1.0 }
fn render(t: &Track) -> Vec<u8> {
    let step = 60.0 / t.bpm / 4.0; let steps = 128usize; // pattern x2
    let mut buf = vec![0f32; ((steps as f32 * step + 0.4) * SR as f32) as usize];
    let mut seed = 2077u32;
    for s in 0..steps {
        let at = (s as f32 * step * SR as f32) as usize; let p = s % 64;
        let ch = |pat: &str| pat.as_bytes()[p] as char;
        if ch(t.kick) == 'k' { add(&mut buf, at, 0.22, |x| (6.283 * (55.0 * x + 90.0 * (1.0 - (-x * 30.0).exp()) / 30.0)).sin() * (-x * 14.0).exp() * 0.95); }
        if ch(t.snare) == 's' { let mut sd = seed + s as u32 * 977; add(&mut buf, at, 0.16, |x| (noise(&mut sd) * 0.55 + (6.283 * 190.0 * x).sin() * 0.3) * (-x * 22.0).exp()); }
        if ch(t.hat) != '.' { let open = ch(t.hat) == 'O'; let mut sd = seed + s as u32 * 131; let mut prev = 0.0;
            add(&mut buf, at, if open { 0.35 } else { 0.05 }, |x| { let n = noise(&mut sd); let hp = n - prev; prev = n; hp * 0.22 * (-x * if open { 9.0 } else { 70.0 }).exp() }); }
        if ch(t.tom) != '.' { let f = [196.0, 165.0, 131.0, 98.0][(p / 16) % 4] * if ch(t.tom) == 'T' { 1.5 } else { 1.0 };
            add(&mut buf, at, 0.3, |x| (6.283 * f * x).sin() * (-x * 10.0).exp() * 0.7); }
        if s % 2 == 0 { let root = t.roots[(p / 16) % 4];
            add(&mut buf, at, step * 1.9, |x| ((6.283 * root * x).sin() * 0.32 + (6.283 * root * 2.0 * x).sin() * 0.12) * (-x * 6.0).exp()); }
        seed = seed.wrapping_add(1);
    }
    let mut out = Vec::new(); let data = (buf.len() * 2) as u32;
    out.extend(b"RIFF"); out.extend((36 + data).to_le_bytes()); out.extend(b"WAVEfmt ");
    out.extend(16u32.to_le_bytes()); out.extend(1u16.to_le_bytes()); out.extend(1u16.to_le_bytes());
    out.extend(SR.to_le_bytes()); out.extend((SR * 2).to_le_bytes()); out.extend(2u16.to_le_bytes()); out.extend(16u16.to_le_bytes());
    out.extend(b"data"); out.extend(data.to_le_bytes());
    for v in buf { out.extend(((v.clamp(-1.0, 1.0) * 32767.0) as i16).to_le_bytes()); }
    out
}
fn main() {
    let tracks = [
        Track { file: "radio/eryksiu-rose-double-kick.wav", bpm: 172.0,
            kick: "k.k.k.kk.k.k.kkkk.k.k.kk.k.k.kkkk.k.k.kk.k.k.kkkkkkkkkkkkkkkk...",
            snare: "....s.......s.......s.......s.......s.......s.......s.......s...",
            hat: "h.h.h.hOh.h.h.h.h.h.h.hOh.h.h.h.h.h.h.hOh.h.h.h.hOhOhOhOhOhOhOhh",
            tom: "........................................................ttttTTTT",
            roots: [73.42, 58.27, 87.31, 65.41] },
        Track { file: "radio/eryksiu-teased-red-tom-fill.wav", bpm: 150.0,
            kick: "k.....k.k.......k.....k...k.....k.....k.k.......k.k...k.k.k.k.k.",
            snare: "....s.......s.......s.......s.......s.......s.......s.......s...",
            hat: "hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh",
            tom: "..............t...............tt..............ttt....ttttTTTTtt.",
            roots: [82.41, 65.41, 98.0, 73.42] },
        Track { file: "radio/eryksiu-velvet-rose-half-time.wav", bpm: 138.0,
            kick: "k.........k.....k.......k.......k.........k.....k...k...k.......",
            snare: "........s...............s...............s...............s.......",
            hat: "h.h.h.h.h.h.h.O.h.h.h.h.h.h.h.O.h.h.h.h.h.h.h.O.h.h.O.h.O.h.O.hh",
            tom: "....................................................t...t...ttTT",
            roots: [65.41, 49.0, 58.27, 73.42] },
    ];
    for t in &tracks { let wav = render(t); File::create(t.file).unwrap().write_all(&wav).unwrap();
        println!("ok {} {} bytes", t.file, wav.len()); }
}

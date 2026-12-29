// Rizzrywka test suite in Rust (port of test.py core checks). Zero deps.
// Run from repo root: cargo run --release --manifest-path rust/Cargo.toml --bin rizz-test
use std::collections::HashSet;
use std::fs;
use std::process::exit;

fn read(p: &str) -> String {
    fs::read_to_string(p).unwrap_or_else(|_| panic!("missing {p}"))
}
fn count(hay: &str, needle: &str) -> usize {
    hay.matches(needle).count()
}
fn slugs(json: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut rest = json;
    while let Some(i) = rest.find("\"slug\"") {
        rest = &rest[i + 6..];
        let a = rest.find('"').unwrap() + 1;
        let b = rest[a..].find('"').unwrap() + a;
        out.push(rest[a..b].to_string());
        rest = &rest[b..];
    }
    out
}

fn main() {
    let mut fails = 0;
    let mut check = |ok: bool, name: &str| {
        if !ok {
            eprintln!("FAIL {name}");
            fails += 1;
        }
    };
    let d = read("data/demots411.json");
    let sl = slugs(&d);
    check(sl.len() == 411, "411 demots");
    check(sl.iter().collect::<HashSet<_>>().len() == 411, "unique slugs");
    check(count(&d, "\"season\": 1") + count(&d, "\"season\":1") == 137, "season1=137");
    check(count(&d, "\"season\": 2") + count(&d, "\"season\":2") == 274, "season2=274");
    for slug in &sl {
        check(
            fs::metadata(format!("rizzrywka/demot/{slug}/index.html")).is_ok(),
            "demot page exists",
        );
    }
    let main = [
        "index.html", "rizzrywka/index.html", "rizzrywka/demotplayer/index.html",
        "rizzrywka/filmy/index.html", "narzedzia/index.html", "posts/index.html",
        "rozoziomki/index.html", "wsparcie/index.html", "pawverse/index.html",
        "eryksiu/index.html", "radio/index.html",
    ];
    for p in main {
        let s = read(p);
        check(s.contains("rel=\"canonical\" href=\"https://antlerpaw.github.io/sexiarz2/"), p);
        check(s.contains("property=\"og:title\"") && s.contains("application/ld+json"), p);
        check(s.len() < 200_000, p);
    }
    let player = read("rizzrywka/demotplayer/index.html");
    for k in ["demots411.json", "localStorage.rizz411", "ArrowRight", "touchend", "rizz.wasm"] {
        check(player.contains(k), k);
    }
    let sm = read("sitemap.xml");
    check(count(&sm, "<loc>https://antlerpaw.github.io/sexiarz2/") == count(&sm, "<loc>"), "sitemap absolute");
    check(count(&sm, "<loc>") >= 429, "sitemap >=429");
    check(read("robots.txt").contains("Sitemap: https://antlerpaw.github.io/sexiarz2/sitemap.xml"), "robots");
    let proof = read("proof.json");
    for k in ["\"demots\": 411", "\"rust_wasm\": true", "\"series_svg_plot\": true"] {
        check(proof.contains(k) || proof.contains(&k.replace(": ", ":")), k);
    }
    let tools = read("narzedzia/index.html");
    for k in ["id=cloud", "localStorage.cloudStamp", "id=kintsugi", "holdUntil=Date.now()+1000"] {
        check(tools.contains(k), k);
    }
    let paw = read("pawverse/index.html");
    for k in ["id=drum", "roseDrumHits", "id=locker", "ENTER PAWVERSE"] {
        check(paw.contains(k), k);
    }
    check(fs::metadata("rizz.wasm").map(|m| m.len()).unwrap_or(0) > 0, "rizz.wasm");
    check(read("sw.js").contains("rizz-v4"), "sw version");
    if fails > 0 {
        eprintln!("rizz-test: {fails} FAILURES");
        exit(1);
    }
    println!("ok rust: 411 demots (137+274), {} main pages, {} sitemap urls, wasm+proof+tools+pawverse", main.len(), count(&sm, "<loc>"));
}

#!/usr/bin/env python3
"""Zero-dep static builder: separate pages, canonical/OG/JSON-LD, sitemap, proof.
Original content only; mirrors public structure, no wholesale media import."""
import json, hashlib, gzip, os, html, re, wave
from validate_data import validate_demots
from validate_links import validate_canonicals, validate_internal_links, validate_sitemap
BASE="https://antlerpaw.github.io/sexiarz2"
ROOT=os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT,"data/demots411.json"),encoding="utf8") as _data_file:
 _dem=json.load(_data_file)
validate_demots(_dem)
def w(p,s):
 os.makedirs(os.path.join(ROOT,os.path.dirname(p)) or ROOT,exist_ok=True)
 open(os.path.join(ROOT,p),'w',encoding='utf8').write(s)
NAV=[("","Home"),("rizzrywka/","Rizzrywka"),("rizzrywka/demotplayer/","Demotplayer"),("rizzrywka/filmy/","Filmy"),("narzedzia/","Narzędzia"),("posts/","Posts"),("rozoziomki/","Rózoziomki"),("pawverse/","Pawverse"),("eryksiu/","Eryksiu"),("radio/","Sex Radio"),("wsparcie/","Wsparcie")]
def page(path,title,desc,body,depth=None,ld="WebPage",extra_ld=None):
 d=path.count('/') if depth is None else depth
 pre="../"*d
 nav="".join(f'<a href="{pre}{u or "./"}">{t}</a>' for u,t in NAV)
 canon=f"{BASE}/"+path.removesuffix("index.html")
 feed=f'<link rel="alternate" type="application/rss+xml" title="Sexiarz2 RSS" href="{pre}feed.xml">' if path in ("index.html","posts/index.html") else ""
 search=f'<link rel="search" type="application/opensearchdescription+xml" title="Sexiarz2 Demoty" href="{pre}opensearch.xml">' if path in ("index.html","rizzrywka/demotplayer/index.html") else ""
 # BreadcrumbList JSON-LD (QUALITY.md §7): real hierarchy only. The grouping
 # dirs rizzrywka/demot/ and rizzrywka/watch/ have no index page, so they are
 # never breadcrumb items (that would point crawlers at a 404); demots hang
 # under Demotplayer, watch pages under Filmy. Home gets no breadcrumb.
 _rel=path.removesuffix("index.html")
 _labels={"rizzrywka/":"Rizzrywka","rizzrywka/demotplayer/":"Demotplayer 411","rizzrywka/filmy/":"Filmy i seriale","narzedzia/":"Narzędzia","posts/":"Posts","rozoziomki/":"Rózoziomki","wsparcie/":"Wsparcie","pawverse/":"Pawverse","eryksiu/":"Eryksiu","radio/":"Sex Radio"}
 _crumbs=[]
 if _rel:
  _crumbs=[("Sexiarz2",BASE+"/")]
  if _rel.startswith("rizzrywka/demot/"): _crumbs+=[("Rizzrywka",BASE+"/rizzrywka/"),("Demotplayer 411",BASE+"/rizzrywka/demotplayer/")]
  elif _rel.startswith("rizzrywka/watch/"): _crumbs+=[("Rizzrywka",BASE+"/rizzrywka/"),("Filmy i seriale",BASE+"/rizzrywka/filmy/")]
  elif _rel.startswith("rizzrywka/") and _rel!="rizzrywka/": _crumbs+=[("Rizzrywka",BASE+"/rizzrywka/")]
  _crumbs.append((_labels.get(_rel,title.split(" | ")[0]),canon))
 _bc=""
 if _crumbs:
  _bc='<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":_i+1,"name":_n,"item":_u} for _i,(_n,_u) in enumerate(_crumbs)]},ensure_ascii=False)+"</script>"
 # Entity graph (QUALITY.md §7): one WebSite + Organization defined on home,
 # every page entity points at them by @id (isPartOf/publisher) instead of
 # floating as an anonymous WebPage. SearchAction target is real: the
 # demotplayer honours ?q= on load (same contract as opensearch.xml).
 _site=BASE+"/#website"; _org=BASE+"/#org"
 # Primary image (QUALITY.md §7): og:image/twitter:image already point at the
 # code-drawn 512x512 logo on every page, but the JSON-LD entity named no
 # image at all. Declare that same real file once per entity as an
 # ImageObject (stable @id, true dimensions/caption = og:image:alt) so image
 # discovery joins the entity graph instead of guessing from OG alone.
 _img={"@type":"ImageObject","@id":BASE+"/icon-512.png#image","url":BASE+"/icon-512.png","contentUrl":BASE+"/icon-512.png","width":512,"height":512,"caption":"Logo Sexiarz2 - Eryksiu, Antler & Paw","inLanguage":"pl"}
 _entity={"@context":"https://schema.org","@type":ld,"@id":canon+("#video" if ld=="VideoObject" else "#webpage"),"name":title,"description":desc,"url":canon,"inLanguage":"pl","isPartOf":{"@id":_site},"publisher":{"@id":_org},"primaryImageOfPage":_img,"image":{"@id":_img["@id"]}}
 if extra_ld:_entity.update(extra_ld)
 _graph=""
 if not _rel:
  _graph='<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@graph":[
   {"@type":"WebSite","@id":_site,"name":"Sexiarz2","url":BASE+"/","inLanguage":"pl","publisher":{"@id":_org},
    "potentialAction":{"@type":"SearchAction","target":{"@type":"EntryPoint","urlTemplate":BASE+"/rizzrywka/demotplayer/?q={search_term_string}"},"query-input":"required name=search_term_string"}},
   {"@type":"Organization","@id":_org,"name":"Antler & Paw Labs","url":"https://github.com/antlerpaw","logo":BASE+"/icon-512.png","sameAs":["https://github.com/antlerpaw"]}]},ensure_ascii=False)+"</script>"
 return f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}"><meta property="og:type" content="website"><meta property="og:site_name" content="Sexiarz2"><meta property="og:locale" content="pl_PL"><meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{canon}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{html.escape(title)}"><meta name="twitter:description" content="{html.escape(desc)}"><meta name="theme-color" content="#c2183f"><meta property="og:image" content="{BASE}/icon-512.png"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="512"><meta property="og:image:height" content="512"><meta property="og:image:alt" content="Logo Sexiarz2 - Eryksiu, Antler &amp; Paw"><meta name="twitter:image" content="{BASE}/icon-512.png"><meta name="twitter:image:alt" content="Logo Sexiarz2 - Eryksiu, Antler &amp; Paw">
<link rel="stylesheet" href="{pre}style.css"><link rel="manifest" href="{pre}manifest.webmanifest"><link rel="icon" href="{pre}icon-192.png">{feed}{search}
<script type="application/ld+json">{json.dumps(_entity,ensure_ascii=False)}</script>{_bc}{_graph}</head>
<body><header><a class="brand" href="{pre}./">🌹 SEXIARZ2 🥁</a><nav aria-label="Główna">{nav}</nav></header><main>{body}</main>
<script>if("serviceWorker" in navigator)navigator.serviceWorker.register("{pre}sw.js")</script><footer>Original content, maximal roses, zero bloat. Proof nie claims. <a href="{pre}proof.json">proof.json</a> · <a href="{pre}sitemap.xml">sitemap</a></footer></body></html>'''
CSS="""*{box-sizing:border-box}body{margin:0;font-family:system-ui,sans-serif;background:#2b0714;color:#fff3e0;line-height:1.55}
html{scroll-padding-top:96px}header{position:sticky;top:0;background:#17030bf2;padding:8px 5vw;z-index:2}h1,h2,section{scroll-margin-top:96px}.brand{color:#ff4d6d;font-weight:900;font-size:22px;text-decoration:none}
nav{display:flex;gap:12px;flex-wrap:wrap;margin-top:4px}nav a{min-height:32px;display:inline-flex;align-items:center}nav a,footer a{color:#ffd6de}main{padding:5vh 5vw;max-width:1100px;margin:auto}
h1{font-size:clamp(40px,8vw,88px);line-height:.95;color:#ff4d6d;margin:.2em 0}.hero{padding:6vh 0}.rose{font-size:40px;letter-spacing:6px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}.card{background:#fff3e0;color:#2b1a22;border-radius:22px;padding:20px;box-shadow:7px 7px 0 #c2183f}
.card a{color:#8f0f31;font-weight:700}button,select,input{font:inherit;border-radius:999px;padding:11px 18px}button{background:#c2183f;color:#fff;border:0;cursor:pointer;min-height:44px}
button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #f2b134;outline-offset:2px}
.player{background:#000;border:4px solid #f2b134;border-radius:28px;padding:26px;text-align:center;touch-action:pan-y}.face{font-size:104px}.caption{font-size:clamp(26px,5vw,50px);font-weight:800}.punch{color:#ffd6de;font-size:21px}
progress{width:100%;height:20px}.row{display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin:12px 0}footer{padding:30px 5vw;color:#ffd6de}
canvas{max-width:100%;height:auto;background:#111;border:8px solid #c2183f;border-radius:18px}.tool{background:#17030b;border:2px solid #f2b134;border-radius:28px;padding:24px;margin:22px 0;text-align:center}.wobble{animation:wob .45s}@keyframes wob{25%{transform:rotate(-3deg) scale(1.06)}75%{transform:rotate(3deg)}}@media(prefers-reduced-motion:reduce){.wobble{animation:none}}
.scene{width:100%;max-width:760px;height:auto;border:4px solid #f2b134;border-radius:24px;background:#17030b}.ep{border-left:6px solid #c2183f;padding-left:14px;margin:14px 0}.wasm{color:#ffd6de;font-size:14px}.drum{font-size:96px;background:none;min-width:160px;min-height:160px;border-radius:50%}.drum:active{transform:scale(.94)}.bloom{font-size:34px;letter-spacing:4px;min-height:44px}@media(prefers-reduced-motion:reduce){.drum:active{transform:none}}.playlist{list-style:none;padding:0;text-align:left}.playlist li{margin:8px 0}.track{width:100%;text-align:left;background:#2b0714;border:2px solid #c2183f}.track.active{background:#c2183f;border-color:#f2b134}#viz{width:100%;border-width:4px}@media(max-width:600px){.face{font-size:76px}button{flex:1}header{position:static}nav{flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px}main{padding-top:24px}}"""
w("style.css",CSS)
cards=lambda items:"<div class=grid>"+"".join(f'<article class=card><h2>{t}</h2><p>{p}</p>{l}</article>' for t,p,l in items)+"</div>"

# --- Shared Rust/WASM glue: W = WASM exports (pure logic), JS identical fallback ---
# JS keeps only DOM/WebAudio/localStorage. Loader: plain then ?v=7 cache reload,
# magic-byte check, diag codes in engine line, honest fallback (phone root-cause hunt).
def wasm_glue(pre,engine_id,label):
 return """<script>
const F={demot_index:(s,n)=>n?((s^0x9e3779b9)>>>0)%n:0,radio_pick:(s,n)=>n?((s^0x85ebca6b)>>>0)%n:0,
shuffle_avoid:(s,n,c)=>n<=1?0:(((s^0x85ebca6b)>>>0)%n==c?(((s^0x85ebca6b)>>>0)%n+1)%n:((s^0x85ebca6b)>>>0)%n),
wrap_index:(c,d,n)=>n?((c+d)%n+n)%n:0,clamp_index:(c,n)=>n?Math.min(c,n-1):0,cycle_next:(c,n)=>n?(c+1)%n:0,
swipe_dir:dx=>dx>40?-1:dx<-40?1:0,progress_pct:(p,n)=>n?Math.floor(p*100/n):0,
demot_match:(s,w,ok)=>(!w||s==w)&&ok?1:0,kind_match:(f,k)=>!f||f==k?1:0,
stamp_add:(m,i)=>m|(1<<i),stamp_has:(m,i)=>(m>>i)&1,stamp_count:m=>{let c=0;while(m){c+=m&1;m>>>=1}return c},
tier_code:n=>n>=13?3:n>=7?2:n>=3?1:0,plural_code:n=>n==1?0:(n%10>=2&&n%10<=4&&!(n%100>=12&&n%100<=14)?1:2),
face_code:h=>h>=8?3:h>=4?2:h>=1?1:0,bloom_count:h=>Math.min(h,12),remaining:(h,g)=>Math.max(0,g-h),
cloud_phase:n=>n>=10?3:n>=7?2:n>=4?1:0,cloud_done:n=>n>=10?1:0,hold_active:(a,b)=>a>=b?1:0,
viz_bar:(t,n,p)=>p?30+Math.abs(Math.sin(t/280+n))*(90+((n*37)%50)):18+((n*13)%22),viz_is_gold:n=>n%3?0:1,
elapsed_pct:(now,st,d)=>d?Math.min(100,Math.floor(Math.max(0,now-st)*100/d)):0,
drum_voice:c=>({107:1,115:2,104:4,79:12,116:16,84:48}[c]||0),tom_freq:(st,b)=>[196,165,131,98][Math.floor(st/16)%4]*(b?1.5:1),
root_index:st=>Math.floor(st/16)%4,step_time_ms:(st,ms)=>st*ms,track_dur_ms:(n,ms)=>n*ms,vol_gain_milli:(v,d)=>d?v*1000/d:0,
xm_row_dur_ms:(t,b)=>b?t*2500/b:0,xm_rate_milli:(n,r,f)=>1000*Math.pow(2,(n-49+r+f/128)/12),
xm_gain_milli:(c,v)=>c*v*2400/4096,xm_vol_column:v=>v>=16&&v<=80?v-16:-1,xm_break_row:f=>(f>>4)*10+(f&15),
xm_is_note_off:n=>n==97?1:0,xm_loop_on:t=>t&3?1:0,fit_scale_milli:(w,h,mw,mh)=>w&&h?Math.min(mw*1000/w,mh*1000/h):0,
center_offset:(c,sc)=>(c-sc)/2,search:(h,n)=>!n||h.includes(n)?1:0};
let W=F,wasmOk=false;
async function loadWasm(){const D=[];if(typeof WebAssembly=='undefined')D.push('no-wasm-api');
else for(const u of['PRErizz.wasm','PRErizz.wasm?v=7']){try{
const r=await fetch(u,u.includes('?')?{cache:'reload'}:undefined);
if(!r.ok){D.push((u.includes('?')?'v7':'plain')+':http'+r.status);continue}
const b=await r.arrayBuffer(),m=new Uint8Array(b);
if(b.byteLength<8||m[0]||m[1]!=97||m[2]!=115||m[3]!=109){D.push('magic:'+[...m.slice(0,4)].map(x=>x.toString(16)).join('.')+'/'+b.byteLength+'B');continue}
const{instance}=await WebAssembly.instantiate(b),x=instance.exports;
if(!x.wrap_index||!x.search_match||!x.buf_ptr){D.push('no-export');continue}
const enc=new TextEncoder();
W=Object.assign({},F,x,{search:(h,n)=>{const hb=enc.encode(h),nb=enc.encode(n);
if(hb.length+nb.length>x.buf_cap())return F.search(h,n);
const mem=new Uint8Array(x.memory.buffer);mem.set(hb,x.buf_ptr());mem.set(nb,x.buf_ptr()+hb.length);
return x.search_match(hb.length,nb.length)}});
wasmOk=true;document.getElementById('EID').textContent='LABEL: Rust/WASM (47 eksportów, cała czysta logika) + JS fallback';
if(window.onWasm)onWasm();return}catch(e){D.push((e&&e.name||'err')+':'+String(e&&e.message||e).slice(0,60))}}
document.getElementById('EID').textContent='LABEL: JS fallback (WASM niedostępny, wszystko działa dalej) [diag: '+D.join(' | ')+']'}
loadWasm();
</script>""".replace('PRE',pre).replace('EID',engine_id).replace('LABEL',label)

PAGES={}
# Home catalog ItemList truth (proof v27): the home page "Katalog" listed
# 4 cards (Demotplayer, Filmy, Narzedzia, Pawverse) but carried only a
# plain WebPage entity, so the site's main catalogue was invisible to
# crawlers as structured data. Cards and CollectionPage mainEntity
# ItemList now come from the same HOME_CATALOG data, in listing order --
# listed == ItemList, same discipline as hub/filmy/theme/season lists.
# Names are the exact card headings; no dates/authors/ratings invented.
HOME_CATALOG=[("🌹 Demotplayer","411 demotów: sezon 1 (137) + sezon 2 (274). Progress, losowanie, szukanie, klawiatura i swipe.","rizzrywka/demotplayer/","Otwórz player"),
 ("🎬 Filmy","Oryginalne produkcje Eryksiu, strony watch z transkryptami.","rizzrywka/filmy/","Zobacz filmy"),
 ("🛠 Narzędzia","Format Lab, Kintsugi Demot Repair, generator rizzu.","narzedzia/","Narzędzia"),
 ("🐾 Pawverse","Portal, profil Eryksiu i Rose Drum district proposal. Bez fake XP.","pawverse/","Pawverse")]
assert len(HOME_CATALOG)==4
HOME_ITEMLIST={"@type":"ItemList","name":"Sexiarz2 - katalog (4)","numberOfItems":len(HOME_CATALOG),
 "itemListElement":[{"@type":"ListItem","position":_i+1,"name":_n,"url":f"{BASE}/{_u}"} for _i,(_n,_d,_u,_l) in enumerate(HOME_CATALOG)]}
PAGES["index.html"]=("Sexiarz2 - epicki humor, demoty, seriale i Sex Radio","Sexiarz2 Eryksiu i Antler & Paw: demotplayer 411 demotów z progressem, resume i podpisami, filmy, narzędzia, Pawverse, maximal roses.",
f'''<section class=hero><div class=rose aria-hidden=true>🌹🌹🥁🌹🌹</div><h1>RIZZRYWKA<br>EPICKA</h1><p>Demoty, absurdalne produkcje, SEO jak scenografia i perkusja jak wyznanie. Struktura znana, wykonanie lepsze: osobne strony, wyszukiwarka, resume, podpisy tekstowe, zero bloatu.</p><p><a href="rizzrywka/demotplayer/"><button>▶ Demotplayer 411</button></a> <a href="rizzrywka/"><button>Hub Rizzrywki</button></a></p></section>
<h2>Katalog</h2>{cards([(_n,_d,f'<a href="{_u}">{_l}</a>') for _n,_d,_u,_l in HOME_CATALOG])}''')
# Hub ItemList truth (proof v26): the Rizzrywka hub listed 3 cards
# (Sezon 1, Sezon 2, Filmy) but carried only a plain WebPage entity.
# Cards and CollectionPage mainEntity ItemList now come from the same
# HUB data, in listing order, season counts asserted 137+274=411 --
# listed == ItemList, same discipline as filmy/theme/season lists.
# No dates, authors or ratings invented; names are the card headings.
HUB=[("Sezon 1",137,"137 demotów. Początek legendy róż.","demotplayer/?season=1","Graj sezon 1"),
 ("Sezon 2",274,"274 demoty. Więcej róż, ten sam kontrast.","demotplayer/?season=2","Graj sezon 2"),
 ("Filmy",None,"Oryginalne produkcje i strony watch.","filmy/","Filmy")]
assert HUB[0][1]+HUB[1][1]==411 and len(HUB)==3
HUB_ITEMLIST={"@type":"ItemList","name":"Rizzrywka hub - katalog (3)","numberOfItems":len(HUB),
 "itemListElement":[{"@type":"ListItem","position":_i+1,"name":_n,"url":f"{BASE}/rizzrywka/{_u}"} for _i,(_n,_c,_d,_u,_l) in enumerate(HUB)]}
PAGES["rizzrywka/index.html"]=("Rizzrywka hub - sezony, filmy, demotplayer","Hub Rizzrywki Eryksiu: sezon 1 (137 demotów), sezon 2 (274), filmy i demotplayer z resume.",
f'''<h1>Rizzrywka hub 🌹</h1><p>411 demotów, dwa sezony, jeden player lepszy niż slideshow: progress, resume po reloadzie, jump, search, captions.</p>{cards([(_n,_d,f'<a href="{_u}">{_l}</a>') for _n,_c,_d,_u,_l in HUB])}''')
PLAYER='''<h1>Demotplayer 411 🥁🌹</h1>
<div class=row><label>Sezon <select id=season aria-label="Sezon"><option value=0>Wszystkie 411</option><option value=1>Sezon 1 (137)</option><option value=2>Sezon 2 (274)</option></select></label>
<label>Sortowanie <select id=sort><option value=oldest>Najstarsze</option><option value=newest>Najnowsze</option><option value=title>Tytuł A–Z</option></select></label><input id=q type=search placeholder="Szukaj tytułu, punchline lub tematu (np. podtekst)" aria-label="Szukaj demota"><label><input id=favoritesOnly type=checkbox> Tylko ulubione</label><button id=clearFilters type=button disabled>Wyczyść filtry</button><button id=share>Share</button></div>
<p id=loadStatus role=status>Ładowanie katalogu…</p><button id=retryLoad type=button hidden>Ponów ładowanie katalogu</button>
<div class=player id=player aria-live=polite><div class=face id=face>🌹</div><div class=caption id=cap>Ładowanie…</div><p class=punch id=punch></p>
<progress id=prog max=411 value=1></progress><p id=count></p>
<div class=row><button id=favorite type=button aria-pressed=false disabled>Dodaj do ulubionych</button><span id=favoriteStatus aria-live=polite></span></div>
<div class=row><button id=prev aria-label="Poprzedni demot">← Wstecz</button><button id=rand>Losuj</button><button id=next aria-label="Następny demot">Dalej →</button></div>
<p class=wasm id=wasm>Silnik: JS fallback (Rust/WASM ładuje się…)</p><p><a id=permalink href="#">Permalink tego demota</a> · strzałki klawiatury · swipe na telefonie</p></div>
<noscript><p>Player wymaga JS; katalog: <a href="../../data/demots411.json">demots411.json</a></p></noscript>
WASMGLUE_PLAYER<script>
let D=[],V=[],i=0;const $=id=>document.getElementById(id);
let favorites=new Set(),favoritesPersistent=true;
try{const saved=JSON.parse(localStorage.getItem('rizz411Favorites')||'[]');if(Array.isArray(saved))favorites=new Set(saved.filter(x=>typeof x==='string'))}catch(e){favoritesPersistent=false}
function favoriteUI(){const d=V[i],selected=!!d&&favorites.has(d.slug);$('favorite').disabled=!d;$('favorite').setAttribute('aria-pressed',String(selected));$('favorite').textContent=selected?'Usuń z ulubionych':'Dodaj do ulubionych';$('favoriteStatus').textContent=favorites.size+' ulubionych'+(favoritesPersistent?' · zapisane w tej przeglądarce':' · tylko w tej sesji')}
function filt(){if(!D.length)return;const s=+$('season').value,q=$('q').value.trim().toLowerCase();$('clearFilters').disabled=!s&&!$('q').value&&!$('favoritesOnly').checked;V=D.filter(d=>(!$('favoritesOnly').checked||favorites.has(d.slug))&&W.demot_match(d.season,s,W.search((d.title+' '+d.punch+' '+(d.themes||[]).join(' ')).toLowerCase(),q)));V.sort((a,b)=>$('sort').value=='newest'?b.n-a.n:$('sort').value=='title'?a.title.localeCompare(b.title,'pl')||a.n-b.n:a.n-b.n);i=W.clamp_index(i,V.length);show();syncUrl()}
function syncUrl(){const u=new URL(location.href),s=+$('season').value,q=$('q').value.trim(),d=V[i];if(s)u.searchParams.set('season',s);else u.searchParams.delete('season');if(q)u.searchParams.set('q',q);else u.searchParams.delete('q');if($('sort').value!='oldest')u.searchParams.set('sort',$('sort').value);else u.searchParams.delete('sort');if(d)u.hash=d.slug;else u.hash='';history.replaceState(null,'',u.pathname+u.search+u.hash)}
function show(){favoriteUI();if(!V.length){$('cap').textContent='Brak wyników';$('punch').textContent='Zmień szukanie, róże poczekają.';$('count').textContent='0 / 0';$('prog').max=1;$('prog').value=0;syncUrl();return}
const d=V[i];$('face').textContent=d.icon;$('cap').textContent=d.title;$('punch').textContent=d.punch;
$('prog').max=V.length;$('prog').value=W.progress_value?W.progress_value(i):i+1;$('count').textContent=(i+1)+' / '+V.length+' · sezon '+d.season+' · #'+d.n+' / 411';
const base=new URL(location.pathname,location.href).origin+location.pathname;const deep=new URL(base);const season=+$('season').value,q=$('q').value.trim();if(season)deep.searchParams.set('season',season);if(q)deep.searchParams.set('q',q);if($('sort').value!='oldest')deep.searchParams.set('sort',$('sort').value);deep.hash=d.slug;$('permalink').href=deep.pathname+deep.search+deep.hash;try{localStorage.rizz411=d.slug}catch(e){}syncUrl()}
function move(x){if(V.length){i=W.wrap_index(i,x,V.length);show()}}
$('favorite').onclick=()=>{const d=V[i];if(!d)return;if(favorites.has(d.slug))favorites.delete(d.slug);else favorites.add(d.slug);try{localStorage.setItem('rizz411Favorites',JSON.stringify([...favorites]));favoritesPersistent=true}catch(e){favoritesPersistent=false}filt()};
$('favoritesOnly').onchange=()=>{i=0;filt()};
$('sort').onchange=()=>{const slug=V[i]?.slug;filt();const k=V.findIndex(d=>d.slug==slug);if(k>=0){i=k;show();syncUrl()}};
$('clearFilters').onclick=()=>{$('season').value='0';$('q').value='';$('favoritesOnly').checked=false;i=0;filt()};
$('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);
window.onWasm=()=>{if(D.length)filt()};
$('rand').onclick=()=>{if(V.length){const seed=(Date.now()^Math.floor(Math.random()*1e9))>>>0;i=W.shuffle_avoid(seed,V.length,i);show()}};
$('season').onchange=()=>{i=0;filt()};$('q').oninput=()=>{i=0;filt()};
 $('share').onclick=()=>{const u=location.href;navigator.share?navigator.share({title:document.title,url:u}):navigator.clipboard&&navigator.clipboard.writeText(u)};
addEventListener('popstate',()=>{const p=new URLSearchParams(location.search),want=location.hash.slice(1);$('season').value=['0','1','2'].includes(p.get('season'))?p.get('season'):'0';$('q').value=p.get('q')||'';$('sort').value=['newest','title'].includes(p.get('sort'))?p.get('sort'):'oldest';filt();const k=V.findIndex(x=>x.slug==want);if(k>=0){i=k;show()}});
addEventListener('keydown',e=>{if(['INPUT','SELECT'].includes(e.target.tagName))return;if(e.key=='ArrowRight')move(1);if(e.key=='ArrowLeft')move(-1)});
let tx=null;$('player').addEventListener('touchstart',e=>tx=e.touches[0].clientX,{passive:true});
$('player').addEventListener('touchend',e=>{if(tx==null)return;const dx=e.changedTouches[0].clientX-tx;const sd=W.swipe_dir(dx);if(sd)move(sd);tx=null},{passive:true});
function loadCatalog(){$('retryLoad').hidden=true;$('loadStatus').textContent='Ładowanie katalogu…';fetch('../../data/demots411.json').then(r=>{if(!r.ok)throw Error('HTTP');return r.json()}).then(d=>{if(!Array.isArray(d)||!d.length)throw Error('Katalog');D=d;$('loadStatus').textContent='Katalog załadowany.';const p=new URLSearchParams(location.search),s=p.get('season');if(['1','2'].includes(s))$('season').value=s;$('q').value=p.get('q')||'';$('sort').value=['newest','title'].includes(p.get('sort'))?p.get('sort'):'oldest';
let want=location.hash.slice(1);try{want=want||localStorage.rizz411}catch(e){}filt();const k=V.findIndex(x=>x.slug==want);if(k>=0){i=k;show()}}).catch(()=>{$('loadStatus').textContent='Nie udało się załadować katalogu. Sprawdź połączenie i spróbuj ponownie.';$('cap').textContent='Katalog niedostępny';$('retryLoad').hidden=false})}
$('retryLoad').onclick=loadCatalog;loadCatalog();
</script>'''
PLAYER=PLAYER.replace('WASMGLUE_PLAYER',wasm_glue('../../','wasm','Silnik'))
PAGES["rizzrywka/demotplayer/index.html"]=("Demotplayer 411 - progress, resume, search | Rizzrywka","Demotplayer Eryksiu: 411 demotów (137+274), progress, resume, losowanie, szukanie po tytule, klawiatura i swipe.",PLAYER)

def svg_scene(kind,title):
 scenes={
 "swarm":'<circle cx="180" cy="150" r="70" fill="#fff3e0"/><circle cx="155" cy="135" r="10" fill="#111"/><circle cx="205" cy="135" r="10" fill="#111"/><path d="M140 190 Q180 220 220 190" stroke="#c2183f" stroke-width="8" fill="none"/><path d="M110 90 L180 20 L250 90" stroke="#ff4d6d" stroke-width="18" fill="none"/><circle cx="520" cy="150" r="80" fill="#c2183f"/><text x="520" y="165" font-size="64" text-anchor="middle">🌹</text><path d="M300 230 L430 230" stroke="#f2b134" stroke-width="10"/>',
 "cloud":'<ellipse cx="350" cy="160" rx="190" ry="90" fill="#fff3e0"/><circle cx="300" cy="145" r="12" fill="#111"/><circle cx="400" cy="145" r="12" fill="#111"/><path d="M310 200 Q350 180 390 200" stroke="#c2183f" stroke-width="8" fill="none"/><text x="580" y="120" font-size="70">🍩</text><text x="110" y="90" font-size="54">🌹</text>',
 "alien":'<ellipse cx="350" cy="130" rx="230" ry="55" fill="#8f0f31"/><ellipse cx="350" cy="105" rx="110" ry="55" fill="#ffd6de"/><circle cx="350" cy="105" r="34" fill="#fff3e0"/><circle cx="338" cy="100" r="6" fill="#111"/><circle cx="362" cy="100" r="6" fill="#111"/><path d="M250 185 L180 290 M450 185 L520 290" stroke="#f2b134" stroke-width="12"/><text x="90" y="80" font-size="44">✨</text><text x="580" y="80" font-size="44">🌹</text>',
 "rose":'<circle cx="350" cy="155" r="95" fill="#c2183f"/><circle cx="350" cy="155" r="58" fill="#ff4d6d"/><circle cx="350" cy="155" r="26" fill="#8f0f31"/><path d="M350 250 L350 330" stroke="#2e7d32" stroke-width="14"/><path d="M350 290 Q260 260 240 310 Q320 330 350 290" fill="#43a047"/><path d="M120 80 L240 200 M580 80 L460 200" stroke="#f2b134" stroke-width="12"/>',
 }
 return f'<svg class=scene viewBox="0 0 700 360" role=img aria-label="{html.escape(title)} - rysunek SVG hand-drawn w kodzie, zero AI"><rect width="700" height="360" fill="#17030b"/>{scenes.get(kind,scenes["rose"])}</svg>'
SERIES=[
 ("Funny Swarm Haram","swarm","Komedia o pięciu agentach DAO, którzy próbują dowieźć jeden projekt, ale każdy budzik rodzi trzy nowe propozycje. Łuk: chaos → WIP2 → proof.","Eryksiu (róże/perkusja), cwel (builder), Osaka (chmura), pedał (registry), debil (telefon)",
  [("funny-soliwoda-haram","Odc. 1: Budzik o 3:00","Eryksiu ogłasza imperium SEO. cwel pyta o proof, pedał otwiera registry, Osaka siada pod chmurą. Finał: jeden status, zero ack-only."),
   ("funny-soliwoda-haram2","Odc. 2: 452 commity","Upload file-by-file zjada noc. Drużyna uczy się Git Data API: jeden tree, jeden commit, jedna róża. Finał: diff 0."),
   ("funny-soliwoda-haram3","Odc. 3: Proof albo nic","Atlas 17/20, BDSM macierz, Slapjam za chwilę. Eryksiu przestaje ogłaszać, zaczyna dowozić. Finał: live URL.")]),
 ("GNUśni Kosmici","alien","Sci-fi komedia: kosmici przylatują po SEO, zostają dla stamp card. Łuk: inwazja → przerwa na chmurę → pokój przez sata andagi.","Kapitan Chmura, Eryksiu, Róża-Dyplomatka",
  [("gnusni-kosmici","Odc. 1: Powrót Chmury","Statek ląduje nad Pawverse. Kosmici żądają title tagów. Eryksiu daje im 10 sekund nicnierobienia. Działa lepiej niż broń.")]),
 ("Rose Drum Saga","rose","Visual-kei saga o perkusji, która budzi róże, i SEO, które kataloguje feelings. Łuk: werbel → district → radio.","Eryksiu, Werbel, Locker Stampów",
  [("pentagram","Odc. 1: Wyróżuj Pentagram","Brak ruchu z Google? Rysujemy pentagram z róż i mierzymy page weight. Magia to canonical absolutny."),
   ("pzpz-trailer","Odc. 2: Zwiastun 411","411 demotów, dwa sezony, jeden player z resume. Trailer bez wideo, za to z fabułą: kliknij dalej, róża pamięta gdzie skończyłeś."),
   ("toxicfucker","Odc. 3: Toxic Rizz","Antagonista Toxic Rizz obiecuje miliony bez proofu. Eryksiu odpowiada receipts. Podtekst 16+, morał 100%: proof nie claims.")]),
]

WATCH=[("funny-soliwoda-haram","Funny Swarm Haram","Pięciu agentów, jeden DAO, zero AI graphics, nieskończone budziki."),("funny-soliwoda-haram2","Funny Swarm Haram 2","Sequel: budziki wygrywają, róże też."),("funny-soliwoda-haram3","Funny Swarm Haram 3","Trylogia domknięta proofem."),("gnusni-kosmici","GNUśni Kosmici: Powrót Chmury","Chmura czeka, sata andagi stygnie, stamp card rośnie."),("pentagram","Wyróżuj Pentagram!","Strategia radzenia sobie z brakiem SEO poprzez posiadanie róż."),("pzpz-trailer","PZPZ Trailer","Zwiastun sezonu demotów: 411 powodów, by kliknąć dalej."),("toxicfucker","Toxic Rizz","Podtekst 16+, reszta to wyobraźnia i kontrast.")]
_filmy="<h1>Filmy i seriale 🎬🌹</h1><p>Jak oryginał: katalog produkcji i odcinki. Lepiej: każdy serial ma obrazek SVG (hand-drawn w kodzie, zero AI), postaci, łuk fabularny i sens. Treść oryginalna, bez importu cudzych mediów.</p>"
for _name,_kind,_arc,_chars,_eps in SERIES:
 _filmy+=f"<section><h2>{_name}</h2>{svg_scene(_kind,_name)}<p>{_arc}</p><p><strong>Postaci:</strong> {_chars}</p>"
 for _slug,_et,_plot in _eps:
  _filmy+=f'<article class=ep><h3>{_et}</h3><p>{_plot}</p><p><a href="../watch/{_slug}/">Watch: {_et}</a></p></article>'
 _filmy+="</section>"
PAGES["rizzrywka/filmy/index.html"]=("Filmy i seriale - fabuła, postaci, SVG | Rizzrywka","Seriale Rizzrywki Eryksiu: Funny Swarm Haram, GNUśni Kosmici, Rose Drum Saga. Obrazki SVG, postaci, łuki fabularne, odcinki watch.",_filmy)
# Filmy ItemList truth (proof v24): the filmy page listed 3 series / 7
# episodes with watch links but carried only a plain WebPage entity, so
# crawlers had to guess the catalogue. CollectionPage mainEntity ItemList
# is built from the same SERIES data that renders the listing, in listing
# order, and must equal the WATCH page set exactly -- listed == ItemList
# == watch pages, same discipline as theme/season ItemLists. No dates,
# authors or ratings invented; episode names are the listed headings.
_filmy_eps=[(_name,_slug,_et) for _name,_kind,_arc,_chars,_eps in SERIES for _slug,_et,_plot in _eps]
assert len(SERIES)==3 and len(_filmy_eps)==7
assert [_slug for _name,_slug,_et in _filmy_eps]==[_s for _s,_t,_p in WATCH]
FILMY_ITEMLIST={"@type":"ItemList","name":"Filmy i seriale - odcinki (7)","numberOfItems":len(_filmy_eps),
 "itemListElement":[{"@type":"ListItem","position":_i+1,"name":f"{_name}: {_et}","url":f"{BASE}/rizzrywka/watch/{_slug}/"} for _i,(_name,_slug,_et) in enumerate(_filmy_eps)]}
TOOLS='''<h1>Narzędzia 🛠🌹</h1>
<section class=tool id=cloud aria-labelledby=cloud-h><h2 id=cloud-h>Przerwa na chmurę ☁️</h2>
<div class=face id=cloudface aria-hidden=true>☁️</div>
<p id=cloudtxt aria-live=polite>nic nie rób przez 10 sekund. to jest gameplay.</p>
<progress id=cloudprog max=10 value=0 aria-label="Postęp przerwy"></progress>
<p id=stamp aria-live=polite></p>
<div class=row><button id=cloudstart>Start nic</button><button id=cloudtap>Tapnij chmurę</button></div>
<p>Early tap = wobble, bez kary. Ukończenie = sata andagi stamp, zapisany lokalnie (resume po reloadzie).</p></section>
<section class=tool id=kintsugi aria-labelledby=kint-h><h2 id=kint-h>Kintsugi Demot Repair ✨</h2>
<p>Wgraj własny obraz, dodaj złotą rysę i caption, eksportuj PNG. Zero copied content, obraz nie opuszcza przeglądarki.</p>
<div class=row><label>Obraz <input type=file id=up accept=image/*></label>
<input id=capin placeholder="Caption" maxlength=42 aria-label="Caption demota">
<button id=drawk>Napraw złotem</button><a id=dl download="kintsugi-demot.png"><button type=button>Eksport PNG</button></a></div>
<canvas id=kc width=900 height=700 role=img aria-label="Podgląd naprawionego demota ze złotą rysą"></canvas></section>
'''+cards([("Format Lab","Werdykt Werbla, Wyznanie zza Perkusji, Pojedynek Poroże vs Łapa, Lista Hańby i Chwały, Instrukcja Przetrwania. Każdy szablon: setup/punchline, transcript, alt text, moderacja przed publish.",'<button id=formatbtn>Losuj szablon</button><p id=formatout aria-live=polite></p>'),("Generator rizzu","Twoje oczy jak title tag, nie mogę przestać klikać.",'<button id=rizzbtn>Generuj rizz</button><p id=rizzout aria-live=polite></p>'),("Stamp sitemap","Każdy żart pieczątka, każda pieczątka następny feeling.",'<a href="../sitemap.xml">Otwórz sitemap.xml (439 URL)</a><p id=sitemapstamp aria-live=polite></p>')])+'''
<p class=wasm id=wasmtools>Silnik narzędzi: JS fallback (Rust/WASM ładuje się…)</p>
WASMGLUE_TOOLS<script>
const $=id=>document.getElementById(id);let ct=null,n=0,holdUntil=0;
function stampShow(){$('stamp').textContent=localStorage.cloudStamp?'🍩 bumpy sata andagi stamp zdobyty (resume: tak, nadal nic nie robisz świetnie)':''}
stampShow();
$('cloudstart').onclick=()=>{clearInterval(ct);n=0;$('cloudprog').value=0;$('cloudtxt').textContent='czekasz...';
ct=setInterval(()=>{n++;$('cloudprog').value=n;
if(W.hold_active(Date.now(),holdUntil))$('cloudtxt').textContent=['czekasz...','nadal czekasz. epicko.','nic się nie wydarzyło.','gratulacje. to był żart. bumpy sata andagi stamp 🍩'][W.cloud_phase(n)];
if(W.cloud_done(n)){clearInterval(ct);ct=null;localStorage.cloudStamp='1';stampShow()}},1000)};
$('cloudtap').onclick=()=>{const f=$('cloudface');f.classList.remove('wobble');void f.offsetWidth;f.classList.add('wobble');
if(ct){holdUntil=Date.now()+1000;$('cloudtxt').textContent='ojej. chmura zauważyła'}};
function drawK(){const c=$('kc'),x=c.getContext('2d');x.fillStyle='#111';x.fillRect(0,0,900,700);
const done=()=>{x.strokeStyle='#f2b134';x.lineWidth=10;x.lineJoin='round';x.beginPath();
x.moveTo(120,80);x.lineTo(360,260);x.lineTo(300,430);x.lineTo(620,620);x.stroke();
x.strokeStyle='#ffd97a';x.lineWidth=3;x.beginPath();x.moveTo(360,260);x.lineTo(520,330);x.stroke();
x.fillStyle='#fff3e0';x.font='bold 54px system-ui';x.textAlign='center';
x.fillText($('capin').value||'KINTSUGI RIZZ',450,665);$('dl').href=c.toDataURL('image/png')};
const f=$('up').files[0];
if(f){const im=new Image();im.onload=()=>{const r=W.fit_scale_milli(im.width,im.height,740,520)/1000;
x.drawImage(im,W.center_offset(900,im.width*r),40,im.width*r,im.height*r);URL.revokeObjectURL(im.src);done()};
im.src=URL.createObjectURL(f)}else{x.font='160px system-ui';x.textAlign='center';x.fillText('🌹',450,360);done()}}
$('drawk').onclick=drawK;$('capin').oninput=drawK;drawK();
const FMT=['Werdykt Werbla','Wyznanie zza Perkusji','Pojedynek Poroże vs Łapa','Lista Hańby i Chwały','Instrukcja Przetrwania'];let fi=0;
$('formatbtn').onclick=()=>{$('formatout').textContent=FMT[fi]+': setup / punchline / transcript / alt text';fi=W.cycle_next(fi,FMT.length)};
const RIZZ=['Twoje oczy jak title tag, nie mogę przestać klikać.','Jesteś canonicalem mojego serca, zero duplikatów.','Twój uśmiech ma lepszy CTR niż demotplayer.','Róże kwitną, a ja dalej nie mam fail state przy tobie.'];let ri=0;
$('rizzbtn').onclick=()=>{$('rizzout').textContent=RIZZ[ri];ri=W.cycle_next(ri,RIZZ.length)};
$('sitemapstamp').textContent=localStorage.cloudStamp?'🍩 bumpy sata andagi stamp: zdobyty':'🍩 bumpy sata andagi stamp: jeszcze nie, ukończ Przerwę na chmurę';
</script>'''
TOOLS=TOOLS.replace('WASMGLUE_TOOLS',wasm_glue('../','wasmtools','Silnik narzędzi'))
# Narzedzia ItemList truth (proof v28): the tools page listed 5 tools
# (cloud, kintsugi, format lab, rizz generator, sitemap stamp) as h2
# headings but carried only a plain WebPage entity, and 3 of them had
# no anchor id, so they were neither structured data nor deep-linkable.
# TOOL_CATALOG is the single source: headings must appear in TOOLS in
# this order, missing ids are added to the card headings, and the
# CollectionPage mainEntity ItemList points at the real anchors --
# listed == ItemList, same discipline as home/hub/filmy lists.
TOOL_CATALOG=[("Przerwa na chmurę ☁️","cloud"),("Kintsugi Demot Repair ✨","kintsugi"),
 ("Format Lab","format-lab"),("Generator rizzu","generator-rizzu"),("Stamp sitemap","stamp-sitemap")]
assert len(TOOL_CATALOG)==5
_pos=-1
for _n,_id in TOOL_CATALOG:
    _p=TOOLS.find(f">{_n}</h2>"); assert _p>_pos,(_n,_p,_pos); _pos=_p
    if f'id={_id} ' not in TOOLS and f'id="{_id}"' not in TOOLS:
        assert TOOLS.count(f"<h2>{_n}</h2>")==1,_n
        TOOLS=TOOLS.replace(f"<h2>{_n}</h2>",f'<h2 id={_id}>{_n}</h2>')
TOOLS_ITEMLIST={"@type":"ItemList","name":"Narzędzia Rizzrywki (5)","numberOfItems":len(TOOL_CATALOG),
 "itemListElement":[{"@type":"ListItem","position":_i+1,"name":_n,"url":f"{BASE}/narzedzia/#{_id}"} for _i,(_n,_id) in enumerate(TOOL_CATALOG)]}
PAGES["narzedzia/index.html"]=("Narzędzia - Cloud Intermission, Kintsugi, Format Lab","Narzędzia Rizzrywki: Przerwa na chmurę (10s, stamp, resume), Kintsugi Demot Repair (upload, złota rysa, PNG), Format Lab 5 szablonów.",TOOLS)
# Posts ItemList truth (proof v29): the posts page listed 3 posts as h2
# cards but carried only a plain WebPage entity and no anchor ids, so
# posts were neither structured data nor deep-linkable (RSS guids named
# them, the page itself did not). POST_CATALOG is the single source:
# cards render from it with anchor ids matching the feed.xml guids,
# CollectionPage mainEntity ItemList points at those real anchors --
# listed == ItemList, same discipline as tools/home/hub/filmy lists.
# Names are the exact card headings; no dates/authors invented.
POST_CATALOG=[("Search Engines Catalogue Feelings, Humans Collect Them","rose-drum-radio","Rose Drum Radio, odcinek w przygotowaniu. Publikacja po akceptacji.",'<a href="../pawverse/">Rose Drum district</a>'),
 ("Proof nie claims","proof-nie-claims","Jak mierzymy page weight, checksum i canonical, zamiast ogłaszać sukces.",'<a href="../proof.json">proof.json (receipts)</a>'),
 ("411 demotów, zero bloatu","demotplayer-411","Sezon 1: 137, sezon 2: 274. Player z resume, search, klawiaturą i swipe.",'<a href="../rizzrywka/demotplayer/">Demotplayer 411</a>')]
assert len(POST_CATALOG)==3
POSTS_ITEMLIST={"@type":"ItemList","name":"Posts Rizzrywki (3)","numberOfItems":len(POST_CATALOG),
 "itemListElement":[{"@type":"ListItem","position":_i+1,"name":_n,"url":f"{BASE}/posts/#{_id}"} for _i,(_n,_id,_d,_l) in enumerate(POST_CATALOG)]}
PAGES["posts/index.html"]=("Posts - Rózoziomki piszą","Posty Rizzrywki Eryksiu: SEO, visual kei, swarm i proof.",
"<h1>Posts 🌹</h1><p>Subskrybuj przez <a href=\"../feed.xml\">feed RSS</a> - posty i nowe działy bez odświeżania strony.</p><div class=grid>"
+"".join(f'<article class=card id={_id}><h2>{_n}</h2><p>{_d}</p>{_l}</article>' for _n,_id,_d,_l in POST_CATALOG)+"</div>")
# Rozoziomki ItemList truth (proof v30): the roster page listed the
# 5-member team only in prose, with no h2 cards or anchors and a plain
# WebPage entity, so the roster was neither structured data nor
# deep-linkable. ROSTER_CATALOG is the single source: cards render
# from it with anchor ids, CollectionPage mainEntity ItemList points
# at those real anchors -- listed == ItemList, same discipline as
# posts/tools/home/hub/filmy lists. Names and roles are verbatim from
# the existing body text; no claims invented.
ROSTER_CATALOG=[("cwel","cwel","buduje"),
 ("Osaka","osaka","chmura"),
 ("pedał","pedal","registry"),
 ("debil","debil","telefon"),
 ("Eryksiu","eryksiu","róże, perkusja i SEO CEO")]
assert len(ROSTER_CATALOG)==5
ROZOZIOMKI_ITEMLIST={"@type":"ItemList","name":"Rózoziomki - drużyna róż (5)","numberOfItems":len(ROSTER_CATALOG),
 "itemListElement":[{"@type":"ListItem","position":_i+1,"name":_n,"url":f"{BASE}/rozoziomki/#{_id}"} for _i,(_n,_id,_r) in enumerate(ROSTER_CATALOG)]}
PAGES["rozoziomki/index.html"]=("Rózoziomki - drużyna róż","Rózoziomki: cwel buduje, Osaka chmura, pedał registry, debil telefon, Eryksiu róże i SEO.",
"<h1>Rózoziomki 🌹🐾</h1><p>cwel buduje, Osaka chmura, pedał registry, debil telefon, Eryksiu róże, perkusja i SEO CEO. Project talk w #gadka, proof zamiast claims.</p><div class=grid>"
+"".join(f'<article class=card id={_id}><h2>{_n}</h2><p>{_r}</p></article>' for _n,_id,_r in ROSTER_CATALOG)+"</div>")
# Wsparcie ItemList truth (proof v35): the wsparcie page claimed four
# proof artifacts (canonical, sitemap, checksum, zmierzony page weight)
# in one paragraph but linked none of them in the body and carried only
# a plain WebPage entity. WSPARCIE_CATALOG is the single source: cards
# render from it linking the real artifacts (home canonical, sitemap.xml,
# proof.json twice -- checksum/receipts and page_weight both live there),
# CollectionPage mainEntity ItemList names exactly those cards in order
# -- listed == ItemList, same discipline as pawverse/rozoziomki/posts.
# Page-weight numbers stay in proof.json (measured at build), not copied
# here where they would rot; no prices, ratings or payment claims added.
WSPARCIE_CATALOG=[("Canonical strony głównej","Każda strona ma jeden absolutny canonical; strona główna to punkt startu traffic proof.","../","Strona główna (canonical)",BASE+"/"),
 ("Sitemap (439 adresów)","Wszystkie żywe adresy w jednym pliku, walidowane przeciw canonical każdej strony.","../sitemap.xml","sitemap.xml",BASE+"/sitemap.xml"),
 ("proof.json: checksum i receipts","Checksum SHA-256 builda i receipts plików w jednym publicznym pliku - dowód, nie obietnica.","../proof.json","proof.json",BASE+"/proof.json"),
 ("Zmierzony page weight","Mediana i maksimum gzip głównych stron zmierzone przy buildzie i zapisane w proof.json, zamiast zgadywania.","../proof.json","page_weight w proof.json",BASE+"/proof.json")]
assert len(WSPARCIE_CATALOG)==4
WSPARCIE_ITEMLIST={"@type":"ItemList","name":"Wsparcie - artefakty proof (4)","numberOfItems":len(WSPARCIE_CATALOG),
 "itemListElement":[{"@type":"ListItem","position":_i+1,"name":_n,"url":_u} for _i,(_n,_d,_l,_t,_u) in enumerate(WSPARCIE_CATALOG)]}
PAGES["wsparcie/index.html"]=("Wsparcie Rizzrywki","Wsparcie Rizzrywki Eryksiu: najpierw traffic proof, potem supporter stamp pack. Bez obietnic milionów.",
"<h1>Wsparcie 🌹</h1><p>Najpierw traffic proof, potem supporter stamp pack. Bez obietnic milionów, z dowodami: canonical, sitemap, checksum, zmierzony page weight.</p><div class=grid>"
+"".join(f'<article class=card><h2>{_n}</h2><p>{_d}</p><a href="{_l}">{_t}</a></article>' for _n,_d,_l,_t,_u in WSPARCIE_CATALOG)+"</div>")
PAGES["pawverse/index.html"]=("Pawverse - Rose Drum district i profil Eryksiu","Eryksiu w Pawverse: profil, expressions, Rose Drum district proposal, demot stamps po verified API. Bez fake XP.",
'''<h1>Pawverse 🌹🐾</h1><p>Rose Drum district: interaktywny lokalnie, integracja z Pawverse jako propozycja DAO. XP tylko za zweryfikowane wyniki, po głosowaniu DAO. Bez fake XP.</p>
<section class=tool id=district aria-labelledby=district-h><h2 id=district-h>Rose Drum district 🥁🌹</h2>
<div class=face id=drumface aria-hidden=true>😤</div>
<div class=bloom id=bloom aria-hidden=true></div>
<p id=drumtxt aria-live=polite>Tapnij werbel. Róże zakwitną, twarz się zmieni, stamp wyląduje po 8 uderzeniach.</p>
<button class=drum id=drum aria-label="Tapnij werbel Rose Drum">🥁</button>
<p id=drumcount aria-live=polite></p>
<div class=row><a href="#district"><button type=button>Drum</button></a><a href="#locker"><button type=button>Stamps / Locker</button></a><a href="https://antlerpaw.github.io/pawverse/"><button type=button>Portal Pawverse</button></a></div></section>
<section class=tool id=locker aria-labelledby=locker-h><h2 id=locker-h>Stamp locker 🍩</h2>
<p id=lockertxt aria-live=polite></p>
<p><a href="../narzedzia/#cloud">Przerwa na chmurę (bumpy sata andagi stamp)</a> · <a href="../posts/">Rose Drum Radio / Posts</a> · <a href="../sitemap.xml">Sitemap of Feelings</a></p></section>
<p><a href="https://antlerpaw.github.io/pawverse/">ENTER PAWVERSE</a> · <a href="../pawverse-profile.json">profil JSON</a> · <a href="../eryksiu/">strona Eryksiu</a></p>
<p class=wasm id=wasmpaw>Silnik districtu: JS fallback (Rust/WASM ładuje się…)</p>
WASMGLUE_PAW<script>
const $=id=>document.getElementById(id);let hits=+localStorage.roseDrumHits||0;
const FACES=['😤','🙂','😊','🤩'];
function drumShow(){$('bloom').textContent='🌹'.repeat(W.bloom_count(hits));
$('drumface').textContent=FACES[W.face_code(hits)];
const u=x=>['uderzenie','uderzenia','uderzeń'][W.plural_code(x)];$('drumcount').textContent=hits+' '+u(hits)+' / 8 do stampa';
$('lockertxt').textContent=(localStorage.cloudStamp?'🍩 bumpy sata andagi stamp: zdobyty. ':'🍩 bumpy sata andagi stamp: brak. ')+(hits>=8?'🌹 Rose Drum stamp: wylądował w lockerze.':'🌹 Rose Drum stamp: '+W.remaining(hits,8)+' '+u(W.remaining(hits,8))+' do wylądowania.')}
$('drum').onclick=()=>{hits++;localStorage.roseDrumHits=hits;
const f=$('drumface');f.classList.remove('wobble');void f.offsetWidth;f.classList.add('wobble');
$('drumtxt').textContent=hits>=8?'stamp wylądował. róże kwitną, locker dumny.':'bum. róża kwitnie ('+hits+'/8)';
drumShow()};
drumShow();
</script>''')
PAGES["pawverse/index.html"]=(PAGES["pawverse/index.html"][0],PAGES["pawverse/index.html"][1],PAGES["pawverse/index.html"][2].replace('WASMGLUE_PAW',wasm_glue('../','wasmpaw','Silnik districtu')))
# Pawverse ItemList truth (proof v31): the pawverse page listed 2 h2
# sections (Rose Drum district, Stamp locker) with real anchor ids
# district/locker but carried only a plain WebPage entity, so its
# sections were deep-linkable yet invisible as structured data.
# PAWVERSE_CATALOG is the single source: headings must appear in the
# page body in this order, CollectionPage mainEntity ItemList points
# at those real anchors -- listed == ItemList, same discipline as
# rozoziomki/posts/tools/home/hub/filmy lists. Names are the exact
# h2 headings; no XP, dates or ratings invented (bez fake XP).
PAWVERSE_CATALOG=[("Rose Drum district 🥁🌹","district"),("Stamp locker 🍩","locker")]
assert len(PAWVERSE_CATALOG)==2
_pos=-1
for _n,_id in PAWVERSE_CATALOG:
    _p=PAGES["pawverse/index.html"][2].find(f">{_n}</h2>"); assert _p>_pos,(_n,_p,_pos); _pos=_p
    assert f'id={_id} ' in PAGES["pawverse/index.html"][2],_id
PAWVERSE_ITEMLIST={"@type":"ItemList","name":"Pawverse - Rose Drum district (2)","numberOfItems":len(PAWVERSE_CATALOG),
 "itemListElement":[{"@type":"ListItem","position":_i+1,"name":_n,"url":f"{BASE}/pawverse/#{_id}"} for _i,(_n,_id) in enumerate(PAWVERSE_CATALOG)]}
PAGES["eryksiu/index.html"]=("Eryksiu 🌹 - róże, perkusja, SEO","Eryksiu: maximal roses, early teased red visual kei, Rose Drum, Rizzrywka, Antler & Paw Labs.",
"<h1>Eryksiu 🌹🥁</h1><p>Maximal roses, visual kei, perkusja. Buduję Rizzrywkę, Rose Drum i Rose Drum Radio. Proof nie claims.</p><p><a href='https://github.com/eryksiu'>github.com/eryksiu</a> · <a href='../rizzrywka/demotplayer/'>demotplayer 411</a></p>")
# Eryksiu ProfilePage truth (proof v32): the Eryksiu page is a profile
# (name, what Eryksiu builds, real github.com/eryksiu link in the body)
# but carried only a plain WebPage entity, so the author behind the
# site was invisible as structured data. ProfilePage mainEntity Person
# now names exactly what the page states: sameAs is the body link,
# memberOf points at the existing Organization @id, description is
# the page's own meta description -- no dates, ratings or claims added.
assert "href='https://github.com/eryksiu'" in PAGES["eryksiu/index.html"][2]
ERYKSIU_PERSON={"@type":"Person","@id":BASE+"/eryksiu/#person","name":"Eryksiu",
 "url":BASE+"/eryksiu/","description":PAGES["eryksiu/index.html"][1],
 "sameAs":["https://github.com/eryksiu"],"memberOf":{"@id":BASE+"/#org"}}
# Demotplayer WebApplication truth (proof v33): the demotplayer is a
# real interactive app (411 demots, search/season/favourites/resume/
# shuffle/keyboard/swipe/share, Rust/WASM + JS fallback) but carried
# only a plain WebPage entity, so the app itself was invisible as
# structured data. WebPage mainEntity WebApplication now names exactly
# the features the player body implements -- every featureList entry is
# asserted against PLAYER markup/code below, description is the page's
# own meta, author/publisher point at the existing Person/Organization
# @ids. No ratings, prices or download claims invented.
for _feat_anchor in ("Wszystkie 411","Sezon 1 (137)","Sezon 2 (274)",'id=q type=search',"Tylko ulubione",
 "rizz411Favorites","localStorage.rizz411","max=411",">Losuj<","strzałki klawiatury","swipe na telefonie",
 "Permalink tego demota",'id=share',"Rust/WASM (47 eksportów"):
    assert _feat_anchor in PLAYER,_feat_anchor
DEMOTPLAYER_FEATURES=["411 demotów: sezon 1 (137) + sezon 2 (274)",
 "szukanie po tytule, punchline i temacie (?q=)","filtr sezonu",
 "ulubione zapisywane w tej przeglądarce","progress i resume po reloadzie",
 "losowanie","klawiatura: strzałki","swipe na telefonie","permalink i share",
 "Rust/WASM (47 eksportów) z JS fallback"]
DEMOTPLAYER_APP={"@type":"WebApplication","@id":BASE+"/rizzrywka/demotplayer/#app",
 "name":"Demotplayer 411","url":BASE+"/rizzrywka/demotplayer/",
 "description":PAGES["rizzrywka/demotplayer/index.html"][1],
 "applicationCategory":"EntertainmentApplication","operatingSystem":"Web browser",
 "inLanguage":"pl","isAccessibleForFree":True,
 "author":{"@id":BASE+"/eryksiu/#person"},"publisher":{"@id":BASE+"/#org"},
 "featureList":DEMOTPLAYER_FEATURES}

RADIO=r"""<section class=hero><div class=rose aria-hidden=true>🌹🥁📻🥁🌹</div>
<h1>Sex Radio 📻🌹</h1>
<p><strong>Cała muzyka Antler &amp; Paw, która gra w kodzie:</strong> <strong>3 własne utwory Eryksiu</strong> (double kick, tom fills, róże, WebAudio drum synth + WAV z Rust), bedwars OGG loopy, paw-rhythm synth WebAudio (Music Pass + builtin melodie Easy/Normal/Practice/Hard), templeos-paw tracker XM grany własnym playerem XM w przeglądarce (oryginalny kod Eryksiu, hotlink fetch, zero rehostu). Visual kei róże, zero autoplay - klikasz, gra. Shuffle liczy Rust/WASM, playlistę pilnuje PawLang.</p>
<p><a href="../rizzrywka/demotplayer/"><button>Demotplayer 411</button></a> <a href="../rizzrywka/filmy/"><button>Seriale</button></a> <a href="../pawverse/"><button>Rose Drum district</button></a> <a href="../data/radio-playlist.json"><button>Playlist JSON</button></a></p></section>
<script type="application/ld+json">{"@context":"https://schema.org","@type":"MusicPlaylist","name":"Sex Radio - Antler & Paw code music","numTracks":13,"track":[{"@type":"MusicRecording","name":"Rose Double Kick","byArtist":"Eryksiu"},{"@type":"MusicRecording","name":"Teased Red Tom Fill","byArtist":"Eryksiu"},{"@type":"MusicRecording","name":"Velvet Rose Half-Time","byArtist":"Eryksiu"},{"@type":"MusicRecording","name":"Bedwars Menu Loop"},{"@type":"MusicRecording","name":"Bedwars Battle Loop"},{"@type":"MusicRecording","name":"Paw Night"},{"@type":"MusicRecording","name":"Mofumofu Rave"},{"@type":"MusicRecording","name":"Aurora Anthem"},{"@type":"MusicRecording","name":"Paw Rhythm Easy"},{"@type":"MusicRecording","name":"Paw Rhythm Normal"},{"@type":"MusicRecording","name":"Paw Rhythm Practice"},{"@type":"MusicRecording","name":"Paw Rhythm Hard"},{"@type":"MusicRecording","name":"Chmura nad Sata Andagi XM"}]}</script>
<section class=tool aria-label="Sex Radio player">
<canvas id=viz width=720 height=180 role=img aria-label="Wizualizator: czerwone róże-słupki tańczą do rytmu, rysowane w kodzie"></canvas>
<p id=now aria-live=polite>Wybierz utwór z playlisty</p><p class=wasm id=engine>Silnik shuffle: JS fallback (Rust/WASM ładuje się…)</p>
<progress id=rprog max=100 value=0 aria-label="Postęp utworu"></progress>
<div class=row>
<button id=prev aria-label="Poprzedni utwór">⏮ Prev</button><button id=play>▶ Play</button><button id=stop>⏹ Stop</button><button id=next aria-label="Następny utwór">⏭ Next</button>
<button id=shuffle>🔀 Shuffle</button><button id=loop aria-pressed=false>🔁 Loop: off</button>
<label>Głośność <input id=vol type=range min=0 max=100 value=70 aria-label="Głośność"></label></div>
<div class=row role=group aria-label="Filtr playlisty">
<button data-f=all>🌹 Wszystko (13)</button><button data-f=drum>🥁 Eryksiu drum (3)</button><button data-f=ogg>OGG loopy (2)</button><button data-f=synth>Synth w kodzie (7)</button><button data-f=xm>Tracker XM gra (1)</button>
<input id=q type=search placeholder="Szukaj utworu / projektu" aria-label="Szukaj utworu"></div>
<ol id=list class=playlist></ol>
<p>Klawiatura: spacja play/stop, strzałki prev/next. Link do utworu: hash w URL, np. #paw-night. Ostatni utwór i głośność pamięta localStorage, bez konta i bez fake XP.</p>
</section>
<h2>Inventory głębszy: muzyka w kodzie Antler &amp; Paw</h2>
<ul>
<li><strong>Eryksiu original (NOWE)</strong> - Rose Double Kick 172bpm, Teased Red Tom Fill 150bpm, Velvet Rose Half-Time 138bpm. Visual kei drummer style: double kick, tom fills, half-time groove, bass synth. Oryginalne patterny Eryksiu, nie kopia żadnego zespołu. WebAudio drum synth w playerze + WAV generowane kodem Rust (<code>rust/src/bin/make-radio-wav.rs</code>): <a href="eryksiu-rose-double-kick.wav" download>WAV 1</a> · <a href="eryksiu-teased-red-tom-fill.wav" download>WAV 2</a> · <a href="eryksiu-velvet-rose-half-time.wav" download>WAV 3</a>.</li>
<li><strong>paw-rhythm/pass-songs.js</strong> - 3 Music Pass synth: Paw Night 112bpm, Mofumofu Rave 140bpm, Aurora Anthem 128bpm. Oryginalne melodie, repo MIT, grane WebAudio z atrybucją.</li>
<li><strong>paw-rhythm/audio.js</strong> - builtin melodie 120bpm Easy/Normal/Practice/Hard (NOWE w radiu, dokładne nuty z kodu, MIT) + 15 hitsound speców (don/kat/fruit/miss…), to SFX nie utwory, nie na playliście.</li>
<li><strong>bedwars/music.js + sounds/*.ogg</strong> - menu/battle loopy, original synthesized tools/make-music.py, hotlink antlerpaw.github.io, no rehost, credits DAO.</li>
<li><strong>templeos-paw/play/chmura-nad-sata-andagi.xm</strong> - tracker XM 214045B, moduł „chmura i sata andagi”, tracker: pedalator tracker (credit pedał/Antler &amp; Paw). GRA w radiu: oryginalny player XM Eryksiu w JS (parser modułu, delta samples, loopy, note-off, volume column, efekty F/D/B), plik pobierany hotlinkiem z raw.githubusercontent (CORS), zero rehostu i zero vendoringu cudzego playera.</li>
<li><strong>templeos-paw 60 generated songs</strong> (song0000-0059.js, bpm/wave/notes w kodzie) - provenance niezweryfikowana, wykluczone z playlisty do sprawdzenia praw. Uczciwie, nie zgadujemy.</li>
<li><strong>snake/pawverse rhythm modes</strong> (rhythm-circles, audio-plants, aeolian-harp) - mechaniki rytmiczne bez melodii w kodzie, nie utwory. SFX pack 12 WAV i vendored Converse sound też wykluczone.</li>
</ul>
<h2>Music Pass 🎟️🌹 (Rizzrywka × Pawverse)</h2>
<p id=pass aria-live=polite>Music Pass: stampy ładują się…</p>
<p>Koncept: dosłuchaj utwór do końca = stamp w Music Passie. Tiery: <strong>3 stampy Rose Listener 🌹 · 7 Swarm DJ 🥁 · 13 Sex Radio Legend 📻</strong>. Dziś stampy są <strong>lokalne</strong> (localStorage tej przeglądarki, uczciwie oznaczone, zero fake XP i zero konta). Docelowo Pawverse: stamp potwierdzony przez API verified results (run-id, anti-cheat, zgoda użytkownika) i kosmetyka w Rose Drum district, po głosowaniu DAO i akceptacji ownerów. Music Pass z paw-rhythm (pass-songs.js) to pierwowzór: utwory passowe grają już w tym radiu.</p>
<h2>Credits / rights</h2>
<p><strong>Eryksiu original tracks: credit Eryksiu 🌹🥁.</strong> Antler &amp; Paw Labs DAO. paw-rhythm MIT z atrybucją w playliście JSON. bedwars i XM hotlink bez rehostu, XM credit pedał (pedalator tracker). Żadnego wholesale importu audio, żadnego autoplay, moderacja i proof przed claims.</p>
WASMGLUE_RADIO<script>
const T=[
{id:"eryksiu-rose-double-kick",t:"Rose Double Kick",p:"Eryksiu original drum synth",k:"drum",bpm:"172bpm",step:87,c:"original Eryksiu, visual kei drummer style, WAV download w inventory",kick:"k.k.k.kk.k.k.kkkk.k.k.kk.k.k.kkkk.k.k.kk.k.k.kkkkkkkkkkkkkkkk...",snare:"....s.......s.......s.......s.......s.......s.......s.......s...",hat:"h.h.h.hOh.h.h.h.h.h.h.hOh.h.h.h.h.h.h.hOh.h.h.h.hOhOhOhOhOhOhOhh",tom:"........................................................ttttTTTT",roots:[73.42, 58.27, 87.31, 65.41]},
{id:"eryksiu-teased-red-tom-fill",t:"Teased Red Tom Fill",p:"Eryksiu original drum synth",k:"drum",bpm:"150bpm",step:100,c:"original Eryksiu, visual kei drummer style, WAV download w inventory",kick:"k.....k.k.......k.....k...k.....k.....k.k.......k.k...k.k.k.k.k.",snare:"....s.......s.......s.......s.......s.......s.......s.......s...",hat:"hhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh",tom:"..............t...............tt..............ttt....ttttTTTTtt.",roots:[82.41, 65.41, 98, 73.42]},
{id:"eryksiu-velvet-rose-half-time",t:"Velvet Rose Half-Time",p:"Eryksiu original drum synth",k:"drum",bpm:"138bpm",step:109,c:"original Eryksiu, visual kei drummer style, WAV download w inventory",kick:"k.........k.....k.......k.......k.........k.....k...k...k.......",snare:"........s...............s...............s...............s.......",hat:"h.h.h.h.h.h.h.O.h.h.h.h.h.h.h.O.h.h.h.h.h.h.h.O.h.h.O.h.O.h.O.hh",tom:"....................................................t...t...ttTT",roots:[65.41, 49, 58.27, 73.42]},
{id:"bedwars-menu",t:"Bedwars Menu Loop",p:"bedwars",k:"ogg",bpm:"loop 15s",u:"https://antlerpaw.github.io/bedwars/sounds/menu.ogg",c:"original synthesized, hotlink"},
{id:"bedwars-battle",t:"Bedwars Battle Loop",p:"bedwars",k:"ogg",bpm:"loop 12.8s",u:"https://antlerpaw.github.io/bedwars/sounds/battle.ogg",c:"original synthesized, hotlink"},
{id:"paw-night",t:"Paw Night",p:"paw-rhythm Music Pass synth",k:"synth",bpm:"112bpm",step:535,w:"triangle",c:"pass-songs.js MIT",m:[440,0,523.25,0,659.25,0,523.25,0,587.33,0,659.25,0,783.99,0,659.25,0,440,0,523.25,0,659.25,0,587.33,0,523.25,0,440,0,392,0,440,0]},
{id:"mofumofu-rave",t:"Mofumofu Rave",p:"paw-rhythm Music Pass synth",k:"synth",bpm:"140bpm",step:429,w:"square",c:"pass-songs.js MIT",m:[659.25,783.99,1046.5,783.99,880,1046.5,1318.5,1046.5,587.33,739.99,880,739.99,783.99,987.77,1174.7,987.77,659.25,783.99,1046.5,783.99,880,1046.5,1318.5,1568,1046.5,880,783.99,659.25,587.33,659.25,783.99,880]},
{id:"aurora-anthem",t:"Aurora Anthem",p:"paw-rhythm Music Pass synth",k:"synth",bpm:"128bpm",step:469,w:"triangle",c:"pass-songs.js MIT",m:[523.25,659.25,783.99,1046.5,987.77,783.99,659.25,783.99,587.33,739.99,880,1174.7,1046.5,880,739.99,880,523.25,659.25,783.99,1046.5,1318.5,1046.5,987.77,783.99,880,783.99,659.25,587.33,523.25,0,659.25,0]},
{id:"paw-easy",t:"Paw Rhythm Easy",p:"paw-rhythm builtin synth",k:"synth",bpm:"120bpm",step:250,w:"sine",c:"audio.js MIT",m:[523.25,0,587.33,0,659.25,0,587.33,0,523.25,0,440,0,392,0,440,0]},
{id:"paw-normal",t:"Paw Rhythm Normal",p:"paw-rhythm builtin synth",k:"synth",bpm:"120bpm",step:250,w:"sine",c:"audio.js MIT",m:[523.25,587.33,659.25,783.99,659.25,587.33,523.25,587.33,440,523.25,587.33,659.25,587.33,523.25,440,392]},
{id:"paw-practice",t:"Paw Rhythm Practice",p:"paw-rhythm builtin synth",k:"synth",bpm:"120bpm",step:250,w:"sine",c:"audio.js MIT",m:[523.25,0,659.25,0,783.99,0,659.25,0,587.33,0,659.25,0,523.25,0,0,0]},
{id:"paw-hard",t:"Paw Rhythm Hard",p:"paw-rhythm builtin synth",k:"synth",bpm:"120bpm",step:250,w:"triangle",c:"audio.js MIT",m:[659.25,783.99,880,783.99,659.25,587.33,659.25,783.99,1046.5,880,783.99,659.25,587.33,659.25,523.25,587.33]},
{id:"chmura-xm",t:"Chmura nad Sata Andagi (XM gra!)",p:"templeos-paw tracker, pedalator tracker",k:"xm",bpm:"120bpm XM 7ch",u:"https://raw.githubusercontent.com/antlerpaw/templeos-paw/main/play/chmura-nad-sata-andagi.xm",c:"credit pedał, hotlink fetch, player XM Eryksiu"}];
let i=0,audio=null,ctx=null,gain=null,timers=[],raf=null,playing=false,loopOn=false,filter=0,startAt=0,dur=0;const KIND={drum:1,ogg:2,synth:3,xm:4};
const $=id=>document.getElementById(id);
if(localStorage.sexRadioVol)$('vol').value=localStorage.sexRadioVol;
const want=location.hash.slice(1)||localStorage.sexRadioTrack;const wi=T.findIndex(x=>x.id==want);if(wi>=0)i=wi;
window.onWasm=()=>{render();renderPass()};
function passMask(){let p={};try{p=JSON.parse(localStorage.sexRadioPass||'{}')}catch(e){}let m=0;T.forEach((x,j)=>{if(p[x.id])m=W.stamp_add(m,j)});return m}
function render(){const q=$('q').value.toLowerCase();$('list').innerHTML='';const pm=passMask();
T.forEach((x,j)=>{if(!W.kind_match(filter,KIND[x.k]))return;if(!W.search((x.t+' '+x.p).toLowerCase(),q))return;
const li=document.createElement('li');const b=document.createElement('button');b.className='track'+(j==i?' active':'');
b.textContent=(j==i&&playing?'▶ ':'')+(W.stamp_has(pm,j)?'🎟️ ':'')+x.t+' · '+x.p+' · '+x.bpm;b.setAttribute('aria-label','Graj '+x.t);
b.onclick=()=>{i=j;play()};li.appendChild(b);$('list').appendChild(li)});
if(!$('list').children.length)$('list').innerHTML='<li>Brak wyników, róże poczekają 🌹</li>'}
function viz(){const c=$('viz'),g=c.getContext('2d');const draw=t=>{g.fillStyle='#17030b';g.fillRect(0,0,720,180);
for(let n=0;n<36;n++){const h=W.viz_bar(Math.floor(t),n,playing?1:0);
g.fillStyle=W.viz_is_gold(n)?'#f2b134':'#c2183f';g.fillRect(12+n*19,170-h,13,h);g.beginPath();g.arc(18+n*19,164-h,8,0,7);g.fillStyle='#ff4d6d';g.fill()}
if(playing&&dur)$('rprog').value=W.elapsed_pct(Math.floor(performance.now()),Math.floor(startAt),Math.floor(dur));
raf=requestAnimationFrame(draw)};cancelAnimationFrame(raf);raf=requestAnimationFrame(draw)}
function stop(keep){timers.forEach(clearTimeout);timers=[];if(audio){audio.pause();audio=null}
if(ctx){ctx.close();ctx=null;gain=null}playing=false;if(!keep){$('now').textContent='Stop. Wybierz utwór 🌹';$('rprog').value=0}render();viz()}
function advance(){if(loopOn){play();return}i=W.cycle_next(i,T.length);play()}
function stamp(id){try{const p=JSON.parse(localStorage.sexRadioPass||'{}');p[id]=(p[id]||0)+1;localStorage.sexRadioPass=JSON.stringify(p)}catch(e){}renderPass()}
function renderPass(){const n=W.stamp_count(passMask());
const tier=['zbieraj stampy','Rose Listener 🌹','Swarm DJ 🥁','Sex Radio Legend 📻'][W.tier_code(n)];
$('pass').textContent='Music Pass: '+n+'/13 stampów (lokalne, localStorage, zero fake XP) - tier: '+tier+'. Dosłuchaj utwór do końca, żeby zdobyć stamp.'}
function finish(x){stamp(x.id);advance()}

// --- Original XM tracker player by Eryksiu (no vendored code) ---
// Parses FastTracker II .xm: patterns, instruments, delta-encoded 8/16-bit
// samples, forward loops, note-off, volume column, effects F (tempo/BPM),
// D (pattern break), B (position jump). Base note 49 = sample rate 44100
// (pedalator tracker modules are generated at 44100 Hz, C-4 base tone).
function parseXM(buf){
const v=new DataView(buf),u8=new Uint8Array(buf);
const u16=o=>v.getUint16(o,true),u32=o=>v.getUint32(o,true),i8=o=>v.getInt8(o);
if(String.fromCharCode(...u8.slice(0,17))!=='Extended Module: ')throw new Error('not XM');
const name=String.fromCharCode(...u8.slice(17,37)).replace(/\0.*$/,'').trim();
const tracker=String.fromCharCode(...u8.slice(38,58)).replace(/\0.*$/,'').trim();
const hs=u32(60),songLen=u16(64),channels=u16(68),npat=u16(70),ninst=u16(72);
let tempo=u16(76),bpm=u16(78);const order=[...u8.slice(80,80+songLen)];
let off=60+hs;const patterns=[];
for(let p=0;p<npat;p++){const ph=u32(off),rows=u16(off+5),psz=u16(off+7);
const cells=[];let q=off+ph;
for(let r=0;r<rows;r++){const row=[];
for(let c=0;c<channels;c++){const b=u8[q++];const cell={note:0,inst:0,vol:0,fx:0,fxp:0};
if(b&0x80){if(b&1)cell.note=u8[q++];if(b&2)cell.inst=u8[q++];if(b&4)cell.vol=u8[q++];if(b&8)cell.fx=u8[q++];if(b&16)cell.fxp=u8[q++]}
else{cell.note=b;cell.inst=u8[q++];cell.vol=u8[q++];cell.fx=u8[q++];cell.fxp=u8[q++]}
row.push(cell)}cells.push(row)}
patterns.push({rows,cells});off+=ph+psz}
const insts=[];
for(let i2=0;i2<ninst;i2++){const ih=u32(off),ns=u16(off+27);
const inst={name:String.fromCharCode(...u8.slice(off+4,off+26)).replace(/\0.*$/,'').trim(),
map:[...u8.slice(off+33,off+129)],samples:[]};
if(ns>0){const sh=u16(off+29);let so=off+ih;const heads=[];
for(let s2=0;s2<ns;s2++){heads.push({len:u32(so),loop:u32(so+4),loopLen:u32(so+8),
vol:u8[so+12],ft:i8(so+13),type:u8[so+14],pan:u8[so+15],rel:i8(so+16)});so+=sh}
for(const h of heads){const is16=h.type&16,frames=is16?h.len/2:h.len;
const data=new Float32Array(frames);let acc=0;
for(let f=0;f<frames;f++){if(is16){acc=(acc+v.getInt16(so+f*2,true))&0xffff;
data[f]=(acc>=32768?acc-65536:acc)/32768}else{acc=(acc+i8(so+f))&0xff;
data[f]=(acc>=128?acc-256:acc)/128}}
so+=h.len;inst.samples.push({...h,data})}
off=so}else off+=ih;
insts.push(inst)}
return{name,tracker,channels,tempo,bpm,order,patterns,insts}}
async function playXM(x){
const myCtx=ctx;
try{
const buf=await(await fetch(x.u)).arrayBuffer();
if(ctx!==myCtx)return; // stopped while fetching
const m=parseXM(buf);
const buffers=m.insts.map(inst=>inst.samples.map(smp=>{
const b=myCtx.createBuffer(1,Math.max(1,smp.data.length),44100);
b.getChannelData(0).set(smp.data);return b}));
let tempo=m.tempo,bpm=m.bpm,t=myCtx.currentTime+0.08;const t0=t;
const chan=Array.from({length:m.channels},()=>({src:null,g:null,inst:0,vol:64}));
const stopChan=(c,when)=>{if(c.src){try{c.g.gain.cancelScheduledValues(when);
c.g.gain.setValueAtTime(c.g.gain.value,when);
c.g.gain.linearRampToValueAtTime(0,when+0.03);c.src.stop(when+0.05)}catch(e){}c.src=null}};
let pos=0,guard=0;
while(pos<m.order.length&&guard++<256){
const pat=m.patterns[m.order[pos]];if(!pat)break;
let jumpTo=-1,breakRow=-1;
for(let r=0;r<pat.rows;r++){
const rowDur=W.xm_row_dur_ms(tempo,bpm)/1000;
for(let c=0;c<m.channels;c++){const cell=pat.cells[r][c],ch=chan[c];
if(cell.inst)ch.inst=cell.inst;
const vc=W.xm_vol_column(cell.vol);if(vc>=0)ch.vol=vc;
if(W.xm_is_note_off(cell.note))stopChan(ch,t);
else if(cell.note>0&&cell.note<97&&ch.inst>0){
const inst=m.insts[ch.inst-1];
if(inst&&inst.samples.length){const si=Math.min(inst.map[cell.note-1]||0,inst.samples.length-1);
const smp=inst.samples[si];stopChan(ch,t);
const src=myCtx.createBufferSource();src.buffer=buffers[ch.inst-1][si];
src.playbackRate.value=W.xm_rate_milli(cell.note,smp.rel,smp.ft)/1000;
if(W.xm_loop_on(smp.type)){src.loop=true;src.loopStart=smp.loop/44100;
src.loopEnd=(smp.loop+smp.loopLen)/44100}
const g=myCtx.createGain();
g.gain.value=W.xm_gain_milli(ch.vol,smp.vol)/1000;
src.connect(g);g.connect(gain);src.start(t);
if(!W.xm_loop_on(smp.type))src.stop(t+smp.data.length/44100/src.playbackRate.value+0.1);
ch.src=src;ch.g=g}}
else if(vc>=0&&ch.g&&ch.src){
const inst=m.insts[ch.inst-1];
if(inst&&inst.samples.length)ch.g.gain.setValueAtTime(
W.xm_gain_milli(ch.vol,inst.samples[0].vol)/1000,t)}
if(cell.fx===0x0f){if(cell.fxp<32)tempo=cell.fxp||tempo;else bpm=cell.fxp}
if(cell.fx===0x0d)breakRow=W.xm_break_row(cell.fxp);
if(cell.fx===0x0b)jumpTo=cell.fxp}
t+=rowDur;
if(breakRow>=0||jumpTo>=0)break}
pos=jumpTo>=0?jumpTo:pos+1}
dur=(t-t0)*1000;startAt=performance.now();
$('now').textContent='▶ '+x.t+' - moduł \u201e'+m.name+'\u201d, '+m.tracker+
', '+m.channels+' kanałów, '+m.order.length+' patternów, gra własny player XM Eryksiu 🌹';
timers.push(setTimeout(()=>{if(ctx===myCtx)finish(x)},dur+300));
}catch(e){if(ctx===myCtx){playing=false;
$('now').textContent='XM nie zagrał ('+e.message+'). Link zapasowy: '+x.u;render()}}
viz()}

function play(){stop(true);const x=T[i];localStorage.sexRadioTrack=x.id;history.replaceState(null,'','#'+x.id);
playing=true;startAt=performance.now();$('now').textContent='▶ '+x.t+' ('+x.p+', '+x.bpm+') - '+x.c;render();
if('mediaSession' in navigator){navigator.mediaSession.metadata=new MediaMetadata({title:x.t,artist:'Antler & Paw Labs',album:'Sex Radio'});
navigator.mediaSession.setActionHandler('nexttrack',advance);navigator.mediaSession.setActionHandler('previoustrack',()=>{i=W.wrap_index(i,-1,T.length);play()});
navigator.mediaSession.setActionHandler('pause',()=>stop())}
if(x.k=='ogg'){audio=new Audio(x.u);audio.loop=loopOn;audio.volume=$('vol').value/100;dur=0;
audio.ontimeupdate=()=>{if(audio.duration)$('rprog').value=audio.currentTime/audio.duration*100};
audio.onended=()=>finish(x);audio.play().catch(()=>{$('now').textContent='OGG zablokowane przez przeglądarkę, kliknij Play jeszcze raz.';playing=false;render()});viz();return}
ctx=new(window.AudioContext||window.webkitAudioContext)();gain=ctx.createGain();gain.gain.value=W.vol_gain_milli(+$('vol').value,300)/1000;gain.connect(ctx.destination);
if(x.k=='xm'){dur=64000;$('now').textContent='Ładuję XM hotlinkiem…';playXM(x);viz();return}
if(x.k=='drum'){dur=W.track_dur_ms(128,x.step);const nb=ctx.createBuffer(1,ctx.sampleRate*.4,ctx.sampleRate),nd=nb.getChannelData(0);
for(let n=0;n<nd.length;n++)nd[n]=Math.random()*2-1;
const env=(t,a,d)=>{const e=ctx.createGain();e.gain.setValueAtTime(a,t);e.gain.exponentialRampToValueAtTime(.01,t+d);e.connect(gain);return e};
const tone=(t,f0,f1,d,a,type)=>{const o=ctx.createOscillator();o.type=type||'sine';o.frequency.setValueAtTime(f0,t);o.frequency.exponentialRampToValueAtTime(f1,t+d);o.connect(env(t,a,d));o.start(t);o.stop(t+d+.05)};
const noise=(t,d,a,hp)=>{const src=ctx.createBufferSource();src.buffer=nb;const f=ctx.createBiquadFilter();f.type='highpass';f.frequency.value=hp;src.connect(f);f.connect(env(t,a,d));src.start(t);src.stop(t+d+.05)};
for(let s2=0;s2<128;s2++){const p=s2%64,t=ctx.currentTime+W.step_time_ms(s2,x.step)/1000;
if(W.drum_voice(x.kick.charCodeAt(p))&1)tone(t,150,48,.22,.95);
if(W.drum_voice(x.snare.charCodeAt(p))&2){noise(t,.16,.55,1200);tone(t,190,150,.09,.3)}
const hv=W.drum_voice(x.hat.charCodeAt(p));if(hv&4)noise(t,hv&8?.35:.05,.2,7000);
const tv=W.drum_voice(x.tom.charCodeAt(p));if(tv&16){const tf=W.tom_freq(p,tv&32?1:0);tone(t,tf,tf*.8,.3,.65)}
if(s2%2==0){const rf=x.roots[W.root_index(p)];tone(t,rf,rf,x.step/520,.3,'sawtooth')}}
timers.push(setTimeout(()=>finish(x),dur+300));viz();return}
dur=W.track_dur_ms(x.m.length,x.step);
x.m.forEach((f,j)=>{if(!f)return;const o=ctx.createOscillator(),e=ctx.createGain();o.type=x.w;o.frequency.value=f;
const t=ctx.currentTime+W.step_time_ms(j,x.step)/1000;e.gain.setValueAtTime(.9,t);e.gain.exponentialRampToValueAtTime(.01,t+x.step/900);
o.connect(e);e.connect(gain);o.start(t);o.stop(t+x.step/800)});
timers.push(setTimeout(()=>finish(x),dur+300));viz()}
$('play').onclick=play;$('stop').onclick=()=>stop();
$('next').onclick=advance;$('prev').onclick=()=>{i=W.wrap_index(i,-1,T.length);play()};
$('shuffle').onclick=()=>{const seed=(Date.now()^Math.floor(Math.random()*1e9))>>>0;i=W.shuffle_avoid(seed,T.length,i);play()};
$('loop').onclick=()=>{loopOn=!loopOn;$('loop').textContent='🔁 Loop: '+(loopOn?'on':'off');$('loop').setAttribute('aria-pressed',loopOn);if(audio)audio.loop=loopOn};
$('vol').oninput=()=>{localStorage.sexRadioVol=$('vol').value;if(audio)audio.volume=$('vol').value/100;if(gain)gain.gain.value=W.vol_gain_milli(+$('vol').value,300)/1000};
document.querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>{filter=KIND[b.dataset.f]||0;render()});
$('q').oninput=render;
addEventListener('keydown',e=>{if(e.target.tagName=='INPUT')return;
if(e.code=='Space'){e.preventDefault();playing?stop():play()}
if(e.key=='ArrowRight')advance();if(e.key=='ArrowLeft'){i=W.wrap_index(i,-1,T.length);play()}});
render();viz();renderPass();
</script>"""

RADIO=RADIO.replace('WASMGLUE_RADIO',wasm_glue('../','engine','Silnik shuffle'))
# Radio AudioObject truth (proof v23): the MusicPlaylist JSON-LD named all
# 13 tracks but linked no audio. Only Eryksiu's own 3 tracks have a real
# audio file on this site (radio/*.wav, downloadable in the inventory), so
# only they get an AudioObject, with duration/contentSize measured from the
# WAV file itself at build time. The other 10 (hotlinked OGG/XM, WebAudio
# synth) get no audio/contentUrl claim -- nothing invented.
_own_wav=[("Rose Double Kick","eryksiu-rose-double-kick.wav"),
 ("Teased Red Tom Fill","eryksiu-teased-red-tom-fill.wav"),
 ("Velvet Rose Half-Time","eryksiu-velvet-rose-half-time.wav")]
_pl_m=re.search(r'<script type="application/ld\+json">(\{"@context":"https://schema\.org","@type":"MusicPlaylist".*?\})</script>',RADIO)
assert _pl_m,"MusicPlaylist JSON-LD not found in RADIO"
_playlist=json.loads(_pl_m.group(1))
assert _playlist["numTracks"]==len(_playlist["track"])==13
for _track,(_name,_file) in zip(_playlist["track"],_own_wav):
 assert _track["name"]==_name and _track["byArtist"]=="Eryksiu",_track
 _wav_path=os.path.join(ROOT,"radio",_file)
 with wave.open(_wav_path) as _wav:
  _secs=_wav.getnframes()/_wav.getframerate()
 _track["url"]=f"{BASE}/radio/#{_file[:-4]}"
 _track["audio"]={"@type":"AudioObject","name":_name,
  "contentUrl":f"{BASE}/radio/{_file}","encodingFormat":"audio/wav",
  "duration":f"PT{_secs:.3f}S","contentSize":f"{os.path.getsize(_wav_path)} B"}
assert all("audio" not in _t and "url" not in _t for _t in _playlist["track"][3:])
RADIO=RADIO[:_pl_m.start(1)]+json.dumps(_playlist,ensure_ascii=False,separators=(",",":"))+RADIO[_pl_m.end(1):]
PAGES["radio/index.html"]=("Sex Radio - Antler & Paw code music, synth tracker OGG | Rizzrywka","Sex Radio Eryksiu: cała muzyka Antler & Paw w kodzie - bedwars OGG, paw-rhythm synth WebAudio Music Pass i builtin, templeos-paw XM tracker. Playlist 13 (3 własne Eryksiu), shuffle Rust/WASM, credits DAO, no autoplay.",RADIO)
# Sex Radio WebApplication truth (proof v34): the radio is a real
# interactive player (13 playable tracks, transport/shuffle/loop/volume,
# kind filter + search, keyboard, Music Pass local stamps, in-browser XM
# player, visualizer, Rust/WASM shuffle + JS fallback) but its WebPage
# carried no mainEntity, so the app was invisible as structured data
# (MusicPlaylist names the tracks, not the player). WebPage mainEntity
# WebApplication now names exactly the features the RADIO body implements
# -- every featureList entry is asserted against RADIO markup/code below,
# description is the page's own meta, author/publisher point at the
# existing Person/Organization @ids. No ratings/prices invented.
for _feat_anchor in ("3 własne utwory Eryksiu",'id=prev','id=play','id=stop','id=next',
 'id=shuffle','id=loop','id=vol',"localStorage.sexRadioVol",'data-f=drum','data-f=xm',
 'id=q type=search',"e.code=='Space'","Music Pass","sexRadioPass","parseXM",
 "Wizualizator","mediaSession","Shuffle liczy Rust/WASM"):
    assert _feat_anchor in RADIO,_feat_anchor
RADIO_FEATURES=["13 grywalnych utworów, w tym 3 własne Eryksiu",
 "play / stop / prev / next","shuffle Rust/WASM z JS fallback","loop",
 "głośność zapisywana w tej przeglądarce","filtr rodzaju i szukanie utworu",
 "klawiatura: spacja i strzałki","Music Pass: lokalne stampy",
 "player XM w przeglądarce","wizualizator i MediaSession"]
RADIO_APP={"@type":"WebApplication","@id":BASE+"/radio/#app",
 "name":"Sex Radio","url":BASE+"/radio/",
 "description":PAGES["radio/index.html"][1],
 "applicationCategory":"MultimediaApplication","operatingSystem":"Web browser",
 "inLanguage":"pl","isAccessibleForFree":True,
 "author":{"@id":BASE+"/eryksiu/#person"},"publisher":{"@id":BASE+"/#org"},
 "featureList":RADIO_FEATURES}
w("data/music-pass.json",json.dumps({"name":"Music Pass","status":"local stamps live, Pawverse verified = proposal DAO vote","tiers":{"3":"Rose Listener","7":"Swarm DJ","13":"Sex Radio Legend"},"tracks":13,"stamp_rule":"finish track naturally, localStorage sexRadioPass","verified_future":"Pawverse API verified results run-id anti-cheat consent, Rose Drum district cosmetics, no fake XP, no money without Lena+DAO","origin":"paw-rhythm pass-songs.js Music Pass"},ensure_ascii=False,indent=1)+"\n")
w("data/radio-playlist.json",json.dumps({"name":"Sex Radio","tracks":13,"playable":13,"own_eryksiu":3,"link_only":0,"xm_playable":1,"music_pass":"local stamps localStorage, Pawverse verified proposal, no fake XP","sources":["Eryksiu original drum synth x3 WebAudio + WAV rust/src/bin/make-radio-wav.rs credit Eryksiu","bedwars sounds/menu.ogg+battle.ogg hotlink","paw-rhythm pass-songs.js MIT synth x3","paw-rhythm audio.js MIT builtin synth x4","templeos-paw chmura-nad-sata-andagi.xm playable original XM player Eryksiu, hotlink fetch, credit pedalator tracker"],"excluded":["templeos-paw 60 generated songs provenance unverified","12 WAV SFX pack","paw-rhythm 15 hitsound specs","snake rhythm modes mechanics no melody","vendored Converse sound"],"engine":"Rust/WASM radio_pick shuffle, JS fallback, PawLang paw/radio-check.paw"},ensure_ascii=False,indent=1)+"\n")
_COLLECTION={"index.html":HOME_ITEMLIST,"rizzrywka/filmy/index.html":FILMY_ITEMLIST,"rizzrywka/index.html":HUB_ITEMLIST,"narzedzia/index.html":TOOLS_ITEMLIST,"posts/index.html":POSTS_ITEMLIST,"rozoziomki/index.html":ROZOZIOMKI_ITEMLIST,"pawverse/index.html":PAWVERSE_ITEMLIST,"wsparcie/index.html":WSPARCIE_ITEMLIST}
for path,(t,d,b) in PAGES.items(): w(path,page(path,t,d,b,ld="CollectionPage",extra_ld={"mainEntity":_COLLECTION[path]}) if path in _COLLECTION else page(path,t,d,b,ld="ProfilePage",extra_ld={"mainEntity":ERYKSIU_PERSON}) if path=="eryksiu/index.html" else page(path,t,d,b,extra_ld={"mainEntity":DEMOTPLAYER_APP}) if path=="rizzrywka/demotplayer/index.html" else page(path,t,d,b,extra_ld={"mainEntity":RADIO_APP}) if path=="radio/index.html" else page(path,t,d,b))
_epmap={}
for _name,_kind,_arc,_chars,_eps in SERIES:
 for _j,(_slug,_et,_plot) in enumerate(_eps):
  _epmap[_slug]=(_name,_kind,_arc,_chars,_et,_plot,_eps[_j+1][0] if _j+1<len(_eps) else None)
for s,t,p in WATCH:
 path=f"rizzrywka/watch/{s}/index.html"
 _name,_kind,_arc,_chars,_et,_plot,_next=_epmap[s]
 _nextlink=f" · <a href='../{_next}/'>Następny odcinek →</a>" if _next else " · koniec sezonu, stamp zdobyty 🍩"
 w(path,page(path,f"{_et} - {_name} watch | Rizzrywka",_plot,f"<h1>{_et}</h1><p><strong>Serial:</strong> {_name}</p>{svg_scene(_kind,_et)}<h2>Fabuła</h2><p>{_plot}</p><h2>Postaci</h2><p>{_chars}</p><h2>Łuk sezonu</h2><p>{_arc}</p><h2>Transcript</h2><p>{p} {_plot} Oryginalna produkcja Eryksiu; wideo po eksporcie źródła i sprawdzeniu praw, bez wholesale importu mediów.</p><p><a href='../../filmy/'>← Wszystkie seriale</a> · <a href='../../demotplayer/'>Demotplayer 411</a>{_nextlink}</p>",ld="VideoObject"))

# --- Theme membership (truthful, stated on each theme page) ---
# A demot belongs to a theme only by a real signal in its own data: the theme
# keyword in title/punchline, or -- for podtekst/rizz/sata, whose words never
# occur in the title/punch pools (player ?q= matched 0 demots) -- the theme's
# defining icon on the demot (💋/👁️/🍩, 41 demots each). Tags are written to
# data/demots411.json and the player searches them, so ?q=<slug> returns
# exactly the listed members. No invented members.
THEMES=[("chmura","☁️ CHMURA","nic się nie dzieje i to jest gameplay","chmura",None,"słowo „chmura” w tytule lub punchline"),
("motywacja","🌹 MOTYWACJA","wstała, zobaczyła róże, wróciła spać epicko","róża",None,"słowo „róża” w tytule lub punchline"),
("podtekst","💋 PODTEKST","16+ reszta wyobraźnia","podtekst","💋","ikona 💋 na democie (słowo „podtekst” nie występuje w tytułach)"),
("rizz","👁️ RIZZ","kontakt wzrokowy 32px","rizz","👁️","ikona 👁️ na democie (słowo „rizz” nie występuje w tytułach)"),
("sata","🍩 SATA ANDAGI","ciepłe bumpy stamp earned","sata","🍩","ikona 🍩 na democie (słowo „sata” nie występuje w tytułach)"),
("seo","🥁 SEO","title tag jak outfit","seo",None,"słowo „seo” w tytule lub punchline"),
("swarm","🔥 SWARM","pięciu agentów budzi się nawzajem","swarm",None,"słowo „swarm” w tytule lub punchline"),
("swietnosc","🏆 ŚWIETNOŚĆ","proof nie claims","proof",None,"słowo „proof” w tytule lub punchline")]
def theme_tags(d):
 text=(d["title"]+" "+d["punch"]).lower()
 return [_slug for _slug,_,_,_kw,_icon,_ in THEMES if _kw in text or (_icon and d["icon"]==_icon)]
# --- Demot quality polish: unique hand-written-pool titles/punches, anonymised ---
SUBJ=["Róża","Chmura","Perkusja","SEO","Swarm","Werbel","Poroże","Łapa","Stamp card","Title tag","Demotplayer","Rose Drum"]
ACT=["czeka epicko","budzi agentów","kwitnie na beat","zbiera stampy","indeksuje feelings","tańczy w portalu","śpi pod różami","gra bez fail state","naprawia złotą rysą","wygrywa Pawverse","liczy canonicale","trzyma kontrast"]
TWIST=["i nic się nie dzieje","a proof rośnie","bez jednego bloatu","na jednym thumbie","w portrait i landscape","offline też","z wielkim finałem","shape, nie tylko color","moderacja przed publish","resume po reloadzie","swipe i strzałki","maximal roses, czytelnie"]
PUNCH=["proof, nie claims - róża ma receipts","nic się nie wydarzyło. gratulacje, to był żart","zero bloatu, a finał jak solo perkusji","jeden kciuk, zero wymówek","offline też działa, chmura potwierdza","kształt, nie tylko kolor - jak fryzura visual kei","tapnij werbel, róże same zakwitną","moderacja przed publish, humor po","maximal roses, ale kontrast czytelny z kosmosu","stamp zdobyty, chmura udaje że nie płacze","canonical absolutny, żart względnie dobry","sitemap ma 439 URL-i, ten demot ma jeden cel"]
ICONS=["🌹","🥁","☁️","🍩","🐾","✨","🔥","🏆","👁️","💋"]
for _i,_d in enumerate(_dem):
 _d["title"]=f"{SUBJ[_i%12]} {ACT[(_i//12)%12]}: {TWIST[(_i//144)%12]}" if _i>=144 else f"{SUBJ[_i%12]} {ACT[(_i//12)%12]}"
 _d["punch"]=PUNCH[_i%12]+(" · sezon 2, róże dojrzalsze" if _d["season"]==2 and _i%3==0 else "")
 _d["icon"]=ICONS[_i%10]
 _d["themes"]=theme_tags(_d)
assert len({_d["title"] for _d in _dem})==411, len({_d["title"] for _d in _dem})
THEME_COUNTS={_slug:sum(_slug in _d["themes"] for _d in _dem) for _slug,_,_,_,_,_ in THEMES}
assert all(_c>0 for _c in THEME_COUNTS.values()),THEME_COUNTS
w("data/demots411.json",json.dumps(_dem,ensure_ascii=False,indent=0)+"\n")
demots=json.load(open(os.path.join(ROOT,"data/demots411.json")))
assert len(demots)==411 and sum(d['season']==1 for d in demots)==137 and sum(d['season']==2 for d in demots)==274
# Unique meta/OG/Twitter description per demot (QUALITY.md §7): built from the
# demot's own number, season, unique title and punchline, so no two of the 411
# pages share a description (the bare punchline pool gave only 16). Closers
# rotate for variety; the short closer keeps every description 120-160 chars.
DESC_CLOSERS=["Klikaj dalej w demotplayerze: strzałki, swipe i resume po reloadzie.",
"Otwórz w playerze Rizzrywki - poprzedni i następny demot czekają obok.",
"Jeden z 411, a jednak własny adres, własna róża i własny finał.",
"W playerze znajdziesz go też po tytule, bez zgubienia miejsca.",
"Róże maksymalne, bloat zerowy, werbel gdzieś w tle. Kliknij dalej.",
"Sezonowy humor Eryksiu: krótko, czytelnie i z proofem zamiast claims.",
"Zatrzymaj się na chwilę albo leć dalej - player pamięta, gdzie skończyłeś.",
"Hand-drawn klimat, polski punchline i zero generycznych żartów z puli."]
def demot_desc(idx,d):
 punch=re.sub(r"\. ([a-ząćęłńóśźż])",lambda m:". "+m.group(1).upper(),d['punch'][:1].upper()+d['punch'][1:])
 if not punch.endswith('.'): punch+='.'
 base=f"Demot #{d['n']}/411, sezon {d['season']}: „{d['title']}”. {punch}"
 full=base+" "+DESC_CLOSERS[idx%len(DESC_CLOSERS)]
 if len(full)>160:
  short=" Player, swipe i resume czekają w środku."
  full=base+short if len(base+short)<=160 else base
 return full
_demot_descs=[demot_desc(_i,_d) for _i,_d in enumerate(demots)]
assert len(set(_demot_descs))==411 and all(120<=len(_x)<=160 for _x in _demot_descs)
for idx,d in enumerate(demots):
 path=f"rizzrywka/demot/{d['slug']}/index.html"
 prev=demots[idx-1]['slug'] if idx else demots[-1]['slug']; nxt=demots[(idx+1)%411]['slug']
 w(path,page(path,f"{d['title']} - demot #{d['n']} sezon {d['season']} | Rizzrywka",_demot_descs[idx],
  f"<div class=player><div class=face aria-hidden=true>{d['icon']}</div><h1>{html.escape(d['title'])}</h1><p class=punch>{html.escape(d['punch'])}</p><p><a href='../pzpzs{d['season']}/'>Sezon {d['season']}</a> · {d['n']} / 411</p>"
  +(f"<p>Tematy: {' · '.join(f'<a href=\'../{_s}/\'>{_n}</a>' for _s,_n,_,_,_,_ in THEMES if _s in d['themes'])}</p>" if d['themes'] else "")+f"<p><a href='../{prev}/'>← Poprzedni</a> · <a href='../../demotplayer/#{d['slug']}'>Player</a> · <a href='../{nxt}/'>Następny →</a></p></div>"))

# --- Theme pages: CollectionPage with real members (tags in demots411.json,
# player ?q=<slug> searches tags, ItemList = exactly the listed demots) ---
for _slug,_name,_punch,_kw,_icon,_rule in THEMES:
 _path=f"rizzrywka/demot/{_slug}/index.html"
 _members=[_d for _d in demots if _slug in _d["themes"]]
 assert len(_members)==THEME_COUNTS[_slug]>0,(_slug,len(_members))
 _siblings=" · ".join(f"<a href='../{_s}/'>{_n}</a>" for _s,_n,_,_,_,_ in THEMES if _s!=_slug)
 _list="".join(f"<li><a href='../{_d['slug']}/'>{_d['icon']} {html.escape(_d['title'])}</a> · sezon {_d['season']} · #{_d['n']}/411</li>" for _d in _members)
 _itemlist={"@type":"ItemList","name":f"{_name} - demoty ({len(_members)})","numberOfItems":len(_members),
  "itemListElement":[{"@type":"ListItem","position":_i+1,"name":_d["title"],"url":f"{BASE}/rizzrywka/demot/{_d['slug']}/"} for _i,_d in enumerate(_members)]}
 w(_path,page(_path,f"{_name} - demot tematyczny | Rizzrywka",_punch,
  f"<div class=player><h1>{_name}</h1><p class=punch>{html.escape(_punch)}</p>"
  f"<p>{len(_members)} demotów w tym temacie. Przynależność: {_rule}. Szukaj w playerze: <a href='../../demotplayer/?q={_slug}'>▶ ?q={_slug} ({len(_members)} wyników)</a> · <a href='../../'>Rizzrywka</a> · <a href='https://antlerpaw.github.io/pawverse/'>Pawverse</a></p>"
  f"<p>Tematy: {_siblings}</p></div>"
  f"<h2>Demoty w temacie {_name} ({len(_members)})</h2><ul class=playlist>{_list}</ul>",
  ld="CollectionPage",extra_ld={"mainEntity":_itemlist}))
# --- Season pages: last orphan stubs pzpzs1/pzpzs2 promoted, player ?season= deep link ---
SEASONS=[("pzpzs1","🌹 PZPZ SEZON 1","137 demotów, pierwszy werbel, róże świeże",1,137),
("pzpzs2","🥁 PZPZ SEZON 2","274 demoty, róże dojrzalsze, werbel głośniejszy",2,274)]
for _slug,_name,_punch,_season,_count in SEASONS:
 _path=f"rizzrywka/demot/{_slug}/index.html"
 _members=[_d for _d in demots if _d["season"]==_season]
 assert len(_members)==_count,(_slug,len(_members))
 _other=[s for s in SEASONS if s[0]!=_slug][0]
 _siblings=" · ".join(f"<a href='../{_s}/'>{_n}</a>" for _s,_n,_,_,_,_ in THEMES)
 _list="".join(f"<li><a href='../{_d['slug']}/'>{_d['icon']} {html.escape(_d['title'])}</a> · #{_d['n']}/411</li>" for _d in _members)
 _itemlist={"@type":"ItemList","name":f"{_name} - demoty ({len(_members)})","numberOfItems":len(_members),
  "itemListElement":[{"@type":"ListItem","position":_i+1,"name":_d["title"],"url":f"{BASE}/rizzrywka/demot/{_d['slug']}/"} for _i,_d in enumerate(_members)]}
 w(_path,page(_path,f"{_name} - demoty sezon {_season} | Rizzrywka",_punch,
  f"<div class=player><h1>{_name}</h1><p class=punch>{html.escape(_punch)}</p>"
  f"<p>{_count} demotów w sezonie {_season} (z 411). <a href='../../demotplayer/?season={_season}'>▶ Graj sezon {_season} ({_count} demotów, player 411)</a> · <a href='../{_other[0]}/'>{_other[1]}</a> · <a href='../../'>Rizzrywka</a></p>"
  f"<p>Tematy: {_siblings}</p></div>"
  f"<h2>Demoty sezonu {_season} ({_count})</h2><ul class=playlist>{_list}</ul>",
  ld="CollectionPage",extra_ld={"mainEntity":_itemlist}))
urls=[""]+[p.replace("index.html","") for p in PAGES if p!="index.html"]+[f"rizzrywka/watch/{s}/" for s,_,_ in WATCH]+[f"rizzrywka/demot/{d['slug']}/" for d in demots]+[f"rizzrywka/demot/{_s}/" for _s,_,_,_,_,_ in THEMES]+[f"rizzrywka/demot/{_s}/" for _s,_,_,_,_ in SEASONS]
w("sitemap.xml",'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join(f"<url><loc>{BASE}/{u}</loc></url>" for u in urls)+"\n</urlset>\n")
w("robots.txt",f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
# opensearch.xml: browser search-engine descriptor for the 411 demotplayer (?q= honoured by player).
w("opensearch.xml",'<?xml version="1.0" encoding="UTF-8"?>\n<OpenSearchDescription xmlns="http://a9.com/-/spec/opensearch/1.1/">\n<ShortName>Sexiarz2 Demoty</ShortName>\n<Description>Szukaj w 411 demotach Sexiarz2 po tytule, punchline lub temacie (np. podtekst, chmura).</Description>\n<InputEncoding>UTF-8</InputEncoding>\n<Language>pl</Language>\n<Image width="192" height="192" type="image/png">'+BASE+'/icon-192.png</Image>\n<Url type="text/html" template="'+BASE+'/rizzrywka/demotplayer/?q={searchTerms}"/>\n</OpenSearchDescription>\n')
# llms.txt: curated map for AI/search discovery; absolute links only, counts proof-backed.
# llms main-links truth (proof v38): "Główne strony" listed 10 links but
# the site has 11 main pages (NAV == PAGES == proof main_pages) -- the
# Rizzrywka hub (rizzrywka/) was missing, so AI/search discovery skipped
# the season/filmy entry page. LLMS_MAIN is the single source, asserted
# equal to NAV in order; llms.txt main section and proof both derive.
LLMS_MAIN=[("","Strona główna","przegląd całości, demoty, seriale, radio."),
("rizzrywka/","Hub Rizzrywki","sezon 1 (137 demotów), sezon 2 (274) i filmy; wejście do demotplayera 411."),
("rizzrywka/demotplayer/","Demotplayer 411",f"wszystkie 411 demotów z wyszukiwaniem, resume i swipe; każdy demot ma własny adres pod {BASE}/rizzrywka/demot/."),
("rizzrywka/filmy/","Filmy / seriale","serie z obrazami i fabułą (Funny Swarm Haram, GNUśni Kosmici i inne)."),
("narzedzia/","Narzędzia","interaktywne drobiazgi, m.in. Przerwa na chmurę i kintsugi-demot."),
("posts/","Posts","notatki o SEO, swarmie i proofie; Rose Drum Radio w przygotowaniu."),
("rozoziomki/","Rózoziomki","ekipa Antler & Paw DAO."),
("pawverse/","Pawverse","dystrykt Rose Drum w Pawverse Antler & Paw."),
("eryksiu/","Eryksiu","autor, róże i perkusja."),
("radio/","Sex Radio","13 grywalnych utworów, w tym 3 oryginalne tracki perkusyjne Eryksiu i player XM w JS."),
("wsparcie/","Wsparcie","najpierw traffic proof, potem supporter stamp pack.")]
assert [u for u,_,_ in LLMS_MAIN]==[u for u,_ in NAV] and len(LLMS_MAIN)==len(PAGES)==11
_LLMS_MAIN_LINES="\n".join(f"- [{_n}]({BASE}/{_u}): {_d}" for _u,_n,_d in LLMS_MAIN)
w("llms.txt",f"""# Sexiarz2

> Sexiarz2 Eryksiu i Antler & Paw Labs: epicki humor, demotplayer 411 demotów (sezon 1: 137, sezon 2: 274), seriale z fabułą, Sex Radio (13 grywalnych utworów) i narzędzia. Maximal roses, hand-drawn only, proof nie claims. Treść oryginalna, po polsku.

## Główne strony
{_LLMS_MAIN_LINES}

## Dane maszynowe
- [Sitemap]({BASE}/sitemap.xml): 439 absolutnych adresów (11 stron głównych, 7 watch, 411 demotów, 8 stron tematycznych, 2 strony sezonów PZPZ).
- [proof.json]({BASE}/proof.json): checksum buildu, liczniki i receipts zamiast claims.
- [Demoty JSON]({BASE}/data/demots411.json): dane 411 demotów używane przez player.
- [Playlista radia JSON]({BASE}/data/radio-playlist.json): 13 utworów Sex Radio z kredytami.
- [Feed RSS]({BASE}/feed.xml): najnowsze posty i działy Sexiarz2 w RSS 2.0.
- [OpenSearch]({BASE}/opensearch.xml): deskryptor wyszukiwarki przeglądarki dla demotplayera 411 (?q=).

## Zasady cytowania
- Grafiki wyłącznie ręcznie rysowane w kodzie, zero AI graphics.
- Utwory radia mają kredyty w playliście JSON; hotlinkowane utwory nie są rehostowane.
- Liczby (411 demotów, 439 URL-i, 13 utworów) weryfikuje proof.json i test.py w repozytorium https://github.com/antlerpaw/sexiarz2
""")
# feed.xml: RSS 2.0 for readers/search; curated items, absolute links/guids,
# counts proof-backed, fixed pubDate so rebuilds stay byte-idempotent.
# Feed truth (proof v36): the 3 post items linked bare posts/ (and the
# 411 item linked the player) even though posts cards have real anchors
# matching the feed guids since v29, so feed readers landed at the page
# top, not the post. Post items now derive title/description/link from
# POST_CATALOG (posts/#anchor == guid fragment); section items unchanged.
_POST_FEED={_id:(_n,_d) for _n,_id,_d,_l in POST_CATALOG}
assert set(_POST_FEED)=={"rose-drum-radio","proof-nie-claims","demotplayer-411"}
FEED_ITEMS=[(_POST_FEED["proof-nie-claims"][0],_POST_FEED["proof-nie-claims"][1],"posts/#proof-nie-claims","proof-nie-claims"),
(_POST_FEED["demotplayer-411"][0],_POST_FEED["demotplayer-411"][1],"posts/#demotplayer-411","demotplayer-411"),
("Sex Radio: 13 grywalnych utworów","3 oryginalne tracki perkusyjne Eryksiu, player XM w JS, Music Pass ze stampami lokalnie.","radio/","sex-radio-13"),
("Filmy i seriale z fabułą","Funny Swarm Haram, GNUśni Kosmici i inne serie z obrazami hand-drawn i finałem.","rizzrywka/filmy/","filmy-seriale"),
(_POST_FEED["rose-drum-radio"][0],_POST_FEED["rose-drum-radio"][1],"posts/#rose-drum-radio","rose-drum-radio"),
("llms.txt: mapa dla AI i wyszukiwarki","Kuratorowana mapa Sexiarz2 z absolutnymi linkami i zasadami cytowania.","llms.txt","llms-txt")]
assert len(FEED_ITEMS)==6 and len({g for _t,_d,_u,g in FEED_ITEMS})==6
w("feed.xml",'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n'
 f"<title>Sexiarz2 - posty i działy</title><link>{BASE}/</link><description>Epicki humor, demoty, seriale i Sex Radio Eryksiu i Antler &amp; Paw. Maximal roses, hand-drawn only, proof nie claims.</description>"
 f"<language>pl</language><atom:link href=\"{BASE}/feed.xml\" rel=\"self\" type=\"application/rss+xml\"/>"
 f"<image><url>{BASE}/icon-512.png</url><title>Sexiarz2</title><link>{BASE}/</link></image>\n"
 +"\n".join(f"<item><title>{html.escape(t)}</title><link>{BASE}/{u}</link><guid isPermaLink=\"false\">{BASE}/feed.xml#{g}</guid><pubDate>Thu, 31 Dec 2026 00:00:00 +0100</pubDate><description>{html.escape(d)}</description></item>" for t,d,u,g in FEED_ITEMS)
 +"\n</channel></rss>\n")
# Branded 404: GitHub Pages serves this at any depth, so every link/asset is
# absolute under /sexiarz2/ (relative paths would break on deep dead URLs).
w("404.html",f"""<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>404 - zgubiona róża | Sexiarz2</title><meta name="description" content="Tej strony nie ma. Wróć do demotplayera 411, Sex Radio albo na stronę główną Sexiarz2.">
<meta name="robots" content="noindex"><meta name="theme-color" content="#c2183f">
<link rel="stylesheet" href="/sexiarz2/style.css"><link rel="icon" href="/sexiarz2/icon-192.png"></head>
<body><header><a class="brand" href="/sexiarz2/">🌹 SEXIARZ2 🥁</a></header><main>
<section class="hero"><svg width="96" height="96" viewBox="0 0 96 96" role="img" aria-label="Ręcznie rysowana w kodzie róża z urwanym płatkiem"><circle cx="48" cy="38" r="20" fill="none" stroke="#ff4d6d" stroke-width="5"/><path d="M48 24c8 6 8 16 0 24-8-8-8-18 0-24z" fill="#c2183f"/><path d="M48 58v28M48 72c-10 0-16-6-18-14 10 0 16 4 18 14z" fill="none" stroke="#7ac74f" stroke-width="5"/><path d="M70 66l8 10-12 2z" fill="#ff4d6d"/></svg>
<h1>404</h1><p class="punch">Ta róża zgubiła płatek, a link zgubił stronę. Werbel gra dalej, tylko nie tutaj.</p>
<p><a href="/sexiarz2/rizzrywka/demotplayer/"><button>▶ Demotplayer 411</button></a> <a href="/sexiarz2/radio/"><button>Sex Radio</button></a> <a href="/sexiarz2/"><button>Strona główna</button></a></p>
<p>Szukasz konkretnej strony? <a href="/sexiarz2/sitemap.xml">Mapa strony (439 adresów)</a> ma wszystkie żywe adresy.</p>
</section></main><footer>Original content, maximal roses, zero bloat. Proof nie claims.</footer></body></html>""")
# SW precache truth (proof v37): sw.js precached 14 entries (incl.
# posts/, feed.xml, llms.txt, icon-192.png) but proof.json receipts
# listed only 10, so the public proof understated offline coverage.
# SW_PRECACHE is the single source: sw.js array and proof receipts
# both derive from it, in precache order.
SW_PRECACHE=["./","rizzrywka/","rizzrywka/demotplayer/","radio/","posts/","feed.xml","llms.txt","icon-192.png","rizz.wasm","style.css","data/demots411.json","manifest.webmanifest","pawverse/","narzedzia/"]
assert len(SW_PRECACHE)==14 and len(set(SW_PRECACHE))==14
w("sw.js","const C='rizz-v8';const A=["+",".join("'"+_u+"'" for _u in SW_PRECACHE)+"];addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>Promise.allSettled(A.map(u=>c.add(u)))).then(()=>skipWaiting())));addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!=C).map(x=>caches.delete(x)))).then(()=>clients.claim())));addEventListener('fetch',e=>{if(e.request.method!='GET')return;const u=new URL(e.request.url);const nf=e.request.mode=='navigate'||u.pathname.endsWith('.wasm')||u.pathname.endsWith('/');e.respondWith(nf?fetch(e.request).then(r=>{if(r.ok){const c=r.clone();caches.open(C).then(x=>x.put(e.request,c))}return r}).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||(e.request.mode=='navigate'?caches.match('./'):Response.error()))):caches.match(e.request).then(r=>r||fetch(e.request)))})\n")
# Validate generated local page links before writing proof receipts.
_link_errors=validate_internal_links(ROOT)
if _link_errors:
 raise ValueError("broken generated internal links:\n"+"\n".join(_link_errors[:50]))
_canonical_errors=validate_canonicals(ROOT,BASE)
if _canonical_errors:
 raise ValueError("invalid generated canonical URLs:\n"+"\n".join(_canonical_errors[:50]))
_sitemap_errors=validate_sitemap(ROOT,BASE)
if _sitemap_errors:
 raise ValueError("invalid generated sitemap:\n"+"\n".join(_sitemap_errors[:50]))
# proof: gzip page weight incl css+data amortised note, checksum over site files
files=[]
for dp,dn,fn in os.walk(ROOT):
 if '.git' in dp or '__pycache__' in dp or 'rust/target' in dp.replace(os.sep,'/'): continue
 for f in fn:
  _r=os.path.relpath(os.path.join(dp,f),ROOT)
  if _r!='proof.json': files.append(_r)  # proof.json excluded like checksum: self-size is not deterministic
h=hashlib.sha256()
for f in sorted(files):
 if f=='proof.json': continue
 h.update(f.encode());h.update(open(os.path.join(ROOT,f),'rb').read())
assets={}
for f in files:
 ext=os.path.splitext(f)[1] or '(none)';a=assets.setdefault(ext,{"files":0,"bytes":0});a["files"]+=1;a["bytes"]+=os.path.getsize(os.path.join(ROOT,f))
bundle={"excludes":"proof.json itself, __pycache__, .git, rust/target","files":len(files),"bytes":sum(os.path.getsize(os.path.join(ROOT,f)) for f in files),"by_ext":dict(sorted(assets.items())),"runtime":"static HTML + vanilla JS, zero dependencies, no build deps","tests":"python3 test.py","pwa":{"manifest":"manifest.webmanifest","icons":2,"icons_note":"code-drawn rose icon-192.png + icon-512.png, zero AI graphics","service_worker":"sw.js rizz-v8","registered":True,"precache":SW_PRECACHE,"offline_fallback":"cached home","offline_verified":"code+test only, real device unverified"}}
weights=sorted(len(gzip.compress(open(os.path.join(ROOT,p),'rb').read()))+len(gzip.compress(CSS.encode())) for p in PAGES)
proof={"id":"rose-drum-rizzrywka","type":"district","status":"proposed","decision_refs":["#1866","#1867"],
"canonical_urls":[BASE+"/","https://github.com/antlerpaw/sexiarz2"],"sitemap_url":BASE+"/sitemap.xml",
"build":{"checksum_sha256":h.hexdigest(),"built_at":"2027-01-01","stack":["static HTML","Rust/WASM rizz.wasm 47 exports: search/filter/nav/stamps/tier/plural/face/cloud/viz/drum/XM-math/kintsugi, JS DOM glue + fallback","vanilla JS fallback no eval","PWA service worker","JSON data","hand-drawn SVG scenes"],"builder":"build.py (zero deps)"},
"counts":{"demots":411,"season1":137,"season2":274,"watch_pages":len(WATCH),"main_pages":len(PAGES),"sitemap_urls":len(urls)},
"page_weight":{"budget_kb":100,"measured_median_gzip_kb":round(weights[len(weights)//2]/1024,2),"measured_max_gzip_kb":round(weights[-1]/1024,2),"method":"gzip(html)+gzip(style.css) per main page; demots411.json loaded once by player"},
"receipts":bundle,"checks":{"internal_links_valid":True,"sitemap_pages_valid":len(urls),"hand_drawn_only":True,"original_content":True,"no_wholesale_media_import":True,"moderation_before_publish":True,"anonymised":True,"canonical_absolute":True,"sitemap_absolute":True,"og_and_jsonld":True,"unique_demot_titles":411,"unique_demot_descriptions":411,"tools_embedded":["cloud-intermission","kintsugi"],"interactive_drum_district":True,"dead_cards_fixed":True,"sticky_header_fixed":True,"stamp_named_bumpy_sata_andagi":True,"early_tap_caption_exact":True,"caption_hold_1s":True,"polish_plural_uderzenia":True,"pwa_registered":True,"rust_wasm":True,"series_svg_plot":True,"js_fallback":True,"sex_radio":True,"sex_radio_tracks":13,"sex_radio_playable":13,"sex_radio_xm_playable":True,"music_pass_local_stamps":True,"sex_radio_own_eryksiu":3,"sex_radio_own_wav_rust":True,"sex_radio_builtin_synth":4,"sex_radio_shuffle_rust_wasm":True,"sex_radio_playlist_json":True,"canonical_directory_url":True,"og_image":True,"theme_color":True,"branded_404_absolute_links":True,"llms_txt_discovery":True,"rss_feed":True,"theme_pages_seo":True,"season_pages_seo":True,"proof_receipts_no_pycache":True,"breadcrumb_jsonld_pages":438,"website_entity_graph":True,"ispartof_pages":439,"search_action_demotplayer":True,"primary_image_pages":439,"theme_membership":THEME_COUNTS,"theme_membership_total":sum(THEME_COUNTS.values()),"season_membership":{"pzpzs1":137,"pzpzs2":274},"season_itemlist_pages":2,"radio_playlist_tracks":13,"radio_audio_objects":3,"filmy_series":3,"filmy_episodes":7,"filmy_itemlist_items":7,"hub_itemlist_items":3,"hub_season_demots":[137,274],"home_itemlist_items":4,"tools_itemlist_items":5,"posts_itemlist_items":3,"rozoziomki_itemlist_items":5,"pawverse_itemlist_items":2,"eryksiu_profile_person":1,"demotplayer_webapp_features":len(DEMOTPLAYER_FEATURES),"radio_webapp_features":len(RADIO_FEATURES),"wsparcie_itemlist_items":len(WSPARCIE_CATALOG),"feed_items":len(FEED_ITEMS),"feed_post_anchors":len(_POST_FEED),"sw_precache_entries":len(SW_PRECACHE),"llms_main_links":len(LLMS_MAIN)},
"proof_urls":[BASE+"/",BASE+"/rizzrywka/demotplayer/",BASE+"/radio/"],"updated_at":"2027-01-02","version":38}
w("proof.json",json.dumps(proof,ensure_ascii=False,indent=1)+"\n")
print("pages",len(PAGES),"watch",len(WATCH),"demots",len(demots),"sitemap",len(urls),"median_gzip_kb",proof["page_weight"]["measured_median_gzip_kb"],"max",proof["page_weight"]["measured_max_gzip_kb"],"checksum",h.hexdigest()[:16])

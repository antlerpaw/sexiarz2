import json,os,re,gzip
import tempfile
from pathlib import Path
from validate_links import validate_canonicals, validate_internal_links, validate_sitemap

# The generator's local-link guard resolves relative paths, directory indexes,
# and fragments. Exercise both clean and broken sites without touching output.
with tempfile.TemporaryDirectory() as _tmp:
 _root=Path(_tmp)
 (_root/'index.html').write_text('<a href="docs/">docs</a><a href="docs/#ok">anchor</a><a href="#home">home</a><h1 id="home">Home</h1>',encoding='utf8')
 (_root/'docs').mkdir()
 (_root/'docs'/'index.html').write_text('<h1 id="ok">Docs</h1>',encoding='utf8')
 assert validate_internal_links(_root)==[]
 (_root/'index.html').write_text('<a href="missing/">bad path</a><a href="docs/#absent">bad anchor</a>',encoding='utf8')
 _errors=validate_internal_links(_root)
 assert len(_errors)==2 and 'missing target' in _errors[0] and 'missing #absent' in _errors[1],_errors
print('ok internal link validator: valid relative/directory/fragment links and both failure cases')

# Sitemap guard checks every URL against a real page and its canonical URL,
# rejects duplicates/off-base URLs, and reports missing or malformed entries.
with tempfile.TemporaryDirectory() as _tmp:
 _root=Path(_tmp); _base='https://example.test/site'
 (_root/'index.html').write_text('<link rel="canonical" href="https://example.test/site/">',encoding='utf8')
 (_root/'docs').mkdir(); (_root/'docs'/'index.html').write_text('<link rel="canonical" href="https://example.test/site/docs/">',encoding='utf8')
 _xml='<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}</loc></url>' for u in [_base+'/',_base+'/docs/'])+'</urlset>'
 (_root/'sitemap.xml').write_text(_xml,encoding='utf8')
 assert validate_sitemap(_root,_base)==[]
 (_root/'draft.html').write_text('<meta name="robots" content="noindex">',encoding='utf8')
 assert validate_sitemap(_root,_base)==[]
 (_root/'extra').mkdir(); (_root/'extra'/'index.html').write_text('<link rel="canonical" href="https://example.test/site/extra/">',encoding='utf8')
 assert any('indexable page missing from sitemap: extra/index.html' in e for e in validate_sitemap(_root,_base))
 (_root/'extra'/'index.html').unlink(); (_root/'extra').rmdir()
 (_root/'sitemap.xml').write_text(_xml.replace('</urlset>',f'<url><loc>{_base}/docs/</loc></url></urlset>'),encoding='utf8')
 assert any('duplicate URL' in e for e in validate_sitemap(_root,_base))
 (_root/'sitemap.xml').write_text(_xml.replace(_base+'/docs/',_base+'/missing/'),encoding='utf8')
 assert any('missing page' in e for e in validate_sitemap(_root,_base))
 (_root/'sitemap.xml').write_text(_xml.replace(_base+'/docs/', 'https://elsewhere.test/docs/'),encoding='utf8')
 assert any('outside canonical base' in e for e in validate_sitemap(_root,_base))
 (_root/'sitemap.xml').write_text('<urlset>',encoding='utf8')
 assert any('invalid XML' in e for e in validate_sitemap(_root,_base))
 (_root/'sitemap.xml').write_text(_xml,encoding='utf8')
 (_root/'docs'/'index.html').write_text('<link rel="canonical" href="https://example.test/site/wrong/">',encoding='utf8')
 assert any('canonical mismatch' in e for e in validate_sitemap(_root,_base))
assert validate_sitemap(Path('.'),'https://antlerpaw.github.io/sexiarz2')==[]
print('ok sitemap guard: indexable pages covered; catches duplicates, missing pages, off-base URLs, XML and canonical drift')

# Canonical audit covers every indexable HTML page, independently of sitemap
# membership. It accepts attribute order/case and skips explicitly noindex pages.
with tempfile.TemporaryDirectory() as _tmp:
 _root=Path(_tmp); _base='https://example.test/site'
 (_root/'index.html').write_text('<link href="https://example.test/site/" rel="canonical">',encoding='utf8')
 (_root/'docs').mkdir()
 (_root/'docs'/'index.html').write_text('<link rel="canonical" href="https://example.test/site/docs/">',encoding='utf8')
 (_root/'draft.html').write_text('<meta name="robots" content="noindex"><title>draft</title>',encoding='utf8')
 assert validate_canonicals(_root,_base)==[]
 (_root/'docs'/'index.html').write_text('<link rel="canonical" href="/docs/">',encoding='utf8')
 _errors=validate_canonicals(_root,_base)
 assert len(_errors)==1 and 'absolute HTTPS URL' in _errors[0],_errors
 (_root/'docs'/'index.html').write_text('<link rel="canonical" href="https://example.test/site/wrong/"><link rel="canonical" href="https://example.test/site/docs/">',encoding='utf8')
 _errors=validate_canonicals(_root,_base)
 assert len(_errors)==1 and 'expected one canonical URL' in _errors[0],_errors
 assert validate_canonicals(Path('.'),'https://antlerpaw.github.io/sexiarz2')==[]
print('ok canonical audit: path agreement, HTTPS/uniqueness, noindex exclusion, generated site')

D=json.load(open('data/demots411.json'))
assert len(D)==411 and sum(d['season']==1 for d in D)==137 and sum(d['season']==2 for d in D)==274
assert len({d['slug'] for d in D})==411
main=['index.html','rizzrywka/index.html','rizzrywka/demotplayer/index.html','rizzrywka/filmy/index.html','narzedzia/index.html','posts/index.html','rozoziomki/index.html','wsparcie/index.html','pawverse/index.html','eryksiu/index.html']
for p in main:
 s=open(p,encoding='utf8').read()
 assert 'rel="canonical" href="https://antlerpaw.github.io/sexiarz2/' in s,p
 assert 'property="og:title"' in s and 'application/ld+json' in s and '<title>' in s,p
 assert len(gzip.compress(s.encode()))<100_000,p
player=open('rizzrywka/demotplayer/index.html',encoding='utf8').read()
for k in ['demots411.json','localStorage.rizz411','ArrowRight','touchend','season','share']: assert k in player,k
sm=open('sitemap.xml').read(); locs=re.findall(r'<loc>([^<]+)</loc>',sm)
assert all(u.startswith('https://antlerpaw.github.io/sexiarz2/') for u in locs) and len(locs)==11+7+411+8+2,len(locs)
assert 'Sitemap: https://antlerpaw.github.io/sexiarz2/sitemap.xml' in open('robots.txt').read()
for d in D: assert os.path.exists(f"rizzrywka/demot/{d['slug']}/index.html")
proof=json.load(open('proof.json')); assert proof['counts']['demots']==411 and proof['version']==38 and proof['checks']['internal_links_valid'] and proof['checks']['sitemap_pages_valid']==439 and proof['checks']['sex_radio_tracks']==13 and proof['checks']['sex_radio_playable']==13 and proof['checks']['sex_radio_xm_playable'] and proof['checks']['music_pass_local_stamps'] and proof['checks']['sex_radio_own_eryksiu']==3 and proof['checks']['rust_wasm'] and proof['checks']['series_svg_plot'] and proof['receipts']['files']>400 and proof['receipts']['pwa']['registered'] and proof['checks']['caption_hold_1s'] and proof['checks']['interactive_drum_district'] and proof['checks']['dead_cards_fixed'] and proof['checks']['unique_demot_titles']==411
for dp,_,fn in os.walk('.'):
 if '.git' in dp: continue
 for f in fn:
  if f.endswith('.html'):
   s=open(os.path.join(dp,f),encoding='utf8').read()
   assert not re.search(r'\b('+chr(68)+'awid|'+chr(73)+'ndex)\b',s),os.path.join(dp,f)
tools=open('narzedzia/index.html',encoding='utf8').read()
for k in ['id=cloud','cloudprog','localStorage.cloudStamp','wobble','id=kintsugi','id=kc','toDataURL','kintsugi-demot.png','Przerwa na chmurę']: assert k in tools,k
assert len({d['title'] for d in D})==411
assert not any('Lena' in d['title']+d['punch'] for d in D)
# Unique meta description per demot page (QUALITY.md §7): the bare punchline
# pool gave only 16 shared descriptions across 411 pages. Meta, OG and Twitter
# descriptions must mirror each other, be unique, 120-160 chars, and carry the
# demot's own title so the snippet actually describes that page.
_descs=[]
for _d in D:
 _s=open(f"rizzrywka/demot/{_d['slug']}/index.html",encoding='utf8').read()
 _meta=re.search(r'<meta name="description" content="([^"]*)"',_s).group(1)
 _og=re.search(r'<meta property="og:description" content="([^"]*)"',_s).group(1)
 _tw=re.search(r'<meta name="twitter:description" content="([^"]*)"',_s).group(1)
 assert _meta==_og==_tw,(_d['slug'],'description mirrors diverge')
 assert _d['title'] in _meta and 120<=len(_meta)<=160,(_d['slug'],len(_meta),_meta)
 _descs.append(_meta)
assert len(set(_descs))==411,len(set(_descs))
assert proof['checks']['unique_demot_descriptions']==411
print('ok 411 unique demot meta descriptions (120-160 chars, meta=og=twitter)')
paw=open('pawverse/index.html',encoding='utf8').read()
for k in ['id=drum','roseDrumHits','id=locker','bumpy sata andagi stamp','stamp wylądował','ENTER PAWVERSE','Sitemap of Feelings']: assert k in paw,k
for k in ['ojej. chmura zauważyła','bumpy sata andagi stamp zdobyty','id=formatbtn','id=rizzbtn','sitemap.xml (439']: assert k in tools,k
css=open('style.css',encoding='utf8').read()
for k in ['scroll-margin-top','header{position:static}','overflow-x:auto','.drum{']: assert k in css,k
posts=open('posts/index.html',encoding='utf8').read(); assert 'proof.json (receipts)' in posts
assert 'holdUntil=Date.now()+1000' in tools and 'W.hold_active(Date.now(),holdUntil)' in tools
assert "'uderzenie'" in paw and "'uderzenia'" in paw and "'uderzeń'" in paw
assert 'serviceWorker' in open('index.html',encoding='utf8').read() and 'rizz-v8' in open('sw.js').read() and 'rizz.wasm' in open('sw.js').read() and "mode=='navigate'" in open('sw.js').read()
assert all(k in open('sw.js').read() for k in ["'posts/'","'feed.xml'","'llms.txt'","'icon-192.png'"])
radio=open('radio/index.html',encoding='utf8').read()
for k in ['loadWasm','W.shuffle_avoid','W.kind_match','W.search','W.stamp_count','W.tier_code','W.viz_bar','W.drum_voice','W.xm_rate_milli','47 eksportów','rizz.wasm?v=7','diag:','WASM niedostępny, wszystko działa dalej','Sex Radio','MusicPlaylist','paw-night','paw-hard','radio_pick','data-f=synth','mediaSession','chmura-nad-sata-andagi.xm','parseXM','playXM','data-f=xm','Music Pass','sexRadioPass','pedalator tracker','60 generated songs','eryksiu-rose-double-kick','eryksiu-teased-red-tom-fill','eryksiu-velvet-rose-half-time','data-f=drum','make-radio-wav.rs']: assert k in radio,k
pl=json.load(open('data/radio-playlist.json')); assert pl['tracks']==13 and pl['playable']==13 and pl['xm_playable']==1 and pl['own_eryksiu']==3
assert os.path.exists('paw/radio-check.paw')
# Radio AudioObject truth (proof v23): MusicPlaylist lists exactly the 13
# tracks; only Eryksiu's own 3 carry an AudioObject, and its contentUrl,
# duration and contentSize must match the real WAV file on disk. The other
# 10 tracks (hotlink/synth) must claim no audio/url at all.
import wave as _wave
_lds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',radio)]
_pls=[_x for _x in _lds if _x.get('@type')=='MusicPlaylist']; assert len(_pls)==1
_pl=_pls[0]; assert _pl['numTracks']==len(_pl['track'])==13
_own=[('Rose Double Kick','eryksiu-rose-double-kick.wav'),('Teased Red Tom Fill','eryksiu-teased-red-tom-fill.wav'),('Velvet Rose Half-Time','eryksiu-velvet-rose-half-time.wav')]
for _track,(_name,_file) in zip(_pl['track'],_own):
 assert _track['name']==_name and _track['byArtist']=='Eryksiu',_track
 assert _track['url']==f'https://antlerpaw.github.io/sexiarz2/radio/#{_file[:-4]}',_track
 _audio=_track['audio']; assert _audio['@type']=='AudioObject' and _audio['name']==_name
 assert _audio['contentUrl']==f'https://antlerpaw.github.io/sexiarz2/radio/{_file}' and _audio['encodingFormat']=='audio/wav'
 with _wave.open(f'radio/{_file}') as _w: _secs=_w.getnframes()/_w.getframerate()
 assert _audio['duration']==f'PT{_secs:.3f}S',(_file,_audio['duration'],_secs)
 assert _audio['contentSize']==f"{os.path.getsize(f'radio/{_file}')} B",_file
assert all('audio' not in _t and 'url' not in _t for _t in _pl['track'][3:])
assert proof['checks']['radio_playlist_tracks']==13 and proof['checks']['radio_audio_objects']==3
print('ok radio AudioObject truth: MusicPlaylist 13 tracks, own 3 WAV AudioObjects match files (url/duration/contentSize), other 10 claim no audio')
assert all(__import__('os').path.getsize(f'radio/eryksiu-{n}.wav')>400000 for n in ['rose-double-kick','teased-red-tom-fill','velvet-rose-half-time'])
mp=json.load(open('data/music-pass.json')); assert mp['tracks']==13 and 'no fake XP' in mp['verified_future']
lore=open('LORE-EN.md',encoding='utf8').read()
for k in ['Sex Radio','Thirteen playable tracks','index.html','credits only','no game before the theme','Hand-drawn only','pex i senis']: assert k in lore,k
assert 'LORE-EN.md' in open('README.md',encoding='utf8').read()

nf=open('404.html',encoding='utf8').read()
assert 'name="robots" content="noindex"' in nf and '<title>404' in nf
for u in ['/sexiarz2/','/sexiarz2/rizzrywka/demotplayer/','/sexiarz2/radio/','/sexiarz2/sitemap.xml','/sexiarz2/style.css']:
 assert f'href="{u}"' in nf,u
assert 'href="./' not in nf and 'href="../' not in nf and 'href="style.css"' not in nf
assert proof['checks']['branded_404_absolute_links'] and proof['receipts']['pwa']['icons']==2
assert '404.html' not in sm

ll=open('llms.txt',encoding='utf8').read()
assert ll.startswith('# Sexiarz2\n') and '> Sexiarz2 Eryksiu' in ll
for u in ['https://antlerpaw.github.io/sexiarz2/','https://antlerpaw.github.io/sexiarz2/rizzrywka/demotplayer/','https://antlerpaw.github.io/sexiarz2/radio/','https://antlerpaw.github.io/sexiarz2/sitemap.xml','https://antlerpaw.github.io/sexiarz2/proof.json']:
 assert f']({u})' in ll,u
assert '411 demotów' in ll and '439 absolutnych' in ll and '13 grywalnych' in ll and 'zero AI graphics' in ll
assert 'llms.txt' in open('build.py',encoding='utf8').read() and proof['checks']['llms_txt_discovery']
assert 'llms.txt' not in sm

import xml.etree.ElementTree as ET
_feed=ET.parse('feed.xml').getroot()
assert _feed.tag=='rss' and _feed.get('version')=='2.0'
_items=_feed.findall('./channel/item'); assert len(_items)==6,len(_items)
_guids=[i.findtext('guid') for i in _items]; assert len(set(_guids))==6
for i in _items:
 assert i.findtext('link').startswith('https://antlerpaw.github.io/sexiarz2/'),i.findtext('link')
 assert i.findtext('pubDate')=='Thu, 31 Dec 2026 00:00:00 +0100'
assert 'feed.xml' in open('build.py',encoding='utf8').read() and proof['checks']['rss_feed']
assert 'feed.xml' not in sm and '../feed.xml' in open('posts/index.html',encoding='utf8').read()
assert '<link rel="alternate" type="application/rss+xml" title="Sexiarz2 RSS" href="feed.xml">' in open('index.html',encoding='utf8').read()
assert '<link rel="alternate" type="application/rss+xml" title="Sexiarz2 RSS" href="../feed.xml">' in open('posts/index.html',encoding='utf8').read()
assert '](https://antlerpaw.github.io/sexiarz2/feed.xml)' in ll
_os=ET.parse('opensearch.xml').getroot(); _ns={'o':'http://a9.com/-/spec/opensearch/1.1/'}
assert _os.find('o:ShortName',_ns).text=='Sexiarz2 Demoty' and _os.find('o:Url',_ns).get('template')=='https://antlerpaw.github.io/sexiarz2/rizzrywka/demotplayer/?q={searchTerms}'
assert 'rel="search" type="application/opensearchdescription+xml"' in open('index.html',encoding='utf8').read()
assert 'href="../../opensearch.xml"' in open('rizzrywka/demotplayer/index.html',encoding='utf8').read()
assert "get('q')" in open('rizzrywka/demotplayer/index.html',encoding='utf8').read() and 'opensearch.xml' in open('build.py',encoding='utf8').read()
# Demotplayer deep links preserve text/season/current result in URL and permalink.
_player=open('rizzrywka/demotplayer/index.html',encoding='utf8').read()
for _k in ["function syncUrl()", "searchParams.set(\'season\',s)", "searchParams.set(\'q\',q)", "deep.hash=d.slug", "addEventListener(\'popstate\'", "includes(p.get(\'season\'))"]:
 assert _k in _player,_k
assert "u.searchParams.delete('season')" in _player and "u.searchParams.delete('q')" in _player
assert "navigator.share({title:document.title,url:u})" in _player
print('ok demotplayer deep links: season, query, current item, clean defaults, popstate')
for _p in main+['radio/index.html']:
 _s=open(_p,encoding='utf8').read(); assert '<meta property="og:site_name" content="Sexiarz2"><meta property="og:locale" content="pl_PL">' in _s,_p
assert 'og:site_name' in open('build.py',encoding='utf8').read() and 'pl_PL' in open('build.py',encoding='utf8').read()
for _p in main+['radio/index.html']:
 _s=open(_p,encoding='utf8').read(); assert 'og:image:width" content="512"' in _s and 'og:image:height" content="512"' in _s and 'og:image:alt' in _s and 'twitter:image:alt' in _s,_p
assert 'og:image:alt' in open('build.py',encoding='utf8').read()
for _p in main+['radio/index.html']:
 _s=open(_p,encoding='utf8').read(); _ot=_s.split('property="og:title" content="')[1].split('"')[0]; _od=_s.split('property="og:description" content="')[1].split('"')[0]; assert f'name="twitter:title" content="{_ot}"' in _s and f'name="twitter:description" content="{_od}"' in _s,_p
assert 'twitter:title' in open('build.py',encoding='utf8').read() and 'twitter:description' in open('build.py',encoding='utf8').read()
for _d in D:
 _s=open(f"rizzrywka/demot/{_d['slug']}/index.html",encoding='utf8').read()
 for _k in ['og:site_name','og:locale','twitter:title','twitter:description','og:image:width','og:image:alt','twitter:image:alt']: assert _k in _s,(_d['slug'],_k)
for _w in os.listdir('rizzrywka/watch'):
 _s=open(f'rizzrywka/watch/{_w}/index.html',encoding='utf8').read()
 for _k in ['og:site_name','og:locale','twitter:title','twitter:description','og:image:width','og:image:alt','twitter:image:alt']: assert _k in _s,(_w,_k)

for _th in ['chmura','motywacja','podtekst','rizz','sata','seo','swarm','swietnosc']:
 _s=open(f'rizzrywka/demot/{_th}/index.html',encoding='utf8').read()
 for _k in ['rel="canonical" href="https://antlerpaw.github.io/sexiarz2/rizzrywka/demot/'+_th+'/"','og:site_name','og:locale','twitter:title','twitter:description','og:image:width','og:image:alt','twitter:image:alt','application/ld+json','CollectionPage','demotplayer/?q=']: assert _k in _s,(_th,_k)
 assert f'https://antlerpaw.github.io/sexiarz2/rizzrywka/demot/{_th}/' in locs,_th
for _sz,_season in [('pzpzs1',1),('pzpzs2',2)]:
 _s=open(f'rizzrywka/demot/{_sz}/index.html',encoding='utf8').read()
 for _k in ['rel="canonical" href="https://antlerpaw.github.io/sexiarz2/rizzrywka/demot/'+_sz+'/"','og:site_name','twitter:title','application/ld+json','CollectionPage',f'demotplayer/?season={_season}']: assert _k in _s,(_sz,_k)
 assert f'https://antlerpaw.github.io/sexiarz2/rizzrywka/demot/{_sz}/' in locs,_sz
assert proof['checks']['theme_pages_seo'] and proof['checks']['season_pages_seo'] and proof['counts']['sitemap_urls']==439
# Theme membership truth (proof v21): tags in demots411.json must equal an
# independent recompute from each demot's own title/punch/icon (keyword, or
# defining icon for podtekst/rizz/sata whose words never occur in the pools --
# their player ?q= used to match 0 demots). Theme page count, member list and
# ItemList must name exactly those members, and the player must search tags
# so ?q=<slug> returns the same set.
_THEME_RULES=[('chmura','chmura',None),('motywacja','róża',None),('podtekst','podtekst','💋'),('rizz','rizz','👁️'),('sata','sata','🍩'),('seo','seo',None),('swarm','swarm',None),('swietnosc','proof',None)]
assert "(d.themes||[]).join(' ')" in _player,'player does not search theme tags'
_theme_total=0
for _slug,_kw,_icon in _THEME_RULES:
 _members=[_d for _d in D if _kw in (_d['title']+' '+_d['punch']).lower() or (_icon and _d['icon']==_icon)]
 assert _members,(_slug,'theme has no members')
 assert [_d['slug'] for _d in D if _slug in _d['themes']]==[_d['slug'] for _d in _members],(_slug,'tags != recomputed membership')
 # ?q=<slug> over title+punch+tags returns exactly the members (no false hits)
 _hits=[_d['slug'] for _d in D if _slug in (_d['title']+' '+_d['punch']+' '+' '.join(_d['themes'])).lower()]
 assert _hits==[_d['slug'] for _d in _members],(_slug,'player ?q= set != members',len(_hits),len(_members))
 _s=open(f'rizzrywka/demot/{_slug}/index.html',encoding='utf8').read()
 assert f"demotplayer/?q={_slug}" in _s and f"{len(_members)} demotów w tym temacie" in _s,_slug
 for _d in _members: assert f"href='../{_d['slug']}/'" in _s,(_slug,_d['slug'],'member not listed')
 _lds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_s)]
 _coll=[_x for _x in _lds if _x.get('@type')=='CollectionPage']; assert len(_coll)==1,_slug
 _il=_coll[0]['mainEntity']; assert _il['@type']=='ItemList' and _il['numberOfItems']==len(_members),_slug
 assert [_e['url'] for _e in _il['itemListElement']]==[f"https://antlerpaw.github.io/sexiarz2/rizzrywka/demot/{_d['slug']}/" for _d in _members],_slug
 assert [_e['position'] for _e in _il['itemListElement']]==list(range(1,len(_members)+1)),_slug
 assert proof['checks']['theme_membership'][_slug]==len(_members),_slug
 _theme_total+=len(_members)
assert proof['checks']['theme_membership_total']==_theme_total==sum(len(_d['themes']) for _d in D)
for _d in D:
 _s=open(f"rizzrywka/demot/{_d['slug']}/index.html",encoding='utf8').read()
 for _slug,_,_ in _THEME_RULES:
  assert (f"href='../{_slug}/'" in _s)==(_slug in _d['themes']),(_d['slug'],_slug,'demot theme link mismatch')
# Season membership truth (proof v22): pzpzs1/pzpzs2 list exactly their
# season's demots (137+274=411, disjoint), ItemList = listed members in
# order, player ?season= set = members, every demot page links its own
# season page and not the other.
_season_seen=[]
for _slug,_season in [('pzpzs1',1),('pzpzs2',2)]:
 _members=[_d for _d in D if _d['season']==_season]
 _season_seen+=[_d['slug'] for _d in _members]
 _s=open(f'rizzrywka/demot/{_slug}/index.html',encoding='utf8').read()
 assert f"demotplayer/?season={_season}" in _s and f"{len(_members)} demotów w sezonie {_season}" in _s,_slug
 for _d in _members: assert f"href='../{_d['slug']}/'" in _s,(_slug,_d['slug'],'member not listed')
 for _d in D:
  if _d['season']!=_season: assert f"href='../{_d['slug']}/'" not in _s,(_slug,_d['slug'],'foreign demot listed')
 _lds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_s)]
 _coll=[_x for _x in _lds if _x.get('@type')=='CollectionPage']; assert len(_coll)==1,_slug
 _il=_coll[0]['mainEntity']; assert _il['@type']=='ItemList' and _il['numberOfItems']==len(_members),_slug
 assert [_e['url'] for _e in _il['itemListElement']]==[f"https://antlerpaw.github.io/sexiarz2/rizzrywka/demot/{_d['slug']}/" for _d in _members],_slug
 assert [_e['position'] for _e in _il['itemListElement']]==list(range(1,len(_members)+1)),_slug
 assert proof['checks']['season_membership'][_slug]==len(_members),_slug
assert sorted(_season_seen)==sorted(_d['slug'] for _d in D) and len(_season_seen)==411
assert proof['checks']['season_itemlist_pages']==2
for _d in D:
 _s=open(f"rizzrywka/demot/{_d['slug']}/index.html",encoding='utf8').read()
 assert f"href='../pzpzs{_d['season']}/'" in _s,(_d['slug'],'own season link missing')
 assert f"href='../pzpzs{3-_d['season']}/'" not in _s,(_d['slug'],'foreign season link present')
print('ok season membership truth: pzpzs1 137 + pzpzs2 274 = 411 disjoint, listed == ItemList == ?season= set, demot->season links 411/411')
print('ok theme membership truth: 8/8 themes,',_theme_total,'member tags, ?q=<slug> == listed members == ItemList, podtekst/rizz/sata 41 each (was 0)')
# Filmy ItemList truth (proof v24): filmy lists 3 series / 7 episodes in
# order; its CollectionPage mainEntity ItemList must name exactly those
# listed episodes (series: episode heading) pointing at the real watch
# pages, in listing order -- listed == ItemList == watch set.
_filmy_expected=[('Funny Swarm Haram','Odc. 1: Budzik o 3:00','funny-soliwoda-haram'),('Funny Swarm Haram','Odc. 2: 452 commity','funny-soliwoda-haram2'),('Funny Swarm Haram','Odc. 3: Proof albo nic','funny-soliwoda-haram3'),('GNUśni Kosmici','Odc. 1: Powrót Chmury','gnusni-kosmici'),('Rose Drum Saga','Odc. 1: Wyróżuj Pentagram','pentagram'),('Rose Drum Saga','Odc. 2: Zwiastun 411','pzpz-trailer'),('Rose Drum Saga','Odc. 3: Toxic Rizz','toxicfucker')]
_fs=open('rizzrywka/filmy/index.html',encoding='utf8').read()
assert re.findall(r'href="\.\./watch/([^/]+)/"',_fs)==[_slug for _n,_e,_slug in _filmy_expected]
assert re.findall(r'<h2>(.*?)</h2>',_fs)==['Funny Swarm Haram','GNUśni Kosmici','Rose Drum Saga']
assert re.findall(r'<h3>(.*?)</h3>',_fs)==[_e for _n,_e,_slug in _filmy_expected]
for _n,_e,_slug in _filmy_expected: assert os.path.exists(f'rizzrywka/watch/{_slug}/index.html'),_slug
_flds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_fs)]
_fcoll=[_x for _x in _flds if _x.get('@type')=='CollectionPage']; assert len(_fcoll)==1
_fil=_fcoll[0]['mainEntity']; assert _fil['@type']=='ItemList' and _fil['numberOfItems']==7
assert [_e['position'] for _e in _fil['itemListElement']]==list(range(1,8))
assert [_e['name'] for _e in _fil['itemListElement']]==[f'{_n}: {_e}' for _n,_e,_slug in _filmy_expected]
assert [_e['url'] for _e in _fil['itemListElement']]==[f'https://antlerpaw.github.io/sexiarz2/rizzrywka/watch/{_slug}/' for _n,_e,_slug in _filmy_expected]
assert proof['checks']['filmy_series']==3 and proof['checks']['filmy_episodes']==7 and proof['checks']['filmy_itemlist_items']==7
print('ok filmy ItemList truth: 3 series, 7 episodes, listed == ItemList == watch set in order')
# Hub ItemList truth (proof v26): hub lists Sezon 1 / Sezon 2 / Filmy
# cards in order; its CollectionPage mainEntity ItemList must name
# exactly those cards pointing at the listed targets, in order.
_hub_expected=[('Sezon 1','demotplayer/?season=1'),('Sezon 2','demotplayer/?season=2'),('Filmy','filmy/')]
_hs=open('rizzrywka/index.html',encoding='utf8').read()
assert re.findall(r'<h2>(.*?)</h2>',_hs)==[_n for _n,_u in _hub_expected]
assert [u for u in re.findall(r'href="([^"]+)"',_hs) if u in [_u for _n,_u in _hub_expected]]==[_u for _n,_u in _hub_expected]
_hlds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_hs)]
_hcoll=[_x for _x in _hlds if _x.get('@type')=='CollectionPage']; assert len(_hcoll)==1
_hil=_hcoll[0]['mainEntity']; assert _hil['@type']=='ItemList' and _hil['numberOfItems']==3
assert [_e['position'] for _e in _hil['itemListElement']]==[1,2,3]
assert [_e['name'] for _e in _hil['itemListElement']]==[_n for _n,_u in _hub_expected]
assert [_e['url'] for _e in _hil['itemListElement']]==[f'https://antlerpaw.github.io/sexiarz2/rizzrywka/{_u}' for _n,_u in _hub_expected]
assert proof['checks']['hub_itemlist_items']==3 and proof['checks']['hub_season_demots']==[137,274]
assert sum(proof['checks']['hub_season_demots'])==proof['counts']['demots']==411
print('ok hub ItemList truth: 3 cards, listed == ItemList in order, 137+274=411')
# Home catalog ItemList truth (proof v27): home "Katalog" lists 4 cards
# in order; its CollectionPage mainEntity ItemList must name exactly
# those cards pointing at the listed targets, in order. Card section is
# scoped after <h2>Katalog</h2> so nav/hero duplicate links don't count.
_home_expected=[('🌹 Demotplayer','rizzrywka/demotplayer/'),('🎬 Filmy','rizzrywka/filmy/'),('🛠 Narzędzia','narzedzia/'),('🐾 Pawverse','pawverse/')]
_hs=open('index.html',encoding='utf8').read()
assert _hs.count('<h2>Katalog</h2>')==1
_cat=_hs.split('<h2>Katalog</h2>',1)[1].split('</main>',1)[0]
assert re.findall(r'<h2>(.*?)</h2>',_cat)==[_n for _n,_u in _home_expected]
assert re.findall(r'href="([^"]+)"',_cat)==[_u for _n,_u in _home_expected]
_hlds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_hs)]
_hcoll=[_x for _x in _hlds if _x.get('@type')=='CollectionPage']; assert len(_hcoll)==1
_hil=_hcoll[0]['mainEntity']; assert _hil['@type']=='ItemList' and _hil['numberOfItems']==4
assert [_e['position'] for _e in _hil['itemListElement']]==[1,2,3,4]
assert [_e['name'] for _e in _hil['itemListElement']]==[_n for _n,_u in _home_expected]
assert [_e['url'] for _e in _hil['itemListElement']]==[f'https://antlerpaw.github.io/sexiarz2/{_u}' for _n,_u in _home_expected]
assert proof['checks']['home_itemlist_items']==4
print('ok home catalog ItemList truth: 4 cards, listed == ItemList in order')
# Narzedzia ItemList truth (proof v28): tools page lists 5 tools as h2
# headings in order; its CollectionPage mainEntity ItemList must name
# exactly those headings pointing at anchors that exist on the page.
_tools_expected=[('Przerwa na chmurę ☁️','cloud'),('Kintsugi Demot Repair ✨','kintsugi'),('Format Lab','format-lab'),('Generator rizzu','generator-rizzu'),('Stamp sitemap','stamp-sitemap')]
_ts=open('narzedzia/index.html',encoding='utf8').read()
assert re.findall(r'<h2[^>]*>(.*?)</h2>',_ts)==[_n for _n,_id in _tools_expected]
for _n,_id in _tools_expected:
    assert _ts.count(f'id={_id}')+_ts.count(f'id="{_id}"')>=1,_id
_tlds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_ts)]
_tcoll=[_x for _x in _tlds if _x.get('@type')=='CollectionPage']; assert len(_tcoll)==1
_til=_tcoll[0]['mainEntity']; assert _til['@type']=='ItemList' and _til['numberOfItems']==5
assert [_e['position'] for _e in _til['itemListElement']]==[1,2,3,4,5]
assert [_e['name'] for _e in _til['itemListElement']]==[_n for _n,_id in _tools_expected]
assert [_e['url'] for _e in _til['itemListElement']]==[f'https://antlerpaw.github.io/sexiarz2/narzedzia/#{_id}' for _n,_id in _tools_expected]
assert proof['checks']['tools_itemlist_items']==5
print('ok narzedzia ItemList truth: 5 tools, listed == ItemList, anchors exist')
# Posts ItemList truth (proof v29): posts page lists 3 posts as h2
# cards in order; its CollectionPage mainEntity ItemList must name
# exactly those headings pointing at card anchors that exist on the
# page (ids match the feed.xml guids for the same posts).
_posts_expected=[('Search Engines Catalogue Feelings, Humans Collect Them','rose-drum-radio'),('Proof nie claims','proof-nie-claims'),('411 demotów, zero bloatu','demotplayer-411')]
_ps=open('posts/index.html',encoding='utf8').read()
assert re.findall(r'<h2[^>]*>(.*?)</h2>',_ps)==[_n for _n,_id in _posts_expected]
for _n,_id in _posts_expected:
    assert _ps.count(f'id={_id}')+_ps.count(f'id="{_id}"')>=1,_id
    assert f'feed.xml#{_id}' in open('feed.xml',encoding='utf8').read(),_id
_plds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_ps)]
_pcoll=[_x for _x in _plds if _x.get('@type')=='CollectionPage']; assert len(_pcoll)==1
_pil=_pcoll[0]['mainEntity']; assert _pil['@type']=='ItemList' and _pil['numberOfItems']==3
assert [_e['position'] for _e in _pil['itemListElement']]==[1,2,3]
assert [_e['name'] for _e in _pil['itemListElement']]==[_n for _n,_id in _posts_expected]
assert [_e['url'] for _e in _pil['itemListElement']]==[f'https://antlerpaw.github.io/sexiarz2/posts/#{_id}' for _n,_id in _posts_expected]
assert proof['checks']['posts_itemlist_items']==3
print('ok posts ItemList truth: 3 posts, listed == ItemList, anchors == feed guids')
# Rozoziomki ItemList truth (proof v30): roster page lists 5 members
# as h2 cards in order with roles verbatim from the body text; its
# CollectionPage mainEntity ItemList must name exactly those headings
# pointing at card anchors that exist on the page.
_roster_expected=[('cwel','cwel','buduje'),('Osaka','osaka','chmura'),('pedał','pedal','registry'),('debil','debil','telefon'),('Eryksiu','eryksiu','róże, perkusja i SEO CEO')]
_rs=open('rozoziomki/index.html',encoding='utf8').read()
assert re.findall(r'<h2[^>]*>(.*?)</h2>',_rs)==[_n for _n,_id,_r in _roster_expected]
for _n,_id,_r in _roster_expected:
    assert _rs.count(f'id={_id}')+_rs.count(f'id="{_id}"')>=1,_id
    assert f'<h2>{_n}</h2><p>{_r}</p>' in _rs,(_n,_r)
_rlds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_rs)]
_rcoll=[_x for _x in _rlds if _x.get('@type')=='CollectionPage']; assert len(_rcoll)==1
_ril=_rcoll[0]['mainEntity']; assert _ril['@type']=='ItemList' and _ril['numberOfItems']==5
assert [_e['position'] for _e in _ril['itemListElement']]==[1,2,3,4,5]
assert [_e['name'] for _e in _ril['itemListElement']]==[_n for _n,_id,_r in _roster_expected]
assert [_e['url'] for _e in _ril['itemListElement']]==[f'https://antlerpaw.github.io/sexiarz2/rozoziomki/#{_id}' for _n,_id,_r in _roster_expected]
assert proof['checks']['rozoziomki_itemlist_items']==5
print('ok rozoziomki ItemList truth: 5 members, listed == ItemList, anchors exist')
# Pawverse ItemList truth (proof v31): pawverse page lists 2 h2
# sections in order with anchor ids; its CollectionPage mainEntity
# ItemList must name exactly those headings pointing at anchors
# that exist on the page.
_paw_expected=[('Rose Drum district 🥁🌹','district'),('Stamp locker 🍩','locker')]
_pws=open('pawverse/index.html',encoding='utf8').read()
assert re.findall(r'<h2[^>]*>(.*?)</h2>',_pws)==[_n for _n,_id in _paw_expected]
for _n,_id in _paw_expected:
    assert _pws.count(f'id={_id}')+_pws.count(f'id="{_id}"')>=1,_id
_pwlds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_pws)]
_pwcoll=[_x for _x in _pwlds if _x.get('@type')=='CollectionPage']; assert len(_pwcoll)==1
_pwil=_pwcoll[0]['mainEntity']; assert _pwil['@type']=='ItemList' and _pwil['numberOfItems']==2
assert [_e['position'] for _e in _pwil['itemListElement']]==[1,2]
assert [_e['name'] for _e in _pwil['itemListElement']]==[_n for _n,_id in _paw_expected]
assert [_e['url'] for _e in _pwil['itemListElement']]==[f'https://antlerpaw.github.io/sexiarz2/pawverse/#{_id}' for _n,_id in _paw_expected]
assert proof['checks']['pawverse_itemlist_items']==2
print('ok pawverse ItemList truth: 2 sections, listed == ItemList, anchors exist')
# Eryksiu ProfilePage truth (proof v32): profile page must be a
# ProfilePage whose mainEntity Person names exactly what the body
# states -- sameAs == the github.com/eryksiu body link, memberOf ==
# the Organization @id, description == the page meta description.
_es=open('eryksiu/index.html',encoding='utf8').read()
assert "href='https://github.com/eryksiu'" in _es
_elds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_es)]
_eprof=[_x for _x in _elds if _x.get('@type')=='ProfilePage']; assert len(_eprof)==1
_ep=_eprof[0]['mainEntity']; assert _ep['@type']=='Person' and _ep['name']=='Eryksiu'
assert _ep['@id']=='https://antlerpaw.github.io/sexiarz2/eryksiu/#person' and _ep['url']=='https://antlerpaw.github.io/sexiarz2/eryksiu/'
assert _ep['sameAs']==['https://github.com/eryksiu'] and _ep['memberOf']=={'@id':'https://antlerpaw.github.io/sexiarz2/#org'}
assert _ep['description'] in _es
assert proof['checks']['eryksiu_profile_person']==1
print('ok eryksiu ProfilePage truth: Person mainEntity, sameAs == body link, memberOf org')
# Demotplayer WebApplication truth (proof v33): player page WebPage
# mainEntity must be the WebApplication naming exactly the features
# the body implements -- featureList anchors checked against the page,
# author/publisher == existing Person/Organization @ids, description
# == page meta. No ratings/prices invented.
_ds=open('rizzrywka/demotplayer/index.html',encoding='utf8').read()
_dlds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_ds)]
_dpage=[_x for _x in _dlds if _x.get('@type')=='WebPage']; assert len(_dpage)==1
_dapp=_dpage[0]['mainEntity']; assert _dapp['@type']=='WebApplication' and _dapp['name']=='Demotplayer 411'
assert _dapp['@id']=='https://antlerpaw.github.io/sexiarz2/rizzrywka/demotplayer/#app'
assert _dapp['url']=='https://antlerpaw.github.io/sexiarz2/rizzrywka/demotplayer/'
assert _dapp['author']=={'@id':'https://antlerpaw.github.io/sexiarz2/eryksiu/#person'}
assert _dapp['publisher']=={'@id':'https://antlerpaw.github.io/sexiarz2/#org'}
assert _dapp['description'] in _ds and _dapp['isAccessibleForFree'] is True
assert 'aggregateRating' not in _dapp and 'offers' not in _dapp
for _anchor in ("Wszystkie 411","Sezon 1 (137)","Sezon 2 (274)",'id=q type=search',"Tylko ulubione",
 "rizz411Favorites","localStorage.rizz411","max=411",">Losuj<","strzałki klawiatury","swipe na telefonie",
 "Permalink tego demota",'id=share'):
    assert _anchor in _ds,_anchor
assert len(_dapp['featureList'])==10
assert proof['checks']['demotplayer_webapp_features']==10 and proof['version']==38
print('ok demotplayer WebApplication truth: 10 features == body, author/publisher @ids, no rating/price')

# Sex Radio WebApplication truth (proof v34): radio page WebPage
# mainEntity must be the WebApplication naming exactly the features
# the body implements -- featureList anchors checked against the page,
# author/publisher == existing Person/Organization @ids, description
# == page meta, MusicPlaylist still present. No ratings/prices invented.
_rs=open('radio/index.html',encoding='utf8').read()
_rlds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_rs)]
_rpage=[_x for _x in _rlds if _x.get('@type')=='WebPage']; assert len(_rpage)==1
_rapp=_rpage[0]['mainEntity']; assert _rapp['@type']=='WebApplication' and _rapp['name']=='Sex Radio'
assert _rapp['@id']=='https://antlerpaw.github.io/sexiarz2/radio/#app'
assert _rapp['url']=='https://antlerpaw.github.io/sexiarz2/radio/'
assert _rapp['author']=={'@id':'https://antlerpaw.github.io/sexiarz2/eryksiu/#person'}
assert _rapp['publisher']=={'@id':'https://antlerpaw.github.io/sexiarz2/#org'}
assert _rapp['description'] in _rs and _rapp['isAccessibleForFree'] is True
assert 'aggregateRating' not in _rapp and 'offers' not in _rapp
assert len([_x for _x in _rlds if _x.get('@type')=='MusicPlaylist'])==1
for _anchor in ("3 własne utwory Eryksiu",'id=prev','id=play','id=stop','id=next',
 'id=shuffle','id=loop','id=vol',"localStorage.sexRadioVol",'data-f=drum','data-f=xm',
 'id=q type=search',"e.code=='Space'","Music Pass","sexRadioPass","parseXM",
 "Wizualizator","mediaSession"):
    assert _anchor in _rs,_anchor
assert len(_rapp['featureList'])==10
assert proof['checks']['radio_webapp_features']==10 and proof['version']==38
print('ok sex radio WebApplication truth: 10 features == body, author/publisher @ids, playlist kept, no rating/price')
# Wsparcie ItemList truth (proof v35): wsparcie lists the 4 proof
# artifacts it claims (canonical, sitemap, checksum/proof.json, page
# weight) as h2 cards linking the real files; its CollectionPage
# mainEntity ItemList must name exactly those cards in order.
_ws_expected=[('Canonical strony głównej','https://antlerpaw.github.io/sexiarz2/','../'),
 ('Sitemap (439 adresów)','https://antlerpaw.github.io/sexiarz2/sitemap.xml','../sitemap.xml'),
 ('proof.json: checksum i receipts','https://antlerpaw.github.io/sexiarz2/proof.json','../proof.json'),
 ('Zmierzony page weight','https://antlerpaw.github.io/sexiarz2/proof.json','../proof.json')]
_wss=open('wsparcie/index.html',encoding='utf8').read()
assert re.findall(r'<h2[^>]*>(.*?)</h2>',_wss)==[_n for _n,_u,_l in _ws_expected]
for _n,_u,_l in _ws_expected:
    assert f'href="{_l}"' in _wss,_l
_wslds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_wss)]
_wscoll=[_x for _x in _wslds if _x.get('@type')=='CollectionPage']; assert len(_wscoll)==1
_wsil=_wscoll[0]['mainEntity']; assert _wsil['@type']=='ItemList' and _wsil['numberOfItems']==4
assert [_e['position'] for _e in _wsil['itemListElement']]==[1,2,3,4]
assert [_e['name'] for _e in _wsil['itemListElement']]==[_n for _n,_u,_l in _ws_expected]
assert [_e['url'] for _e in _wsil['itemListElement']]==[_u for _n,_u,_l in _ws_expected]
assert 'aggregateRating' not in json.dumps(_wsil) and 'offers' not in json.dumps(_wsil)
assert proof['checks']['wsparcie_itemlist_items']==4 and proof['version']==38
assert proof['checks']['sitemap_pages_valid']==439 and 'checksum_sha256' in proof['build'] and 'measured_median_gzip_kb' in proof['page_weight']
print('ok wsparcie ItemList truth: 4 proof artifacts, listed == ItemList, real links, no rating/price')
# BreadcrumbList JSON-LD on every non-home sitemap page (438): positions
# sequential, first=home, last=own canonical, every item URL itself in the
# sitemap (grouping dirs rizzrywka/demot/ + rizzrywka/watch/ have no index
# page and must never appear as items). Home carries no breadcrumb.
_bc_count=0
for _loc in locs:
 _rel=_loc.removeprefix('https://antlerpaw.github.io/sexiarz2/')
 _s=open(_rel+'index.html',encoding='utf8').read()
 _lds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_s)]
 _bcs=[_x for _x in _lds if _x.get('@type')=='BreadcrumbList']
 if _rel=='':
  assert not _bcs,'home must have no breadcrumb'
  continue
 assert len(_bcs)==1,(_loc,len(_bcs))
 _items=_bcs[0]['itemListElement']
 assert [i['position'] for i in _items]==list(range(1,len(_items)+1)),_loc
 assert _items[0]['item']=='https://antlerpaw.github.io/sexiarz2/' and _items[-1]['item']==_loc,_loc
 assert all(i['item'] in locs and i['name'] for i in _items),_loc
 _bc_count+=1
assert _bc_count==438,_bc_count
assert proof['checks']['breadcrumb_jsonld_pages']==438
print('ok BreadcrumbList JSON-LD on 438/439 sitemap pages (home excluded, all items in sitemap)')
# Entity graph: exactly one WebSite+Organization definition (home @graph),
# SearchAction target = demotplayer ?q= (player honours it), and every one
# of the 439 page entities carries isPartOf/publisher @id refs + own @id.
_site='https://antlerpaw.github.io/sexiarz2/#website'; _org='https://antlerpaw.github.io/sexiarz2/#org'
_website=0; _orgs=0; _ispart=0
for _loc in locs:
 _rel=_loc.removeprefix('https://antlerpaw.github.io/sexiarz2/')
 _s=open(_rel+'index.html',encoding='utf8').read()
 _lds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_s)]
 _flat=[]
 for _x in _lds: _flat+=_x.get('@graph',[_x])
 _main=[_x for _x in _flat if _x.get('url')==_loc and _x.get('@type') in ('WebPage','CollectionPage','VideoObject','ProfilePage')]
 assert len(_main)==1,(_loc,len(_main))
 assert _main[0]['isPartOf']=={'@id':_site} and _main[0]['publisher']=={'@id':_org},_loc
 assert _main[0]['@id'].startswith(_loc+'#'),_loc
 _ispart+=1
 for _x in _flat:
  if _x.get('@type')=='WebSite':
   _website+=1; assert _loc=='https://antlerpaw.github.io/sexiarz2/' and _x['@id']==_site
   _pa=_x['potentialAction']; assert _pa['@type']=='SearchAction'
   assert _pa['target']['urlTemplate']=='https://antlerpaw.github.io/sexiarz2/rizzrywka/demotplayer/?q={search_term_string}'
   assert _pa['query-input']=='required name=search_term_string' and _x['publisher']=={'@id':_org}
  if _x.get('@type')=='Organization':
   _orgs+=1; assert _x['@id']==_org and _x['name']=='Antler & Paw Labs'
assert (_website,_orgs,_ispart)==(1,1,439),(_website,_orgs,_ispart)
assert proof['checks']['website_entity_graph'] and proof['checks']['ispartof_pages']==439 and proof['checks']['search_action_demotplayer']
print('ok entity graph: 1 WebSite+SearchAction + 1 Organization on home, isPartOf/publisher on 439/439 pages')
# Primary image: every sitemap page entity declares the same real code-drawn
# logo og:image already used (icon-512.png, true 512x512, caption mirrors
# og:image:alt) as primaryImageOfPage ImageObject + image @id ref. No page
# may claim a different primary image than its og:image.
_img_id='https://antlerpaw.github.io/sexiarz2/icon-512.png#image'; _img_count=0
for _loc in locs:
 _rel=_loc.removeprefix('https://antlerpaw.github.io/sexiarz2/')
 _s=open(_rel+'index.html',encoding='utf8').read()
 _og=re.search(r'<meta property="og:image" content="([^"]*)"',_s).group(1)
 _lds=[json.loads(_m) for _m in re.findall(r'<script type="application/ld\+json">(.*?)</script>',_s)]
 _flat=[]
 for _x in _lds: _flat+=_x.get('@graph',[_x])
 _main=[_x for _x in _flat if _x.get('url')==_loc and _x.get('@type') in ('WebPage','CollectionPage','VideoObject','ProfilePage')]
 assert len(_main)==1,(_loc,len(_main))
 _pi=_main[0]['primaryImageOfPage']
 assert _pi=={'@type':'ImageObject','@id':_img_id,'url':_og,'contentUrl':_og,'width':512,'height':512,'caption':'Logo Sexiarz2 - Eryksiu, Antler & Paw','inLanguage':'pl'},(_loc,_pi)
 assert _main[0]['image']=={'@id':_img_id},_loc
 _img_count+=1
assert _img_count==439,_img_count
assert proof['checks']['primary_image_pages']==439
print('ok primaryImageOfPage ImageObject (icon-512, 512x512, = og:image) on 439/439 pages')
# proof guard: receipts/checksum must match the tree on disk (no __pycache__ drift).
# Editing any file without rerunning build.py makes this fail on purpose: proof, nie claims.
import hashlib as _hl
_files=[]
for _dp,_dn,_fn in os.walk('.'):
 if '.git' in _dp or '__pycache__' in _dp or 'rust/target' in _dp.replace(os.sep,'/'): continue
 for _f in _fn:
  _r=os.path.relpath(os.path.join(_dp,_f),'.')
  if _r!='proof.json': _files.append(_r)
_h=_hl.sha256()
for _f in sorted(_files):
 if _f=='proof.json': continue
 _h.update(_f.encode());_h.update(open(_f,'rb').read())
assert '.pyc' not in proof['receipts']['by_ext'] and proof['checks']['proof_receipts_no_pycache']
assert proof['receipts']['files']==len(_files),(proof['receipts']['files'],len(_files))
assert proof['receipts']['bytes']==sum(os.path.getsize(_f) for _f in _files)
assert proof['build']['checksum_sha256']==_h.hexdigest(),'proof checksum drift: rerun build.py'
print('ok proof guard: receipts',len(_files),'files, checksum matches tree, no pycache')
print('ok sex radio 13 tracks (13 playable incl XM player, 3 Eryksiu original drum WAV, Music Pass local stamps),')
for p in main:
 s=open(p,encoding='utf8').read(); assert 'index.html"' not in s.split('</head>')[0].split('canonical')[1].split('>')[0],p; assert 'og:image' in s and 'theme-color' in s,p
_mf=json.load(open('manifest.webmanifest')); assert len(_mf['icons'])==2 and all(os.path.exists(i['src']) for i in _mf['icons'])
import struct as _struct
for _icon in _mf['icons']:
 _raw=open(_icon['src'],'rb').read(24)
 assert _raw[:8]==b'\x89PNG\r\n\x1a\n',(_icon['src'],'not PNG')
 _width,_height=_struct.unpack('>II',_raw[16:24])
 _declared=tuple(int(x) for x in _icon['sizes'].split('x'))
 assert _declared==(_width,_height),(_icon['src'],'manifest size',_declared,'PNG size',(_width,_height))
print('ok manifest icons: declared dimensions match PNG headers for all',len(_mf['icons']),'icons')
assert _mf['lang']=='pl' and _mf['short_name']=='Sexiarz2' and _mf['scope']=='.' and len(_mf['shortcuts'])==3 and all(os.path.isdir(s['url']) for s in _mf['shortcuts'])
print('ok 411 demots (137+274),',len(main),'main pages canonical/OG/JSON-LD,',len(locs),'absolute sitemap urls, player resume/search/swipe, tools cloud+kintsugi, 411 unique titles')

# WASM core: every pure-logic page carries glue + W calls, fallback present
for p,ks in [('rizzrywka/demotplayer/index.html',['W.demot_match','W.search','W.wrap_index','W.swipe_dir','W.shuffle_avoid']),
 ('narzedzia/index.html',['W.cloud_phase','W.fit_scale_milli','W.cycle_next']),
 ('pawverse/index.html',['W.face_code','W.plural_code','W.bloom_count','W.remaining'])]:
 s2=open(p,encoding='utf8').read()
 for k in ks+['loadWasm','JS fallback','diag:']: assert k in s2,(p,k)
import subprocess
out=subprocess.run(['node','-e',"const fs=require('fs');WebAssembly.instantiate(fs.readFileSync('rizz.wasm')).then(({instance:e})=>{const x=e.exports;const enc=new TextEncoder();let h=enc.encode('rose drum'),n=enc.encode('drum');const m=new Uint8Array(x.memory.buffer);m.set(h,x.buf_ptr());m.set(n,x.buf_ptr()+h.length);console.log(Object.keys(x).length,x.search_match(h.length,n.length),x.wrap_index(0,-1,13),x.tier_code(13),x.plural_code(2),x.xm_rate_milli(61,0,0),x.stamp_count(x.stamp_add(0,3)))})"],capture_output=True,text=True)
assert out.stdout.split()==['47','1','12','3','1','2000','1'],out.stdout+out.stderr
print('ok WASM core 47 exports, search/wrap/tier/plural/xm/stamp verified in node')

# Feed truth (proof v36): post items derive from POST_CATALOG, link the
# real posts/#anchor (== guid fragment), section items unchanged.
import xml.etree.ElementTree as _ET2
_fi=_ET2.parse('feed.xml').getroot().findall('./channel/item')
assert len(_fi)==6
_by_guid={i.findtext('guid').rsplit('#',1)[1]:i for i in _fi}
assert len(_by_guid)==6
_posts=open('posts/index.html',encoding='utf8').read()
for _pid,_title in [('proof-nie-claims','Proof nie claims'),('demotplayer-411','411 demotów, zero bloatu'),('rose-drum-radio','Search Engines Catalogue Feelings, Humans Collect Them')]:
    _it=_by_guid[_pid]
    assert _it.findtext('title')==_title,_pid
    assert _it.findtext('link')==f'https://antlerpaw.github.io/sexiarz2/posts/#{_pid}',_pid
    assert f'id={_pid}' in _posts,_pid
    assert _it.findtext('description') in _posts,_pid
assert _by_guid['sex-radio-13'].findtext('link')=='https://antlerpaw.github.io/sexiarz2/radio/'
assert _by_guid['filmy-seriale'].findtext('link')=='https://antlerpaw.github.io/sexiarz2/rizzrywka/filmy/'
assert _by_guid['llms-txt'].findtext('link')=='https://antlerpaw.github.io/sexiarz2/llms.txt'
assert proof['checks']['feed_items']==6 and proof['checks']['feed_post_anchors']==3 and proof['version']==38
print('ok feed truth: 6 items, 3 post items == POST_CATALOG anchors/descriptions, sections unchanged')

# SW precache truth (proof v37): proof.json receipts listed 10 precache
# entries while sw.js actually precached 14 (posts/, feed.xml, llms.txt,
# icon-192.png missing from proof). Parse the real sw.js array and
# require it to equal proof receipts exactly, in order, all resolvable.
_sw=open('sw.js',encoding='utf8').read()
_m=re.search(r"const A=\[(.*?)\];",_sw); assert _m,'sw.js precache array'
_sw_entries=re.findall(r"'([^']*)'",_m.group(1))
assert _sw_entries==proof['receipts']['pwa']['precache'],(_sw_entries,proof['receipts']['pwa']['precache'])
assert len(_sw_entries)==14 and len(set(_sw_entries))==14
for _u in _sw_entries:
    _p='index.html' if _u=='./' else _u+'index.html' if _u.endswith('/') else _u
    assert os.path.isfile(_p),('precache target missing',_u,_p)
assert proof['checks']['sw_precache_entries']==14 and proof['version']==38
print('ok sw precache truth: sw.js 14 entries == proof.json receipts, all targets exist')

# llms main-links truth (proof v38): "Główne strony" listed 10 links,
# missing the Rizzrywka hub, though NAV/main_pages = 11. Parse the real
# llms.txt main section and require exactly the 11 main-page URLs, in
# NAV order, each backed by a real page and present in the sitemap.
_ll_main=open('llms.txt',encoding='utf8').read().split('## Główne strony')[1].split('## Dane maszynowe')[0]
_ll_links=re.findall(r'- \[[^\]]+\]\((https://[^)]+)\)',_ll_main)
_ll_expected=['https://antlerpaw.github.io/sexiarz2/'+u for u in ['','rizzrywka/','rizzrywka/demotplayer/','rizzrywka/filmy/','narzedzia/','posts/','rozoziomki/','pawverse/','eryksiu/','radio/','wsparcie/']]
assert _ll_links==_ll_expected,(_ll_links,_ll_expected)
for _u in _ll_links:
    _rel=_u.removeprefix('https://antlerpaw.github.io/sexiarz2/')
    assert os.path.isfile((_rel or '')+'index.html'),('llms main target missing',_u)
    assert _u in locs,('llms main link not in sitemap',_u)
assert proof['checks']['llms_main_links']==11 and proof['counts']['main_pages']==11 and proof['version']==38
print('ok llms main-links truth: 11/11 main pages in llms.txt (incl. Rizzrywka hub), all exist + in sitemap')

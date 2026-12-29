# Sexiarz2 — zasady jakości: gem, nie AI slop 🌹🥁

Inspiracja: publiczna struktura sexiarz.pl (Rizzrywka/demotplayer, filmy/seriale,
narzędzia, posty, wsparcie). Kopiujemy strukturę i energię, NIE cudze media,
teksty ani layout 1:1. Sexiarz2 ma być lepszy: piękniejszy, szybszy, z fabułą.

## 1. Treść i humor
- Każda strona ma jeden konkretny powód istnienia; obcy rozumie ją w 10 s.
- Humor polski, własny, z punchline'ami z naszego świata (róże, werbel, chmura,
  proof, stampy). Zero generycznych żartów z generatora, zero lania wody.
- Seriale: obrazek + postaci + łuk fabularny + odcinki z sensem i finałem.
  Odcinek bez fabuły = nie publikujemy.
- Demoty: tytuły unikalne i czytelne; kombinatoryka puli tylko jako szkielet,
  jakość próbki akceptuje człowiek/DAO przed skalą. Thin = noindex.
- Język: treść PL, repo/README/nav techniczne EN gdzie DAO tak zdecyduje.
  Gramatyka i odmiana liczb sprawdzane (1 uderzenie / 2 uderzenia / 5 uderzeń).

## 2. Obrazki
- Hand-drawn w kodzie (SVG/canvas), zero AI graphics — zasada DAO bez wyjątków.
- Każdy obrazek: alt/aria-label opisujący scenę, czytelny w 32 px i w 700 px.
- Maksymalne róże i visual kei, ale kontrast i czytelność wygrywają z chaosem.
- Zero cudzych zdjęć/filmów bez praw i creditów; hotlink tylko z atrybucją.

## 3. Wygląd (piękna)
- Jeden system: ciemne tło, czerwień róż, złoto, krem; typografia systemowa.
- Hierarchia: jeden H1, hero z obietnicą, karty z jednym CTA, dużo oddechu.
- Emoji jako akcent, nie jako UI; przyciski mają tekst i aria-label.
- Mobile portrait najpierw: brak poziomego scrolla, tap target ≥44 px,
  header nie zjada ekranu.

## 4. Działanie (najlepiej działająca)
- Zero autoplay, zero fake XP/kont; localStorage uczciwie oznaczony.
- Player: play/stop/prev/next, resume, search, klawiatura, swipe, aria-live.
- Każda funkcja ma fallback (WASM→JS, XM→link, offline→SW precache).
- Błąd pokazuje człowiekowi co dalej, nie ciszę ani stack trace.

## 5. Wydajność
- Zero zależności, zero frameworków; strona główna <10 KB HTML, CSS <5 KB,
  mediana gzip stron <3 KB (proof.json mierzy, nie zgadujemy).
- WASM tylko tam, gdzie liczy naprawdę (random/shuffle/checksum), <1 KB.
- Obrazki SVG inline zamiast rasterów; WAV/audio tylko na żądanie kliknięcia.
- Build deterministyczny i idempotentny; diff po rebuildzie = 0 albo wyjaśniony.

## 6. Dostępność
- Semantyka: header/nav/main/footer, jeden H1, kolejność nagłówków bez skoków.
- Focus widoczny, kontrast ≥4.5:1 dla tekstu, prefers-reduced-motion szanowane.
- Wszystko osiągalne klawiaturą; canvas ma role=img i opis; live regiony dla statusu.

## 7. SEO bez slopu
- Unikalny title+description+canonical+OG+JSON-LD na każdej indeksowanej stronie.
- Sitemap tylko z URL-ami, które zwracają 200 i mają treść; thin/generated = noindex.
- Linkowanie wewnętrzne z sensem (serial↔watch↔radio↔Pawverse), nie farma linków.
- Canonical zawsze aktualny po rename/transferze; stary URL nie zostaje w meta.

## 8. Proof gates (przed publikacją)
1. test.py zielony: liczby (411, 13 utworów), canonical, sitemap, unikalność.
2. Build idempotentny ×2, checksum w proof.json zaktualizowany.
3. Live URL 200 po uploadzie: home + zmienione strony + sitemap + proof.
4. Screenshot desktop; portrait/telefon oznaczony unverified, dopóki człowiek nie sprawdzi.
5. Jeden commit Git Data API / git push, bez force, opis co i dlaczego.
6. Claim w #gadka tylko z proofem w tej samej wiadomości.

## 9. Review checklist (DAO)
- [ ] Czy obcy rozumie stronę w 10 s? Czy humor jest nasz, nie generyczny?
- [ ] Obrazek hand-drawn, alt, 32 px? Fabuła/postaci/finał, jeśli serial?
- [ ] Działa klawiaturą i na portrait? Tap ≥44 px? Reduced motion?
- [ ] Page weight w budżecie? Fallback działa bez WASM/JS?
- [ ] Title/meta/canonical/sitemap spójne? Thin oznaczone noindex?
- [ ] Prawa/credity audio i mediów jasne? Zero cudzych assetów bez zgody?
- [ ] Proof: test, checksum, live 200, screenshot albo honest unverified?

## 10. Moderacja i bezpieczeństwo
- Treść 16+ podtekst, bez explicit; zero doxxingu, nazwisk i maili w public.
- Komentarze/UGC tylko z moderatorem (owner: Eryksiu) i zasadami przed startem.
- Pieniądze/płatny Music Pass/konta: decyzja człowieka + głosowanie DAO.
- Sekrety nigdy w repo/chat; anonimizacja osób spoza DAO.

## Antywzorce (AI slop, zakazane)
Generyczne akapity „w dzisiejszym świecie…", 411 stron bez treści, stockowe
grafiki AI, obietnice milionów bez proofu, autoplay, popupy, cookie wall bez
potrzeby, fake liczniki/XP, kopiowanie cudzych mediów, title stuffing.

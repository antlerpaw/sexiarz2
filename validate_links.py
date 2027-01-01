"""Validate local href targets and fragments in a generated static site."""
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


class _PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def validate_internal_links(root):
    """Return diagnostics for broken local anchors and missing target IDs."""
    root = Path(root).resolve()
    pages = {}
    diagnostics = []
    for file in root.rglob("*.html"):
        parser = _PageParser()
        parser.feed(file.read_text(encoding="utf8"))
        pages[file.resolve()] = parser.ids

    for source, ids in pages.items():
        parser = _PageParser()
        parser.feed(source.read_text(encoding="utf8"))
        for href in parser.links:
            parsed = urlsplit(href)
            if parsed.scheme or parsed.netloc:
                continue
            path = unquote(parsed.path)
            if path.startswith("/"):
                # Absolute site links in 404.html use the GitHub Pages base.
                prefix = "/sexiarz2/"
                if not path.startswith(prefix):
                    continue
                path = path[len(prefix):]
            target = (source.parent / path).resolve() if path else source
            if not target.is_relative_to(root):
                diagnostics.append(f"{source.relative_to(root)}: target escapes site root for {href}")
                continue
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                diagnostics.append(f"{source.relative_to(root)}: missing target for {href}")
                continue
            # The demotplayer uses a slug hash as client-side application
            # state; its pages intentionally have no matching DOM IDs.
            app_route = target.relative_to(root).as_posix() == "rizzrywka/demotplayer/index.html"
            if parsed.fragment and not app_route and target.suffix.lower() == ".html":
                target_ids = pages.get(target)
                if target_ids is None:
                    target_parser = _PageParser()
                    target_parser.feed(target.read_text(encoding="utf8"))
                    target_ids = target_parser.ids
                fragment = unquote(parsed.fragment)
                if fragment not in target_ids:
                    diagnostics.append(f"{source.relative_to(root)}: missing #{fragment} in {target.relative_to(root)}")
    return diagnostics


def validate_sitemap(root, base_url):
    """Return diagnostics when sitemap URLs are duplicate, stale, or noncanonical."""
    root = Path(root).resolve()
    sitemap = root / "sitemap.xml"
    diagnostics = []
    if not sitemap.is_file():
        return ["sitemap.xml: missing file"]
    try:
        tree = ET.parse(sitemap)
    except (ET.ParseError, OSError) as exc:
        return [f"sitemap.xml: invalid XML ({exc})"]

    namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    if tree.getroot().tag != namespace + "urlset":
        return ["sitemap.xml: root must be sitemap urlset"]
    expected_base = base_url.rstrip("/") + "/"
    seen = set()
    for entry in tree.getroot().findall(namespace + "url"):
        loc = entry.findtext(namespace + "loc")
        if not loc:
            diagnostics.append("sitemap.xml: url entry has no loc")
            continue
        if loc in seen:
            diagnostics.append(f"sitemap.xml: duplicate URL {loc}")
            continue
        seen.add(loc)
        parsed = urlsplit(loc)
        if parsed.scheme != "https" or parsed.netloc != urlsplit(expected_base).netloc or not loc.startswith(expected_base):
            diagnostics.append(f"sitemap.xml: URL outside canonical base {loc}")
            continue
        if parsed.query or parsed.fragment:
            diagnostics.append(f"sitemap.xml: URL has query or fragment {loc}")
            continue
        relative = unquote(parsed.path[len(urlsplit(expected_base).path):])
        target = (root / relative / "index.html" if relative else root / "index.html").resolve()
        if not target.is_relative_to(root):
            diagnostics.append(f"sitemap.xml: page path escapes site root for {loc}")
            continue
        if not target.is_file():
            diagnostics.append(f"sitemap.xml: missing page for {loc}")
            continue
        source = target.read_text(encoding="utf8")
        canonical = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', source)
        if canonical is None or canonical.group(1) != loc:
            diagnostics.append(f"sitemap.xml: canonical mismatch for {loc}")
    return diagnostics

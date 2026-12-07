"""Check the generated site, links, metadata and source image references."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SITE = "https://nikitapiazenko.com"


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def check():
    tree = ET.parse(DIST / "sitemap.xml")
    urls = {e.text for e in tree.findall("{*}url/{*}loc")}
    pages = {}
    links = []
    for path in sorted(DIST.rglob("index.html")):
        route = "/" + path.relative_to(DIST).as_posix().removesuffix("index.html")
        doc = Document()
        doc.feed(path.read_text())
        pages[route] = doc
        assert SITE + route in urls, route
        assert sum(t == "h1" for t, _ in doc.tags) == 1, route
        assert [a["href"] for t, a in doc.tags if t == "link" and a.get("rel") == "canonical"] == [SITE + route], route
        ids = Counter(a["id"] for _, a in doc.tags if "id" in a)
        assert max(ids.values()) == 1, (route, ids)
        for tag, attrs in doc.tags:
            if tag == "img":
                assert "alt" in attrs, (route, attrs)
            for attr in ("href", "src", "action"):
                if attrs.get(attr):
                    links.append((route, attrs[attr]))
            for variant in attrs.get("srcset", "").split(","):
                if variant.strip():
                    links.append((route, variant.strip().split()[0]))
    assert len(pages) == len(urls), (len(pages), len(urls))
    for route, raw in links:
        url = urlsplit(urljoin(SITE + route, raw))
        if url.hostname == "askfortask.co.uk" and url.path.startswith("/portfolio/images/"):
            assert (ROOT.parent / "public" / url.path.lstrip("/")).is_file(), raw
        if url.hostname != "nikitapiazenko.com":
            continue
        if url.path in pages:
            if url.fragment:
                assert any(a.get("id") == url.fragment for _, a in pages[url.path].tags), (route, raw)
        elif url.path not in ("/out/instagram", "/api/enquiry"):
            assert (DIST / url.path.lstrip("/")).is_file(), (route, raw)
    print(f"{len(pages)} pages, {len(links)} link and asset references checked.")


if __name__ == "__main__":
    check()

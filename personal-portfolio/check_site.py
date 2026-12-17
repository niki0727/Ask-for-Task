"""Check the generated site, links, metadata and source image references."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit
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
    editions = set()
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
        keys = [a["data-frame"] for _, a in doc.tags if "data-frame" in a]
        assert len(keys) == len(set(keys)), f"Ambiguous shared photograph on {route}"
        assert len([a for t, a in doc.tags if t == "dialog"]) == int(bool(keys)), route
        for tag, attrs in doc.tags:
            if tag == "meta" and attrs.get("property") == "og:image":
                links.append((route, attrs["content"]))
            if attrs.get("data-cover"):
                links.append((route, attrs["data-cover"]))
            if tag == "img":
                assert "alt" in attrs, (route, attrs)
            for attr in ("href", "src", "action"):
                if attrs.get(attr):
                    links.append((route, attrs[attr]))
            for variant in attrs.get("srcset", "").split(","):
                if variant.strip():
                    links.append((route, variant.strip().split()[0]))
    assert len(pages) == len(urls), (len(pages), len(urls))
    # A single opening, and no work lost to empty filters or unpublished references.
    assert sum(a.get("class") == "opening-image" for _, a in pages["/"].tags) == 1
    work = pages["/work/"].tags
    filters = {a["data-subject"] for _, a in work if a.get("data-subject")}
    cards = {a["href"]: a["data-subjects"].split() for _, a in work if "data-subjects" in a}
    assert set(cards) == {path for path in pages if path.startswith("/work/") and path != "/work/"}
    assert filters == {subject for subjects in cards.values() for subject in subjects}
    assert all(categories for categories in cards.values())
    # Header, viewer, closing invitation and footer must all carry the chosen shoot.
    for path in cards:
        enquiry = "/contact/?reference=" + path.split("/")[2]
        actions = [a["href"] for t, a in pages[path].tags if t == "a" and a.get("href", "").startswith("/contact/")]
        assert len(actions) == 4 and set(actions) == {enquiry}, (path, actions)
    assert all(a["href"] in cards for _, a in pages["/"].tags if "data-subjects" in a)
    assert all(a.get("href", "").startswith("/") for path, doc in pages.items()
               for _, a in doc.tags if path.startswith("/archive/") and "data-frame" in a)

    for route, raw in links:
        url = urlsplit(urljoin(SITE + route, raw))
        if url.hostname == "askfortask.co.uk" and url.path.startswith("/portfolio/images/"):
            assert (ROOT.parent / "public" / url.path.lstrip("/")).is_file(), raw
        if url.hostname != "nikitapiazenko.com":
            continue
        if url.path.startswith("/editions/"):
            editions.add(url.path)
        if url.path == "/contact/" and "reference" in parse_qs(url.query):
            reference = parse_qs(url.query)["reference"][0]
            assert "/work/" + reference + "/" in pages, (route, raw)
            assert any(a.get("value") == reference for t, a in pages[url.path].tags if t == "option"), raw
        if url.path in pages:
            if url.fragment.startswith("photo="):
                assert any(a.get("data-frame") == url.fragment[6:] for _, a in pages[url.path].tags), (route, raw)
            elif url.fragment:
                assert any(a.get("id") == url.fragment for _, a in pages[url.path].tags), (route, raw)
        elif url.path not in ("/out/instagram", "/api/enquiry"):
            assert (DIST / url.path.lstrip("/")).is_file(), (route, raw)
    # No unused exports, original files or proof documents in the release.
    bundled = {"/" + f.relative_to(DIST).as_posix() for f in (DIST / "editions").rglob("*") if f.is_file()}
    assert editions == bundled, editions ^ bundled
    assert all(f.endswith(".webp") for f in bundled), bundled
    print(f"{len(pages)} pages, {len(links)} link and asset references checked.")


if __name__ == "__main__":
    check()

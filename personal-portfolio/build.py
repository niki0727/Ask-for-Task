"""Generate Nikita's personal portfolio using the existing published, cleared image exports."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import json
import shutil
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
PUBLIC = ROOT.parent / "public"
SITE = "https://nikitapiazenko.com"
ADOBE = "https://npiazenko.myportfolio.com"
PROJECTS = json.loads((ROOT / "projects.json").read_text())
PAGES = {}
PHOTOS = {}
CONTACT = "/contact/"
HOME = "/"
# Values below describe the visible frame where the legacy label was an editing note.
ALT = {
    "22": "A woman raises her arms as her orange dress turns on a Soho street.",
    "21": "A woman in an orange dress beneath the Soho street sign.",
    "23": "A woman in sunglasses and an orange dress in the London sunshine.",
    "04": "Two people dancing beneath the red canopy of the District boat.",
    "08": "Beams of coloured light cross the dance floor at Gallery 1986.",
    "10": "A cup by the café window as a pedestrian walks past.",
    "12": "A barista pouring milk into a black cup.",
    "13": "Four pastries on plates seen from above at the café window.",
    "45": "A glass of affogato and coffee beans on a dark table.",
    "32": "People crossing a London street in slanting sunlight.",
    "33": "Sunlight flaring across the windows of a pale building.",
    "35": "A figure framed by a shadowed passageway.",
}


class GalleryParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.story = ""
        self.key = None
        self.images = {}

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag in {"section", "details"} and "story" in values.get("class", "").split():
            self.story = values.get("aria-label", "")
        if tag == "a":
            self.key = values.get("data-key") if values.get("class") == "photo" else None
            if self.key:
                self.images[self.key] = {"file": values["href"], "story": self.story}
        if tag == "img" and self.key:
            self.images[self.key].update(values)
            self.key = None


def copy_image(source):
    source_file = PUBLIC / source.lstrip("/")
    target = DIST / "photos" / source_file.name
    if not target.is_file() or source_file.stat().st_mtime_ns != target.stat().st_mtime_ns:
        shutil.copy2(source_file, target)
    return "/photos/" + target.name


def load_photographs():
    registry = json.loads((ROOT.parent / "company-ops/photography-rights-register.json").read_text())
    cleared = {(s["route"], s["story"]) for s in registry["stories"] if s["status"] == "cleared"}
    for gallery in sorted({p["source"] for p in PROJECTS}):
        parser = GalleryParser()
        parser.feed((PUBLIC / "portfolio" / gallery / "index.html").read_text())
        for project in (p for p in PROJECTS if p["source"] == gallery):
            if (gallery, project["story"]) not in cleared:
                raise ValueError(f'Check publication rights for {project["title"]}')
            for key in project["images"]:
                item = parser.images[key]
                if item["story"] != project["story"]:
                    raise ValueError(f'Image {key} belongs to {item["story"]}')
                candidates = []
                for entry in item["srcset"].split(","):
                    source, width = entry.strip().split()
                    candidates.append(f"{copy_image(source)} {width}")
                PHOTOS[key] = dict(src=copy_image(item["src"]), full=copy_image(item["file"]),
                                   sizes=", ".join(candidates), width=item["width"], height=item["height"],
                                   alt=ALT.get(key, item["alt"]))


def photo(key, sizes, priority=False):
    p = PHOTOS[key]
    load = 'loading="eager" fetchpriority="high"' if priority else 'loading="lazy"'
    return (f'<img src="{p["src"]}" srcset="{p["sizes"]}" sizes="{sizes}" width="{p["width"]}" '
            f'height="{p["height"]}" alt="{escape(p["alt"])}" {load} decoding="async">')


def arrow():
    return '<span class="arrow" aria-hidden="true">↗</span>'


def navlink(path, text, current):
    active = ' aria-current="page"' if path == current else ""
    return f'<a href="{path}"{active}>{text}</a>'


def page(path, title, description, body, image=None, kind="WebPage", image_urls=None):
    if path in PAGES:
        raise ValueError(f"Duplicate page {path}")
    if not path.startswith("/") or not path.endswith("/"):
        raise ValueError(f"Page path must start and end with /: {path}")
    PAGES[path] = image_urls or []
    image = image or PHOTOS["77"]["full"]
    full_image = image if image.startswith("https://") else SITE + image
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": kind, "@id": SITE + path + "#page", "url": SITE + path,
         "name": title, "description": description, "primaryImageOfPage": full_image,
         "creator": {"@id": SITE + "/about/#nikita"}},
        {"@type": "Person", "@id": SITE + "/about/#nikita", "name": "Nikita Piazenko",
         "url": SITE + "/about/", "sameAs": ["https://www.instagram.com/piazenko_nikita/", ADOBE + "/"]}]}
    nav = "".join(navlink(link, label, path) for link, label in
                  [("/work/", "Work"), ("/about/", "About"), ("/services/", "Commissions"), (CONTACT, "Contact")])
    output = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}"><link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Nikita Piazenko">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{escape(full_image)}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#f8f6f1">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="preload" href="/fonts/instrument-serif.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="/site.css"><script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("<", "&lt;")}</script></head>
<body><a class="skip" href="#main">Skip to content</a><header class="site-header frame">
<a href="/" class="signature" aria-label="np. — Nikita Piazenko, home">n<span>p</span>.</a><nav aria-label="Main navigation">{nav}</nav></header>
<main id="main" class="frame">{body}</main>
<footer class="frame footer"><a class="footer-name" href="/">Nikita Piazenko</a>
<div class="footer-links"><a href="/out/instagram">Instagram {arrow()}</a><a href="/contact/">Contact {arrow()}</a></div>
<p class="fine">Commercial enquiries handled by <a href="https://askfortask.co.uk/">ASK FOR TASK LTD</a>.</p></footer></body></html>"""
    folder = DIST / path.lstrip("/")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(output)


def project_url(project):
    return f'/work/{project["slug"]}/'


def caption(project):
    detail = project["discipline"] + (" · " + project["place"] if project.get("place") else "")
    return f'<span class="caption"><strong>{escape(project["title"])}</strong><span>{escape(detail)}</span></span>'


def project_link(project, sizes, priority=False):
    return (f'<a class="plate" href="{project_url(project)}">'
            f'{photo(project["images"][0], sizes, priority)}{caption(project)}</a>')


def link_row(href, title, label):
    return f'<a class="index-row" href="{href}"><span>{title}</span><small>{label}</small>{arrow()}</a>'


def contact_link(label="Enquire about a project", reference=None):
    href = f"/contact/?reference={reference}" if reference else CONTACT
    return f'<a class="text-link" href="{href}">{label} {arrow()}</a>'


def work_index():
    cards = "".join(project_link(p, "(max-width: 680px) 90vw, 45vw", i == 0) for i, p in enumerate(PROJECTS))
    film = f'<section class="film"><h2>Moving image</h2>{link_row(ADOBE+"/v","Covent Garden","Short film · Watch on Adobe Portfolio")}{link_row(ADOBE+"/music-video","Music video","Two films · Watch on Adobe Portfolio")}</section>'
    page("/work/", "Selected work — Nikita Piazenko", "Selected photography and films by Nikita Piazenko, from fashion in Soho to music in Vilnius and the streets of London.",
         f'<div class="page-head" id="selected-work"><h1>Selected work</h1><a class="quiet-link" href="/archive/">Full archive {arrow()}</a></div>'
         f'<div class="projects-grid">{cards}</div>{film}', kind="CollectionPage")


def home():
    editorial = next(p for p in PROJECTS if p["slug"] == "liv-kirby")
    selected = [p for p in PROJECTS if p["slug"] in ("ice-hockey", "soho-in-motion", "district-29", "london-grand-coffee")]
    cards = "".join(project_link(p, "(max-width: 680px) 92vw, 45vw") for p in selected)
    portrait, cover = "work-1074", "elysium-cover"
    feature = (f'<article class="cover-story"><a class="cover-portrait" href="{project_url(editorial)}" aria-label="View the Liv Kirby editorial">'
               + photo(portrait, "(max-width: 680px) 92vw, 49vw", True) + '</a>'
               '<div class="cover-copy"><div><p class="issue">Elysium Lifestyle · June 2026</p>'
               '<h2>Liv Kirby</h2><p class="cover-sub">The garden portraits behind the cover.</p></div>'
               f'<a class="cover-print" href="{project_url(editorial)}" aria-label="Explore the Elysium Lifestyle cover shoot">'
               + photo(cover, "(max-width: 680px) 23vw, 13vw") + '</a>'
               f'<a class="text-link" href="{project_url(editorial)}">View the editorial {arrow()}</a></div></article>')
    page("/", "Nikita Piazenko — Photographer, Filmmaker & Creative", "Photography, film and visual storytelling by Nikita Piazenko. Explore editorial portraits, music, sport and hospitality, or get in touch about a commission.",
         '<div class="masthead"><h1>Nikita Piazenko</h1><div class="byline"><p>Photographer · Filmmaker · Creative</p>'
         '<a class="text-link" href="/contact/">Enquire about a project '+arrow()+'</a></div></div>' + feature
         + '<section class="selected" id="selected-work"><div class="section-title"><h2>Selected work</h2><a class="quiet-link" href="/work/">All projects '+arrow()+'</a></div>'
         + f'<div class="projects-grid">{cards}</div></section>'
         + f'<section class="film"><h2>Moving image</h2>{link_row(ADOBE+"/v","Covent Garden","Watch the short film")}</section>',
         image=PHOTOS[portrait]["full"], image_urls=[PHOTOS[k]["full"] for k in [portrait, cover] + [p["images"][0] for p in selected]])



def projects():
    for index, project in enumerate(PROJECTS):
        images = project["images"]
        gallery = []
        for i, key in enumerate(images):
            p = PHOTOS[key]
            orientation = "portrait" if int(p["height"]) > int(p["width"]) else "landscape"
            css = f'gallery-item {orientation}' + (' lead' if i == 0 else '')
            gallery.append(f'<a href="{p["full"]}" class="{css}" data-view aria-label="View full photograph. {escape(p["alt"])}">'
                           + photo(key, "(max-width: 680px) 92vw, " + ("82vw" if i == 0 else "45vw"), i == 0) + "</a>")
        category = project["discipline"] + (" · " + project["place"] if project.get("place") else "")
        next_project = PROJECTS[(index + 1) % len(PROJECTS)]
        body = (f'<div class="project-head"><a class="crumb" href="/work/">← Selected work</a><h1>{project["title"]}</h1>'
                f'<div class="project-intro"><p>{project["description"]}</p><div class="credit">{category}<br>Photography by Nikita Piazenko</div></div></div>'
                f'<div class="gallery">{"".join(gallery)}</div>'
                f'<div class="end-project">{contact_link("Enquire about a similar shoot", project["slug"])}{link_row(project_url(next_project),next_project["title"],"Next project")}</div>'
                '<dialog class="viewer" aria-label="Photograph viewer"><div class="viewer-bar"><span aria-live="polite" data-count></span>'
                '<button type="button" data-close>Close <span aria-hidden="true">×</span></button></div><img data-frame alt="">'
                '<div class="viewer-controls"><button type="button" data-prev>← Previous</button><button type="button" data-next>Next →</button></div></dialog>'
                '<script src="/gallery.js" defer></script>')
        page(project_url(project), project["title"]+" — "+project["discipline"]+" photography | Nikita Piazenko",
             project["description"], body, PHOTOS[images[0]]["full"], "CollectionPage", [PHOTOS[key]["full"] for key in images])


def about():
    for ext in ["avif", "jpg"]:
        shutil.copy2(PUBLIC / f"assets/founder/nikita-piazenko.{ext}", DIST / "photos")
    body = ('<div class="page-head"><h1>About</h1></div><div class="about-grid"><picture>'
            '<source type="image/avif" srcset="/photos/nikita-piazenko.avif"><img src="/photos/nikita-piazenko.jpg" width="697" height="952" alt="Nikita Piazenko holding his camera" fetchpriority="high"></picture>'
            '<div class="about-text"><h2>I’m Nikita.</h2><p>I photograph people, places and the things that happen between them. My work takes me from London streets and restaurant counters to dance floors in Vilnius.</p>'
            '<p>On a portrait shoot, I’ll give direction when it helps. At a live event, I’m usually watching for the moment just before someone notices the camera.</p>'
            '<p>I also work in moving image. You can see my <a href="https://npiazenko.myportfolio.com/v">Covent Garden short film</a> and my editorial work with <a href="https://mysohotimes.co.uk/nikita-piazenko/">My Soho Times</a>.</p>'
            +contact_link("Get in touch")+'</div></div>')
    page("/about/", "About Nikita Piazenko — Photographer & Filmmaker", "Meet Nikita Piazenko, a photographer and filmmaker working across portraiture, live events, hospitality and editorial stories.", body, "/photos/nikita-piazenko.jpg", "ProfilePage")


def services():
    rows = [
        ("Portraits & editorial", "Portrait sittings, fashion stories and publication-ready edits.", "liv-kirby"),
        ("Events & music", "Event coverage from the first arrivals to the last track, including performances and the people around them.", "district-29"),
        ("Hospitality & commercial", "Food, interiors, products and people at work, photographed for menus, campaigns and websites.", "london-grand-coffee"),
        ("Film & aerial", "Moving image, aerial photography and video. Flight planning starts with access, airspace and weather at your location.", "london-from-above")]
    by_slug = {p["slug"]: p for p in PROJECTS}
    table = ""
    for title, text, slug in rows:
        project = by_slug[slug]
        table += (f'<article class="commission"><a href="{project_url(project)}" aria-label="View {escape(project["title"])}">'
                  + photo(project["images"][0], "(max-width: 680px) 88vw, 32vw") + '</a>'
                  f'<div><h2>{title}</h2><p>{text}</p><div class="commission-links">'
                  f'<a href="{project_url(project)}">{escape(project["title"])} {arrow()}</a>'
                  + contact_link("Discuss a commission", slug) + '</div></div></article>')
    page("/services/", "Photography & film commissions — Nikita Piazenko", "Commission Nikita for portrait, event, hospitality, brand and aerial photography or moving image in London and on location.",
         '<div class="page-head"><h1>Commissions</h1></div><p class="standfirst">Tell me what you’re making, where it will be seen and when you need it.</p>'
         + table + '<div class="service-end"><p>I’ll come back with availability and a quote covering the shoot, edit, delivery and agreed use.</p>'+contact_link()+'</div>')


def contact():
    fragment = (ROOT / "contact-form.html").read_text()
    options = "".join(f'<option value="{p["slug"]}">{escape(p["title"])}</option>' for p in PROJECTS)
    fragment = fragment.replace("<!-- project options -->", options)
    page(CONTACT, "Contact Nikita Piazenko — Photography & film enquiries", "Get in touch with Nikita Piazenko about photography, moving image or a creative commission in London and on location.",
         '<div class="page-head"><h1>Get in touch</h1></div><p class="standfirst">Have a shoot in mind? Tell me a little about it.</p>'+fragment, kind="ContactPage")
    for filename in ["contact.css", "contact.js"]:
        shutil.copy2(ROOT / filename, DIST / filename)


def not_found():
    page("/missing-page/", "Page unavailable — Nikita Piazenko", "Return to the portfolio or enquire about a project.",
         '<div class="page-head"><h1>Page unavailable</h1></div><p class="standfirst">This link may have changed.</p>'
         +link_row("/work/", "Selected work", "Explore projects")+link_row(CONTACT, "Contact", "Get in touch"))
    temporary = DIST / "missing-page/index.html"
    markup = temporary.read_text().replace('<link rel="canonical" href="'+SITE+'/missing-page/">', '<meta name="robots" content="noindex">')
    (DIST / "404.html").write_text(markup)
    temporary.unlink()
    temporary.parent.rmdir()
    del PAGES["/missing-page/"]


def sitemap():
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    images = "http://www.google.com/schemas/sitemap-image/1.1"
    ET.register_namespace("", ns)
    ET.register_namespace("image", images)
    root = ET.Element(f"{{{ns}}}urlset")
    for path, urls in PAGES.items():
        url = ET.SubElement(root, f"{{{ns}}}url")
        ET.SubElement(url, f"{{{ns}}}loc").text = SITE + path
        for image in urls:
            child = ET.SubElement(url, f"{{{images}}}image")
            ET.SubElement(child, f"{{{images}}}loc").text = image if image.startswith("https://") else SITE + image
    ET.ElementTree(root).write(DIST / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /out/\nSitemap: {SITE}/sitemap.xml\n")


def render():
    (DIST / "photos").mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "static", DIST, dirs_exist_ok=True)
    load_photographs()
    home()
    work_index()
    projects()
    about()
    services()
    contact()
    from archive import build_archive
    build_archive(DIST, page)
    not_found()
    sitemap()
    print(f"Built {len(PAGES)} public pages")


def build():
    # Build into a fresh directory so removed projects and photographs cannot leak into a later release.
    global DIST
    target = ROOT / "dist"
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        DIST = Path(temp) / "new"
        PAGES.clear()
        PHOTOS.clear()
        try:
            render()
            previous = Path(temp) / "previous"
            if target.exists():
                target.rename(previous)
            try:
                DIST.rename(target)
            except OSError:
                if previous.exists():
                    previous.rename(target)
                raise
        finally:
            DIST = target


if __name__ == "__main__":
    build()

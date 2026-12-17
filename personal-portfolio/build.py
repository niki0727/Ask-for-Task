"""Generate Nikita's personal portfolio using the existing published, cleared image exports."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import json
import shutil
import tempfile
import xml.etree.ElementTree as ET
from viewer import viewer
from archive import Gallery as ArchiveGallery, build_archive

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
PUBLIC = ROOT.parent / "public"
SITE = "https://nikitapiazenko.com"
ADOBE = "https://npiazenko.myportfolio.com"
PROJECTS = json.loads((ROOT / "projects.json").read_text())
BY_SLUG = {p["slug"]: p for p in PROJECTS}
EDITIONS = json.loads((ROOT / "editions.json").read_text())
PAGES = {}
PHOTOS = {}
CONTACT = "/contact/"
# Values below describe the visible frame where the legacy label was an editing note.
ALT = {
    "01": "A DJ’s hands at the decks in amber light.",
    "02": "Two people talking in the crowd.",
    "37": "A London passageway lit at night.",
    "09": "A microphone in front of red lights at FashionTV.",
    "27": "A guest looks back over her shoulder in front of the FashionTV sign.",
    "48": "A basketball player reaches up for a shot by the fence.",
    "24": "A DJ in narrow sunglasses turns into the last light filtering through trees.",
    "14": "London Grand Coffee’s black shopfront between white columns.",
    "46": "A player slides across the ice in front of goal.",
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


def edition(key, story):
    item = EDITIONS[key]
    if item["story"] != story:
        raise ValueError(f"{key} does not belong to this story")
    paths = [f"/editions/{key}-{width}.webp" for width in item["sizes"]]
    sizes = ", ".join(f"{path} {width}w" for path, width in zip(paths, item["sizes"]))
    return dict(src=paths[0], full=paths[-1], sizes=sizes, width=item["width"],
                height=item["height"], alt=item["alt"])


def local_photo(href, attrs):
    candidates = []
    for entry in attrs["srcset"].split(","):
        source, width = entry.strip().split()
        candidates.append(f"{copy_image(source)} {width}")
    return dict(src=copy_image(attrs["src"]), full=copy_image(href), sizes=", ".join(candidates),
                width=attrs["width"], height=attrs["height"], alt=ALT.get(attrs.get("data-key"), attrs["alt"]))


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
                if key in EDITIONS:
                    PHOTOS[key] = edition(key, project["story"])
                    if key in parser.images:
                        # Keep the original public file URLs working for previous shares.
                        legacy = parser.images[key]
                        copy_image(legacy["file"])
                        for variant in legacy["srcset"].split(","):
                            copy_image(variant.strip().split()[0])
                    continue
                item = parser.images[key]
                if item["story"] != project["story"]:
                    raise ValueError(f'Image {key} belongs to {item["story"]}')
                PHOTOS[key] = local_photo(item["file"], {**item, "data-key": key})


def photo(key, sizes, priority=False):
    p = PHOTOS[key]
    load = 'loading="eager" fetchpriority="high"' if priority else 'loading="lazy"'
    decode = "auto" if priority else "async"
    return (f'<img src="{p["src"]}" srcset="{p["sizes"]}" sizes="{sizes}" width="{p["width"]}" '
            f'height="{p["height"]}" alt="{escape(p["alt"])}" {load} decoding="{decode}">')


def arrow():
    return '<span class="arrow" aria-hidden="true">↗</span>'


def navlink(path, text, current):
    active = ' aria-current="page"' if path == current else ""
    if path == "/work/" and current.startswith("/work/") and path != current:
        active = ' aria-current="true"'
    if path == "/archive/" and current.startswith("/archive/") and path != current:
        active = ' aria-current="true"'
    return f'<a href="{path}"{active}>{text}</a>'


def page(path, title, description, body, image=None, kind="WebPage", image_urls=None):
    if path in PAGES:
        raise ValueError(f"Duplicate page {path}")
    if not path.startswith("/") or not path.endswith("/"):
        raise ValueError(f"Page path must start and end with /: {path}")
    PAGES[path] = image_urls or []
    image = image or PHOTOS["greece-white-wall"]["full"]
    full_image = image if image.startswith("https://") else SITE + image
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": kind, "@id": SITE + path + "#page", "url": SITE + path,
         "name": title, "description": description, "primaryImageOfPage": full_image,
         "creator": {"@id": SITE + "/about/#nikita"}},
        {"@type": "Person", "@id": SITE + "/about/#nikita", "name": "Nikita Piazenko",
         "url": SITE + "/about/", "sameAs": ["https://www.instagram.com/piazenko_nikita/", ADOBE + "/"]}]}
    nav = "".join(navlink(link, label, path) for link, label in
                  [("/work/", "Work"), ("/film/", "Films"), ("/archive/", "Archive"), ("/about/", "About"), ("/services/", "Commissions")])
    project = BY_SLUG.get(path.split("/")[-2]) if path.startswith("/work/") else None
    enquiry = f'/contact/?reference={project["slug"]}' if project else CONTACT
    action = f'<a class="enquire" href="{enquiry}">Enquire {arrow()}</a>' if path != CONTACT else ""
    name = "Nikita <i>Piazenko</i>"
    signature = f'<a href="/" class="signature" aria-label="Nikita Piazenko, home">{name}</a>' if path != "/" else ""
    body_class = "home" if path == "/" else "inside"
    main_class = "" if path == "/" else "frame"
    if path == "/about/":
        schema["@graph"][0]["mainEntity"] = {"@id": SITE + "/about/#nikita"}
    output = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}"><link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Nikita Piazenko">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{escape(full_image)}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#f8f7f3">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="preload" href="/fonts/newsreader-normal-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site.css"><script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("<", "&lt;")}</script></head>
<body class="{body_class}"><a class="skip" href="#main">Skip to content</a><header class="site-header frame">
{signature}<nav id="navigation" aria-label="Main navigation">{nav}</nav>
<div class="header-end">{action}<button type="button" aria-expanded="false" aria-controls="navigation" hidden>Menu</button></div>
</header><script src="/nav.js" defer></script>
<main id="main" class="{main_class}">{body}</main>
<footer class="frame footer"><a class="footer-name" href="/">{name}</a>
<div class="footer-links"><a href="/out/instagram">Instagram {arrow()}</a><a href="{enquiry}">Contact {arrow()}</a></div>
<p class="fine">Commercial enquiries handled by <a href="https://askfortask.co.uk/">ASK FOR TASK LTD</a>.</p></footer></body></html>"""
    folder = DIST / path.lstrip("/")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(output)


def project_url(project):
    return f'/work/{project["slug"]}/'


def cover_key(project):
    return project.get("cover", project["images"][0])


SUBJECTS = {
    "portraits": "Fashion & portraits", "events": "Events & music",
    "hospitality": "Food & interiors", "sport": "Sport",
    "places": "Places & aerial", "objects": "Still life",
}
GROUPS = {"people": "portraits", "events": "events", "hospitality": "hospitality",
          "sport": "sport", "travel": "places", "aerial": "places", "streets": "places", "products": "objects"}
CROSS_LIST = {"fashiontv": "portraits", "the-botree": "hospitality", "coodie": "hospitality"}
GRID_SIZE = "(max-width: 700px) 45vw, (max-width: 950px) 46vw, (max-width: 1750px) 30vw, 525px"


def project_link(project, sizes, priority=False):
    subjects = " ".join(filter(None, (GROUPS[project["source"]], CROSS_LIST.get(project["slug"]))))
    detail = project.get("credit", project["discipline"])
    if project.get("place"):
        detail += " · " + project["place"]
    return (f'<a class="plate" data-subjects="{subjects}" href="{project_url(project)}">'
            f'{photo(cover_key(project), sizes, priority)}'
            f'<span class="caption"><strong>{escape(project["title"])}</strong>'
            f'<span>{escape(detail)}</span></span></a>')


def link_row(href, title, label):
    return f'<a class="index-row" href="{href}"><span>{title}</span><small>{label}</small>{arrow()}</a>'


def contact_link(label="Enquire about a project", reference=None):
    href = f"/contact/?reference={reference}" if reference else CONTACT
    return f'<a class="text-link" href="{href}">{label} {arrow()}</a>'


def work_index():
    filters = '<a href="/work/" data-subject="" aria-current="true">All</a>'
    filters += "".join(f'<a href="/work/?subject={key}" data-subject="{key}">{escape(label)}</a>'
                       for key, label in SUBJECTS.items())
    cards = "".join(project_link(p, GRID_SIZE, i == 0) for i, p in enumerate(PROJECTS))
    page("/work/", "Selected photography — Nikita Piazenko",
         "Photography by Nikita Piazenko, from FashionTV and an Elysium Lifestyle cover to restaurant interiors, sport and the Greek coast.",
         f'<div class="page-head work-head" id="selected-work"><h1>Work</h1><div class="work-links"><a class="quiet-link" href="/in-passing/">In passing {arrow()}</a><a class="quiet-link" href="/archive/">Full archive {arrow()}</a></div></div>'
         f'<nav class="subjects" aria-label="Filter work by subject" hidden>{filters}</nav>'
         '<span class="visually-hidden" role="status" id="result-count"></span>'
         f'<div class="projects-grid">{cards}</div><script src="/subjects.js" defer></script>'
         f'<div class="end-project">{link_row("/archive/", "Archive", "Browse all collections")}{link_row("/film/", "Films", "Watch three films")}</div>',
         image=PHOTOS[cover_key(PROJECTS[0])]["full"], kind="CollectionPage",
         image_urls=[PHOTOS[cover_key(p)]["full"] for p in PROJECTS])


def in_passing():
    # Keep both the original project and the frame ID stable for links and enquiries.
    pairs = [
        (("see-greece", "greece-white-wall"), ("soho-in-motion", "21")),
        (("soho-in-motion", "fresh-1159"), ("london-streets", "32")),
        (("see-greece", "greece-ferry"), ("ce-la-vi", "63")),
        (("liv-kirby", "liv-kirby-window"), ("london-after-dusk", "remainder-0724")),
        (("the-botree", "adobe-events-085"), ("fashiontv", "work-0850")),
        (("district-29", "06"), ("district-29", "vilnius-7685")),
        (("district-29", "vilnius-8169"), ("london-streets", "69")),
    ]
    labels = {"06": "District 29 · At the rail", "vilnius-7685": "District 29 · On the river",
              "vilnius-8169": "Gallery 1986", "liv-kirby-window": "Liv Kirby · Elysium Lifestyle",
              "adobe-events-085": "The BoTree · My Soho Times"}
    frames, fallback = [], []
    for pair in pairs:
        for slug, key in pair:
            project = BY_SLUG[slug]
            if key not in project["images"]:
                raise ValueError(f"{key} missing from {slug}")
            item = PHOTOS[key]
            label = labels.get(key, project["title"])
            frames.append(dict(slug=slug, key=key, label=label, alt=item["alt"], src=item["src"],
                               sizes=item["sizes"], full=item["full"], portrait=int(item["height"]) > int(item["width"])))
            fallback.append(f'<a href="/work/{slug}/#photo={key}" data-frame="{key}">'
                            + photo(key, "45vw") + f'<span>{escape(label)}</span></a>')
    path = "/in-passing/"
    PAGES[path] = [f["full"] for f in frames]
    html = (ROOT / "in-passing.html").read_text()
    html = html.replace("%%images%%", json.dumps(frames, ensure_ascii=False).replace("<", "\u003c"))
    html = html.replace("%%fallback%%", "".join(fallback)).replace("%%cover%%", SITE + frames[0]["full"])
    folder = DIST / "in-passing"
    folder.mkdir()
    (folder / "index.html").write_text(html)


def films():
    movies = [
        ("covent-garden", "Covent Garden", "21 sec", "BJM2IaFZxn8", "/v"),
        ("music-1", "Music video I", "43 sec", "JGKKUmhwGca", "/music-video"),
        ("music-2", "Music video II", "1 min 32 sec", "4_2tI5-5GWN", "/music-video"),
    ]
    screen = []
    for slug, title, duration, player, path in movies:
        src = f"https://www-ccv.adobe.io/v1/player/ccv/{player}/embed?bgcolor=%23191919&amp;lazyLoading=true&amp;api_key=BehancePro2View"
        screen.append(f'<section class="film-piece" id="{slug}"><div><h2>{title} <small>{duration}</small></h2>'
                      f'<a href="{ADOBE}{path}">Open on Adobe Portfolio {arrow()}</a></div>'
                      f'<iframe src="{src}" title="{title} by Nikita Piazenko" loading="lazy" allowfullscreen></iframe></section>')
    page("/film/", "Films by Nikita Piazenko — London & music videos",
         "Watch Covent Garden, a short film set in London, and two music videos from Nikita Piazenko’s moving image portfolio.",
         '<div class="page-head"><h1>Films</h1>' + contact_link("Discuss a film") + '</div>'
         + ''.join(screen), image=PHOTOS["drone-024"]["full"], kind="CollectionPage")


def opening():
    return ('<section class="opening" aria-label="Featured photography">'
            '<a class="opening-image" href="/work/see-greece/" aria-label="See Greece, view the story">'
            + photo("greece-white-wall", "(max-width: 700px) max(100vw, 46svh), max(48vw, 61svh)", True)
            + f'<span>See Greece {arrow()}</span></a>'
            '<div class="identity"><h1>Nikita <i>Piazenko</i></h1>'
            '<p>Photography &amp; film <span>London &amp; on location</span></p></div>'
            '<a class="explore" href="#selected-work">Explore work <span aria-hidden="true">↓</span></a></section>')


def home():
    chosen = ["fashiontv", "london-after-dusk", "curonian-lagoon", "mare-fabris", "basketball", "aqua-nueva"]
    cards = "".join(project_link(BY_SLUG[slug], GRID_SIZE) for slug in chosen)
    feature = ('<section class="published"><div class="published-text"><p class="eyeline">Elysium Lifestyle · June 2026</p>'
               '<h2>Liv Kirby</h2><p>A cover shoot in a walled garden.</p>'
               f'<a class="text-link" href="/work/liv-kirby/">View the story {arrow()}</a></div>'
               '<a class="published-main" href="/work/liv-kirby/">' + photo("liv-kirby-roses", "(max-width: 700px) 78vw, 39vw") + '</a>'
               '<a class="published-print" href="/work/liv-kirby/#photo=elysium-cover">' + photo("elysium-cover", "(max-width: 700px) 36vw, 18vw") + '</a></section>')
    page("/", "Nikita Piazenko — Photographer & Filmmaker in London",
         "Explore Nikita Piazenko’s photography and film. Editorial portraits, music, live events, hospitality and personal work in London and on location.",
         opening() + '<div class="frame">'
         + '<section id="selected-work"><div class="section-title"><h2>Selected stories</h2><a class="quiet-link" href="/in-passing/">In passing '+arrow()+'</a></div>'
         + f'<div class="projects-grid">{cards}</div>'
         + f'<div class="browse-more"><a href="/work/">Browse {len(PROJECTS)} stories {arrow()}</a>'
         + f'<a href="/archive/">Full archive {arrow()}</a></div></section>' + feature
         + '<section class="print-feature"><a class="jacket" href="/work/see-greece/#book" aria-label="Look inside See Greece">'
         + '<img src="/editions/see-greece-cover-640.webp" srcset="/editions/see-greece-cover-640.webp 640w, /editions/see-greece-cover-1440.webp 1440w" '
         + 'sizes="(max-width: 700px) 130vw, 64vw" width="1440" height="626" loading="lazy" alt="See Greece photobook cover"></a>'
         + '<div><p class="eyeline">Photobook</p><h2>See Greece</h2>'
         + f'<a class="text-link" href="/work/see-greece/#book">Look inside {arrow()}</a></div></section>'
         + '<div class="home-end">' + link_row("/services/", "Commissions", "Plan a shoot") + link_row("/film/", "Films", "Watch the work") + '</div></div>',
         image_urls=[PHOTOS[k]["full"] for k in ["greece-white-wall", "liv-kirby-roses", "elysium-cover"] + [cover_key(BY_SLUG[s]) for s in chosen]])


def story_frame(key, full=False):
    p = PHOTOS[key]
    size = "84vw" if full else "(max-width: 700px) 92vw, 45vw"
    return (f'<a href="{p["full"]}" class="gallery-item" data-frame="{key}" aria-label="View full photograph. {escape(p["alt"])}">'
            + photo(key, size, full) + "</a>")


def see_greece_book():
    # Selected contiguous spreads from the print layout. Never serve the source PDFs.
    descriptions = {
        "cover": "See Greece book jacket. A black cat on the back, a man facing the harbour on the front.",
        "leaf-06": "A blue shelter at the edge of a road.",
        "leaf-07": "An unpaved road leads towards the sea.",
        "leaf-08": "Houses on the green hills above an inlet.",
        "leaf-09": "A bend in the road overlooking the coast.",
        "leaf-10": "A single parasol and a boat. We had a long road ahead, but the first swim in Greece can’t wait. A small beach on the way, and nobody there but us.",
        "leaf-11": "Two photographs of the seafront, a palm and empty sunbeds.",
        "leaf-12": "Two views of a road at night, lit by street lamps and approaching headlights.",
        "leaf-13": "Two mountain silhouettes at dusk, one with an empty bench in the foreground.",
    }

    def leaf(key):
        path = "/editions/see-greece-" + key
        size = "88vw" if key == "cover" else "44vw"
        height = 626 if key == "cover" else 1234
        return (f'<a href="{path}-1440.webp" data-frame="book-{key}">'
                f'<img src="{path}-640.webp" srcset="{path}-640.webp 640w, {path}-1440.webp 1440w" sizes="{size}" '
                f'width="1440" height="{height}" alt="{escape(descriptions[key])}" loading="lazy"></a>')

    spreads = ['<div class="spread" data-label="Cover">' + leaf("cover") + '</div>']
    for number in [6, 8, 10, 12]:
        spreads.append(f'<div class="spread" data-label="Pages {number}–{number+1}">'
                       + leaf(f"leaf-{number:02}") + leaf(f"leaf-{number+1:02}") + '</div>')
    return ('<section id="book" class="book" data-gallery aria-labelledby="book-heading">'
            '<div class="section-title"><h2 id="book-heading">Inside the book</h2>'
            '<div class="book-turn" hidden><button type="button" aria-label="Previous spread">←</button>'
            '<span aria-live="polite">Cover</span><button type="button" aria-label="Next spread">→</button></div></div>'
            '<div class="book-stage"><div class="book-spreads" tabindex="0" role="group" aria-label="See Greece, cover and selected spreads">'
            + "".join(spreads) + '</div></div></section><script src="/book.js" defer></script>')


def projects():
    archive = {}
    for source in {p["source"] for p in PROJECTS}:
        gallery = ArchiveGallery()
        gallery.feed((PUBLIC / "portfolio" / source / "index.html").read_text())
        for story in gallery.stories:
            archive[source, story["title"]] = story
    for index, project in enumerate(PROJECTS):
        images = project["images"]
        title = escape(project["title"])
        description = escape(project["description"])
        category = project["discipline"] + (" · " + project["place"] if project.get("place") else "")
        credit = " · " + escape(project["credit"]) if project.get("credit") else ""
        book = see_greece_book() if project["slug"] == "see-greece" else ""
        if book:
            credit += '<a class="book-link" href="#book">Look inside the book ↓</a>'
        following = PROJECTS[(index + 1) % len(PROJECTS)]
        body = (f'<article class="story" data-gallery><header class="story-intro"><div class="story-layout">'
                f'<div><a class="crumb" href="/work/">← All work</a><h1>{title}</h1>'
                f'<div class="credit">{escape(category)}{credit}</div></div>'
                f'{story_frame(images[0], True)}</div><p class="story-copy">{description}</p></header>')
        for i in range(1, len(images), 2):
            pair = images[i:i+2]
            body += '<div class="story-pair">' + "".join(story_frame(key) for key in pair) + '</div>'
        collection = archive[project["source"], project["story"]]
        archive_link = ""
        included = {EDITIONS.get(key, {}).get("archiveFile", Path(PHOTOS[key]["full"]).name) for key in images}
        if any(Path(href).name not in included for href, _ in collection["photos"]):
            archive_url = f'/archive/{project["source"]}/#{collection["id"]}'
            archive_link = f'<a href="{archive_url}">Archive set · {len(collection["photos"])} photographs {arrow()}</a>'
        body += ('</article>' + book + viewer(project["slug"]) + '<div class="end-project"><div class="story-links">'
                 + contact_link("Enquire about a similar shoot", project["slug"]) + archive_link + '</div>'
                 + link_row(project_url(following), following["title"], "Next story") + '</div>')
        page(project_url(project), project["title"]+" — "+project["discipline"]+" | Nikita Piazenko",
             project["description"], body, PHOTOS[cover_key(project)]["full"], "CollectionPage", [PHOTOS[key]["full"] for key in images])


def about():
    body = ('<div class="about-grid"><picture>'
            '<img src="/editions/nikita-london-960.webp" srcset="/editions/nikita-london-560.webp 560w, /editions/nikita-london-960.webp 960w, /editions/nikita-london-1397.webp 1397w" sizes="(max-width: 700px) 90vw, 38vw" width="1397" height="2100" alt="Nikita Piazenko on a London rooftop at dusk" fetchpriority="high"></picture>'
            '<div class="about-text"><h1>I’m Nikita.</h1><p>I’m a Lithuanian photographer based in London. I was given my first camera when I moved to Italy and taught myself to use it.</p>'
            '<p>When I photograph a show, I want to remember what it felt like to be in the crowd. Sometimes that means <a href="/work/open-air/#photo=work-0927">turning my back to the stage</a>.</p>'
            '<p>I photograph events and editorial stories for <a href="https://mysohotimes.co.uk/nikita-piazenko/">My Soho Times</a>. My work also includes <a href="/work/liv-kirby/">a cover for Elysium Lifestyle</a> and <a href="/work/see-greece/">a book of photographs from Greece</a>.</p>'
            + contact_link("Get in touch")+'</div></div>')
    page("/about/", "About Nikita Piazenko — Photographer & Filmmaker", "Meet Nikita Piazenko, a Lithuanian photographer and filmmaker based in London, working across portraiture, live events, hospitality and editorial stories.", body, "/editions/nikita-london-1397.webp", "ProfilePage")


def services():
    rows = [
        ("Portraits & editorial", "Location portraits and fashion stories for magazine covers, features and personal commissions.", "liv-kirby"),
        ("Events & music", "For a live show or private event, send the running order and let me know who you need photographed.", "fashiontv"),
        ("Hospitality & commercial", "Food, interiors, products and people at work, photographed for menus, campaigns and websites.", "mare-fabris"),
        ("Film & aerial", "Short films, music videos and aerial photography. I plan each flight around access, airspace and weather at your location.", "london-from-above")]
    table = ""
    for title, text, slug in rows:
        project = BY_SLUG[slug]
        film_link = f'<a href="/film/">Watch films {arrow()}</a>' if slug == "london-from-above" else ""
        table += (f'<article class="commission"><a href="{project_url(project)}" aria-label="View {escape(project["title"])}">'
                  + photo(project["images"][0], "(max-width: 700px) 88vw, 32vw") + '</a>'
                  f'<div><h2>{title}</h2><p>{text}</p><div class="commission-links">'
                  f'<a href="{project_url(project)}">{escape(project["title"])} {arrow()}</a>'
                  + film_link + contact_link("Discuss a commission", slug) + '</div></div></article>')
    table += ('<figure class="testimonial"><blockquote>“Everything went very smoothly; Nikita sent us all the footage very quickly, and the quality was excellent.”</blockquote>'
              '<figcaption>Kirill · Music event <a href="https://askfortask.co.uk/photography/#photo-review-title:~:text=Nikita%20is%20a%20very%20good%20photographer">Read the full review ↗</a></figcaption></figure>')
    page("/services/", "Photography & film commissions — Nikita Piazenko", "Commission Nikita for portrait, event, hospitality, brand and aerial photography or moving image in London and on location.",
         '<div class="page-head"><h1>Commissions</h1></div><p class="standfirst">For availability and a quote, send your date, location and how you’ll use the photographs.</p>'
         + table + '<div class="service-end"><p>My quote covers the shoot, editing, delivery and agreed usage.</p>'+contact_link()+'</div>')


def contact():
    fragment = (ROOT / "contact-form.html").read_text()
    options = "".join(f'<option value="{p["slug"]}" data-cover="{PHOTOS[cover_key(p)]["src"]}">{escape(p["title"])}</option>' for p in PROJECTS)
    fragment = fragment.replace("<!-- project options -->", options)
    body = ('<div class="contact-layout"><div class="contact-intro"><h1 id="receipt-title">Get in touch</h1>'
            '<p>I’ll reply by email with availability and pricing.</p>'
            '<a class="enquiry-email" href="mailto:hello@nikitapiazenko.com">hello@nikitapiazenko.com</a>'
            '</div>' + fragment + '</div>')
    page(CONTACT, "Contact Nikita Piazenko — Photography & film enquiries", "Get in touch with Nikita Piazenko about photography, moving image or a creative commission in London and on location.",
         body, kind="ContactPage")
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
    # Keep earlier public portrait URLs available to sites linking to the first edition.
    for ext in ["avif", "jpg"]:
        shutil.copy2(PUBLIC / f"assets/founder/nikita-piazenko.{ext}", DIST / "photos")
    shutil.copytree(ROOT / "static", DIST, dirs_exist_ok=True)
    load_photographs()
    home()
    work_index()
    in_passing()
    projects()
    about()
    films()
    services()
    contact()
    replacements = {item["archiveFile"]: key for key, item in EDITIONS.items() if "archiveFile" in item}
    build_archive(DIST, page, replacements, edition, local_photo, PROJECTS)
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

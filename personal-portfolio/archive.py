"""Publish the photographic archive from the cleared high-resolution exports."""
import json
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from shutil import copyfile
from viewer import viewer

HERE = Path(__file__).resolve().parent
PORTFOLIO = HERE.parent / "public" / "portfolio"
A4T = "https://askfortask.co.uk"
CATEGORIES = {
    "people": "Portraits & editorial", "events": "Events & nightlife",
    "hospitality": "Food & hospitality", "aerial": "Aerial",
    "streets": "Streets & places", "travel": "Travel & landscape",
    "sport": "Sport & action", "products": "Objects & still life",
}


class Gallery(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stories = []
        self.pending = None
        self.text_target = None
        self.description = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = a.get("class", "").split()
        if tag in ("section", "details") and "story" in classes:
            self.stories.append(dict(title=a["aria-label"], id=a["id"], notes=[], photos=[]))
        if tag == "a" and "photo" in classes:
            self.pending = a["href"]
            self.key = a["data-key"]
        if tag == "img" and self.pending:
            a["data-key"] = self.key
            self.stories[-1]["photos"].append((self.pending, a))
            self.pending = None
        if tag == "p":
            self.text_target = "deck" if "deck" in classes else ("note" if "story-deck" in classes else None)

    def handle_data(self, text):
        if self.text_target == "deck":
            self.description += text
        elif self.text_target == "note":
            self.stories[-1]["notes"].append(text)

    def handle_endtag(self, tag):
        if tag == "p":
            self.text_target = None


# Keys, not array positions, keep old story anchors and shared photos stable.
LEADS = {
    "people": "work-1095", "events": "work-0850", "hospitality": "adobe-food-029",
    "streets": "32", "sport": "84", "aerial": "drone-024", "travel": "v13-coast", "products": "72",
}
STRIPS = {
    "FashionTV": ["work-0850", "fashion-drive-068", "27"],
    "Aqua Nueva": ["aqua-013", "adobe-events-043", "adobe-events-042"],
    "Mare Fabris Osteria": ["adobe-food-029", "adobe-food-031", "adobe-food-027"],
    "Bocca in Cielo": ["adobe-food-018", "adobe-food-016", "adobe-food-019"],
    "London Grand Coffee": ["13", "10", "45"],
    "CE LA VI · Interiors": ["63", "celavi-drive-006", "64"],
    "Liv Kirby · Garden editorial": ["work-1095", "work-1074", "elysium-cover"],
    "Basketball": ["84", "sports-0024", "sports-0026"],
    "District 29 · Boat to Gallery 1986": ["vilnius-7118", "district29-057", "08"],
    "Highlights · Open air festival": ["work-0939", "57", "work-0927"],
}


def thumbnail(asset, sizes, decorative=False):
    alt = "" if decorative else escape(asset["alt"])
    return (f'<img src="{asset["src"]}" srcset="{asset["sizes"]}" sizes="{sizes}" '
            f'width="{asset["width"]}" height="{asset["height"]}" '
            f'alt="{alt}" loading="lazy" decoding="async">')


def build_archive(dist, page, replacements, edition, local_photo, projects):
    copyfile(HERE / "archive.css", dist / "archive.css")
    style = '<link rel="stylesheet" href="/archive.css">'
    rights = json.loads((HERE.parent / "company-ops/photography-rights-register.json").read_text())
    cleared = {(s["route"], s["story"]) for s in rights["stories"] if s["status"] == "cleared"}
    index = []
    covers = []
    stories = {(p["source"], p["story"]): p["slug"] for p in projects}
    for slug, title in CATEGORIES.items():
        gallery = Gallery()
        gallery.feed((PORTFOLIO / slug / "index.html").read_text())
        sections = []
        image_urls = []
        assets = {}
        # Move the featured set up without renumbering any existing links.
        gallery.stories.sort(key=lambda story: all(a["data-key"] != LEADS[slug] for _, a in story["photos"]))
        for story in gallery.stories:
            if (slug, story["title"]) not in cleared:
                raise ValueError(f"Uncleared archive story: {slug} / {story['title']}")
            sid = escape(story["id"])
            name = escape(story["title"])
            if sid == "77-london-deb-fa":
                # Publication permission for this particular set names the A4T portfolio.
                sections.append(f'<section class="ar-held" id="{sid}"><h2>{name}</h2><a href="{A4T}/portfolio/events/#{sid}">View this story on A4T Studio ↗</a></section>')
                continue
            frames = []
            for href, attrs in story["photos"]:
                replacement = replacements.get(Path(href).name)
                asset = edition(replacement, story["title"]) if replacement else local_photo(href, attrs)
                assets[attrs["data-key"]] = asset
                image_urls.append(asset["full"])
                # Even a higher-resolution export retains the old filename as the sharing fragment.
                thumb = thumbnail(asset, "(max-width: 640px) 44vw, 29vw")
                frames.append(f'<a href="{asset["full"]}" data-frame="{escape(Path(href).stem)}">{thumb}</a>')
            project = stories.get((slug, story["title"]))
            notes = "" if project else "".join(f"<p>{escape(note)}</p>" for note in story["notes"])
            if project:
                notes += f'<a class="ar-feature" href="/work/{project}/">View the edited story ↗</a>'
            keys = [a["data-key"] for _, a in story["photos"]]
            selected = STRIPS.get(story["title"], list(dict.fromkeys([keys[0], keys[len(keys)//2], keys[-1]])))
            if not set(selected).issubset(keys):
                raise ValueError(f"Unknown preview in {name}")
            preview = "".join(thumbnail(assets[key], "(max-width: 640px) 29vw, 14vw", True) for key in selected)
            label = "image" if len(frames) == 1 else "images"
            ref = f' data-project="{escape(project)}"' if project else ""
            sections.append(f'<details id="{sid}" data-gallery{ref}><summary><span class="ar-strip">{preview}</span>'
                            f'<h2>{name}</h2><span class="ar-count">{len(frames)} {label}</span></summary>'
                            f'{notes}<div class="ar-frames">{"".join(frames)}</div></details>')
        path = f"/archive/{slug}/"
        cover = assets[LEADS[slug]]
        covers.append(cover["full"])
        index.append(f'<a href="{path}">{thumbnail(cover, "(max-width: 640px) 92vw, 46vw")}'
                     f'<span>{escape(title)} ↗</span></a>')
        body = (f'{style}<div class="ar"><a href="/archive/">← Archive</a><h1>{escape(title)}</h1>'
                f'<div class="ar-stories">{"".join(sections)}</div>'
                f'{viewer()}</div>')
        page(path, f"{title} archive | Nikita Piazenko", gallery.description, body, image=cover["full"], kind="CollectionPage", image_urls=image_urls)
    page("/archive/", "Photographic archive", "Browse Nikita Piazenko’s photographic collections and complete stories.",
         f'{style}<div class="ar"><a href="/work/">← Selected work</a><h1>Archive</h1><div class="ar-index" id="collections">{"".join(index)}</div></div>',
         image=covers[0], kind="CollectionPage", image_urls=covers)

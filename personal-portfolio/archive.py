"""Publish the photographic archive using the existing high-resolution asset URLs."""
import json
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from shutil import copyfile
from urllib.parse import urljoin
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
        if tag == "img" and self.pending:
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


def thumbnail(photo, cover=False):
    href, attrs = photo
    sizes = "(max-width: 640px) 92vw, 46vw" if cover else "(max-width: 640px) 44vw, 28vw"
    srcset = ", ".join(urljoin(A4T, item.strip()) for item in attrs["srcset"].split(","))
    return (f'<img src="{A4T}{escape(attrs["src"])}" srcset="{escape(srcset)}" sizes="{sizes}" '
            f'width="{int(attrs["width"])}" height="{int(attrs["height"])}" '
            f'alt="{escape(attrs["alt"])}" loading="lazy" decoding="async">')


def build_archive(dist, page, replacements, edition):
    copyfile(HERE / "archive.css", dist / "archive.css")
    style = '<link rel="stylesheet" href="/archive.css">'
    rights = json.loads((HERE.parent / "company-ops/photography-rights-register.json").read_text())
    cleared = {(s["route"], s["story"]) for s in rights["stories"] if s["status"] == "cleared"}
    index = []
    for slug, title in CATEGORIES.items():
        gallery = Gallery()
        gallery.feed((PORTFOLIO / slug / "index.html").read_text())
        sections = []
        image_urls = []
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
            for photo in story["photos"]:
                href, attrs = photo
                # Keep the original filename as the fragment even when a new export is available.
                key = Path(href).stem
                replacement = replacements.get(Path(href).name)
                if replacement:
                    asset = edition(replacement, story["title"])
                    target = asset["full"]
                    thumb = (f'<img src="{asset["src"]}" srcset="{asset["sizes"]}" sizes="(max-width: 640px) 44vw, 28vw" '
                             f'width="{asset["width"]}" height="{asset["height"]}" alt="{escape(asset["alt"])}" loading="lazy" decoding="async">')
                else:
                    target = A4T + href
                    thumb = thumbnail(photo)
                image_urls.append(target)
                frames.append(f'<a href="{escape(target)}" data-frame="{escape(key)}">{thumb}</a>')
            notes = "".join(f"<p>{escape(note)}</p>" for note in story["notes"])
            cover = story["photos"][0][1]
            preview = f'<img src="{A4T}{escape(cover["src"])}" alt="" width="90" height="70" loading="lazy">'
            sections.append(f'<details id="{sid}" data-gallery><summary>{preview}<h2>{name}</h2><span>{len(frames)} images</span></summary>{notes}<div class="ar-frames">{"".join(frames)}</div></details>')
        path = f"/archive/{slug}/"
        cover = gallery.stories[0]["photos"][0]
        index.append(f'<a href="{path}">{thumbnail(cover, True)}<span>{escape(title)} ↗</span></a>')
        body = (f'{style}<div class="ar"><a href="/archive/">← Archive</a><h1>{escape(title)}</h1>'
                f'<p>{escape(gallery.description)}</p><div class="ar-stories">{"".join(sections)}</div>'
                f'{viewer()}</div>')
        page(path, f"{title} archive | Nikita Piazenko", gallery.description, body, image=A4T+cover[0], kind="CollectionPage", image_urls=image_urls)
    page("/archive/", "Photographic archive", "Browse Nikita Piazenko’s photographic collections and complete stories.",
         f'{style}<div class="ar"><a href="/work/">← Selected work</a><h1>Archive</h1><div class="ar-index" id="collections">{"".join(index)}</div></div>',
         image=A4T + cover[0], kind="CollectionPage")

"""Export the Seer Frights web editions from the supplied KDP covers and print backgrounds."""
from __future__ import annotations

import argparse
import html
import sys
import hashlib
import json
from pathlib import Path
import re
import shutil

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = Path("C:/SeerPress/SEERFRIGHTS")
MANIFEST = ROOT / "data/frights-artwork.json"
SOURCE_URL = re.compile(
    r"(?:(?P<host>https?://frights\.i4seer\.com)|(?<![\w/-]))(?P<path>/(?:images|assets)/[^\s\"'<>?(),]+\.(?:webp|jpg|png|css|woff2?)"
    r"|/style\.css|/site\.js|/favicon(?:\.svg|-\d+x\d+\.png)|/site\.webmanifest)"
    r"(?:\?v=[a-zA-Z0-9-]+)?"
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def web_url(path):
    return "/" + path.relative_to(ROOT).as_posix() + "?v=" + sha(path)[:12]


def save_webp(image, path, width, quality=87):
    height = round(width * image.height / image.width)
    image.resize((width, height), Image.Resampling.LANCZOS).save(path, quality=quality, method=5)
    return height


def collect_inputs(source, selected, catalog, published):
    if not source.is_dir():
        raise FileNotFoundError(source)
    folders = {int(p.name[4:]): p for p in source.glob("book[0-9][0-9]") if p.is_dir()}
    if not published.issubset(folders):
        raise ValueError(f"Missing published source folders: {sorted(published - folders.keys())}")
    if selected and selected - folders.keys():
        raise ValueError(f"Unknown source book numbers: {sorted(selected - folders.keys())}")
    inputs = []
    for number in sorted(selected or folders):
        folder = folders[number]
        art = folder / "images-print/background.png"
        covers = list((folder / "kdp-export").glob("*-cover-front.jpg"))
        if not art.exists() and not covers and not selected and number not in published:
            continue
        if not art.is_file() or len(covers) != 1:
            raise ValueError(f"{folder.name}: supply one KDP front JPEG and images-print/background.png")
        slug = covers[0].name.removesuffix("-cover-front.jpg")
        if number in catalog and catalog[number]["slug"] != slug:
            raise ValueError(f"{folder.name}: KDP cover slug does not match the catalog")
        title = re.search(r'^title:\s*"(.+)"\s*$', (folder / "metadata.yaml").read_text(encoding="utf-8-sig"), re.M)
        if not title:
            raise ValueError(f"{folder.name}: title missing in metadata.yaml")
        inputs.append((number, title[1], slug, covers[0], art))
    return inputs


def export(source, selected):
    catalog = {b["number"]: b for b in json.loads(MANIFEST.read_text(encoding="utf-8"))["books"]}
    editions = json.loads((ROOT / "docs/amazon-editions.json").read_text(encoding="utf-8"))
    published = {b["number"] for b in editions["books"] if b.get("status","published") == "published"}
    inputs = collect_inputs(source, selected, catalog, published)
    images = ROOT / "images"
    for number, title, slug, front, background in inputs:
        jpeg = images / f"cover-{slug}-front.jpg"
        webp = images / f"cover-{slug}-front-web.webp"
        art = images / f"art-{slug}.webp"
        thumbnail = images / f"art-{slug}-thumb.webp"
        shutil.copyfile(front, jpeg)
        with Image.open(front) as cover:
            height = save_webp(cover, webp, 900, 90)
            if number == 1:
                save_webp(cover, ROOT / "assets/seer-collections/covers/seer-frights.webp", 400)
        with Image.open(background) as painting:
            rgb = painting.convert("RGB")
            # Keep the whole painted spread available to page layouts. The subject is on the right.
            save_webp(rgb, art, 1600)
            focus = ImageOps.fit(rgb, (640,400), Image.Resampling.LANCZOS, centering=(0.85, 0.59))
            focus.save(thumbnail, quality=86, method=5)
            if number == 1:
                hero = ImageOps.fit(rgb, (1920,1080), Image.Resampling.LANCZOS)
                hero.save(images / "seer-frights-series-hero.webp", quality=89, method=5)
                hero.save(images / "seer-frights-series-hero.jpg", quality=90, optimize=True)
                for target in (ROOT / "assets/seer-collections").glob("seer-frights-*.webp"):
                    shutil.copyfile(images / "seer-frights-series-hero.webp", target)
                social = images / "seer-frights-share.jpg"
                with Image.open(front) as front_cover:
                    card = ImageOps.fit(rgb, (1200,630), Image.Resampling.LANCZOS)
                    poster = front_cover.resize((356,550), Image.Resampling.LANCZOS)
                    card.paste(poster, (75,40))
                    card.save(social, quality=89, optimize=True)
        catalog[number] = {
            "number": number, "title": title, "slug": slug,
            "source": front.relative_to(source).as_posix(), "source_sha256": sha(front),
            "source_art": background.relative_to(source).as_posix(), "source_art_sha256": sha(background),
            "width": 900, "height": height,
            "jpeg": web_url(jpeg), "webp": web_url(webp), "artwork": web_url(art), "thumbnail": web_url(thumbnail),
        }
        print(f"Exported {number:02}: {title}", flush=True)
    if not selected or 1 in selected:
        for name in ("author","logo"):
            with Image.open(source / f"book01/images-kindle/{name}.jpg") as image:
                save_webp(image, images / f"{name}.webp", min(image.width, 900))
    MANIFEST.write_text(json.dumps({"source":"SEERFRIGHTS","books":[catalog[n] for n in sorted(catalog)]},
                        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def refresh_publication():
    sys.path[:0] = [str(ROOT / '.runtime'), str(ROOT.parent / 'SEERWORLDS_WEB/.runtime')]
    from bs4 import BeautifulSoup
    from datetime import date
    publication = json.loads((ROOT / 'docs/amazon-editions.json').read_text(encoding='utf-8'))
    books = [book for book in publication['books'] if book.get('status', 'published') == 'published']
    by_slug = {book['page'].strip('/').split('/')[-1]: book for book in books}
    checked = date.fromisoformat(publication['verified_on'])
    checked_label = f'{checked:%B} {checked.day}, {checked.year}'
    for file in ROOT.rglob('*.html'):
        if any(part.startswith('.') for part in file.relative_to(ROOT).parts):
            continue
        doc = BeautifulSoup(file.read_text(encoding='utf-8'), 'html.parser')
        book = by_slug.get(file.parent.name) if file.parent.parent.name == 'books' else None
        if book:
            actions = doc.select_one('.book-actions')
            if actions:
                for old in actions.select('a[href*="amazon.com"]'):
                    old.decompose()
                buttons = ''.join(f'<a class="btn {style}" href="{html.escape(book[key],quote=True)}" target="_blank" rel="noopener" aria-label="{html.escape(book["title"],quote=True)} — {label} on Amazon">{label} on Amazon</a>' for key,label,style in [('kindle','Kindle','btn-accent'),('paperback','Paperback','btn-paper')] if book.get(key))
                actions.insert(0, BeautifulSoup(buttons,'html.parser'))
                for old in doc.select('[data-edition-availability]'):
                    old.decompose()
                note = doc.new_tag('p', attrs={'class':'edition-availability','data-edition-availability':''})
                note.string = 'Available now in Kindle and paperback.'
                actions.insert_after(note)
        if file == ROOT / 'books/index.html':
            section = doc.select_one('.section-head')
            if section:
                for old in section.select('.publication-summary'):
                    old.decompose()
                summary = doc.new_tag('p', attrs={'class':'publication-summary'})
                summary.string = 'All eight published books are available in Kindle and paperback.'
                section.append(summary)
        if file == ROOT / 'news/index.html':
            feature = doc.select_one('.news-feature')
            if feature:
                stamp = feature.select_one('time')
                if stamp:
                    stamp['datetime'] = checked.isoformat()
                    stamp.string = checked_label
                    for sibling in list(stamp.next_siblings):
                        sibling.extract()
                    stamp.parent.append(' · Publication check')
                feature.select_one('h2').string = 'Eight frights. Kindle and paperback.'
                for p in feature.select('p'):
                    if 'All eight are available on Kindle.' in p.get_text(' ',strip=True):
                        p.string = 'All eight books are available in Kindle and paperback.'
                for old in feature.select('[data-paperback-update]'):
                    old.decompose()
                note = doc.new_tag('p', attrs={'data-paperback-update':''})
                note.string = 'Don’t Feed the Statue now has a paperback edition listed on Amazon. The first eight books can each be read on their own.'
                feature.select_one('h2').parent.insert(3,note)
            for article in doc.select('.news-entry'):
                heading = article.select_one('.eyebrow')
                if heading and heading.get_text(' ',strip=True).startswith('Book 8'):
                    heading.string = 'Book 8 · Kindle and paperback'
        file.write_text(str(doc), encoding='utf-8', newline='\n')
    print(f'Updated publication pages: {len(books)} books, {publication["edition_counts"]}.', flush=True)


def refresh_versions():
    catalog = json.loads(MANIFEST.read_text(encoding="utf-8"))["books"]
    css_path = ROOT / "style.css"
    css = css_path.read_text(encoding="utf-8").split("/* Synced book artwork */")[0].rstrip()
    rules = [f'.book-{b["number"]} {{ --book-art: url("{b["artwork"]}"); }}' for b in catalog]
    css_path.write_text(css + "\n\n/* Synced book artwork */\n" + "\n".join(rules) + "\n", encoding="utf-8")
    def version(match):
        local = ROOT / match["path"].lstrip("/")
        return (match["host"] or "") + web_url(local) if local.is_file() else match[0]
    # Update leaf styles before the main stylesheet, manifest and final HTML references.
    for file in [*sorted((ROOT/"assets").rglob("*.css")), css_path, ROOT/"site.webmanifest", *sorted(ROOT.rglob("*.html"))]:
        if any(part.startswith(".") for part in file.relative_to(ROOT).parts):
            continue
        old = file.read_text(encoding="utf-8")
        new = SOURCE_URL.sub(version, old)
        if new != old:
            file.write_text(new, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--versions-only", action="store_true")
    parser.add_argument("--book", type=int, action="append", help="Select a book number; repeat for additional books")
    args = parser.parse_args()
    if args.book and args.versions_only:
        parser.error("--book cannot be combined with --versions-only")
    if not args.versions_only:
        export(args.source, set(args.book) if args.book else None)
    refresh_publication()
    refresh_versions()

# Seer Frights website

Static publisher site for frights.i4seer.com.

## Painted cover editions

The eight published books use the front JPEGs from each book's KDP export and the text-free paintings in its print folder. The web covers retain their paperback proportions. The home page, book pages, catalog, About, News and 404 page use the night-green, lantern amber and ivory palette from the books. The reading panels use a light paper background.

Source books are in C:/SeerPress/SEERFRIGHTS. Run the artwork sync from the website folder with Python and Pillow. BeautifulSoup is required for the publication pages and may be installed in this site's .runtime or the adjacent SEERWORLDS_WEB/.runtime.

    python scripts/sync_frights_artwork.py
    python scripts/sync_frights_artwork.py --book 3
    python scripts/sync_frights_artwork.py --versions-only

The sync exports new paintings where present. Unpublished books 9–20 have no new artwork in this source tree, so their previous files and manifest entries remain available. The source paths and fingerprints for each edition are in data/frights-artwork.json. Purchase links are read from docs/amazon-editions.json. Family navigation and publisher discovery use the shared Seer Press destinations.

## 2026-10-26 artwork and theme refresh

October 31: refreshed the covers and backgrounds for Book 2, The Scarecrows Know Your Name, and Book 8, Don't Feed the Statue. Use `python scripts/sync_frights_artwork.py --book 2 --book 8` to refresh selected books while preserving other artwork exports. All existing listings, purchase URLs and site themes are retained.

- Synced all 20 current front covers and text-free illustrations from `C:\SEERFRIGHTS`, including the website’s eight listed books. Source JPEGs are copied exactly; 900 × 1440 WebP covers, landscape artwork, and lightweight thumbnails are exported for the web.
- Replaced the older photographic hero with Book 1’s actual engraved swamp illustration. A six-image strip introduces the places and objects on the first six covers.
- Applied the cover typography and palette to every page, including the catalog, book details, About, News, other collections, navigation, buttons, browser colors, and favicons. Book banners use their own updated artwork.
- Preserved existing book listings, availability, story copy, and verified purchase links.
- Added `data/frights-artwork.json` with source fingerprints and a repeatable sync: `python scripts/sync_frights_artwork.py`. Requires Pillow and fonttools. Use `--source` to specify a different source folder or `--versions-only` after editing site styles or markup.
- All artwork, fonts, CSS, metadata images, and shared collection images use content-based cache versions.

## 2026-10-22 site refresh
- Updated every featured cover from the current `C:\SEERFRIGHTS\bookNN\images-print\cover-front.png` artwork, with 900 × 1440 WebP and 1600 × 2560 JPEG versions.
- Added pages and catalog entries for Books 6–8, verified Amazon format links, related books, navigation, release news, and sitemap entries.
- Book detail pages follow the Seer Worlds structure: a separate title banner, narrower cover column, purchase buttons beside the book information, a distinct story panel, and compact book facts. The Frights colors, typography, covers, and existing story copy remain.
- Replaced the combined raster-text panorama with a cinematic lakeside hero. The headline and buttons are live HTML, with a separate image area on mobile.
- Refreshed cross-series imagery from the current Seer Worlds and Seer Warns websites.
- Replaced the author biography with the supplied personal note, formatted with a larger opening paragraph and a distinct signature.
- Hero artwork was created with the built-in image-generation tool; [art direction and exact prompt](docs/hero-art-direction.txt).
- Images and stylesheets have content-based URL versions to refresh browser caches.

## 2026-09-06 layout correction
- Corrected responsive cover rendering so HTML intrinsic height hints cannot stretch portrait covers.
- Corrected Home, Books, News, and every individual book page.
- Rebalanced the desktop homepage hero so the SEER FRIGHTS wordmark and decorative cover stack never overlap.

## 2026-09-06 homepage hero update
The homepage now uses the approved combined Seer Frights series artwork rather than stacked book covers. It combines visual elements from the swamp, scarecrow field, Camp Sunny Pines, the house, and recurring kid-scale objects into one panoramic hero. The live site header remains separate from the artwork, the Explore Books button is clickable, and mobile gets a real CTA over the cropped panorama.

## Domain links prepared October 31, 2026

This local project targets `https://frights.i4seer.com/`. Website links, metadata and page generators use the i4seer.com collection subdomains. The publisher bar links to i4Seer Home and all six collections, with a compact Collections menu on smaller screens. Family links open in the same tab; Amazon links remain unchanged. Local CNAME files are prepared for the target addresses. Deployment, GitHub Pages settings, DNS, redirects and validation are handled by the site owner. No deployment or validation is performed by this update. Historical verification records in docs retain their original addresses and dates.


## Current cover refresh — December 29, 2026

Books now live under `C:/SeerPress`; this website is in `C:/SeerPress_Web/SEERFRIGHTS_WEB`. Run `python scripts/refresh_covers.py` (Pillow required) to import the current KDP front JPEGs and `images-print/background.png` paintings. This artwork-only command keeps reader copy, publication status, Amazon links, navigation and the existing theme. It records exact source paths, hashes and retained editions in `data/cover-refresh.json`; books without new exports retain their earlier artwork. The new command supersedes the older source-refresh paths below. A normal page build still uses saved local artwork. No Git or deployment actions.

## Shared author section

The About author section matches https://i4seer.com/about/#author, including its scarecrow image, caption, four-paragraph note, typography and responsive layout. Local artwork, font and stylesheet copies are in `assets/author-note/`; the content snapshot is `data/author-note.json`. `scripts/author_section.py` refreshes only this section. The available page builders call the renderer and refresh helper automatically.

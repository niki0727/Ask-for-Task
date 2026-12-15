# Nikita Piazenko

The personal portfolio publishes on nikitapiazenko.com. The commercial studio, booking information, published client feedback and photographer matching stay at askfortask.co.uk/photography/. The two sites share the existing contact delivery infrastructure.

## Build and update

From the repository root, run `python3 personal-portfolio/build.py`. Python’s standard library builds HTML into `personal-portfolio/dist/`. To preview the static pages locally, run `python3 -m http.server 8117 --directory personal-portfolio/dist`. A static preview cannot send an enquiry. Use the Worker for a delivery test.

Edit `personal-portfolio/projects.json` to change the Work index order, titles, credits or selected frames. In `build.py`, use `opening()` for the single opening photograph and `home()` for the six stories above the magazine feature. The Work page groups stories by source with optional cross-listing in `CROSS_LIST`. Share a filtered view using `/work/?subject=portraits`. Each entry identifies a source collection, its registered story and the image keys in display order. Keys come from the corresponding gallery in `public/portfolio/`. Keep slugs stable for shared links. A new project in the manifest gains its own page, internal links and sitemap entry on rebuild.

Keep original photographs separately. Add web exports with descriptive alt text, accurate dimensions and responsive variants through the existing A4T portfolio preparation workflow. Record publication permission in the photography rights register before selecting a new story. The build reuses the approved exports without recompression. The archive and project pages share local copies of the approved web exports. The original A4T addresses still work. In `archive.py`, use `LEADS` and `STRIPS` to change cover photos and story previews without renumbering anchors. An entry with an `archiveFile` in `editions.json` replaces its display copy and retains the original filename as its sharing key. The eight drone frames use 2,400-pixel exports from the matching DJI originals. Smaller legacy frames open without enlargement. Record domain-limited permission separately and link back to its permitted publication.

Use `personal-portfolio/static/site.css` for the editorial layout and `build.py` for shared templates and written pages. Hosting, email configuration and rollback commands are in HOSTING.md.

## Adding a new edit

Keep full-size originals, print proofs, Lightroom catalogues and private contact sheets outside the web tree. For a new edited photograph, place only its approved, colour-managed WebP copies in `personal-portfolio/static/editions/`. Name each file with its key and width, for example `greece-ferry-1440.webp`. In `editions.json`, record the original filename, the cleared source story, the available widths, the largest export’s dimensions and a description. Add the key to its project in `projects.json` in display order. Photo keys appear in shareable links. Keep them stable.

The rooftop portrait uses NP1_5051 from the photographer’s own collection. The book preview uses the cover and four spreads from the See Greece Part 1 print layout, pages 6–13. Each page opens independently. Change the selected pages in `see_greece_book()` and keep descriptions in sync. The original book and photographs stay on the owner’s drives. Video continues to stream from the original Adobe players. Verify playback after changing Adobe visibility settings.

Run `python3 personal-portfolio/build.py`, `python3 personal-portfolio/check_site.py` and `npm run check` from the repository root before deployment. Check a desktop and a phone layout, tap through the book, share a photograph and follow its project enquiry link. The static check rejects ambiguous photo links, orphaned editions and unmatched project references. See HOSTING.md for deployment and recovery, and CONTACT.md for delivery checks.

## Migration map

| Existing A4T URL | Destination or ongoing use |
| --- | --- |
| /photography/ including #selected-work | Retained studio service page. View selected work leads to the personal portfolio. Existing reviews, hire-a-photographer and enquiry links remain available. |
| /portfolio/ | 301 to https://nikitapiazenko.com/archive/ |
| /portfolio/people/, /portfolio/aerial/, /portfolio/hospitality/, /portfolio/products/, /portfolio/sport/, /portfolio/streets/, /portfolio/travel/ | 301 to the corresponding /archive/ collection on the personal domain. Original story and photo fragments continue to work. |
| /portfolio/personal/ | 301 to https://nikitapiazenko.com/archive/people/#curonian-portraits |
| /portfolio/events/ | Retained on A4T. The 77 London set has an approval specifically naming that portfolio. The personal events archive links to its approved location. |
| /portfolio/images/* | Existing media stays at its original address. |
| Adobe Portfolio | Original remains available, including the video player. |

`src/personal-portfolio.js` lists the permanent redirects. All are path-specific. The existing studio site owns its sitemap and the personal site publishes its own. If recovering from a failed launch, restore the previous A4T Worker version first, verify the legacy galleries, then restore the personal Worker version if needed. The previous A4T source is Git commit 499e940469c8d2966e4e278afcd44f4842a3d3c9. Preserve every media file during rollback. Cached permanent redirects can outlive a rollback, so keep the personal domains and archive paths reachable.

# Nikita Piazenko

The personal portfolio publishes on nikitapiazenko.com. The commercial studio, booking information, published client feedback and photographer matching stay at askfortask.co.uk/photography/. The two sites share the existing contact delivery infrastructure.

## Build and update

From the repository root, run `python3 personal-portfolio/build.py`. Python’s standard library builds HTML into `personal-portfolio/dist/`. To preview the static pages locally, run `python3 -m http.server 8117 --directory personal-portfolio/dist`. A static preview cannot send an enquiry. Use the Worker for a delivery test.

Edit `personal-portfolio/projects.json` to change the homepage order, titles, credits or selected frames. The homepage cover story and its featured projects are chosen in the home() template in build.py. Each entry identifies a source collection, its registered story and the image keys in display order. Keys come from the corresponding gallery in `public/portfolio/`. Keep slugs stable for shared links. A new project in the manifest gains its own page, internal links and sitemap entry on rebuild.

Keep original photographs separately. Add web exports with descriptive alt text, accurate dimensions and responsive variants through the existing A4T portfolio preparation workflow. Record publication permission in the photography rights register before selecting a new story. The build reuses the approved exports without recompression. The full archive serves existing image URLs and attributes. Record domain-limited permission separately and link back to its permitted publication.

Use `personal-portfolio/static/site.css` for the editorial layout and `build.py` for shared templates and written pages. Hosting, email configuration and rollback commands are in HOSTING.md.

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

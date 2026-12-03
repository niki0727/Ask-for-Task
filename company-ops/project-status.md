# Project status

As of: 25 August 2026 (Europe/Athens)

## Executive view

- **Overall:** Amber
- **Why:** Outreach inventory is scheduled and website checks are green, but revenue conversion remains unproven. The first substantive human outreach reply was an explicit cease-and-desist instruction, and there is still no positive reply or qualified opportunity.
- **Immediate attention:** Enforce the Screen Share suppression, monitor the 24 August follow-ups, and protect the 25 August–7 September queue from duplicates or unauthorised changes.

| Workstream | Health | Current state | Next action | Main risk / blocker |
| --- | --- | --- | --- | --- |
| Community / digital outreach | Red/amber | 15 prospects inferred delivered on 23 Aug; six final follow-ups sent 24 Aug; 20 first touches scheduled; one explicit cease-and-desist reply | Suppress Screen Share; monitor the remaining follow-ups and scheduled cohort | Negative human reply, routed inboxes and no positive reply |
| Visual-production outreach | Amber | 5 sent on 23 Aug; 20 first touches scheduled, including prospects 26–30 on 25 Aug | Measure direct vs routed exposure and production ownership | Agency ownership and routed addresses |
| Writing outreach | Amber | 5 sent on 23 Aug; 5 first touches scheduled | Measure response to contained proof offers | Internal marketing ownership and routed addresses |
| Conversion control | Red | First substantive human reply is negative; no positive reply, conversation, proposal or win | Review each cohort after five UK working days and enforce suppression | Positioning, sender credibility, route quality, offer size and contact tolerance |
| Website and Worker | Green | Trust remediation and visual-system consolidation are live as Worker version `2cfc9a0b-ea27-43dc-8398-543ca0becb64`; automated and live custom-domain checks pass | Monitor live behaviour and preserve the canonical system | Real-user behaviour and Search Console coverage remain unverified |

## Known delivery facts

- The 23 August live activation involved 16 attempts for 15 prospects, with one Tilia address bounce and one retry to an official regional address.
- Forty-five first-touch emails are queued for 25 August–7 September; 31 August is excluded.
- Queued messages are not yet sent and must remain separate in reporting.
- Community prospects 40–44 are scheduled for 26 August between 09:15 and 11:15 UK time.
- Visual prospects 26–30 are scheduled for 25 August between 09:15 and 11:15 UK time.
- Six community follow-ups were sent on 24 August. Automatic away messages came from Community TechAid, The Restart Project and Screen Share; Screen Share then sent an explicit cease-and-desist response and is permanently suppressed.
- The three prospect-generation automations are paused; the weekly conversion-review automation remains active.
- No qualified opportunity, proposal, win, or evidenced outreach profit is recorded in the current conversion log.

## 25 August 2026 — Visual-system consolidation prepared

- **Delivery state:** Implemented and locally verified; not deployed.
- **Direction:** The current light blue/lime public identity is the company baseline. Dark navy remains a controlled trust/campaign variant.
- **Implementation:** `public/a4t-system.css` is now the canonical source for shared colour, typography, spacing, shape, motion, and focus tokens. All 22 deployed HTML pages load it before the existing component layers, whose historical token names now resolve through compatibility aliases.
- **Source control:** `public/` is documented as the deployment source of truth. Duplicate root pages and older stylesheet experiments remain preserved as legacy snapshots and are not active in the public build.
- **Controls:** The static audit rejects missing, reordered, or legacy public stylesheet links.
- **Verification:** `npm run check` passed 36 tests and the audit of 22 HTML pages / 20 indexable routes. `npx wrangler deploy --dry-run` passed.
- **Next action:** Owner: Nikita Piazenko. Review and explicitly authorise production deployment if the consolidation is accepted. No deployment date is committed.

## 25 August 2026 — Full visual-system release candidate completed

- **Delivery state:** Complete and release-verified locally; not deployed.
- **System:** Active typography, route colours, layout measures, spacing primitives, radii, shadows, motion, focus states, logo usage, and mobile interaction targets resolve through the canonical design system.
- **Reference:** A noindex `/design-system/` route provides internal visual QA for colour, typography, actions, evidence components, forms, dark surfaces, focus, and responsive behaviour.
- **Source consolidation:** The former root site and its uncommitted homepage hardening work are preserved under `archive/legacy-site/`. `public/` is now the only active deployment source.
- **Accessibility corrections:** Computed QA identified and corrected muted-text, teal-action, dark-result, and photography-caption contrast. Representative mobile controls now provide at least 44px targets.
- **Verification:** `git diff --check`, 36 tests, the audit of 23 HTML pages / 20 indexable routes, and the Wrangler dry run pass. Homepage, design-system reference, contact, photography, and the DMAR case study pass at 1280px and 390px with one H1, no horizontal overflow, no missing images, no computed contrast failures, and no active target below 44px.
- **Next action:** Owner: Nikita Piazenko. Explicitly authorise or reject production deployment. No deployment date is committed.

## Decisions needed

1. When to schedule the recurring weekly company-report preparation, if an automated cadence is desired.

## 25 August 2026 — Visual-system release deployed

- **Delivery state:** Deployed and live-verified.
- **Production version:** `2cfc9a0b-ea27-43dc-8398-543ca0becb64`.
- **Release evidence:** `npm run check` passed 36 tests and the audit of 23 HTML pages / 20 indexable routes. Wrangler read 114 production assets and deployed 26 new or modified assets.
- **Live verification:** The homepage, contact, photography, DMAR case study, internal design-system reference, and canonical system stylesheet returned HTTP 200 with security headers present. Every checked page loaded the canonical system layer. Desktop and 390px mobile checks found one H1, no horizontal overflow, the expected mobile menu, no missing visible images, and no visible mobile target below 44px.
- **Source control note:** Production was deployed from commit `4c30a7a`; `origin/master` remains at `289c84f` until a separate push is authorised.
- **Next action:** Owner: Nikita Piazenko. Monitor customer-facing behaviour and decide whether to authorise pushing commit `4c30a7a` to the connected GitHub branch.

## 24 August 2026 — Baseline website trust and quality audit

- **Review status:** Not approved pending findings review. This is an independent review outcome, not a production incident declaration.
- **High findings:** Public contact, review, and professional-application routes rely on honeypots and validation but have no enforceable rate limit or Turnstile; the site repeatedly promises a response within 48 hours while the Terms state that no enquiry response timeframe is guaranteed.
- **Medium findings:** Several design/contact accent combinations fail WCAG AA contrast in computed browser checks; contact and professional forms do not put a Privacy Policy link at the collection/consent point; the ESG page has no named specialist, qualification, or case-study evidence; some mobile footer links render below the recommended 44-by-44 CSS-pixel target.
- **SEO/content status:** All 20 sitemap routes returned HTTP 200 with unique titles, descriptions, canonical URLs, one H1, and dimensioned images. The review form is correctly `noindex, follow` and excluded from the sitemap. Search index coverage remains unverified without Search Console access.
- **Performance status:** Chrome DevTools lab traces added after the baseline review. The homepage measured 258 ms LCP and 0.00 CLS on desktop, then 342 ms LCP and 0.00 CLS with Fast 4G and 4x CPU mobile emulation. The image-heavy photography page measured 339 ms LCP and 0.00 CLS under the same mobile emulation. Lighthouse mobile scores on the homepage were 100 for accessibility, best practices, SEO, and agentic browsing. No CrUX field data was available, so real-user LCP, CLS, and INP remain unverified. A 60 ms forced layout on the desktop homepage trace originated in `updatePagePosition` in `public/script.js`; Chrome estimated no metric savings, so this is non-blocking optimisation work rather than a release finding.
- **Positive controls verified:** HTTP-to-HTTPS and `www` redirects, HSTS, restrictive CSP, framing protection, no-store API responses, custom 404 status, server-side payload validation, parameterised D1 statements, retention cleanup, and a successful Wrangler dry run.
- **Evidence:** Live HTTP and browser checks plus `npm run check` and `npx wrangler deploy --dry-run`, all run 24 Aug 2026. No live form was submitted and no production or source fix was made.
- **Next action:** Owner: Nikita Piazenko. Review and accept, reject, or reclassify each finding before implementation. No implementation date is committed.

## 24 August 2026 — Website trust remediation prepared

- **Delivery state:** Prepared and locally verified; not deployed.
- **High findings addressed:** Contact, review, and professional-application routes now use route-scoped D1 short-window limits. The site now says enquiries are usually answered within two business days, while the Terms explain that complex, incomplete, or out-of-hours enquiries may take longer.
- **Medium findings addressed:** Form consent text links directly to the Privacy Policy; affected accent colours pass WCAG AA contrast checks; mobile footer links meet the 44 CSS-pixel target; and the responsible-growth page states the specialist-selection and evidence boundary without claiming unavailable credentials or case studies.
- **Privacy design:** The rate limiter stores a SHA-256 hash of the route and client address, not the raw address, and scheduled retention removes expired records.
- **Verification:** `npm test` passed 36 tests; `npm run audit` passed 22 HTML pages / 20 indexable routes; `npm run check`, `git diff --check`, local migration `0007`, and `npx wrangler deploy --dry-run` passed. Browser checks covered desktop contact and mobile contact, reviews, professionals, terms, safety, design, and photography without horizontal overflow. Six local submissions from one test address produced five processed requests followed by HTTP 429 with `Retry-After`.
- **Release dependency:** Owner: Nikita Piazenko. Explicitly authorise the remote D1 migration and production deployment. No release date is committed.
- **Source:** `src/worker.js`, `src/worker.test.js`, `migrations/0007_create_form_rate_limits.sql`, public HTML/CSS/JS, `scripts/audit-site.mjs`, and local verification output from 24 Aug 2026.

## 24 August 2026 — Website trust release deployed

- **Delivery state:** Deployed and smoke-tested.
- **Production version:** `30d3f55e-65b8-4965-91dd-8641dd953ab4`.
- **Database:** Remote migration `0007_create_form_rate_limits.sql` applied to `askfortask_messages`; Wrangler reports no pending migrations.
- **Live verification:** The apex homepage, contact, privacy, Terms, and contact-config routes returned HTTP 200; `www` redirected to the apex with HTTP 301; HSTS and CSP were present; the API remained `no-store`; the custom missing-page route returned HTTP 404; and contact configuration reported Resend, sender, recipient, and D1 configured. No live customer form was submitted.
- **Next action:** Owner: Nikita Piazenko. Monitor submissions and Worker errors. No further production change is committed.

## 18 November 2026 — Studio pilot hiring-readiness audit

- **Status:** Local pilot reviewed at `bc6d829`. Chrome verified the drawing in view, reduced-motion behavior, no horizontal overflow at 320, 390 and 1440 pixels, local access, photography specialty selection, directory opt-in, and project/task persistence after reload. Both Studio server tests passed.
- **Primary gap:** A public profile can show availability and link to a portfolio. It has no profile-specific enquiry route, and the general Studio contact link appears below the directory. The pilot has no booking or payment flow.
- **Next action:** Nikita Piazenko owns the decision. Make a studio-managed enquiry available from creator cards, pilot with a small roster of consenting creators and real work samples, and verify hosted sign-in and end-to-end enquiry delivery before inviting companies. No date committed.

## 18 November 2026 — Creator portfolio and hiring pilot

- **Status:** Implemented in the local Studio preview. Explore leads with Nikita's published work. Members can add three credited project links without uploading media. Available public profiles accept guest enquiries, which are stored with the server-resolved creator and a reference.
- **Verification:** Chrome at 320 and 390 px, local creator publishing and guest submission, both Studio integration tests, disposable PostgreSQL, and operator retrieval, handoff status and cleanup of a synthetic enquiry.
- **Next action:** Nikita Piazenko owns the hosted pilot. The dedicated staging host, verified sender and test inboxes still need to be configured before testing real email delivery and a human handoff. No date committed.

## 19 November 2026 — Creator profile editor

- **Scope:** Profile, private projects and account navigation, live profile preview, compact avatar cropping, introduction and bio, remote availability, social links, selected-project ordering and image links, and public-page text import.
- **Verification:** Photo validation and privacy, older-profile compatibility, optional details persistence, public profile output, private-address import rejection, source limits, and structured AI drafts tested locally. PostgreSQL tests passed. The staging schema now includes profile details and avatars.
- **Owner decision:** Nikita requested profile tools now and AI connection later. Live generation remains dependent on the host's OpenAI key and selected model.
- **Staging release:** Deployed commit 2817ea8. Real email sign-in opened the new creator editor, and hosted public-page import returned the photography page text for review. Existing creator fields and the saved private project remain available. Avatar and publishing QA used disposable local accounts.

## 19 November 2026 — Public launch audit

- **Outcome:** Controlled staging pilot verified. Public onboarding, enquiry operations, and recovery/availability remain the three launch priorities.
- **Fixes:** Same-tab email links now work without reloading. Sign-out clears imported source and pending creator drafts before another member uses the editor. Preview footer wording corrected.
- **Evidence:** Four tests passed, dependency audit clear, guest enquiry accepted and retrieved from staging, synthetic record cleaned up, browser regression checks passed. Audit fixes committed as 23cffda.
- **Owner:** Nikita Piazenko. AI connection remains deferred. Production date and budget remain uncommitted.
- **Record:** company-ops/studio-launch-audit-20261119.md.

## 19 November 2026 — Public Studio launch preparation

- **User decision:** Keep all infrastructure free. Use studio.askfortask.co.uk for the public app and retain the current Render and Supabase services.
- **Prepared:** A4T-only enquiry inbox, private notes, reply links, handoff statuses, durable alert retries and idempotency, public confirmed-email registration, persistent submission counters, and canonical-origin redirects.
- **Infrastructure:** Cloudflare CNAME added. Render reports the domain verified and its certificate issued. Private database schema upgrades applied.
- **Recovery:** An encrypted export of the Studio and Auth schemas restored successfully into a temporary local database. A Mac LaunchAgent is registered for daily 03:20 backups with 30-day retention. This depends on Nikita's Mac and retains copies locally.
- **Remaining dependency:** The existing working Resend sending key must be pasted into STUDIO_RESEND_KEY in the prepared Render form before real alert delivery can be verified.
- **Public verification:** studio.askfortask.co.uk returns HTTP 200. Registration is open, the old Render address redirects, a real sign-in email points to the public domain, and the owner can review a synthetic guest enquiry in the A4T inbox.
- **Merged:** ac217bd is on master and codex/studio-pilot. Public web code cbcaf6b is deployed. The additional commit fixes the installed local backup scheduler's locale.
- **Scheduled recovery evidence:** The launchd job ran successfully with exit code 0 and restored 37 tables from an encrypted snapshot. Free hosting retains its idle shutdown. Backups remain on Nikita's Mac.
- **Outstanding:** Email alerts require the saved Resend key in Render. Passwords is locked; the owner input request remains pending. Synthetic public enquiry 1cd4f0d1-bceb-430d-ba1d-e8c8d328560d is retained for the delivery test.

## 19 November 2026 — Public launch verification complete

- **Live release:** 1eb71f3 is merged into master and deployed from master at studio.askfortask.co.uk.
- **Resolved:** The owner supplied the Resend key. Both queued and fresh synthetic enquiries generated alerts on their first attempts. Actual Outlook receipt, correct references, public inbox links and same-tab navigation were verified.
- **Operator check:** Both synthetic tests were closed through the A4T inbox with notes. The open queue is empty. No human handoff was claimed for these automated tests.
- **Recovery:** The scheduled Mac backup job exited with code 0 and restored a 37-table encrypted snapshot. Daily 03:20 scheduling and 30-day local retention are configured.
- **Agreed limits:** Hosting remains free with idle shutdown. Backup copies depend on the owner's Mac. AI remains deferred.

### 19 November 2026 — Main website and public Studio alignment

Final release review connects the main website's Creator Studio navigation and homepage creator call to action to https://studio.askfortask.co.uk. The approved outlined blue A4T mark with lime slash is shared across the main-site headers, Studio, creator profiles and privacy page. Studio links back to A4T services and identifies ASK FOR TASK LTD. The existing main homepage layout and client services remain in place; the CV application remains a secondary route.

Verification: main-site tests and 29-page audit pass, all 38 photography stories cleared in the existing register, Studio's eight integration tests pass, production Studio dependencies have zero reported vulnerabilities, and Worker deployment dry-run passes. Mobile menu and 320/390/1440-pixel layouts checked without overflow. Root development tooling has four reported high advisories in Wrangler's transitive development dependencies; these are not Studio runtime dependencies. No toolchain upgrade is bundled into this branding release.

Release verified public: main Worker version df8d177a-8dca-431c-a5cd-5be3d7f2885d and Studio application commit 8047d69. Render reports succeeded/live. Main release files match public responses, Studio logo/profile/privacy routes return 200, and both public pages show no captured browser console errors or warnings.

### 23 November 2026 — Creator Studio integrated into the homepage

Nikita requested prominent creator membership and sign-in on the main homepage, with Studio feeling part of the same website. The opening section now contains Creator Studio email access, creator discovery and workspace entry alongside the existing client-service proposition. All main-site creator links point to /studio/ on askfortask.co.uk.

The same application, accounts and database now support the /studio/ mount. A fixed-upstream Worker route forwards only Studio cookies, bounds request bodies, rejects cross-site writes and preserves application security headers. Session and email-verification cookies stay scoped to /studio/. Profile/avatar URLs, private projects, operator calls and sign-out respect the mount. Existing standalone routes remain available during rollout; canonical redirects will follow after the main route is verified.

Verification before release: 53 tests pass, including new same-site forwarding, cross-site rejection, failure handling, mounted sign-in/session/logout and profile URL coverage. The site audit and Worker dry-run pass. Chrome confirmed local sign-in into the mounted workspace and no mobile horizontal overflow; the homepage exposes both client and creator routes immediately. No database migration or paid infrastructure is required.

Public integration verified: application f90ad43 is live on Render, main Worker version 67462645-99d2-4b21-939c-b875ad26233b is deployed, and all 55 tests plus the main-site audit pass. A live check caught main-page trailing-slash normalization affecting mounted API calls; the routing order was corrected and covered by a Worker regression test. Real homepage email delivery, old-link redirect, email confirmation, returning member access, guest enquiry receipt, alert delivery and operator closure were verified. See studio-homepage-integration-20261123.md for the release evidence.

### 24 November 2026 — Studio sign-in and creator onboarding

The public sign-in request now reaches Supabase from Cloudflare while the free Studio app starts. A real request reached the owner’s Gmail inbox, and the form now confirms requests below the submit button. The app server still handles email verification and account sessions.

The onboarding update adds a dedicated email-confirmation screen, discipline and specialty selectors, local city suggestions with free-text entry, and a shorter path to a private profile. Full portfolios use a link to the creator’s own work. Existing accounts keep their data. Passphrase setup remains optional and explains how to save and reuse the phrase.

Verification covered the mounted Studio browser flow with simulated email verification, choosing and saving specialties and location, returning sign-in with a passphrase, and expired-link and temporary-error recovery. No schema changes or paid services are required.

## 1 December 2026 — audit-remediation candidate prepared

**Overall website health: amber until release review.** Codex prepared fixes from the independent 27 November all-page audit on a clean branch based on canonical master `68f17c8`; the shared Documents workspace and its uncommitted work remain untouched. Studio now starts in the background after a successful sign-in-email request, safe reads retry once after a hibernation response, and writes remain single-attempt. The public Studio landing page has canonical/social metadata and sitemap coverage, the supporting Studio privacy notice is deliberately `noindex, follow`, precise provider-city claims were removed pending current provider evidence, and the email-confirmation heading no longer creates a second H1. A deployment-source guard rejects dirty or stale release checkouts.

**Verification:** 64 tests pass, including safe-read recovery, no write replay, best-effort warming and background wake after email acceptance. Asset versions, 312-image sitemap, all 40 cleared Photography stories and the site audit pass; the site audit now covers 28 indexable routes and enforces Studio canonical, description, heading, social metadata and sitemap rules. Wrangler was updated from 4.136.3 to 4.170.0 using the existing lockfile workflow; the dependency audit now reports zero vulnerabilities and the new version completes the Worker dry run. Local mobile Chrome confirms one visible H1, correct canonical/social metadata, no overflow, no broken images and Lighthouse 100 for accessibility, best practices, SEO and agentic browsing. The Photography payload observation remains an optional efficiency opportunity because Chrome estimated zero FCP/LCP improvement and measured mobile LCP was 778 ms. **Owner:** Codex for the prepared candidate and evidence; Nikita for production approval. **Next action:** commit the clean candidate, run its release guard, then request explicit deployment approval. No deployment date is committed.

## 3 December 2026 — audit-remediation deployment authorised

Nikita explicitly authorised the prepared production release. The canonical candidate remains based on master `68f17c8` and includes commit `9c3a535`. A fresh install detected a new high-severity transitive `ws` advisory in the current Wrangler/Miniflare toolchain; Wrangler 4.170.0 is still current, so `ws` is pinned to fixed version 8.23.1 through npm overrides. After this release-only adjustment, `npm audit` reports zero vulnerabilities, all 64 tests and the site/rights/image audits pass, and the production Worker dry run succeeds. **Owner/next:** Codex commits and pushes the clean candidate, deploys the configured Worker, then records exact production version and live verification. No migration, DNS, secret or provider-plan change.

**Deployed and verified:** Master `2eccfb1` is live as Worker version `0cbdfb37-7f19-413c-ad69-4626376b4dcc`. Wrangler reports the version at 100% traffic. Live Studio landing and privacy pages return HTTP 200 with the expected security headers, canonical/indexing metadata and updated privacy wording; the sitemap includes `/studio/`. The public directory returned the live creator data after a 22.4-second free-tier wake, and the temporary fallback notice is hidden once data arrives. Mobile Chrome at 390px found one visible H1, no overflow and no broken image; Lighthouse passed all 55 checks with 100 accessibility, best practices, SEO and agentic-browser scores. All 39 public parity targets match source; eight internal shell build paths correctly remain inaccessible with 404. No production form, sign-in email, migration, DNS, secret or database write was used for verification. **Status:** Website/Worker green; free-tier first-wake latency remains an accepted provider constraint with recovery now improved. **Next action:** monitor real sign-in/account behavior; no date committed.

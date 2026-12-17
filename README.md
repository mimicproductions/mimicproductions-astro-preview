# Mimic Productions headless preview

Astro preview built from the Mimic Productions live website on 15 December 2026. Includes all 335 sitemap routes and the linked service directory: 121 service pages, 41 project pages, 112 articles, blog categories and company pages.

The production domain, Wix backend, analytics configuration and DNS have not been changed. The preview uses `noindex, nofollow`, blocks indexing in robots.txt and retains production canonicals, social metadata and structured data.

## Run locally

```sh
npm ci
npm run dev
```

Build with `npm run build`, then `npm run preview`. For GitHub Pages, use `PREVIEW_BASE=/mimicproductions-astro-preview npm run build`.

## Content and layout

`src/data/pages/` contains the migrated content snapshots. The homepage, articles, blog directories, service directory and 41 project details use native layouts. Other pages retain their original section styles with responsive repairs. The remaining project uses its original layout. Shared navigation, mega menus, background video playback, service filters and service pagination run on a small local script. Images and videos remain on the original Wix CDN.

Content does not update automatically. To refresh the source snapshots, create a Python environment, install `requirements.txt`, run `python scripts/sync_source.py --refresh`, then `python scripts/rebuild_content.py`. These scripts only read public HTML and sitemaps. Raw source captures are excluded from Git. Hosting/CDN logs and server-side analytics can still record these requests.

Original text, headings, page titles, descriptions, canonicals, social tags and JSON-LD are checked against `src/data/seo-baseline.json`. This baseline is refreshed when the source is refreshed.

```sh
python scripts/check_seo.py
```

Use the Python environment where `requirements.txt` was installed. Run the build before this check. Set the same `PREVIEW_BASE` for both commands when building a subdirectory deployment.

## Responsive layouts

All 336 routes were checked from 320px phones through 1920px desktops. Original fixed-width sections use intrinsic layouts through 1100px, with tablet grids, readable intro columns and constrained project action buttons. Service logo strips render as native grids, and one-pixel media placeholders resolve to their original images. The 13px mega-menu text and arrow-free links are preserved.

## Typography and navigation

The preview loads the original live-site Helvetica Light and Nimbus Sans font faces from the same Wix font CDN. Shared services, industries and company mega menus support keyboard navigation, Escape and outside-click dismissal, with an accordion layout on smaller screens. Mega menu text matches the 13px main navigation, without directional link arrows. Background videos have no visible pause buttons and respect reduced-motion preferences.

## Enquiries and other integrations

The homepage and contact page render a schema-driven Wix enquiry form. Its public visitor client reads the current schema and submits through the shipped Wix Forms store, with required-field validation and success/error states. The form is named `Headless Website Enquiry` in the original site’s Forms dashboard. No administrator credentials are exposed. External video/project destinations remain linked. Visitor analytics have not been reimplemented. Browser verification mocks submission transport and does not send real enquiries.

This is a separate review deployment. A production switch still needs consent and analytics configuration, redirect and integration checks, and a production cutover review. There is no production cutover or CNAME in this project.

## Automated review

Browser reviews use isolated contexts with service workers blocked and request interception installed before navigation. Tracker requests are blocked, including Wix BI, Visitor Analytics, Google Analytics/Tag Manager/Ads, Meta, Clarity and Hotjar. Network evidence is in `docs/verification/`. No real enquiries are submitted during review. Blocking browser analytics does not hide source requests from hosting or server logs.

## Layout and SEO parity

Shared heading levels, body text, spacing and logo-aligned content gutters are applied across the preview. The journal has a featured article and responsive cards. The footer retains the live content, links and partner logos, with an 88% content grid aligned to the header, equal link spacing and responsive columns.

Background video scenes fit below the header using the available viewport height. On compact screens, dense descriptions flow below a shorter player instead of being clipped. Inline article videos retain playback controls and stay within the available screen height. Video layouts were checked at nine desktop, tablet, phone and landscape sizes.

Preview builds remain noindex. `npm run build:production` writes `dist-production` with the original robots directives and sitemap files. Both build modes validate all 336 routes against the original metadata, meaningful H1/H2/H3 headings, canonical links, social tags, language, alternate links and structured data. The deployment workflow validates production parity before publishing the noindex preview.

Fixed Wix content sections now use intrinsic text, media and card layouts. The shared font scale is 40/32/24px for H1/H2/H3 on desktop and 32/28/22px on phones; descriptions use 18px (17px on phones), 1.6 line height and 20px paragraph spacing. Section spacing is 64/48/36px across desktop/tablet/phone. Article sections retain clear heading separation; condensed journal fonts remain the original live font family. Dense video copy moves below the player on short screens. Hero titles use a smaller scale in short landscape windows.

## Latest page layouts

The homepage industry introduction, celebrity credits, Mimic Studio block and Featured In heading are centered. The studio group uses a transparent cutout asset. The About page follows the original live section sequence, including awards, values, founder history, studio, careers and contact. The Projects index features a Matrix production, search and pagination. All 112 individual articles use a cover, metadata, reading time, sticky contents navigation, readable content column and related posts, following the Mimic Minds editorial layout in the Productions theme. Article body text and existing headings are preserved.

The form’s owner settings and schema remain in Wix: [Edit enquiry form](https://manage.wix.com/dashboard/20db1d0f-b8d3-49e6-8100-03577875df69/wix-forms/form/bee56ced-6b7a-489e-9c35-f7b473e516b0), [Submissions](https://manage.wix.com/dashboard/20db1d0f-b8d3-49e6-8100-03577875df69/wix-forms/form/bee56ced-6b7a-489e-9c35-f7b473e516b0/submissions).

## Service pages and community registration

The 121 industry-specific service pages use native hero, client-strip, content, card, FAQ and project sections. Main and specialist service pages use the shared content grid and place their existing H1 in the hero. English text uses left-to-right direction. Original headings and paragraphs are retained, including the legacy questions in a compact additional-questions disclosure.

The footer includes the Mimic Productions logo and six social icons. Join Our Community opens a native dialog immediately, with a close button, Escape support and a schema-driven registration form. It submits to the existing Wix Join Our Community form, including required consent. Verification mocks registration writes so no test registrations reach Wix. [Community registrations](https://manage.wix.com/dashboard/20db1d0f-b8d3-49e6-8100-03577875df69/wix-forms/form/7e21fd1b-3428-4fcd-a259-0fdfed3e0fd8/submissions).

## Viewport heroes and project case studies

Service and project media heroes fit within the available screen height below the sticky header. The title and visual stay in the first screen; supporting copy flows into a separate section when the screen is too short. Hero placement, visible titles, image bounds and horizontal overflow are checked at five desktop, phone and landscape sizes. Static pages use a consistent dark palette, with decorative raster arrows removed and legacy text colours corrected.

All 41 project pages use artwork-led heroes, project facts, alternating story sections, contribution cards, credits and an accessible image gallery with close, previous/next and keyboard controls. Existing project copy and SEO headings are retained.

## Static body alignment

Static page bodies use a native document flow with the obsolete Wix canvas dimensions removed. Long video sections pair readable copy with a visible, controllable player; video-only sections span the content grid. Text-only sections use heading/body columns or balanced prose columns on desktop and stack on phones. Recovered project images use a responsive gallery. All words and SEO headings are preserved. The 39 static bodies pass 117 desktop/tablet/phone checks for unused columns, empty sections, text bounds and horizontal overflow.


## Site-wide typography and layout review

Every route is reviewed at 1440, 768, 390 and 320px widths. Shared typography uses 40/32/24px headings on desktop, 32/28/22px on phones, 18/17px body copy and 16px secondary copy. Section spacing is 64/48/36px. Narrow or short heroes place supporting descriptions below the title and artwork. Compact heroes size to their content rather than reserving a full empty viewport.

Service enquiry sections use heading/body columns. Client logos use compact strips. Article covers have native image frames, with long captions below the hero. Article tables become labelled rows on phones and small tablets. Single- and two-card listings rebalance after filtering and pagination. Empty rich-text wrappers and isolated dash paragraphs are removed or converted to semantic lists while preserving meaningful text and SEO headings.

Review image assets are cached outside the repository after validating their public HTTP responses, so automated rendering checks are not affected by image network timing. No production tracking code or historical analytics is changed.


Blog cover images span the full title-container width and retain their natural aspect ratio. Blog headers use content height instead of shrinking the cover into a viewport-height frame. All 112 individual post pages were checked at five widths, including the 98 pages with cover images.


## Footer subscriptions and community dialog

The six social links sit below the company description. Newsletter and community actions use two responsive footer cards. The newsletter button links to the existing LinkedIn subscription flow, with a neutral white-and-grey Subscribe button, a shine hover treatment and reduced-motion support.

Community signup opens a centred native dialog with a blurred backdrop, a top-right close button, outside-click and Escape dismissal, and background scroll locking. The existing Wix form handles required fields, consent and contact details. A successful signup shows a thank-you message inside the dialog and stays on the current page, even if the Wix form has a redirect configured. Verification reads the real Wix schema and mocks submission writes, so no test registrations reach Wix.

## Service and industry design

The 155 service and industry pages share viewport-aware heroes, image-and-text sections, clickable service cards and consistent spacing. Character Services has a dedicated character hero, studio overview, nine-service grid and pipeline sections. Every route ends with a shared responsive CTA panel. CTA buttons include a shine hover effect that respects reduced-motion preferences. Original URLs, metadata and meaningful headings are preserved and checked against the migration baseline.

The community card subtitle is “Be part of what’s next. Stay connected.”

## Full-width page heroes

The 203 marketing and project page heroes use full-bleed background images or video, a dark contrast overlay, left-aligned text. Service, industry and project heroes include two CTA buttons. The homepage has no generic project CTA or hero action buttons. Its white text sits directly over the original full-frame video, without an added dark panel or overlay. Heroes fit below the header on desktop, mobile and short landscape screens. Longer supporting copy moves immediately below the hero when space is limited. Blog articles retain the wide cover-image layout.

## Editorial content and project credits

Long service copy is split at its original headings into feature, detail, demonstration and compact navigation sections. Existing service content uses varied media proportions, full-width image sections and smaller detail views. Related production cards expose their project names and work descriptions beneath each image, rather than relying on nested Wix gallery overlays. The caption catalog preserves the original card copy and uses the current live project index and project service records. All original meaningful headings are retained.

The five Character Services films fill the content width, preserve the complete video frame and autoplay muted in a loop when visible. Native playback controls are removed. Reduced-motion preferences pause automatic playback.

Static and service pages use left-aligned editorial grids, alternating image and text compositions, and responsive gallery cards. Local responsive verification covers all 336 routes at 1440, 768, 390 and 320 pixels. Article reading layouts and existing page content are preserved.

The latest design pass removes empty project metadata using the recorded `project-placeholder-omissions.json`, restores 77 live gallery titles/descriptions, displays all 18 Mimicverse brands with Mimic Minds copy in its card, and redesigns the freelance role and contact pages. Standalone middle images fill the page content gutter at their natural aspect ratio.

Mobile verification covers all 336 routes at 320, 360, 390 and 430 pixels. Content galleries stack in a single column, while award icons retain compact rows. Project listing summaries show their complete text on phones. Grid stacking, image widths and project-copy visibility pass all 1,344 checks.

Text-only editorial grids span a sole child across both tracks. Long standalone desktop copy uses balanced text columns, and single-card contrast sections avoid nested panels. The empty-column audit covers all 336 routes at 1920, 1440, 768, 390 and 320 pixels, with 1,680 checks passing.

The static-page review covers 42 pages at desktop, tablet and phone widths. Twelve pages replace oversized heading sidebars beside long content with headings above balanced prose or numbered card grids. Phone cards stack into one column. The privacy reading layout remains unchanged.

Service-page verification covers 155 routes. Lone capability cards fill their column, desktop card tracks match the item count, and odd tablet rows span the remaining space. Mobile cards stack in one column. Hero copy sits above the contrast overlay. Service checks include 775 spacing checks, 465 card-grid checks and 620 phone-layout checks.

All 155 solution pages include a centred next-service section with a named destination button. Existing static-page service connections follow the production sequence; industry pages retain the industry when moving to the next service category. Text-only editorial sections are centred and use the available content width; image and project grids retain their layouts. Responsive validation covers 620 page-size combinations, with additional connector checks and preserved source headings.

# Natthawut — Graphic Designer

A bilingual portfolio with six independent primary pages and individual project pages. Static HTML, CSS, and JavaScript; no paid services or runtime dependencies.

## Content and pages

- Edit artwork, project notes, featured projects, and exclusions in `content/portfolio.json`.
- Edit the client-facing Thai and English copy in `scripts/client_copy.py`.
- Run `python3 scripts/build-pages.py` to regenerate the HTML routes and browser project data.
- Primary routes: `/`, `/work/`, `/videos/`, `/about/`, `/services/`, `/contact/`.
- Project routes: `/work/<project-id>/` for design and `/videos/<project-id>/` for video.
- Artwork is drawn from the user-supplied Google Drive folder; source references remain in the source content file and are excluded from browser data.
- Keep the exclusions in `content/portfolio.json`. Course Catalog shows its cover only.

## Typography and motion

- Inter Variable from the official distribution: https://rsms.me/inter/.
- Display text uses Inter's display optical size; body text uses its automatic optical size.
- Thai text uses Kittithada when the visitor has it installed and falls back to the bundled Sarabun webfont. The Sarabun license is included with the assets.
- Short curved page transitions and a scroll-driven footer reveal use native scrolling. Reduced-motion preferences and an explicit motion control are supported.
- All principal content, navigation, and artwork remain accessible without JavaScript. JavaScript adds language switching, category filtering, and LINE ID copying.

## Contact

- Email: natthawutfarnn@gmail.com
- LINE ID: farnfia1122
- Fastwork: https://fastwork.com/user/ks66j3

Site identity and existing audience are preserved in `.openai/hosting.json` and Sites settings. No employment duration, customer metrics, qualifications, or testimonials have been invented.

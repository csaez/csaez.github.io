# csaez.github.io

Source of [cesarsaez.com](https://www.cesarsaez.com), the personal site of
Cesar Saez. A small Python script renders Markdown content through Jinja2
templates into static HTML, hosted on GitHub Pages. No framework, no CSS or
JS build step, and only three dependencies (Jinja2, Markdown, and Pillow for
the link preview images).

## What the site is

A personal engineering publication, not a CV site. The central line is
"Making room for better engineering."

The site has an argument, not just a slogan: creating is cheap, but
shipping still runs through people who read, judge and decide. An
organisation that has only moved its backlog into a review queue has
gained nothing; to deliver, and to get anything from the new capability,
it has to optimise for human attention. "Making room" means making room
for attention. The thesis sits under the headline (`content/site/thesis.md`)
and is argued in full in a note. Other notes are whatever Cesar has worked
out; many relate to the thesis, none have to. It is framed as
organisational change: AI is the background cause, not the subject, and
the site doesn't position Cesar as an AI specialist.

## Site and resume

They have different jobs, and the test that separates them is how fast
something goes stale.

| | Resume (`/resume/`, PDF) | Site (everything else) |
| --- | --- | --- |
| Job | Get through screening: two pages, ATS-friendly, scannable | Show how Cesar thinks: what he notices, how he reasons and decides |
| Readers | Recruiters, hiring managers screening | Peers, hiring managers past the screen, anyone arriving via a note |
| Owns | Current facts: roles, numbers, skills, education | The thesis and the notes |
| Changes | When the job changes | When he has worked something out |

Nothing on the site should need editing on a job change except the about
block (`content/site/about.md`). So the home page carries no numbers or
achievements: the thesis, notes, an about block with a light timeline
(titles and years from the resume, one-line summaries from site copy),
recommendations and contact. Stories that used to be planned as case
studies are notes: a dated note can cite facts as they stood then.

The visual direction is a technical journal: editorial typography and
hairline rules, Tokyo Night Moon colours, dark only, no hero image. Understated over
flashy; no stock imagery, gradients, decorative illustrations or animated
backgrounds. A visual earns its place only if it says something on its own.

## Sources of truth

| Source | What it is | Rendered? |
| --- | --- | --- |
| `content/resume/` | The resume: compact, factual, one bullet per achievement. The source of current facts and numbers. | Yes: `/resume/`, plus titles and years in the home timeline |
| `content/site/` | Site copy that is not resume content: `thesis.md` (home standfirst), `about.md` (about block), `contact.md` (contact invitation), `timeline.md` (one-line role summaries) | Yes: home page |
| `content/notes/` | Notes, long or short, Markdown with TOML front matter | Yes: `/notes/` |
| `config.toml` | Site metadata and home-page copy (tagline, kicker, description) | Yes |

On the site, the kind of leader Cesar is shows through concrete stories,
not adjectives.

The resume stays the compact source of truth. Longer write-ups on the site
expand resume bullets; they never replace them, and the resume never depends
on them. If a fact changes, change it in `content/resume/`. Published notes
can be edited too.

## Quick start

Requires Python 3.11+.

```
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python build.py            # add --drafts to include draft notes
python -m http.server -d dist
```

Then open http://localhost:8000. Rebuild after every change; `dist/` is
generated and git-ignored.

## Pages

| URL | Template | Notes |
| --- | --- | --- |
| `/` | `home.html` | Headline, byline, thesis and a "Start here" link to the thesis note, Notes (without the thesis note), About (with timeline), Recommendations, Contact |
| `/resume/` | `resume.html` | The printable resume and PDF source. On screen it is a site page (masthead, footer, site type); in print only `resume.css` applies |
| `/notes/` | `notes.html` | All notes, newest first |
| `/notes/<slug>/` | `note.html` | One note, a reply-by-email line and "Keep reading" (two related notes: shared tags first, then nearest in date) |
| `/notes/feed.xml` | (build.py) | Atom feed |
| `/llms.txt` | (build.py) | Index for LLM agents ([llmstxt.org](https://llmstxt.org)): the thesis, then links to the Markdown copies, thesis note first |
| `/index.md`, `/resume/index.md`, `/notes/index.md`, `/notes/<slug>/index.md` | (build.py) | Markdown copy of each page, from the same content. Each HTML page links its copy (`rel="alternate"`) and `llms.txt` (`rel="describedby"`) |
| `/sitemap.xml` | (build.py) | |

## Project layout

```
config.toml          metadata, home copy, resume sections, links
content/resume/*.md  the resume (see formats below)
content/site/*.md    site copy (thesis.md, about.md, contact.md, timeline.md)
content/notes/*.md   notes
templates/           base.html, home.html, notes.html, note.html, resume.html,
                     _masthead.html, _footer.html (shared with the resume),
                     _macros.html (the notes list, shared)
static/              copied as-is: site.css, resume.css, fonts/, favicons
build.py             the generator; writes everything to dist/
og.py                link preview images (og.png per page) and the favicons
.github/workflows/pages.yml   build and deploy on push to main
```

## Resume content (`content/resume/`)

| File | Format |
| --- | --- |
| `intro.md` | One plain Markdown paragraph |
| `impact.md`, `skills.md` | One bullet per item. Impact bullets start with `**Label:**` |
| `experience.md`, `education.md`, `recommendations.md` | One `##` per entry (company, school or person), then `###` lines for details (position, dates), then the Markdown body |

Example entry:

```
## Company, City

### Job title

### Jan 2020 - Present

- **Headline achievement.** Supporting detail.
```

Notes:

- HTML comments in resume content are stripped before rendering, including
  in the published Markdown copies. To hide a role, comment out its full
  entry and any matching summary in `content/site/timeline.md`.
- The home timeline shows each role's title (without the parenthetical) and
  years. Its summary comes from `content/site/timeline.md`; a role missing
  there falls back to its first bullet's bold lead.
- Consecutive `experience.md` entries with the same `##` title are grouped
  under one company heading on the resume.
- `recommendations.md` is shown on the home page only; the resume
  cannot render it. Details are the person's current role, then how they
  worked with Cesar and the year (`### Managed Cesar, 2017`), shown in the
  caption. Quote verbatim; mark cuts with `[...]`.
- Typographic quotes and dashes are generated by Markdown (`smarty`), so write
  plain ASCII.

## Site copy (`content/site/`)

HTML comments are stripped, so drafting notes can sit in the files.

- `thesis.md`, `about.md`, `contact.md` - plain Markdown paragraphs.
  `contact.md` sits under the email address at the bottom of the home page.
- `timeline.md` - one `##` per role with the job title exactly as in
  `experience.md`, an optional `### Company` (the resume's `##` line) when a
  title appears at more than one company, then one line. Describe what the
  role was about, not what it achieved; no numbers. The build fails if an
  entry matches no role.

## Notes (`content/notes/`)

Notes can be long or short: an essay, or one observation in a paragraph.
The bar to publish is deliberately low. The file name is the URL slug.
Front matter is TOML between `+++` lines; only `title` and `date` are
required:

```
+++
title = "When prototypes become cheap, attention becomes expensive"
date = 2027-03-01
summary = "Optional. Shown in lists, the feed and the page description."
tags = ["engineering"]   # optional
status = "published"     # optional; "draft" is skipped unless built with --drafts
+++

Markdown body. `##` for sections, `>` for a pull quote.
```

Each `##` section gets an id and a hover link, so it can be shared
directly. Notes of 1,500+ words or 4+ sections also get a contents list,
beside the text on wide screens and above it otherwise (thresholds in
`build.py`, `TOC_MIN_WORDS` and `TOC_MIN_SECTIONS`).

Without a `summary`, the start of the first paragraph is used.

`content/notes/attention-is-the-constraint.md` is the thesis essay; the
home page links to it under the thesis (`home.thesis_note` in
`config.toml`).

## Configuration (`config.toml`)

- `url`, `name`, `headline`, `email`, `description` - metadata
  (`headline` and `description` are the resume's)
- `goatcounter` - GoatCounter site code for cookieless page counts
  (`templates/_analytics.html`); empty renders no script
- `contact` - resume header line. `{ text = "...", print_only = true }`
  keeps an item off the screen (e.g. phone number)
- `[home]` - `title`, `description` (site meta description), `tagline`
  (Markdown; `*...*` sets the accent italic), `kicker`, `masthead`,
  `byline` (one line above the thesis: who is talking), `notes_intro` (one
  line under the home Notes heading), `lead_quote`, `thesis_note`,
  `thesis_teaser` (hook line under the thesis note title)
- `[resume]` - `title`, `sections` (order and visibility on `/resume/`; any
  of `impact`, `skills`, `experience`, `education`)
- `[[links]]` - `label`, `url`, plus optional `in_header` (also put the URL in
  the resume contact line), `print_only` (resume only, not on the site),
  `rel` and `fediverse` (a Mastodon handle, set as `fediverse:creator` so
  shared links credit the account)

## Styling

- `static/site.css` - the site. Colours are Tokyo Night
  Moon (folke/tokyonight.nvim), dark only. One job per hue: orange accent (headline, email,
  marks inside an article), blue links and interaction, green for the
  current role. Type: Instrument Serif (display), Newsreader (text),
  JetBrains Mono (small labels only), all self-hosted.
- Layout uses two left edges: the page edge for headlines and furniture
  (dates, kickers), and a reading column indented by `--indent` for
  everything you read. Below 760px they collapse into one.
- Navigation: a sticky masthead (static on mobile), a footer site map on
  every page, and a reading-progress bar on notes (CSS scroll timeline, no
  script; hidden where unsupported or with reduced motion).
- `static/resume.css` - the resume, set like a note in the site's type on
  screen and in print. `resume.html` also loads `site.css` with
  `media="screen"` for the masthead, footer and palette; print depends on
  `resume.css` alone (the same type on white, darker ink). Rules for unused elements were pruned, so check it when adding
  markup.

## Link previews

Every page has Open Graph tags (`templates/_og.html`) and an `og.png`
beside it, a 1200x630 card drawn by `og.py` in the site's fonts and
colours, set like a journal page. The head is the mark and the name on a
hairline rule (the mark as tall as the name's capitals, so they read as one
nameplate). The page headline is set large in the middle: the tagline,
"Resume", the notes masthead, or a note's title. The foot mirrors the head:
a rule and a short muted folio (date and reading time on notes, the note
count on /notes/, the first two kicker items elsewhere). Feeds show the
card at about 500px wide, so nothing on it is smaller than the folio. The
title picks the line count and size that fill the width without a stub
line (`MIN_REACH`, `MIN_BALANCE` in `og.py`). Cards are generated on every
build, so nothing to keep in sync.

The mark is two corner brackets framing an orange dot: making room for one
point of attention. `og.py` draws it for the cards and, when run directly
(`python og.py`), rewrites the favicons in `static/` so they stay
identical: `favicon.svg` is the bare mark, its brackets following the
browser's light or dark scheme (`prefers-color-scheme`); `favicon.png`
(browsers without SVG favicons, such as Safari) and `apple-touch-icon.png`
set it on the dark tile, which reads on any background.

The name is already in `og:site_name` and on the card, so `og:title` is the
bare page title; the resume keeps "Resume - Cesar Saez" since there the
name is the subject. The card's head names Cesar, since X shows the card with
no title or description under it. Check a page with a preview debugger (e.g.
opengraph.xyz, LinkedIn Post Inspector) after deploying; LinkedIn and
Mastodon cache previews, so re-scrape after changing a card.

## Print and PDF

`/resume/` is the PDF source: open it and use "Print / save as PDF". The
print matches the screen typography (Instrument Serif, Newsreader,
JetBrains Mono) on white paper.
It targets two A4 pages and ATS-friendly text extraction: one column, text
in reading order, no letter-spacing on headings or dates, and all fonts
self-hosted in `static/fonts/` so the PDF embeds TrueType fonts. If you add a font weight or
style used in print, add its `@font-face` too, or Chrome synthesizes a Type 3
font. Check with `pdfinfo` (2 pages), `pdffonts` and `pdftotext` after
printing.

## Publishing

Pushing to `main` runs `.github/workflows/pages.yml`, which installs
`requirements.txt`, runs `build.py` and deploys `dist/` to GitHub Pages. In the
repository settings, Pages > Source must be set to "GitHub Actions".

## Credits

Resume originally based on [resume-template](https://github.com/jglovier/resume-template)
by Joel Glovier. Fonts: [Instrument Serif](https://github.com/Instrument/instrument-serif),
[Newsreader](https://github.com/productiontype/Newsreader),
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (all SIL Open
Font License). Colours: [Tokyo Night](https://github.com/folke/tokyonight.nvim).

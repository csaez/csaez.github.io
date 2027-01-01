# csaez.github.io

Source of [cesarsaez.com](https://www.cesarsaez.com), the personal site of
Cesar Saez. A small Python script (`build.py`) renders Markdown through
Jinja2 templates into static HTML on GitHub Pages. No framework, no CSS or
JS build step; three dependencies (Jinja2, Markdown, Pillow).

## What the site is

A personal engineering publication, not a CV site: "Making room for better
engineering." Its argument is that creating is cheap, but shipping still
runs through people who read, judge and decide, so organisations have to
optimise for human attention. It is about organisational change; AI is the
background, not the subject. The thesis sits under the headline and is
argued in full in a note; other notes are whatever Cesar has worked out.

The resume and the site have different jobs:

| | Resume (`/resume/`, PDF) | Site (everything else) |
| --- | --- | --- |
| Job | Get through screening: two pages, ATS-friendly | Show how Cesar thinks |
| Owns | Current facts: roles, numbers, skills | The thesis and the notes |
| Changes | When the job changes | When he has worked something out |

So the home page carries no numbers or achievements, and only the about
block (`content/site/about.md`) should need editing on a job change. A
dated note can cite facts as they stood then.

The look is a technical journal: editorial type, hairline rules, Tokyo
Night Moon, dark only. No stock imagery, gradients or decoration; a visual
earns its place only if it says something on its own.

## Quick start

Requires Python 3.11+.

```
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python build.py            # add --drafts to include draft notes
python -m http.server -d dist
```

Pushing to `main` builds and deploys via `.github/workflows/pages.yml`.

## Content

- `content/resume/` - the resume, and the source for facts. One `##` per
  entry, `###` lines for details (title, dates), then the body. Impact
  bullets start with `**Label:**`.
- `content/resume/recommendations.md` - shown on the home page, not the
  resume. Quote verbatim, cuts marked `[...]`; details are the person's
  role, then `### Reported to Cesar, 2026` style.
- `content/site/` - home page copy that isn't resume content: thesis,
  about, contact, and one-line role summaries (`timeline.md`).
- `content/notes/` - one file per note, named by slug. TOML front matter
  between `+++` lines; `title` and `date` required, `summary`, `tags` and
  `status = "draft"` optional. `##` for sections, `>` for a pull quote.
- `config.toml` - metadata, home copy and links; each key is commented.

Write plain ASCII; Markdown generates typographic quotes and dashes. HTML
comments are stripped from content, so notes to self can sit in the files,
and commenting out a resume entry hides it.

## Printing the resume

Open `/resume/` and "Print / save as PDF". It must fit two A4 pages with
embedded TrueType fonts; check with `pdfinfo` and `pdffonts`. Print
depends on `static/resume.css` alone (see its header for the ATS rules).

## Credits

Resume originally based on [resume-template](https://github.com/jglovier/resume-template)
by Joel Glovier. Fonts: [Instrument Serif](https://github.com/Instrument/instrument-serif),
[Newsreader](https://github.com/productiontype/Newsreader),
[JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (all SIL Open
Font License). Colours: [Tokyo Night](https://github.com/folke/tokyonight.nvim).

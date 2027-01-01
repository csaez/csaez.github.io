# Agent instructions

Cesar Saez's personal site. `README.md` is the overview: what the site is,
the site/resume split and where content goes. Details live in comments in
the code and content files (`build.py`, `og.py`, `config.toml`, the CSS,
`content/site/`).

## Hard rules

- Resume facts (roles, dates, metrics) come from `content/resume/`. If one
  changes, change it there.
- Don't invent story details (why a call was made, pushback, outcomes). Ask
  Cesar or leave a clear placeholder.
- The resume prints to two A4 pages with TrueType fonts.

## Defaults (taste; Cesar can override)

- Notes and `content/site/` are Cesar's voice: practical, specific,
  unshowy, specifics over adjectives. The existing notes show the tone,
  not a shape to copy.
- The thesis is organisational change, not AI. A note doesn't have to
  serve it.
- Help him say what he means: start from his draft and what it's trying
  to do.

## Checks (by what changed)

- Anything: `python build.py` (`--drafts` to include draft notes).
- Templates or CSS: also look at the affected pages at desktop and mobile
  widths.
- Resume content, `resume.css`, `resume.html` or fonts: also print `/resume/`
  and check `pdfinfo` (2 pages) and `pdffonts`.

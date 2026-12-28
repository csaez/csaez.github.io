# Agent instructions

This repo is Cesar Saez's personal site. The site exposes his thinking
(notes); the resume at `/resume/` records his achievements. See README
"Site and resume".
`README.md` covers purpose, sources of truth, build, content formats and
print constraints; read it before editing.

## Sources of truth

- `content/resume/` is the resume and the source of current facts and
  numbers. Keep it compact (one bullet per achievement).
- The home page shows no numbers or achievements: only the thesis, notes, an
  about block, a timeline (titles and dates from the resume, one-line
  summaries from `content/site/timeline.md`) and recommendations. Don't add
  impact figures, skills or role detail back to it.
- Notes may cite resume facts as they stood on the note's date; they are not
  updated afterwards.
- `IDENTITY.md` is an internal brief, not site content and not a source of
  facts. `build.py` does not render it.

## Using IDENTITY.md

- Read it before writing or reviewing anything in `content/` or the home copy
  in `config.toml`.
- Use it to choose what to emphasise, which experiences deserve a note, and
  the tone: practical, specific, unshowy.
- Don't quote it or paraphrase its self-descriptions onto the site; show the
  traits through concrete stories and results instead.
- Never publish its "Growth edges" or "Direction" sections.
- Flag content that pulls against it (for example, framing that reduces him
  to delivery or productivity alone) instead of silently rewriting it.

## The thesis

- The site argues one idea: creating is cheap, shipping is limited by human
  attention. A backlog that has only moved into a review queue is no gain;
  to deliver, organisations must optimise for attention. See README "What
  the site is".
- Frame it as organisational change. AI is the background cause, not the
  subject: say "creating", not "generating", and don't lead with AI. Never
  position Cesar as an AI specialist or tool advocate.
- Everything in `content/site/` and the notes is Cesar's voice. Agent drafts
  are starting points and are marked as such (HTML comments, not rendered).

## Writing content

- Facts come from `content/resume/`. If a longer story needs detail the
  resume does not have (why a call was made, pushback, what changed), ask
  Cesar; don't invent it. Leave a clear placeholder instead.
- If a number changes, change it in `content/resume/`. Published notes keep
  the number they were written with.
- Notes can be long or short. Keep the bar to publish low: a short note
  needs only `title` and `date`; don't push it toward an essay.

## Checks

- Run `python build.py` after changes (`--drafts` to include draft notes).
- Print `/resume/` and confirm it still fits two A4 pages with TrueType fonts
  (`pdfinfo`, `pdffonts`).
- Check the home page at desktop and mobile widths.

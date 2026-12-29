# Agent instructions

Cesar Saez's personal site. `README.md` is the reference: what the site is,
the site/resume split, content formats, config and print. Read the parts
relevant to the change.

## Hard rules

- Facts and numbers come from `content/resume/`. If one changes, change it
  there; published notes keep what they said on their date.
- Don't invent story details (why a call was made, pushback, outcomes). Ask
  Cesar or leave a clear placeholder.
- The resume prints to two A4 pages with TrueType fonts.

## Defaults (taste; Cesar can override)

- Content in `content/site/` and the notes is Cesar's voice: practical,
  specific, unshowy. Show traits through stories, not adjectives. The
  existing notes and `content/site/` are the tone reference.
- The thesis is organisational change (creating is cheap, attention is the
  constraint), not AI; don't position Cesar as an AI specialist.
- The home page carries no numbers or achievements; those live in the
  resume.
- Notes can be about anything Cesar has worked out and can be one
  paragraph. Don't push a short note toward an essay or toward the thesis.
- If something pulls against these, mention it rather than silently
  rewriting it.

## Checks (by what changed)

- Anything: `python build.py` (`--drafts` to include draft notes).
- Templates or CSS: also look at the affected pages at desktop and mobile
  widths.
- Resume content, `resume.css`, `resume.html` or fonts: also print `/resume/`
  and check `pdfinfo` (2 pages) and `pdffonts`.

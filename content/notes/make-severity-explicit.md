+++
title = "Make severity explicit"
date = 2026-11-23
summary = "A review comment says what the reviewer noticed but not how much it matters, so every comment reads as critical. One word up front halved our review time."
tags = ["engineering", "code-review"]
+++

Code reviews in my teams on Katana, Foundry's lighting software for film
and animation, used to sit for days: a median of just
over two days per ticket. Nobody was being lazy, and the code wasn't hard
to read. The time went into rounds. A reviewer left a dozen comments, the
author pushed back on some and addressed the rest, the reviewer came back
with more, and each round waited for someone to have a free slot.

## Every comment reads as critical

A review comment carries two things: what the reviewer noticed, and how
much it matters to them. Usually only the first makes it onto the page.
The second stays in the reviewer's head.

Without it, every comment reads as equally critical. A style preference
looks like a real bug, so the author either changes it or argues about
it, and both cost a round. Many of those arguments weren't really about
the code. They were about how much a remark mattered, and nobody had
said.

> The reviewer knows how much a comment matters. Leaving it unsaid is the
> expensive part.

## One word up front

So we made reviewers say it. Every comment starts with a tag from a short
ladder:

- **fix**: this should change; action required.
- **check**: this may be wrong; check it and update if needed.
- **consider**: weigh this option if you haven't already, and let me know
  what you decide. If you keep the current approach, tell me why.
- **nitpick**: probably not worth changing here, but keep it in mind next
  time.
- **question**: I need an answer before I can finish the review, but I'm not
  asking for a code change.
- **no action**: just a comment, ideally a nice one.

The reviewer picks the tag, because only the reviewer knows how much the
comment matters. That also settles the argument in advance: if a nitpick
has to be fixed before merging, it isn't a nitpick.

I kept it low-tech on purpose: a word at the start of a comment, no tool,
no new step in the process. And I kept the ladder short. There's a case
for a performance tag, or a dozen more specific ones, and I resisted it.
Every extra tag is one more thing to remember, and a system people have
to look up is a system they stop using. What mattered was that everyone
used it, not that it covered every case.

## Approving with comments open

Once the required fixes are in and the questions answered, the reviewer
approves. The optional comments are the author's call.

It was also a culture shock. These are rigorous teams on a large,
long-lived codebase, and the instinct was that a change merges when it's
perfect and every comment has been addressed. Approving with comments
open felt like letting something slide. The tags are what made it
defensible: the reviewer had already said, in writing, that the open
comments didn't need action. Even so, the culture took time to catch up
with the tags.

Two habits from the guideline cut the rounds further. Raise everything in
the first pass, so the author isn't chasing a moving target. And when
author and reviewer go round without converging, stop typing and get on a
call. Tags make text good at saying how much something matters; they
don't make it good at disagreeing.

## The cost of a nitpick

Tags also made the cost of nitpicks visible. In the thick of a review,
every suggestion feels like it would make the code a little better, so it
feels like a welcome contribution that costs nothing. From the other
side, someone who came in to fix one bug gets back twenty remarks about
naming and style, and what they hear is "don't bother". It looks obvious
from a distance. It isn't when you're the one writing the comments.

Writing "nitpick" in front of a comment makes you ask whether it's worth
posting, and often it isn't. Mentoring is the exception: there, the detail
is the point.

## What changed

Median review time per ticket went from 2 days 3 hours to 1 day 1 hour,
while the number of tickets going through review went from 76 to 190 over
the same length of time. Nobody started reading faster; there was less to
argue about. I wrote it up as a short guideline, and it became the code
review guideline for every Katana team, helped by asking so little: one
word per comment.

## What it doesn't fix

It made each review cheaper. It didn't ask whether every change needs a
person reading it line by line, and as creating gets cheaper that is the
bigger question, and the subject of
[Attention is the constraint](/notes/attention-is-the-constraint/).

Explicit severity is still the first thing I'd set up in a new team.
Whatever the review process ends up being, the people in it should say
what they mean.<span class="end"></span>

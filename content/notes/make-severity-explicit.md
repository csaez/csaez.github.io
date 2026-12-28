+++
title = "Make severity explicit"
date = 2026-12-28
summary = "Code reviews stalled because every comment looked the same. Tagging each comment with a severity, set by the reviewer, got typical turnaround under two days."
tags = ["engineering", "code-review"]
status = "draft"
+++

<!-- DRAFT by the agent from Cesar's description of review tagging, cut
     from the thesis note. Check it in his voice; set the date and drop
     status = "draft" to publish. -->

Code reviews in my teams at Foundry used to sit for days. Part of the
reason was that every comment looked the same. A style preference and a
real bug arrived with the same weight, so authors treated everything as
blocking, and changes went round and round.

So we started tagging every comment with a severity, on a ladder from
blocking down to nitpick. Two rules made it work.

The reviewer picks the tag. That settles the argument in advance: if a
nitpick has to be fixed before merging, it isn't a nitpick. A reviewer who
thinks something must change has to say so, and an author can tell at a
glance what stands between them and a merge.

When only non-blocking comments are left, the reviewer approves. What to do
with the optional ones is up to the author. Review stops being a
negotiation over every remark.

Once the team was used to explicit severity, I added one more rule:
reviewers keep only their top five non-blocking comments. Twenty minor
remarks bury the two that matter. Five make the review easier to act on,
and push the reviewer to decide what's worth saying.

Typical review turnaround in both teams dropped to under two days.

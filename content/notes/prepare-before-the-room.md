+++
title = "Prepare before the room"
date = 2026-12-07
summary = "A meeting charges everyone's attention for everything in it. One of ours was doing too much and the other was too expensive to happen, and the fix for both was to keep in the room only what needs everyone."
tags = ["engineering", "meetings"]
+++

Two meetings in my teams on Katana, Foundry's lighting software for film
and animation, were failing in opposite ways.
Refinement happened every week and got little done. Feature reviews
were worth having and barely happened at all. The fixes looked
different, but they came from the same idea.

A meeting charges everyone in it for everything in it. An hour with
twelve people is twelve hours of attention, paid for every minute,
including the minutes that concern only two of them. When a meeting is
the only place work can happen, everything ends up in it. When it's the
only way to do something, its price decides what is worth doing.

> A meeting should hold only what needs everyone at once. Everything else
> is paying full price for a part of the room.

## Figuring it out in the room

Refinement is where the whole cross-functional team agrees what upcoming
work means: acceptance criteria, technical and testing notes, estimates.
We hold it every week, so whatever it wastes, it wastes again seven days
later. Ours turned into exploration. Engineers met a feature for the
first time in the session and started asking what product actually
wanted, how it fit the architecture, what was already there. A few
people went back and forth; everyone else lost focus, and little got
refined.

None of those questions were wrong. They were being asked in the most
expensive place, in front of people who couldn't help answer them.

## A facilitator, one sprint ahead

So each upcoming feature now gets a facilitator: an engineer who takes it
on a sprint before it is refined. They get to know the requirements,
spot the technical hurdles and sketch an approach, working with product
and architecture where they need to. The discovery still happens, just
with the few people it concerns, before the session instead of in it.

In the session, product sets out what the feature is for, and the
facilitator leads the technical side, from breakdown to exit criteria
to estimates. Nobody is meeting the feature for the first time, so the
room's time goes to what needs the whole room: challenging the approach
and agreeing what done looks like. We got through three to four times as
many tickets per session.

## A hat, not a rank

I could have prepared every feature myself, but then refinement would
move at the speed of my attention. Instead the facilitator is a hat an
engineer wears for one feature, not a title, and anyone on the team can
volunteer. Nobody becomes the permanent owner of preparation, and
engineers get to try being a tech lead for a single feature without
first having to be one.

What makes people willing to try is what the role leaves out. The
facilitator doesn't write the whole feature, doesn't manage anyone's
schedule and doesn't carry the outcome. If the feature slips or the
scope grows, that's mine: I'm the owner, and my job is to back them up.
A stretch role with the full weight of failure attached is one only the
already confident take on.

We trialled it in one of my two teams first, then expanded it to the
other two teams on Katana, including the one I don't lead. It's now how
every team on the product refines.

## Too expensive to happen

Feature reviews had the opposite problem. A review was a meeting with
people from many teams, and just finding a slot in everyone's calendar
was hard. For a small feature, booking a large, expensive meeting was a
high bar, so reviews happened less often than we wanted, and small
features often went unseen.

Making the meeting better wouldn't have helped; its price was the
problem. So we made a review cheap: the developer records a short screen
demo and posts it in their team's chat channel, where people watch when
it suits them and reply in the thread. That channel stays low-pressure,
for work in progress and small wins, so nobody waits until a demo is
polished. When a feature is worth showing more widely, an emoji reaction
forwards it, through a workflow I set up, to one review channel for the
whole product, where product managers, creative specialists and docs
follow along.

As with [severity tags in code review](/notes/make-severity-explicit/),
I kept it low-tech on purpose: a screen recording, a channel, an emoji.
Nothing to learn before you can take part.

## What the meetings never gave us

The cheaper format turned out to be the better one. A review on a video
call could be recorded and shared, but that was one more step on top of an already
expensive meeting, so it happened sometimes and the recordings ended up
wherever the person who recorded the call left them. When the review is the recording,
nothing is left to chance: it stays, and anyone can tag someone who
should see it, or send it on to docs once the feature settles. And the
review channel holds every review in one place, so scrolling through it
shows how the product has moved, feature by feature.

Live meetings are still fine when a feature needs people to hash out
feedback together; we record them and post them in the same channel.
Feature reviews now happen every sprint, small features included, and
more people see each one than when it took a meeting.

## What stays in the room

None of this made the work disappear. Preparing a feature takes real
time from the facilitator's sprint, and watching a demo still takes
attention. What changed is who spends it and when: the work moved to the
people it concerns, at a time that suits them, and stopped charging
everyone else. What's left for the room is what needs everyone at once:
disagreeing, deciding, agreeing what done looks like.

It's the argument of
[Attention is the constraint](/notes/attention-is-the-constraint/), at
the scale of a calendar. When I look at a recurring meeting now, I don't
ask how to run it better, but what in it actually needs everyone at the
same time.<span class="end"></span>

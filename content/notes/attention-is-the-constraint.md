+++
title = "Attention is the constraint"
date = 2026-11-30
summary = "Creating is cheap. Shipping and deciding still run through people's attention, and if the backlog has only moved into a review queue, nothing has been gained."
tags = ["engineering", "delivery", "organisations"]
+++

For most of my career, making things was the expensive part. Code,
prototypes, tests, documents: each took days of someone's focus, so we
built our processes to ration it.

That cost has collapsed. A first draft now takes minutes, not days. What
hasn't changed is everything after it. Whatever gets made still has to be
read, judged and owned by someone, and every proposal still needs someone
to decide. Nobody's attention has grown to match the output.

I saw it first in my own teams. At Foundry, which makes software for film
and visual effects, I lead two engineering teams on a large, long-lived
desktop application. Every merge request goes through
strict peer review and is then validated by QA. As creating got faster,
both queues piled up, and engineers spent more of their time reviewing
than solving problems. Work moved through the in-progress stage faster,
but delivery didn't follow.

> If the backlog has only moved into a review queue, nothing has been gained.

It's worse than standing still. Work waiting for attention goes stale,
people juggle more half-finished things, and delivery slows down.

## Faster review isn't enough

The obvious answer is to review faster. I've done it: we [made the
severity of every review comment explicit](/notes/make-severity-explicit/), and median review time halved
to about a day while volume rose 2.5x. I'd do it again, but it made the
process cheaper without questioning it. Anything that needs a
person for every item runs at human speed, and people are bad at checking
work that is usually right, day after day. Attention drifts and approval
becomes a habit.

So question the step itself. Strict review of every change made sense
when creating was slow and a mistake was slow to fix. With a delivery
system that catches problems early and ships fixes quickly, much of what
we check up front could be checked later, differently, or not by a person
at all. A step that needs a person for every item is a cost to justify,
not a default to keep.

Where a person does need to judge, move the burden of proof. Today the
reviewer works out what a change was meant to do, whether it does it and
what else it might break, and no reviewer can out-read what an author can
produce.

So do it the way a trial does: whoever makes the claim brings the
evidence. Agree what done looks like before the work starts; the author
shows the test that now passes, a recording of the new behaviour, what
they checked. The reviewer judges whether the evidence holds up. The same
rule applies whether a person or a tool wrote the code. I'm still experimenting with
this: a team has to agree what counts as enough evidence.

## The same queue, higher up

None of this stops at code. Proposals, requests and plans are cheaper to
write too, and they land on the shared teams everyone depends on, teams
sized for a slower world.

Every product version we still maintain has its own nightly test
pipeline, and every morning someone in each team read through the logs to
work out what broke, often the same failure several times over. A ticket
asking engineering experience, the team that owns our build tooling, for
a single report sat on their backlog for at least six months. It missed
their quarterly roadmap twice, and nobody outside the team knew where it
stood.

So I built the report with AI in an afternoon. It answered one question:
what broke last night? The site updated every night and listed each failure
once. A short chat message linked to the details. Four other
products asked to join. Even so, it took more than a month of lobbying,
and finally escalation, for engineering experience to spend about an hour
moving it into their space. It's now how every team deals with the
nightly pipelines.

Nobody there was doing anything wrong. They were busy, and the request
hadn't made their plan. But that's the problem in one line:

> Six months in the backlog. An afternoon to build it. More than a month
> to get an hour of someone's time to move it.

## Answering is not building

That request never needed much of the team's build capacity. It needed
someone to say where it stood, and later to decide. In most teams the
people who do the work also sort and answer what comes in, so when
there's more coming in than they can build, the answer is silence. People
chase, resubmit or route around it, and the pile grows.

Triage and communication need their own capacity, sized for what comes
in, not for what the team can build. Execution will always be limited;
the answer shouldn't be. A clear "not now, and here's why" in a day is
worth more than a "yes" in three months.

And the answer has more options now. The team that owns an area used to
be the only one who could build the solution. Now the person asking can
often build much of it with AI, so the owning team can co-author, set the
standards the work has to meet, or simply give guidance and an AI budget.
What it holds that nobody else does is judgement, not hands.

A plan frozen for the quarter is hard to justify when it leaves out something the
person asking could prototype in an afternoon. Often the best answer is
"build it, and here's what it needs to meet", with the builder bringing
the evidence, the same as for code.

## Making room

The default path is to keep every process as it is: engineers become
full-time reviewers, shared teams become full-time queues, and the
organisation is too busy to take the opportunities it is being handed.

The alternative is to treat attention as the scarce resource it is.
Question every step that needs a person for every item. Make whoever
asks, or whoever builds, bring the evidence. Give answering its own
capacity, and protect the time to decide. Creating will keep getting
cheaper; what matters is making room for people to spend their attention
on the problems that deserve it.<span class="end"></span>

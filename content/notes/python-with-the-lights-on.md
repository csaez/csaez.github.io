+++
title = "Python with the lights on"
date = 2026-12-14
summary = "When I joined Katana, no editor could follow its Python, and it had always been that way. A cost paid a little at a time, by everyone, never shows up anywhere, and fresh eyes only notice it for a few weeks."
tags = ["engineering", "tooling"]
+++

Shortly after joining Katana, I tried to set up my editor for its Python
code and couldn't. Go to definition, documentation on hover, type
checking, autocomplete: none of it worked. When I asked about it, I was
told it had been that way for as long as Katana had existed, and to try
snippets in the Python editor embedded in Katana, which does have
autocomplete.

Katana is Foundry's lighting software for film and animation: a large
commercial application, C++ and Python, with dozens of modules calling
into each other. The questions you ask most often while
working in it are basic: where is this defined, what type is this
variable, what does this class expect? No editor could answer them.
People grepped the repository, matched strings, and read through the
results to work out which one was the right one. Debugging meant print
statements.

What made it a shock was the rest of the engineering culture. The team
is rigorous: type hints, docstrings, strict coding standards, linters on
CI. All of that is information for tools, and the tools couldn't use it
while anyone wrote code. The linter's verdict came back later, in a
merge request.

> We were investing in everything that makes tools useful, and then
> working with the lights off.

## Why it stayed that way

For most people, the cost had stopped being visible. It was paid in
small amounts, by everyone, every day: a grep here, a print statement
there, a module someone had to keep in their head. No dashboard goes
red for that. The team's habits were a sensible adaptation to tools
that couldn't see the code, kept long enough that they stopped looking
like habits.

Some people did see it. A few leaders had argued for reorganising the
whole project so the source tree matched the install tree, which on a
codebase that size and age was never going to happen. Others had tried
various setups, and none of them worked.

## Why it was broken

In the repository, each Python file sits next to the C++ it belongs to.
The shipped product has the layout Python expects, but it contains
compiled `.pyc` files, not the proprietary source. The editor needs both:
the layout to follow an import and the source to show you where it leads.
And much of the API is C++ exposed through bindings, which an editor
can't see into at all.

That layout is common, so I expected language servers to let you map
one tree onto the other. None of the language servers I tried supported
that. I opened an issue on one of them, but there was no simple fix.

## A prototype, then a demo

So I hacked something, at first just for me: a third tree with the
install layout, made of symlinks back to the real source files, plus
type stubs for the C++ modules. Point the language server at it, have
the editor follow symlinks to the real file, and everything works. I
built it by hand for a few modules, with a small Lua function in
Neovim.

Then I showed it to the team in a presentation called "Python with the
lights on". A demo did what an argument couldn't: people felt the
difference in a few minutes, and they were excited.

Getting from there to everyone took longer. When I made time, I hooked
a few small utilities into the CMake build, which already knows where
every Python file comes from and where it goes, so the tree, `pyshim`,
and its stubs are rebuilt on every build and can't go stale. More
demos, buy-in, a merge request and docs followed.

Debuggers came later
and were fiddlier, since each one finds source files its own way, but
the same tree gave both pdb and VS Code what they needed, with no
configuration.

## With the lights on

A year and a half after I joined, every engineer on Katana uses this
every day, and it doesn't feel like anything special is going on. The
editor just works, the way it does on any other project.

Hover over a variable and you see its type; hover over a class and you
see its docs; jump to where something is defined, in Python or in the
C++ stubs, and jump back. A question that used to be a grep and a guess is one
keystroke with an exact answer. The linter that used to come back from
CI now shows up as squiggles while you type, and a breakpoint is an
ordinary thing to reach for.

None of that made anyone more rigorous. The rigour was already there.
It finally paid back while writing code, not only at the gate.

## What I took from it

Looking back, the solution isn't complicated: a tree of symlinks and
some generated stubs, built by a few small hooks in a build that
already knew where everything went. The step that took some imagination
was to stop trying to make the tools understand the project's layout,
or the project match the tools, and to add a third tree that gave the
tools what they expected. Once you see it, it looks obvious, the way
pragmatic fixes often do.

What made it land is that it asked nothing of anyone: no files moved,
no workflow to learn, no fight with the project's history. On a large,
well-established codebase, that is usually the fix that sticks.

> Leave the code where it is, and change how the tools see it.

And it took fresh eyes to start. A newcomer notices what feels strange
for a few weeks, before it becomes normal to them too. Those questions
are worth acting on before they stop feeling strange.<span class="end"></span>

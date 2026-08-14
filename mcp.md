# MCP stack: five servers and what each is for

MCP pays off where the agent needs access to live state: current documentation, a
mockup, the numbers, a competitor's ads. Everything else is cheaper through files
and bash. Below is what survived a few months of pruning, and what each server
taught me in practice.

## context7 — library documentation

Fetches current docs by library name: APIs, configuration, version migrations.
The point is one thing: the model has a knowledge cutoff, and StoreKit, SwiftUI
and every SDK have releases after it. An agent that "remembers" an API writes
confident code against an outdated signature, and the damage shows up in small
places: a renamed parameter, a deprecated initializer, a changed default.

The rule is simple. Before writing code against an unfamiliar or fast-moving API,
query context7 first, then implement. Even when you think you remember it.

## Paper — design: icons, artboards, specs

A local server for a design app. It handles what used to be done with
screenshots and paraphrasing: the agent reads an artboard, pulls out sizes,
tokens and states, generates icons and layouts on the canvas, and returns a
specification in a form that can be implemented directly.

It pairs well with `skills/design-handoff-spec/`: the MCP supplies facts from the
document (spacing, radii, colors down to the token) and the skill fixes the
handoff format — states, responsive behavior, assets, accessibility. Without the
skill the agent produces a list of numbers; without the MCP the skill gets filled
in from memory and lies in the details.

## Figma — mockups and assets

Reads designs into code and back: `get_design_context`, node screenshots,
variables, Code Connect. The main scenario is implementing a screen from the
nodes a designer sent as a link.

The gotcha that cost time: the MCP screenshot does not upscale vectors above
their natural size, while an iOS project needs assets at 3x. Export works through
the Figma REST API (`/v1/images/<fileKey>?ids=<node>&format=png&scale=3` with the
`X-Figma-Token` header), reading the token from a file outside the repo. The
second lesson from the same incident: a token that once appeared in a chat counts
as leaked and gets reissued, even if nothing happened.

## Amplitude — funnels and events

Checking analytics after a release without going to the web: which events
arrived, with what properties, and how the onboarding and paywall funnels behave.

Two lessons, both about trusting the numbers. First, it is easy to mix up project
keys between your own apps, and events land in the wrong project: the chain looks
healthy and the dashboard is empty. Verify with a `GET` for the event list of the
project whose key is actually in the build. Second, the version in events comes
from the build, not from the store's version number, so your first production
release can show up in analytics as `0.4.0` — easy to spot when reading funnels,
as long as you know in advance.

## My own server — ad research

A small home-made MCP in front of the Meta Ad Library. The code is not in this
repo and neither are the mechanics, but the pattern is worth describing, because
it repeats: any source the agent consults regularly is cheaper to wrap in your own
server than to re-explain from scratch every time.

Mine takes an advertiser or a phrase and leaves what it finds on disk as files
with an index. From there the agent works with them as ordinary files: grouping by
hook, comparing how competitors phrase the same promise, noticing which names from
a brief have no visible advertising behind them at all.

What matters in a wrapper like this: the server writes to disk instead of
returning everything into the context. Two hundred results in a tool response are
useless; two hundred files with an index next to them get read selectively and on
purpose.

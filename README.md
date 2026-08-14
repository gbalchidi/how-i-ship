# How I ship with agents

I build and release iOS apps solo, with Claude Code doing most of the typing.
This repo is the part of that setup you can copy: the skills I actually invoke,
the context files I start sessions with, the playbooks I wrote after painful
debugging, and the App Store Connect scripts that replace clicking through the
web UI. Everything here has shipped something. There is no framework to
install and nothing to configure. The files are sanitized copies of what sits
in `~/.claude/skills`, on my desktop, and in the app repos.

The process layer is [superpowers](https://github.com/obra/superpowers), and I
run it as intended: brainstorming before any creative work, a written plan
before code, TDD during, verification before any claim that something is done.
That last one earns its keep the most, because an agent will happily report
success on a build it never ran. On top of that sit the skills in `skills/`, for
the parts superpowers does not cover. `no-ai-slop` edits every text that leaves
my machine, including this README, against an explicit checklist of patterns.
`idea-pipeline` runs a three-stage funnel from market scan to a mini-spec with
two approval gates, so I stop building things nobody pays for.
`design-handoff-spec`, `architecture-decision-record`,
`architecture-diagram-doc`, `docker-compose-creator` and `airflow-dag-builder`
each fix the format of one recurring deliverable; those five started from public
templates and were reworked here, which `skills/README.md` spells out.

Every session starts with an empty context window, so the first message carries
a `CONTEXT.md`: a map of materials, the identifiers, the current state in
prose, and a list of hypotheses already checked and refuted. That last section
is the one that pays for the whole file. Without it the agent confidently walks
back into the dead end that cost a day, and it walks fast. `context/` has the
generic template and a real one from the day a two-day subscription outage was
resolved, anonymized down to the product, its repository and its identifiers. When a session produces knowledge that will outlive
the project, it goes to `playbooks/`. `SUBSCRIPTIONS_LESSONS.md` is two days of
an empty StoreKit catalogue compressed into a checklist, including the cause
that Apple's own troubleshooting technote does not mention: an app record with
no price schedule and no availability serves an empty catalogue in every
storefront while the subscription looks perfectly configured.

Store operations go through the API for the same reason: they are repetitive,
error-prone by hand, and an agent can run them end to end. `tools/asc/` holds a
dependency-free JWT generator, a script that rewrote 350 introductory offers
across 175 territories when a trial went from 7 days to 3, and a staged version
submitter. The offer rewrite is the honest shape of this work: introductory offers have no
PATCH endpoint, so each one is deleted and recreated, which means the run needs
a backup first, a dry run, a single-territory pilot, an idempotent apply that
resumes after failures, and a verify pass that re-reads everything from
scratch. The script's own progress output is not proof.

## What's here

| Path | What it is |
|---|---|
| `skills/` | Seven skills from `~/.claude/skills`. Copy a folder into yours and Claude Code picks it up; `skills/README.md` says when to invoke which |
| `context/CONTEXT.template.md` | Session bootstrap template, with the reasoning for each section |
| `context/example-ios-app.md` | The real thing, anonymized: one iOS app mid-release |
| `playbooks/SUBSCRIPTIONS_LESSONS.md` | App Store subscriptions: why the catalogue is empty, sandbox rules, StoreKit 2 canon, ASC recipes |
| `tools/asc/` | JWT, bulk introductory offers, staged version submit |
| `mcp.md` | The five MCP servers I keep, and what each one taught me |

No secrets are in here. Keys, tokens, review credentials and the offer backup
live outside the repo; scripts read them from the environment. If you clone
this, set `ASC_KEY_ID`, `ASC_ISSUER_ID` and `ASC_PRIVATE_KEY` and read the
headers of the scripts before running anything that writes.

## Shipped with this setup

- [Softly](https://apps.apple.com/us/app/id6766552637) — keyboard that rewrites
  a sharp message before you send it.
- [Dawning](https://apps.apple.com/us/app/id6792035133) — dream diary that
  turns a week of entries into one map.

# <Project> — session bootstrap context

> A generalized version of the `*_CONTEXT.md` files I start sessions with.
> A filled-in real one sits next to it: `example-ios-app.md`.
>
> Ground rules:
> - the file (or its path) goes into the first message of a new session;
> - the source of truth is `CONTEXT.md` inside the project repo; this file is
>   only a snapshot, and the repo wins on any disagreement;
> - no secrets live here: keys, tokens and credentials stay outside the repo,
>   and the text carries environment variable names and placeholders instead;
> - the "Checked and refuted" section matters more than any other: it stops the
>   agent from walking back into the dead end that already cost a day.

> ⚡ STATUS HEADER (date, time): one or two sentences on what was done last,
> what is blocking now, and where to start this session. Overwritten on every
> meaningful change rather than archived.

## How to start a session

Example first message to the agent:

"Continuing <project>. Repo: `<path>` — read `CONTEXT.md` there in full plus
`<the playbook for this class of task>`. Status: <one line>. Next task: <what
exactly we are doing>."

## Map of materials

Everything the agent should find on its own instead of asking.

| What | Where |
|---|---|
| Code | `<repo path>` = `github.com/<org>/<repo>`, branch `<branch>` |
| MAIN context | `<path>/CONTEXT.md` — read in full, first |
| Playbooks for this area | `<path>` — read before tasks of this class |
| API spec / contract | `<path or backend repo>` |
| Open tickets to other people | `<path>` — what we are waiting on, from whom |
| Design | `<figma file key>`, the relevant canvas / node ids |
| Secrets | environment variable names; the values live outside the repo |

## Identifiers

| What | Value |
|---|---|
| Bundle ID / package name | `<...>` |
| Public store IDs | `<...>` |
| Team / organization | `<TEAM_ID>` |
| API access | key `<KEY_ID>`, issuer `<ISSUER_ID>`, key file outside the repo |
| Subscription products | group, product id, price, introductory offer |
| Environments | `https://<host>` (prod), `https://<host>` (staging) |
| Test devices | model + `<DEVICE_UUID>` |
| Test accounts | role and storefront, no emails or passwords |
| People | roles (owner, designer, backend), no contact details |

## State as of <date>

Three to five paragraphs of prose, not a task list. What is uploaded, where it
lives, what is green, what is red. Every claim verifiable: a build number, a
test count, a resource state from the API, never "works fine".

**WHAT IS BLOCKING NOW.** A separate bold paragraph: the symptom, who owns the
fix, where the ticket is, what is already done on our side, and what will
resolve itself once the fix lands.

**Left to do by hand.** The things the API or the agent cannot do and a human
does in the UI.

## Breakdown of the main problem (read first)

For long investigations, a dedicated section with the chronology: symptom, the
previous session's false diagnosis, the real cause, the fix, and how it was
verified. Do not delete the false diagnosis; it explains why the obvious
hypothesis is wrong.

## Checked and REFUTED (do not spend time again)

A numbered list of hypotheses already tested and found false, each with its
proof: a link to official documentation, a support answer, a forum thread, an
API error code. The most valuable section in the file.

1. **"<hypothesis>"** — no, because <proof>.
2. **"<hypothesis>"** — impossible: `<endpoint>` → `<error code>`.

## Comparison with a working project

When something fails in a new project and works in an old one, a
resource-by-resource table finds the cause faster than any checklist.

| | New | Working A | Working B |
|---|---|---|---|
| `<resource>` | `<state>` | `<state>` | `<state>` |

## Quick commands

Copy-pasteable, with environment variables instead of secrets.

```bash
# backend health
curl -sS "https://$BACKEND_HOST/health"

# tests
<command>

# build and install on device
<command>
```

## Tool gotchas (these save time)

A list of "tool behavior that cost me time", one line each, with the cause and
the workaround. It grows every session.

- `<tool>` `<symptom>` → `<workaround>`.

## Open questions

Who each one is for, what exactly we are asking, and what we do until the answer
arrives.

1. **<who>**: <question>. Until answered: <default decision>.

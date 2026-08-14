# ASC ops: three scripts instead of clicking through App Store Connect

Everything you can do in the App Store Connect web UI you can also do through the
API, and through the API an agent can do it. This is the minimal set that covers
two real operations: bulk edits to introductory offers, and submitting a version
for review.

| File | What it does |
|---|---|
| `jwt.swift` | ES256 JWT for the ASC API via CryptoKit, no dependencies. The token lives 20 minutes |
| `asc_offers.py` | `dump` / `apply --dry-run` / `apply --territory` / `apply` / `verify` for subscription introductory offers |
| `submit_version.py` | create a version → set release notes → attach a build → submit for review, in idempotent stages |

Configuration comes from environment variables only; the values are documented in
each file's header. Apple's `.p8` stays outside the repo (Apple hands it over
once), and `offers_backup.json` is not committed either, since it holds the ids of
every offer.

```bash
export ASC_KEY_ID=... ASC_ISSUER_ID=... ASC_PRIVATE_KEY=/secure/path/AuthKey_....p8
swift jwt.swift   # access check: prints a token
```

## Safety

Three things worth knowing before running any of this against a live account.

**The printed token is a credential.** `jwt.swift` writes a JWT with full access
to your App Store Connect account to stdout, valid for 20 minutes. Capture it in
a shell variable; never redirect it to a file, a log, or a bug report. The `.p8`
that signs it cannot be re-downloaded from Apple, only revoked and replaced.

**`apply` is destructive by design.** An introductory offer has no PATCH, so the
script issues DELETE and then POST. If it dies between the two, that territory is
left without an introductory offer until a rerun fixes it, which means new users
there see no trial. Run `dump` first, and rerun `apply` after any failure rather
than leaving it half-done.

**Requests are pinned to Apple's host.** Pagination follows `links.next` from the
response body, so `call()` refuses to send the bearer token anywhere other than
`https://api.appstoreconnect.apple.com`. Keep that check if you extend the
script.

## Case: trial from 7 days to 3, across 350 offers

The task read as one line in the backlog: "cut the free trial from a week to three
days". In ASC that is 350 separate objects — two products (annual and monthly) ×
175 territories — and an introductory offer has **no PATCH**. The only path is to
delete the offer and create a new one with a different duration. By hand that is
350 pairs of actions in a web UI, where by click 200 you no longer remember where
you stopped.

The script does it in one run, but the order matters more than the speed:

1. **`dump`** — a snapshot of all 350 offers into `offers_backup.json`: id,
   territory, duration, mode, dates. This is the only way back: after a DELETE the
   old object cannot be restored.
2. **`apply --dry-run`** — prints exactly what would change and how many. This is
   where a config mistake surfaces: wrong product, wrong target duration, extra
   territories.
3. **`apply --territory USA`** — a pilot on one territory. Check in ASC and in
   sandbox that the offer looks right, and only then go wide.
4. **`apply`** — the full run. It rewrites only offers whose duration differs from
   the target, so a rerun after a failure continues where it stopped instead of
   breaking what already worked. Progress every 25 items; failed territories are
   collected and printed at the end with their error codes, so one network blip
   does not kill the run.
5. **`verify`** — re-reads the offers from scratch and prints the duration
   distribution. `OK` only when all 350 are in the target state. A script's report
   about its own work does not count as verification; the check has to be an
   independent read.

Gotchas that break a run:

- a JWT lives 20 minutes and a full pass takes longer, so the token is regenerated
  every 10 minutes (`bearer()` in `asc_offers.py`);
- ASC returns 429 and 5xx regularly: retry with exponential backoff, and never
  retry a 4xx, which means the request itself is wrong;
- the creation order for a subscription is strict: availability → price → offers.
  An offer in a territory with no price gives 409;
- always call the ASC API with `curl -g`, otherwise the square brackets in
  `filter[territory]` break the URL.

## Case: submitting a version

`submit_version.py` is split into four stages, because a failure in the third one
must not leave a half-submitted version. Every stage first looks for what it is
about to create: a rerun does not create a second version 1.0.5 and does not open
a second reviewSubmission.

What the API cannot do, and what stays with the human: the "In-App Purchases and
Subscriptions" section on the version page, App Privacy labels, the age
questionnaire. An app's first subscription goes to review only together with the
version, and if you do not attach it in the UI, the version flies without it and
the submission has to be cancelled and rebuilt. The check after submitting:
`GET /v1/subscriptions/{id}` must show `WAITING_FOR_REVIEW`.

The full breakdown of subscription configuration and sandbox behavior is in
`../../playbooks/SUBSCRIPTIONS_LESSONS.md`.

# Example project — session bootstrap context

> A real `CONTEXT.md` from an iOS app mid-release (snapshot of 2026-07-29),
> anonymized and translated. The product, its repository, its identifiers, its
> internal documents and its component names are replaced with neutral ones; the
> technical substance, the numbers and the chronology are untouched.
>
> Why this file exists at all: the agent starts from zero every session. One
> document dropped into the first message saves half an hour of digging and,
> more importantly, keeps the agent from walking back into hypotheses that were
> already refuted.

> ⚡ FINAL 2026-07-29 14:12: **VERSION 1.0 + THE SUBSCRIPTION WENT TO REVIEW IN
> ONE SUBMISSION** (build 19, both items WAITING_FOR_REVIEW — verified via the
> API). The first submission went out WITHOUT the subscription; we cancelled and
> rebuilt it (breakdown under "1.0 SUBMISSION — FINAL" in the repo's
> CONTEXT.md). Analytics confirmed in Amplitude. Next session: review state,
> events from the first users.

> Snapshot of DAY 2026-07-28 (the catalogue ARRIVED, the purchase goes through
> StoreKit; the last blocker is the backend not accepting sandbox). The live
> source of truth is `CONTEXT.md` in the repo; if they disagree, trust the repo.

## How to start a session

Example first message:
"Continuing <project>. Repo: `<repo path>` — read `CONTEXT.md` there in full plus
`docs/SUBSCRIPTIONS_LESSONS.md`. Status: the subscription works up to activation
on the backend; waiting on the backend developer for the fixes in
`<notes>/backend-blockers.md` (sandbox verification + review sign-in). After
those: a full purchase smoke test and 1.0 submission prep (screenshots from the
designer, attach the build and the subscription to the version)."

## Map of materials

| What | Where |
|---|---|
| Code | `<repo path>` = `github.com/<org>/<repo>`, branch `main` |
| MAIN context | `<repo path>/CONTEXT.md` — read in full, first |
| Subscriptions playbook (lessons learned) | `docs/SUBSCRIPTIONS_LESSONS.md` in the repo — read before setting up IAP in ANY new project |
| Ticket to backend: submission blockers | `<notes>/backend-blockers.md` — sandbox verification ("invalid environment") + review sign-in |
| API v2 spec | `<notes>/backend-spec.md` (kept outside the repo — owner's call) |
| Backend contract | `docs/API.md` in the backend repo |
| Ticket to backend: week history | `<notes>/map-history-api-request.md` |
| Figma | file `<figma-file-key>`, design canvas `418:2382` |
| Figma token for asset export | `<path to a token file outside the repo, chmod 600>`. ⚠️ The token was once pasted into a chat — reissue it; on 403 ask for a new one |
| Working subscriptions to compare against | context files for two earlier apps of ours, kept next to this one |

## Identifiers

| What | Value |
|---|---|
| Bundle ID | `com.example.app` |
| Apple App ID | `<APP_ID>` |
| Team | `<TEAM_ID>` |
| ASC API | key `<ASC_KEY_ID>` (App Manager role), `.p8` outside the repo, issuer `<ASC_ISSUER_ID>` |
| Subscription | group "Premium"; product `com.example.app.yearly`, $39.99/year, intro FREE_TRIAL 2 weeks |
| Backend | `https://<backend-host>` (`/v1`) |
| TestFlight | group "Testers" `<group-id>`, hasAccessToAllBuilds (do NOT attach builds manually — 422) |
| Test device | a physical iPhone, devicectl id `<DEVICE_UUID>` |
| Sandbox testers | one account on the USA storefront. A second account was deleted (only the web can delete: the API allows GET/UPDATE only) |
| People | owner, designer, backend developer |

## State as of 2026-07-28

TestFlight has build **0.4.0 (15)**: everything from build 14 plus the
designer's fixes from the 28th (transparent login inputs, tags above the title,
and the date in text/secondary on the entry page) plus StoreKit code brought to
Apple's canon. All of it is in `main` and pushed.

**SUBSCRIPTION: the catalogue works, the purchase goes through StoreKit.** The
two-day empty-catalogue saga is closed (two causes, breakdown below and in
`docs/SUBSCRIPTIONS_LESSONS.md` — the playbook for future apps).

**LAST BLOCKER — BACKEND: "invalid environment"** when activating a purchase
on the entitlements endpoint: the backend verifies production only, while
TestFlight and Apple's reviewers are always sandbox. Ticket with a reproduction
and the fix pattern: `<notes>/backend-blockers.md` (it also holds the second
submission blocker: sign-in for the review demo account). The client is ready: a
failed activation does not finish the transaction, so once the backend is fixed
it will arrive on its own via `Transaction.updates`.

**The 1.0 version page in ASC was filled in via the API on the 28th**:
description, keywords, supportUrl, subtitle, privacyPolicyUrl, review contact,
and demo-account details for review.

**Evening of the 28th (agent session): ASC prep finished via the API.** Build 15
is VALID and ATTACHED to version 1.0 (PATCH relationships/build — the API can do
it). Screenshots were ALREADY uploaded (APP_IPHONE_67, 7 of them, COMPLETE).
Copyright was empty and got filled in. Verified: appInfo localization, review
detail, subscription READY_TO_SUBMIT, legal links 200.

**Night of the 28th: both backend blockers CLOSED.** Verification now handles
both environments per Apple's pattern (production first, sandbox fallback on
4040010) and a real purchase arrived; review sign-in works, and the ASC review
details were corrected via the API. Weekly-map history is wired into the client
and covered by tests (65 green); 🛒/🎤 prints are Debug-only. The history smoke
test passed; build 16 uploaded and attached to version 1.0.

**Analytics done on the 29th** (decision: ships in 1.0, SKAN-only, no ATT): 19
funnel events plus Amplitude and AppsFlyer, `appsflyer_id` in auth, user content
never leaves the device; 72 tests green. The first Amplitude key turned out to
belong to another app of ours (smoke events went to the wrong project, though the
chain was confirmed end to end); build 18 with the correct key is uploaded, VALID
and attached to version 1.0.

Left to do by hand: App Privacy labels in the ASC UI (age questionnaire ✅) →
Add for Review (the subscription attaches at that step; there is no section for
it on the version page, which is normal in the new flow). After submitting,
check via the API that the subscription is WAITING_FOR_REVIEW, and check
Amplitude for events after a walk through build 18.

A separate oddity on the Debug path (not a blocker, but unexplained): under the
sandbox account the purchase hits "this account is not allowed to make in-app
purchases". The tester is clean per the API (USA, `interruptPurchases=false`).
Candidates: Screen Time → In-App Purchases (the device already has one stuck
restriction), a sandbox account that is not logged in, or the tester's date of
birth (18+, visible only in the ASC UI).

---

# THE MAIN THING: subscription problem breakdown (read first)

## RESOLUTION: both causes fixed, the catalogue arrived on the morning of the 28th

The product is served in sandbox (~12–16 h after the second fix), the paywall
reaches the system purchase sheet, and the purchase completes. The chronology of
both causes is below; the full playbook is `docs/SUBSCRIPTIONS_LESSONS.md`.

## SECOND cause — found and fixed on the evening of the 27th

**The APP itself had neither a price nor availability.** Comparing app records
through the ASC API: for two working apps on the same account the resources
exist, while for this one `GET /v1/apps/<APP_ID>/appAvailabilityV2` and
`GET /v1/apps/<APP_ID>/appPriceSchedule` returned **404** ("There is no resource
of type 'appAvailabilities'") — the Pricing and Availability page had never been
saved. The working apps had gone through Prepare for Submission, where ASC forces
you to fill it in before submitting. The StoreKit catalogue is built per (app,
storefront) pair, so an app without availability has no catalogue in ANY
storefront and `Product.products` returns 0 without an error. **TN3186 says
NOTHING about this** — you can pass the entire checklist and never find the
cause. It only shows up by comparing against a working app via the API.

The fix via the API (verified with follow-up GETs):
- `POST /v1/appPriceSchedules` — app price **Free** (price point `p=10000`,
  $0.00), baseTerritory USA, same as the working app;
- `POST /v2/appAvailabilities` — **175 territories** `available=true`,
  `availableInNewTerritories=true` (mirroring the subscription's availability);
  USA confirmed, contentStatuses `AVAILABLE_FOR_SALE_UNRELEASED_APP` (normal for
  an unreleased app).

Propagation: TN3186 promises up to an hour; in practice the product arrived in
~12–16 h (a probe an hour after the fix still returned 0, which is normal). Do
not change configuration while waiting: every change restarts propagation. Side
note: on 26 July Apple had an official "In-App Purchases & Sandbox" incident.
Plan B (a control product ID / Business-tail products / clean reinstall / DTS)
was NOT needed; the recipe is kept in `docs/SUBSCRIPTIONS_LESSONS.md`.

## The code was brought to Apple's canon (evening of the 27th)

Based on research into the canon (SKDemo, StoreKit 2 docs, WWDC 21/23); app
tests 61 + design-package tests 80, all green:
- the catalogue loads ONCE at startup and is cached
  (`EntitlementsService.loadProducts`); the retry happens on purchase, since
  Apple does not recommend automatic retries with backoff;
- self-repair: in `refresh()`, if the backend does not grant full access but
  `Transaction.currentEntitlements` holds a live verified subscription, the JWS
  is re-activated on the backend (the reinstall case, or an activation the
  backend missed);
- paywall prices come from `Product.price`/`priceFormatStyle` through a new
  `PaywallPricing` type (all 4 places: onboarding paywall, map gate, mini
  paywall, timeline bullet; before the catalogue loads, the fallback is $39.99).
  In the design package, `priceCaption`/`bullets` are parameterized with the
  previous defaults, so the snapshots are untouched;
- strict `finish()` only after backend activation is kept (the lesson from an
  earlier app: 45 lost transactions; deliberately stricter than Apple's sample).

## FIRST cause (`MISSING_METADATA`) — fixed on the afternoon of the 27th

The subscription sat in `MISSING_METADATA` for two days, and the previous
session's diagnosis was "waiting for Apple's catalogue to propagate". The real
cause: **the price existed for USA only, while availability covered 175
territories.** ASC requires a price in EVERY available territory, and creating a
product through the API does not equalize prices automatically (in the web UI a
checkbox does it, which is why the UI looked complete).

The fix: take the equalizations of the US price point
(`GET /v1/subscriptionPricePoints/{ppId}/equalizations` → 174 of them) and create
`subscriptionPrices` for all remaining territories → `prices total = 175`, and
the state went from **`MISSING_METADATA` to `READY_TO_SUBMIT`**.

⚠️ LESSON ×2: when creating an app or an IAP through the ASC API, always check
what the web UI does implicitly: (a) prices for every availability territory via
equalizations (order: availability → price → offers, otherwise 409);
(b) the app's own `appPriceSchedule` + `appAvailability`.

## Apple's official checklist passed IN FULL

Source: **TN3186 "Troubleshooting In-App Purchases availability in the sandbox"**
(developer.apple.com/documentation/technotes/tn3186-…, published 2025-04-29).
The page text is easiest to fetch as JSON:
`https://developer.apple.com/tutorials/data/documentation/technotes/tn3186-troubleshooting-in-app-purchases-availability-in-the-sandbox.json`
(WebFetch returns an empty page — it is JS-rendered).

| TN3186 item | Status |
|---|---|
| Product ID matches ASC | ✅ `com.example.app.yearly` |
| Price is set | ✅ 175 territories |
| Subscription localization | ✅ en-US (name + description) |
| Subscription GROUP localization | ✅ en-US "Premium" |
| Bundle ID registered and matching | ✅ |
| `IN_APP_PURCHASE` capability on the bundle ID | ✅ verified via the API |
| NOT a wildcard App ID | ✅ explicit `<TEAM_ID>.com.example.app` |
| Valid certificate/profile | ✅ profile valid until 2027-07 |
| No active StoreKit config in the project | ✅ (a local `App.storekit` was created and DELETED — an active config overrides sandbox, a common cause of an empty list) |
| Paid Apps Agreement `Active` | ✅ |
| Bank Accounts `Active` | ✅ |
| Tax Forms `Active` | ✅ |

⚠️ TN3186 states plainly that IAP changes appear in sandbox **within an hour**.
But it has no item about the APP's Pricing and Availability — see "SECOND cause"
above.

## Hypotheses CHECKED and REFUTED (do not spend time again)

1. **"The subscription has to be submitted for review"** — NO. An Apple DTS
   engineer's answer (5 independent threads): "Testing In-App Purchase in the
   Apple sandbox environment doesn't require you submit your In-App Purchases for
   review" (forums/thread/820656 and others). Uploading a binary is not required
   either (official doc "Testing In-App Purchases with sandbox").
2. **"We'll submit the subscription for review separately via the API"** —
   IMPOSSIBLE: `POST /v1/subscriptionSubmissions` → **409
   `STATE_ERROR.INVALID_REQUEST_ENTITY_STATE_INVALID`**. An app's first
   subscription goes to review only together with an app version.
3. **The "In-App Purchases and Subscriptions" section on the version page** —
   affects ONLY review (what gets reviewed with the version), not sandbox
   (forums/thread/786394 + ASC Help). The "attach it to version 1.0" hypothesis
   is closed.
4. **Billing Grace Period** — unrelated to product availability.
5. **Storefront/environment** — fine: log shows `🛒 storefront=USA id=143441`,
   `env=Sandbox`. ⚠️ When the sandbox account is not logged in, the storefront
   falls back to the device's main Apple ID, and if that account sits in a
   storefront where Apple does not process payments, the product never appears.
   Before any check, confirm `storefront=USA` in the log.
6. **It is not the build or the signature** — Debug (devicectl) and TestFlight 14
   gave the same result (though the TestFlight check is invalid anyway because of
   the main Apple ID's storefront, see above).
7. **The SUBSCRIPTION's availability does not affect sandbox** — sandbox ignores
   a product's territory availability (forums/thread/808435), so our 175
   subscription territories were never the cause.

## Comparison with working projects on the same ASC account

Taken through the ASC API on the 27th. Both comparison apps have working
subscriptions.

| | This app | Working app A | Working app B |
|---|---|---|---|
| subscription state | **`READY_TO_SUBMIT`** | `APPROVED` | `WAITING_FOR_REVIEW` |
| subscription prices | 175 | 175 | 175 |
| territories | 175 | 175 | 175 |
| subscription localizations | 1 | 1 | 1 |
| group localization | ✅ | ✅ | ✅ |
| review screenshot | `COMPLETE` | `COMPLETE` | `COMPLETE` |
| intro offers | 175 | 175 | 175 |
| **appPriceSchedule** | was **404** → created Free/USA | USA, Free | USA |
| **appAvailability** | was **404** → created, 175 terr. | ✅ | ✅ |
| app version | 1.0 `PREPARE_FOR_SUBMISSION` | 1.0.4 `READY_FOR_SALE` | 1.0 `REJECTED` (was submitted) |

## Diagnostics in code

The catalogue loads at app startup (`EntitlementsService.loadProducts`), so check
product availability by relaunching, without tapping the paywall:
`🛒 storefront=… / 🛒 env=… / 🛒 catalogue returned N`

```bash
# Debug build console (the phone must be UNLOCKED, otherwise Locked)
xcrun devicectl device process launch --console --terminate-existing \
  --device "$DEVICE_UUID" com.example.app
```
⚠️ You cannot attach a console to a TestFlight/Release build (no get-task-allow).
⚠️ Write devicectl output STRAIGHT to a file (`> file 2>&1`), never through a
pipe with head/grep — buffering eats the output.

The temporary `🛒`/`🎤` prints get removed in B4 (error states); `loadProducts`
itself stays (that is the canon).

## Another bug found — already fixed on the 27th

From an earlier app of ours: there, the `Transaction.updates` listener finished
the transaction ALWAYS, even when the backend answered 502/400 → **45 lost
transactions over 12 weeks** (money charged, no subscription, nothing left to
retry, since `finish()` removes the transaction from the queue forever). We had
the same code (`try?` + `finish()`). Fixed: `finish()` only after a successful
activation; on error the transaction stays in the queue and comes back on the
next launch. `revocationDate` (a refund) is handled separately: finish it and
refresh entitlements, otherwise such a transaction hangs forever.

⚠️ Backend ticket (open): two-environment verification (production with a
sandbox fallback) — Apple's reviewers purchase in sandbox. The official pattern
is prod endpoint first, then retry in sandbox on error 4040010.
⚠️ Check ASSN v2 early: while `subscriptionStatusUrl` and
`subscriptionStatusUrlForSandbox` are `null`, a backend learns nothing about
renewals, cancellations or refunds, so a refunded user keeps access until
someone notices. Both URLs go in through the ASC API once the backend exposes a
webhook. (V1 is officially deprecated, so go straight to V2.)

---

# Design batch from 2026-07-27 — DONE, awaiting acceptance

All in `main`, in build 14. Design-package snapshots: 80 tests; app tests: 61
(57 plus 4 new ones for PaywallPricing), all green.

- **`WeekSwitcher`** (Figma 818:2598): the week period in `ui/label-sm`,
  centered, 32×32 chevrons, the unavailable direction dims to `text/disabled`.
  The chevron is drawn as a `Path` along the mockup's contour (`M19 9 L13 16 L19
  23`, 1.5 round) — no SF Symbols weight has that stroke at height 14.
- **`MapListRow`** (848:3449) + **`MapListingScreen`** (846:3249): a list screen
  with a Close button; rows are "period / N ENTRIES / one-line insight with
  truncation / up to 3 tags", divider `surface/disabled`. Tags reuse the existing
  tag component (the color matched down to token `#81B4F5`). The entry count is
  OPTIONAL: for a finished map the backend does not return it, and "0 ENTRIES"
  would be a lie.
- **`MapScreen`** (778:2464 / 838:3097): a listing button in the header
  (`list.bullet` on a white circle), and the switcher under the title INSTEAD of
  the old period line. The 44pt header height is only added together with the
  button, so empty/in-progress states do not shift.
- **The card at the bottom of a finished map is now "question of the week"**
  (838:3107) instead of an observation: `MapPhase.ready` got `weeklyQuestion`, fed
  by `weekly_question` from the backend; the observation stays as a fallback.
- **`AboutMethodScreen`** (825:2596): hero 350×200 (hero radius 32), three blocks
  of `heading/h2` + `body/md`, spacing 40/16. It replaced the "coming soon" stub
  in Account → ABOUT (part C3 closed).

**Exporting assets from Figma:** the MCP `get_screenshot` does NOT upscale
vectors above their natural size (the hero came out at 1x only), while the
project keeps assets at 3x. The path that works is the REST API:
`GET https://api.figma.com/v1/images/<fileKey>?ids=<node>&format=png&scale=3`
with the `X-Figma-Token` header (read the token from a file outside the repo),
then download the returned URL. That is how the 1050×600 hero was produced.

**External blocker:** week history does not exist on the backend — the weekly-map
endpoint returns the current week only. So the switcher never has neighbours
(both chevrons dimmed) and the listing holds exactly one map. Ticket with the two
endpoints needed: `<notes>/map-history-api-request.md`.

**The subscription gate on history** (owner's decision on the 27th: listing and
switching are subscriber features) enforces itself: without full access you never
reach the map screen, since gate 2 sits above it.

**New questions for the designer** (recorded in CONTEXT.md as #14/#15): whether
to show the observation when the backend returns both an observation and a
question of the week, and what a tap on a listing row should open once history
exists.

---

# Quick commands

```bash
# is the backend alive?
curl -sS "https://$BACKEND_HOST/health"

# tests
cd DesignKit && xcodebuild -scheme DesignKit -destination 'platform=iOS Simulator,name=iPhone 17 Pro' test
cd App && xcodebuild -project App.xcodeproj -scheme App -destination 'platform=iOS Simulator,name=iPhone 17 Pro' test

# build onto the device (generic + devicectl: a concrete destination fails if the
# device has not mounted the developer disk image)
cd App && xcodegen generate
xcodebuild -project App.xcodeproj -scheme App -destination 'generic/platform=iOS' \
  -allowProvisioningUpdates -derivedDataPath /tmp/dd build
xcrun devicectl device install app --device "$DEVICE_UUID" \
  /tmp/dd/Build/Products/Debug-iphoneos/App.app

# TestFlight (bump CURRENT_PROJECT_VERSION in project.yml!)
xcodebuild ... -configuration Release -archivePath build/N.xcarchive archive -allowProvisioningUpdates
xcodebuild -exportArchive -archivePath build/N.xcarchive \
  -exportOptionsPlist build/ExportOptions.plist -exportPath build/exportN -allowProvisioningUpdates
rm -rf build/N.xcarchive build/exportN   # disk space!

# ASC API: the JWT generator (CryptoKit ES256) is tools/asc/jwt.swift; key id and
# issuer come from the environment and the .p8 lives outside the repo.
# Then curl -g (square brackets in a URL require -g!)
curl -g -sS -H "Authorization: Bearer $JWT" \
  "https://api.appstoreconnect.apple.com/v1/subscriptions/<subscription-id>"

# app-level configuration check (after the fix both must exist)
curl -g -sS -H "Authorization: Bearer $JWT" \
  "https://api.appstoreconnect.apple.com/v1/apps/<APP_ID>/appAvailabilityV2"
curl -g -sS -H "Authorization: Bearer $JWT" \
  "https://api.appstoreconnect.apple.com/v1/apps/<APP_ID>/appPriceSchedule"
```

## Tool gotchas (these save time)

- `curl` without `-g` breaks on `filter[territory]` — "bad range in URL".
- macOS has no `timeout`; use background jobs to wait.
- `grep`/`head` in a pipe buffer the output — when reading a live console, write
  all stdout to a file (`> file 2>&1`) and filter the file afterwards.
- Writing to some directories with the Edit/Write tools, and reading via `cp`,
  gives EPERM (TCC on macOS) — write through a bash redirect (`cat > file`) and
  assemble the content in the scratchpad.
- `devicectl … process launch` fails with `Locked` if the iPhone is locked.
- Building with `-destination 'platform=iOS,id=…'` can fail with "developer disk
  image could not be mounted" — build `generic/platform=iOS` and install through
  `devicectl`.
- Homebrew Python (3.14) cannot read plists (`pyexpat` is broken) — use
  `/usr/libexec/PlistBuddy` for provisioning profiles.
- SourceKit diagnostics show false "Cannot find type…" for types from a local
  package outside indexing — verify with `xcodebuild`.
- An ASC JWT lives ≤20 minutes; regenerate on `NOT_AUTHORIZED`.
- `limit[territoryAvailabilities]` maxes out at 50, and that response does not
  return `links.next` — take the total from `meta.paging.total`.

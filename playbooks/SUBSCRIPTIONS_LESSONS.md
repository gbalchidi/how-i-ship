# App Store subscriptions: lessons learned

> Learned the hard way on one of our apps, 2026-07-26…28 (two days of an empty
> catalogue). This is the playbook for every app that follows. Anonymized and
> translated copy of `docs/SUBSCRIPTIONS_LESSONS.md` from the app repo: key paths
> and demo-account credentials are replaced with placeholders.
> The chronology of the same investigation is in `../context/example-ios-app.md`.

## 1. Why `Product.products` returns nothing (and says nothing)

`Product.products(for:)` does NOT throw when a product is missing; it returns an
empty array. Catalogue configuration lives at TWO levels, and either one can be
broken:

**Product level (the subscription):**
- A price must exist in EVERY availability territory. When you create the
  product through the ASC API, price equalization does NOT happen automatically
  (in the web UI a checkbox does it). A product with incomplete prices sits in
  `MISSING_METADATA`, is invisible to StoreKit, and the ASC UI looks complete.
  Fix: equalizations → subscriptionPrices for all territories. Creation order:
  availability → price → offers (otherwise 409).
- Localizations are required for both the product AND the subscription group.
- The `READY_TO_SUBMIT` state is ENOUGH for sandbox: submitting for review is not
  required (confirmed by DTS, forums/thread/820656), and uploading a binary is not
  required either (doc "Testing In-App Purchases with sandbox").

**App level (the app record) — THIS IS NOT IN TN3186:**
- The app must have an `appPriceSchedule` (a price, Free for freemium) and an
  `appAvailability` (territories). If the Pricing and Availability page has never
  been saved (the app record was created through the API, or nobody got to that
  page), NEITHER resource exists, and the app's catalogue is empty in EVERY
  storefront even with a perfectly configured subscription.
- Apps that went through Prepare for Submission are safe: ASC forces the page to
  be filled in before submitting. The ones that get caught are NEW apps still in
  development.
- Diagnosis: both GETs must return data, not 404:
  `GET /v1/apps/{id}/appAvailabilityV2`
  `GET /v1/apps/{id}/appPriceSchedule`
- Fix via the API: `POST /v1/appPriceSchedules` (price point Free `p=10000`,
  baseTerritory USA) + `POST /v2/appAvailabilities` (every territory from
  `GET /v1/territories`, available=true).

**Propagation:** TN3186 promises ≤1 hour; forum experience for new products says
24–48 h happens. In our case, after the app-level fix, the product arrived in
~12–16 hours. Do not change configuration while waiting: every change restarts
propagation. Check Apple's status page too: on 2026-07-26 there was an official
"In-App Purchases & Sandbox" incident.

**The main diagnostic move:** compare app records through the ASC API against a
working app on the same account, resource by resource. That is how the second
cause was found after TN3186 had been passed in full.

## 2. Sandbox testing rules (so you stop chasing ghosts)

- **TestFlight uses the device's MAIN Apple ID** (not the account from
  Settings → Developer). If the main account belongs to a storefront where Apple
  does not process payments, the product will never appear, and the check
  proves nothing. A Debug build plus a sandbox account on the right storefront
  (USA) is the only honest check.
- **Always log the storefront and the environment** when probing the catalogue:
  `Storefront.current` + `AppTransaction.shared.environment`. An empty catalogue
  without those is uninterpretable. Probe at app startup, not by tapping the
  paywall.
- An active `.storekit` config in the scheme overrides sandbox; for sandbox tests
  it must not be in the project.
- Sandbox does not apply a PRODUCT's territory availability (it serves
  everything), but the app's catalogue is built from app availability.
- "Purchases are not allowed" with a live catalogue is NOT an ASC configuration
  problem: check Screen Time → Content & Privacy → In-App Purchases on the
  device, that the sandbox account is signed in (Settings → Developer), and the
  tester in ASC (territory, date of birth 18+, `interruptPurchases`, visible via
  `GET /v2/sandboxTesters`).
- Write devicectl console output straight to a file, not through a pipe
  (buffering eats it).

## 3. StoreKit 2 canon in code (per SKDemo/docs/WWDC, checked 2026-07)

Startup order: the `Transaction.updates` listener FIRST (before UI) →
`Transaction.unfinished`/`currentEntitlements` → load the catalogue once and
cache it.

- **`finish()` only after access is granted.** A transaction finished before a
  successful activation on the backend is the user's money gone (in one of our
  apps 45 transactions burned this way over 12 weeks: the listener did
  `try? activate` plus an unconditional `finish()`). An unfinished transaction
  comes back through `Transaction.updates` on the next launch.
- **Handle `revocationDate` separately**: always finish a refund, otherwise it
  sits in the queue forever.
- **Self-repair**: at startup, if the backend grants no access but
  `currentEntitlements` holds a verified subscription, re-activate its JWS on the
  backend (the reinstall case: StoreKit returns transactions immediately, without
  `AppStore.sync()`).
- **`AppStore.sync()` only on an explicit Restore tap** (it shows a system dialog).
- **Paywall prices only from `Product.price`/`priceFormatStyle`**, never
  hardcoded: 175 storefronts means 175 currencies. A fallback string is fine
  until the catalogue loads.
- **Apple does not recommend catalogue-load retries with backoff** (SKDemo does
  not retry). Retrying on a user action is enough.
- **Backend**: verify the JWS with the App Store Server Library; try production
  first and fall back to sandbox on 4040010 (Apple's reviewers purchase in
  sandbox!); use ASSN v2 (V1 is deprecated) for renewals, cancellations and
  refunds. The URLs go into ASC (`subscriptionStatusUrl` and `...ForSandbox`);
  without them the backend is blind after the first purchase.

## 4. ASC API: recipes and gotchas

- An ES256 JWT lives ≤20 minutes; the key id, issuer id and the path to the `.p8`
  come from the environment, and the key file stays outside the repo. Generator:
  `tools/asc/jwt.swift` in this repo. `curl -g` is mandatory (brackets in
  `filter[...]`).
- Full checklist for creating a subscription via the API: group → group
  localization → product → localization → review screenshot → availability →
  USA price → equalizations → prices for all territories → introductory offers.
  Verify: `state = READY_TO_SUBMIT`, `prices total = territories`.
- App record: `appPriceSchedule` + `appAvailabilities` (see section 1).
- Version metadata goes in through the API: appStoreVersionLocalizations
  (description/keywords/supportUrl), appInfoLocalizations
  (subtitle/privacyPolicyUrl), appStoreReviewDetails (contact, demo account,
  notes). NOT through the API: the "In-App Purchases and Subscriptions" section
  on the version page (UI only; an app's first subscription goes to review ONLY
  together with the version), the age questionnaire (partly), and screenshots
  (possible, but tedious).
- Review sign-in for apps with OTP: a dedicated `<review-account>` with a fixed
  code on the backend. The login and the code live in ASC review details and in
  the backend's secrets, never in the repo. Treat it as a production credential,
  because that is what it is: bind the fixed code to that one account, rate-limit
  the endpoint, and rotate or switch it off after approval. A permanent static
  code on a live login is an open door, and "nobody knows the address" is not a
  control.
- `limit[territoryAvailabilities]` ≤ 50; take the total from `meta.paging.total`.

## 5. Toward a shared payments module

What actually repeats from project to project and belongs in a module:

1. **Client (Swift package)**: the service with the canon from section 3 —
   listener, finish policy, self-repair, catalogue cache, paywall prices; an
   `EntitlementsService` protocol with a mock, plus a `PaywallPricing` type that
   feeds prices to every paywall.
2. **Backend contract**: `POST /entitlements/appstore` (JWS) + `GET /entitlements`
   + an ASSN v2 webhook + prod/sandbox fallback — identical for every app.
3. **ASC scripts**: JWT generator, "create a subscription correctly", and "check
   the catalogue" (every GET from sections 1 and 4 in one run). These used to be
   rewritten from scratch each time; now they live in `tools/asc/`.
4. **Launch checklist** (before the first submission): the catalogue is served in
   sandbox → the purchase completes on a Debug build with a sandbox account →
   activation on the backend → access survives a restart → Restore works →
   ASSN v2 is configured → the review demo account still works.

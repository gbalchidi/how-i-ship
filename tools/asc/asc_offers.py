#!/usr/bin/env python3
"""Dump / rewrite subscription introductory offers via the App Store Connect API.

Usage:
    python3 asc_offers.py dump            # snapshot every offer to offers_backup.json
    python3 asc_offers.py apply --dry-run # show what would change
    python3 asc_offers.py apply --territory USA   # pilot on one territory
    python3 asc_offers.py apply           # full rewrite, all territories
    python3 asc_offers.py verify          # re-list and report durations

Configuration comes from the environment; no identifiers are hardcoded:

    export ASC_SUBSCRIPTIONS='{"annual": "<annual-sub-id>", "monthly": "<monthly-sub-id>"}'
    export ASC_OFFER_DURATION=THREE_DAYS   # ONE_DAY|THREE_DAYS|ONE_WEEK|TWO_WEEKS|ONE_MONTH|...
    export ASC_KEY_ID=... ASC_ISSUER_ID=... ASC_PRIVATE_KEY=...   # see jwt.swift

There is no update endpoint for introductory offers: an offer is deleted and
recreated. Run `dump` first — offers_backup.json is the only way back.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API_HOST = "api.appstoreconnect.apple.com"
BASE = f"https://{API_HOST}/v1"
SCRATCH = os.path.dirname(os.path.abspath(__file__))
TARGET_DURATION = os.environ.get("ASC_OFFER_DURATION", "THREE_DAYS")


def subscriptions() -> dict:
    """Read lazily: submit_version.py imports only call() from this module."""
    try:
        return json.loads(os.environ["ASC_SUBSCRIPTIONS"])
    except KeyError:
        sys.exit('ASC_SUBSCRIPTIONS is not set: {"annual": "<id>", "monthly": "<id>"}')
    except json.JSONDecodeError as e:
        sys.exit(f"ASC_SUBSCRIPTIONS is not valid JSON: {e}")


_bearer = {"value": None, "at": 0}


def bearer() -> str:
    """JWTs live 20 minutes; refresh every 10 to stay clear of the edge."""
    if _bearer["value"] is None or time.time() - _bearer["at"] > 600:
        out = subprocess.run(
            ["swift", f"{SCRATCH}/jwt.swift"], capture_output=True, text=True, check=True
        )
        _bearer["value"] = out.stdout.strip()
        _bearer["at"] = time.time()
    return _bearer["value"]


def call(method: str, path: str, body=None, retries: int = 3):
    url = path if path.startswith("http") else f"{BASE}{path}"
    # Pagination follows links.next from the response body. Pin the host so a
    # tampered or mistyped link can never receive the bearer token.
    parts = urllib.parse.urlsplit(url)
    if parts.scheme != "https" or parts.hostname != API_HOST:
        raise RuntimeError(f"refusing to send credentials to {parts.geturl()!r}")
    for attempt in range(retries):
        req = urllib.request.Request(url, method=method)
        req.add_header("Authorization", f"Bearer {bearer()}")
        data = None
        if body is not None:
            req.add_header("Content-Type", "application/json")
            data = json.dumps(body).encode()
        try:
            with urllib.request.urlopen(req, data) as resp:
                raw = resp.read()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            detail = e.read().decode()
            # 429/5xx are transient; 4xx are not worth repeating.
            if e.code in (429, 500, 502, 503) and attempt < retries - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            raise RuntimeError(f"{method} {url} -> {e.code}: {detail}") from None


def fetch_offers(sub_id: str) -> list:
    offers, path = [], f"/subscriptions/{sub_id}/introductoryOffers?include=territory&limit=200"
    while path:
        page = call("GET", path)
        for o in page["data"]:
            terr = (o.get("relationships", {}).get("territory", {}).get("data") or {}).get("id")
            offers.append({
                "id": o["id"],
                "territory": terr,
                "duration": o["attributes"].get("duration"),
                "offerMode": o["attributes"].get("offerMode"),
                "numberOfPeriods": o["attributes"].get("numberOfPeriods"),
                "startDate": o["attributes"].get("startDate"),
                "endDate": o["attributes"].get("endDate"),
            })
        path = page.get("links", {}).get("next")
    return offers


def cmd_dump():
    snapshot = {name: fetch_offers(sid) for name, sid in subscriptions().items()}
    with open(f"{SCRATCH}/offers_backup.json", "w") as f:
        json.dump(snapshot, f, indent=2)
    for name, offers in snapshot.items():
        durations = {}
        for o in offers:
            durations[o["duration"]] = durations.get(o["duration"], 0) + 1
        print(f"{name}: {len(offers)} offers — {durations}")
    print(f"\nsaved to {SCRATCH}/offers_backup.json")


def create_offer(sub_id: str, territory: str) -> dict:
    return call("POST", "/subscriptionIntroductoryOffers", {
        "data": {
            "type": "subscriptionIntroductoryOffers",
            "attributes": {
                "duration": TARGET_DURATION,
                "offerMode": "FREE_TRIAL",
                "numberOfPeriods": 1,
            },
            "relationships": {
                "subscription": {"data": {"type": "subscriptions", "id": sub_id}},
                "territory": {"data": {"type": "territories", "id": territory}},
            },
        }
    })


def cmd_apply(dry_run: bool, only_territory: str | None):
    for name, sub_id in subscriptions().items():
        offers = fetch_offers(sub_id)
        todo = [o for o in offers if o["duration"] != TARGET_DURATION]
        if only_territory:
            todo = [o for o in todo if o["territory"] == only_territory]
        print(f"\n=== {name} ({sub_id}): {len(todo)} to rewrite ===")
        if dry_run:
            for o in todo[:5]:
                print(f"  would replace {o['territory']}: {o['duration']} -> {TARGET_DURATION}")
            if len(todo) > 5:
                print(f"  ... and {len(todo) - 5} more")
            continue
        ok, failed = 0, []
        for o in todo:
            try:
                call("DELETE", f"/subscriptionIntroductoryOffers/{o['id']}")
                create_offer(sub_id, o["territory"])
                ok += 1
                if ok % 25 == 0:
                    print(f"  {ok}/{len(todo)}")
            except RuntimeError as e:
                failed.append((o["territory"], str(e)))
        print(f"  done: {ok} rewritten, {len(failed)} failed")
        for terr, err in failed[:10]:
            print(f"    FAIL {terr}: {err[:160]}")


def cmd_verify():
    for name, sub_id in subscriptions().items():
        offers = fetch_offers(sub_id)
        durations = {}
        for o in offers:
            durations[o["duration"]] = durations.get(o["duration"], 0) + 1
        status = "OK" if set(durations) == {TARGET_DURATION} else "MISMATCH"
        print(f"{name}: {len(offers)} offers — {durations} [{status}]")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "dump"
    if cmd == "dump":
        cmd_dump()
    elif cmd == "apply":
        terr = None
        if "--territory" in sys.argv:
            terr = sys.argv[sys.argv.index("--territory") + 1]
        cmd_apply("--dry-run" in sys.argv, terr)
    elif cmd == "verify":
        cmd_verify()
    else:
        print(__doc__)

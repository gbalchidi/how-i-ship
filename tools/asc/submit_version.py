#!/usr/bin/env python3
"""Create an App Store version, attach a build, submit for review.

Runs in stages so a failure leaves a diagnosable state rather than a half-
submitted version. Every stage is idempotent: it looks for what it would
create before creating it. Stages can be run one by one:

    python3 submit_version.py                      # version notes build submit
    python3 submit_version.py version notes        # stop before touching the build
    python3 submit_version.py submit               # only submit what is already set up

Configuration comes from the environment:

    export ASC_APP_ID=<numeric app id>             # from GET /v1/apps
    export ASC_VERSION=1.0.5
    export ASC_BUILD_ID=<build uuid from GET /v1/builds>   # must be VALID
    export ASC_WHATS_NEW="Bug fixes and performance improvements."
    export ASC_COPYRIGHT="<legal entity>"
    export ASC_KEY_ID=... ASC_ISSUER_ID=... ASC_PRIVATE_KEY=...   # see jwt.swift

Note the asymmetry that costs a resubmit: the first subscription of an app
reaches review only together with an app version, and the "In-App Purchases
and Subscriptions" section of the version page is not exposed by the API.
After this script reports SUBMITTED, check the subscription state with
GET /v1/subscriptions/{id} — if it is still READY_TO_SUBMIT, the version went
without it and has to be cancelled and resubmitted from the UI.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asc_offers import call  # JWT handling + retries


def env(name: str, default: str | None = None) -> str:
    value = os.environ.get(name, default)
    if not value:
        sys.exit(f"{name} is not set")
    return value


APP_ID = env("ASC_APP_ID")
VERSION = env("ASC_VERSION")
WHATS_NEW = env("ASC_WHATS_NEW", "Bug fixes and performance improvements.")


def find_version():
    r = call("GET", f"/apps/{APP_ID}/appStoreVersions?limit=5&filter[versionString]={VERSION}")
    return r["data"][0] if r.get("data") else None


def stage_version():
    existing = find_version()
    if existing:
        print(f"  version {VERSION} already exists: {existing['id']} ({existing['attributes'].get('appStoreState')})")
        return existing["id"]
    r = call("POST", "/appStoreVersions", {
        "data": {
            "type": "appStoreVersions",
            "attributes": {
                "platform": "IOS",
                "versionString": VERSION,
                "releaseType": "AFTER_APPROVAL",
                "copyright": env("ASC_COPYRIGHT"),
            },
            "relationships": {"app": {"data": {"type": "apps", "id": APP_ID}}},
        }
    })
    print(f"  created version {VERSION}: {r['data']['id']}")
    return r["data"]["id"]


def stage_notes(version_id):
    r = call("GET", f"/appStoreVersions/{version_id}/appStoreVersionLocalizations?limit=10")
    for loc in r.get("data", []):
        if loc["attributes"].get("locale") == "en-US":
            call("PATCH", f"/appStoreVersionLocalizations/{loc['id']}", {
                "data": {
                    "type": "appStoreVersionLocalizations",
                    "id": loc["id"],
                    "attributes": {"whatsNew": WHATS_NEW},
                }
            })
            print(f"  updated en-US whatsNew on {loc['id']}")
            return
    r = call("POST", "/appStoreVersionLocalizations", {
        "data": {
            "type": "appStoreVersionLocalizations",
            "attributes": {"locale": "en-US", "whatsNew": WHATS_NEW},
            "relationships": {
                "appStoreVersion": {"data": {"type": "appStoreVersions", "id": version_id}}
            },
        }
    })
    print(f"  created en-US localization: {r['data']['id']}")


def stage_build(version_id):
    build_id = env("ASC_BUILD_ID")
    call("PATCH", f"/appStoreVersions/{version_id}/relationships/build", {
        "data": {"type": "builds", "id": build_id}
    })
    print(f"  attached build {build_id}")


def stage_submit(version_id):
    subs = call("GET", f"/apps/{APP_ID}/reviewSubmissions?limit=10&filter[state]=READY_FOR_REVIEW,WAITING_FOR_REVIEW,IN_REVIEW")
    if subs.get("data"):
        s = subs["data"][0]
        print(f"  submission already open: {s['id']} ({s['attributes'].get('state')})")
        return s["id"]
    r = call("POST", "/reviewSubmissions", {
        "data": {
            "type": "reviewSubmissions",
            "attributes": {"platform": "IOS"},
            "relationships": {"app": {"data": {"type": "apps", "id": APP_ID}}},
        }
    })
    sub_id = r["data"]["id"]
    print(f"  created review submission: {sub_id}")

    call("POST", "/reviewSubmissionItems", {
        "data": {
            "type": "reviewSubmissionItems",
            "relationships": {
                "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": sub_id}},
                "appStoreVersion": {"data": {"type": "appStoreVersions", "id": version_id}},
            },
        }
    })
    print("  added version as submission item")

    r = call("PATCH", f"/reviewSubmissions/{sub_id}", {
        "data": {"type": "reviewSubmissions", "id": sub_id, "attributes": {"submitted": True}}
    })
    print(f"  SUBMITTED — state: {r['data']['attributes'].get('state')}")
    return sub_id


if __name__ == "__main__":
    stages = sys.argv[1:] or ["version", "notes", "build", "submit"]
    vid = None
    if "version" in stages:
        print("[1/4] version")
        vid = stage_version()
    else:
        found = find_version()
        if not found:
            sys.exit(f"version {VERSION} not found — run the version stage first")
        vid = found["id"]
    if "notes" in stages:
        print("[2/4] release notes")
        stage_notes(vid)
    if "build" in stages:
        print("[3/4] build")
        stage_build(vid)
    if "submit" in stages:
        print("[4/4] submit for review")
        stage_submit(vid)
    print("\ndone. version id:", vid)

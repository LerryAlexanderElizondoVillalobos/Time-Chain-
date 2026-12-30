#!/usr/bin/env python3
"""Request a recovery run when no recent Time Chain block exists."""
from __future__ import annotations
import base64
import datetime as dt
import json
import os
import urllib.request

API = "https://api.github.com/repos/LerryAlexanderElizondoVillalobos/Time-Chain-"
WORKFLOW = "build-one-block.yml"
BRANCH = "main"
STALE_AFTER_SECONDS = 420

def api(path: str, token: str, method: str = "GET", payload: dict | None = None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        API + path, data=data, method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "time-chain-schedule-watchdog"
        }
    )
    with urllib.request.urlopen(req, timeout=25) as response:
        body = response.read()
        return response.status, json.loads(body) if body else None

def main() -> int:
    token = os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("GH_TOKEN is required; cannot verify or dispatch recovery.")
    _, listing = api("/contents/chain%20time/blocks?ref=main", token)
    blocks = [item for item in listing or [] if item.get("type") == "file" and item.get("name", "").endswith(".json")]
    stale = True
    if blocks:
        latest = max(blocks, key=lambda item: item["name"])
        _, raw = api("/contents/" + latest["path"].replace(" ", "%20") + "?ref=main", token)
        block = json.loads(base64.b64decode(raw["content"]).decode("utf-8"))
        created = dt.datetime.fromisoformat(block["collection"]["created_at_utc"].replace("Z", "+00:00"))
        age = (dt.datetime.now(dt.timezone.utc) - created).total_seconds()
        print(f"Latest block {block['block'].get('sequence')} age: {age:.0f} seconds.")
        stale = age > STALE_AFTER_SECONDS
    else:
        print("No block file found; bootstrap generation is required.")

    if not stale:
        print("Chain is fresh. No recovery dispatch needed.")
        return 0

    _, runs = api(f"/actions/workflows/{WORKFLOW}/runs?branch={BRANCH}&per_page=10", token)
    active = [
        run for run in runs.get("workflow_runs", [])
        if run.get("status") in {"queued", "in_progress", "waiting", "pending"}
    ]
    if active:
        print("Block workflow already active; skipping duplicate dispatch.")
        return 0

    status, _ = api(f"/actions/workflows/{WORKFLOW}/dispatches", token, "POST", {"ref": BRANCH})
    print(f"Recovery dispatch accepted by GitHub (HTTP {status}).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

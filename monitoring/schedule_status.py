#!/usr/bin/env python3
"""Write a machine-readable heartbeat for Time Chain's five-minute cycle.

This records the actual runner time. The next timestamp is only the next
nominal UTC cron boundary; GitHub Actions does not guarantee exact dispatch.
"""
from __future__ import annotations
import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOCKS = ROOT / "chain time" / "blocks"
STATUS = ROOT / "chain time" / "chain_status.json"
INTERVAL_SECONDS = 300
SCHEDULE_OFFSET_SECONDS = 120

def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)

def iso(value: dt.datetime) -> str:
    return value.astimezone(dt.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def next_nominal_slot(epoch: int) -> dt.datetime:
    next_epoch = (
        ((epoch - SCHEDULE_OFFSET_SECONDS) // INTERVAL_SECONDS + 1)
        * INTERVAL_SECONDS
        + SCHEDULE_OFFSET_SECONDS
    )
    return dt.datetime.fromtimestamp(next_epoch, dt.timezone.utc)

def main() -> None:
    now = utc_now()
    epoch = int(now.timestamp())
    next_slot = next_nominal_slot(epoch)
    block_files = sorted(p for p in BLOCKS.glob("*.json") if p.is_file())
    latest = None
    if block_files:
        data = json.loads(block_files[-1].read_text(encoding="utf-8"))
        latest = {
            "file": block_files[-1].name,
            "sequence": data.get("block", {}).get("sequence"),
            "block_id": data.get("block", {}).get("block_id"),
            "created_at_utc": data.get("collection", {}).get("created_at_utc"),
            "block_hash": data.get("chain_integrity", {}).get("block_hash"),
        }
    payload = {
        "chain": "Time Chain",
        "status_updated_at_utc": iso(now),
        "schedule": {
            "cron": "2-59/5 * * * *",
            "timezone": "UTC",
            "interval_seconds": INTERVAL_SECONDS,
            "next_nominal_slot_utc": iso(next_slot),
            "note": "Nominal cron boundary only; GitHub Actions may start later or skip a scheduled event."
        },
        "latest_block": latest,
        "block_count": len(block_files),
    }
    STATUS.parent.mkdir(parents=True, exist_ok=True)
    STATUS.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

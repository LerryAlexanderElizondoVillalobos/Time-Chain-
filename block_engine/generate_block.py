#!/usr/bin/env python3
"""Create one Time Chain block from enabled public NTP sources.

The script is intentionally one-shot. Scheduling is handled separately by
GitHub Actions. Only registry entries with enabled=true are queried.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import socket
import struct
import time
import uuid

import rfc8785
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "chain time" / "block_template.json"
REGISTRY = ROOT / "time_sources" / "source_registry.json"
SCHEMA = ROOT / "schemas" / "block_schema.json"
BLOCKS = ROOT / "chain time" / "blocks"
NTP_EPOCH = 2_208_988_800
TIMEOUT = 4.0

def utc_now():
    return dt.datetime.now(dt.timezone.utc)

def iso(value):
    return value.astimezone(dt.timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")

def query_ntp(host, port=123):
    """Return parsed NTP response and exact response packet bytes."""
    addr = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_DGRAM)[0][4]
    request = bytearray(48)
    request[0] = 0x23
    t1 = time.time()
    sec = int(t1 + NTP_EPOCH)
    frac = int(((t1 + NTP_EPOCH) - sec) * 2**32)
    originate = struct.pack("!II", sec, frac)
    request[40:48] = originate
    start = time.monotonic()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(TIMEOUT)
        sock.sendto(request, addr)
        packet, peer = sock.recvfrom(512)
    t4 = time.time()
    rtt = (time.monotonic() - start) * 1000
    if len(packet) < 48 or (packet[0] & 7) != 4 or packet[24:32] != originate:
        raise ValueError("Invalid NTP server response")
    li, stratum = packet[0] >> 6, packet[1]
    if not 1 <= stratum <= 15:
        raise ValueError(f"Server unsynchronized or invalid stratum: {stratum}")
    def stamp(raw):
        s, f = struct.unpack("!II", raw)
        return s - NTP_EPOCH + f / 2**32
    t2, t3 = stamp(packet[32:40]), stamp(packet[40:48])
    offset = ((t2 - t1) + (t3 - t4)) / 2
    return {
        "server_timestamp": dt.datetime.fromtimestamp(t3, dt.timezone.utc),
        "rtt_ms": round(rtt, 3),
        "offset_ms": round(offset * 1000, 3),
        "stratum": stratum,
        "leap_indicator": li,
        "peer_ip": peer[0],
        "packet": packet,
    }

def canonical_hash(block):
    payload = dict(block)
    payload["chain_integrity"] = dict(block["chain_integrity"])
    payload["chain_integrity"]["block_hash"] = None
    return hashlib.sha256(rfc8785.dumps(payload)).hexdigest()

def main():
    started = utc_now()
    template = json.loads(TEMPLATE.read_text(encoding="utf-8"))
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    enabled = [s for s in registry["sources"] if s.get("enabled") is True and s.get("protocol","").upper().startswith("NTP")]
    if not enabled:
        raise SystemExit("No approved NTP sources are enabled. Refusing to create an empty-source block.")
    BLOCKS.mkdir(parents=True, exist_ok=True)

    previous_hash = None
    previous_files = sorted(BLOCKS.glob("*.json"))
    sequence = 0
    if previous_files:
        previous = json.loads(previous_files[-1].read_text(encoding="utf-8"))
        previous_hash = previous["chain_integrity"]["block_hash"]
        sequence = previous["block"]["sequence"] + 1

    observations = []
    queried = successful = 0
    for source in enabled:
        endpoints = source.get("endpoints") or ([source["endpoint"]] if source.get("endpoint") else [])
        for host in endpoints:
            item = {
                "source_id": source["source_id"], "source_name": source["name"],
                "operator": source["operator"], "category": source["category"],
                "protocol": source["protocol"], "endpoint": f"{host}:{int(source.get('port', 123))}/UDP",
                "status": "not_queried", "queried_at_utc": None,
                "source_timestamp_utc": None, "time_scale": source.get("time_scale"),
                "round_trip_ms": None, "offset_ms": None, "stratum": None,
                "leap_indicator": None, "smear_policy": source.get("leap_policy"),
                "raw_response_sha256": None, "eligible_for_consensus": False,
                "error_code": None, "error_message": None
            }
            queried += 1
            item["queried_at_utc"] = iso(utc_now())
            try:
                response = query_ntp(host, int(source.get("port", 123)))
                successful += 1
                item.update({
                    "status": "success",
                    "source_timestamp_utc": iso(response["server_timestamp"]),
                    "round_trip_ms": response["rtt_ms"],
                    "offset_ms": response["offset_ms"],
                    "stratum": response["stratum"],
                    "leap_indicator": response["leap_indicator"],
                    "raw_response_sha256": hashlib.sha256(response["packet"]).hexdigest(),
                    "error_code": None, "error_message": None
                })
            except Exception as exc:
                item.update({"status": "failed", "error_code": type(exc).__name__,
                             "error_message": str(exc)[:500]})
            observations.append(item)
            time.sleep(0.25)

    if successful == 0:
        raise SystemExit(
            "No enabled time source returned a valid NTP response; "
            "refusing to create a block without real source data."
        )

    finished = utc_now()
    block = template
    block["block"]["sequence"] = sequence
    block["block"]["cycle_id"] = iso(started)
    block["block"]["block_id"] = f"TC-{sequence:012d}-{uuid.uuid4().hex[:12]}"
    block["block"]["scheduled_at_utc"] = None
    block["collection"].update({
        "started_at_utc": iso(started), "finished_at_utc": iso(finished),
        "created_at_utc": iso(utc_now()), "duration_ms": round((finished-started).total_seconds()*1000,3),
        "execution_environment": f"GitHub Actions / {os.getenv('RUNNER_OS','local')}",
        "clock_reference": "Runner system clock; source offsets are measured against this clock"
    })
    block["time_sources"] = observations
    block["collection_status"] = "complete" if successful == len(observations) and observations else ("partial" if successful else "no_valid_sources")
    block["validation"].update({
        "schema_valid": True, "sources_expected": len(observations),
        "sources_queried": queried, "sources_successful": successful,
        "validation_timestamp_utc": iso(utc_now())
    })
    block["chain_integrity"].update({"previous_hash": previous_hash, "block_hash": "0" * 64})
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(block),
        key=lambda error: list(map(str, error.absolute_path))
    )
    if errors:
        details = []
        for error in errors:
            location = ".".join(str(part) for part in error.absolute_path) or "<root>"
            details.append(f"{location}: {error.message}")
        raise SystemExit("Block schema validation failed:\n" + "\n".join(details))
    block["validation"]["schema_valid"] = True
    block["chain_integrity"]["block_hash"] = canonical_hash(block)
    filename = f"{sequence:012d}_{block['block']['block_id']}.json"
    target = BLOCKS / filename
    target.write_text(json.dumps(block, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"created":str(target.relative_to(ROOT)),"sequence":sequence,
      "queried":queried,"successful":successful,"block_hash":block["chain_integrity"]["block_hash"]},indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

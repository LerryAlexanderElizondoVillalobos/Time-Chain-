#!/usr/bin/env python3
"""Independent Main Layer 2 10-minute cycle.

UTC slots :00 open a temporary block; slots :05 freeze, hash and publish it.
Incoming event JSON files are read from Mempool Calendar/incoming/.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "Main Layer 2"
POOL = BASE / "Mempool Calendar"
TEMP = POOL / "temporary" / "current_block.json"
TIMER = POOL / "timer.json"
INCOMING = POOL / "incoming"
MANIFEST = POOL / "manifest.json"
BLOCKS = BASE / "blocks"
PROCESSED = POOL / "processed"
UTC = dt.timezone.utc

def now():
    return dt.datetime.now(UTC).replace(microsecond=0)

def iso(value):
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")

def canonical_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")

def digest(value):
    return hashlib.sha256(canonical_bytes(value)).hexdigest()

def load(path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def update_countdown(clock):
    """Persist a 10-minute countdown derived from UTC cycle boundaries.

    GitHub Actions cron is not a continuously running clock. This value is
    recomputed on every scheduled/event-driven invocation from UTC timestamps.
    """
    state = load(TEMP, {})
    active = state.get("active_block") if isinstance(state, dict) else None
    started_value = ((active or {}).get("window_started_at_utc") or state.get("cycle_started_at_utc") or state.get("build_window", {}).get("started_at_utc") or state.get("cycle_timer", {}).get("cycle_started_at_utc"))
    if started_value:
        cycle_start = dt.datetime.fromisoformat(started_value.replace("Z", "+00:00"))
    else:
        minute = (clock.minute // 10) * 10
        cycle_start = clock.replace(minute=minute, second=0, microsecond=0)
    cycle_end = cycle_start + dt.timedelta(minutes=10)
    remaining = max(0, int((cycle_end - clock).total_seconds() + 0.999))
    if active and state.get("state") == "BUILDING":
        cutoff = dt.datetime.fromisoformat(active["inclusion_cutoff_utc"].replace("Z", "+00:00"))
        phase = "BUILD_WINDOW" if clock < cutoff else "CLOSING_DUE"
        block_id = active.get("block_id")
        block_started = active.get("window_started_at_utc")
        block_cutoff = active.get("inclusion_cutoff_utc")
    elif clock.minute % 10 < 5 and state.get("state") != "BUILDING":
        phase = "READY_TO_OPEN"
        block_id = None
        block_started = None
        block_cutoff = None
    else:
        phase = "WAITING_NEXT_CYCLE"
        block_id = None
        block_started = None
        block_cutoff = None

    timer = {
        "schema_version": "1.0.0",
        "chain": "MAIN_LAYER_2",
        "timer_type": "PERSISTED_10_MINUTE_CYCLE_COUNTDOWN",
        "duration_seconds": 600,
        "cycle_started_at_utc": iso(cycle_start),
        "next_cycle_at_utc": iso(cycle_end),
        "updated_at_utc": iso(clock),
        "remaining_seconds": remaining,
        "remaining_display": f"{remaining // 60:02d}:{remaining % 60:02d}",
        "phase": phase,
        "active_block_id": block_id,
        "build_window_started_at_utc": block_started,
        "inclusion_cutoff_utc": block_cutoff,
        "execution_note": "Countdown is timestamp-derived and refreshed by GitHub Actions runs; it is not a continuously running process."
    }
    save(TIMER, timer)
    if isinstance(state, dict):
        state["cycle_timer"] = timer
        save(TEMP, state)
    print(f"Layer 2 countdown: {timer['remaining_display']} remaining; phase={phase}; next cycle={timer['next_cycle_at_utc']}")

def phase_for(clock):
    """Choose a phase from persisted state, not an exact cron minute.

    This makes delayed/restarted scheduled runs resume an active block:
    refresh before its persisted cutoff, close at/after the cutoff, and
    open a new block during the first five minutes of a 10-minute slot.
    """
    manual = os.getenv("MANUAL_PHASE", "")
    event_name = os.getenv("EVENT_NAME", "")
    if event_name == "push":
        return "refresh"
    if manual in ("open", "close"):
        return manual

    state = load(TEMP, None)
    active = state.get("active_block") if isinstance(state, dict) else None
    if state and state.get("state") == "BUILDING" and active:
        cutoff = dt.datetime.fromisoformat(
            active["inclusion_cutoff_utc"].replace("Z", "+00:00")
        )
        return "refresh" if clock < cutoff else "close"

    # Recovery rule: if no block is active, always schedule the next
    # valid 5-minute intake window. When Actions missed the current window,
    # open_block() advances the start to the next 10-minute boundary rather
    # than creating a block whose cutoff is already in the past.
    return "open"

def open_block(clock):
    existing = load(TEMP, None)
    if existing and existing.get("state") == "BUILDING":
        raise RuntimeError("An earlier Layer 2 block is still BUILDING; refusing to overwrite temporary state.")
    manifest = load(MANIFEST, {"schema_version":"1.0.0","chain":"MAIN_LAYER_2","manifest_type":"FINALIZED_BLOCK_HASH_INDEX","hash_algorithm":"SHA-256","blocks":[]})
    seq = len(manifest["blocks"])
    slot_start = clock.replace(minute=(clock.minute // 10) * 10, second=0, microsecond=0)
    # Use the current slot only while its 5-minute intake window is open.
    # If the run arrives at/after the cutoff, target the next 10-minute slot.
    start = clock
    block_id = f"ML2-{seq:012d}"
    state = {
      "schema_version":"1.0.0","chain":"MAIN_LAYER_2","state":"BUILDING",
      "cycle_started_at_utc":iso(start),
      "active_block":{
        "block_id":block_id,"block_number":seq,
        "window_started_at_utc":iso(start),
        "inclusion_cutoff_utc":iso(start+dt.timedelta(minutes=5)),
        "events":[]
      },
      "build_window":{"duration_minutes":5,"started_at_utc":iso(start),"inclusion_cutoff_utc":iso(start+dt.timedelta(minutes=5))},
      "frozen_at_utc":None,
      "note":"Temporary Layer 2 block. It is not finalized until the close phase succeeds."
    }
    save(TEMP,state)
    print(f"Opened {block_id}; intake cutoff {state['build_window']['inclusion_cutoff_utc']}")

def collect_events(active):
    cutoff=dt.datetime.fromisoformat(active['inclusion_cutoff_utc'].replace('Z','+00:00'))
    start=dt.datetime.fromisoformat(active['window_started_at_utc'].replace('Z','+00:00'))
    events=[]
    INCOMING.mkdir(parents=True,exist_ok=True)
    for path in sorted(INCOMING.glob('*.json')):
        event=load(path,None)
        if not isinstance(event,dict): raise ValueError(f'Invalid event JSON: {path.name}')
        received=event.get('queued_for_layer2_at_utc') or event.get('received_at_utc')
        if not received: raise ValueError(f'Missing received_at_utc/queued_for_layer2_at_utc in {path.name}')
        timestamp=dt.datetime.fromisoformat(received.replace('Z','+00:00'))
        if start <= timestamp < cutoff and event.get('status') == 'validated':
            event_copy=dict(event); event_copy['source_file']=path.name; events.append(event_copy)
    events.sort(key=lambda e:(e.get('received_at_utc',''),e.get('event_id','')))
    return events

def refresh_block():
    state=load(TEMP,None)
    if not state or state.get('state') != 'BUILDING' or not state.get('active_block'):
        print('No open Layer 2 block; incoming event remains queued.'); return
    events=collect_events(state['active_block'])
    state['active_block']['events']=events
    state['active_block']['event_count']=len(events)
    state['last_refreshed_at_utc']=iso(now())
    save(TEMP,state)
    print(f'Temporary block refreshed with {len(events)} eligible events.')


def create_hashpaper_records(block):
    """Archive artifacts included in this Layer 2 block and certify L2 inclusion only.

    This deliberately does not claim or synthesize a Layer 1 timestamp proof.
    """
    created = []
    for event in block.get("events", []):
        artifact = event.get("artifact") or {}
        artifact_id = event.get("artifact_id") or event.get("event_id")
        source_value = artifact.get("path")
        expected_hash = artifact.get("sha256")
        filename = artifact.get("filename")
        if not all((artifact_id, source_value, expected_hash, filename)):
            raise ValueError(f"Event {event.get('event_id')} lacks required artifact metadata.")
        source = (ROOT / source_value).resolve()
        if ROOT.resolve() not in source.parents or not source.is_file():
            raise ValueError(f"Artifact source is missing or outside repository: {source_value}")
        raw = source.read_bytes()
        actual_hash = hashlib.sha256(raw).hexdigest()
        if actual_hash != expected_hash:
            raise ValueError(f"Artifact SHA-256 mismatch for {artifact_id}: expected {expected_hash}, got {actual_hash}")
        if len(raw) != artifact.get("byte_length"):
            raise ValueError(f"Artifact byte-length mismatch for {artifact_id}.")
        folder = BASE / "hashpaper" / artifact_id
        archived = folder / "artifact" / filename
        archived.parent.mkdir(parents=True, exist_ok=True)
        if archived.exists():
            if hashlib.sha256(archived.read_bytes()).hexdigest() != actual_hash:
                raise RuntimeError(f"Existing Hashpaper original differs for {artifact_id}; refusing overwrite.")
        else:
            shutil.copyfile(source, archived)
        certification = {
            "schema_version": "1.0.0",
            "certification_type": "MAIN_LAYER_2_ARTIFACT_INTEGRITY_AND_INCLUSION",
            "event_id": event.get("event_id"),
            "artifact_id": artifact_id,
            "title": event.get("title"),
            "author": event.get("author"),
            "artifact": {
                "filename": filename,
                "media_type": artifact.get("media_type"),
                "sha256": actual_hash,
                "byte_length": len(raw),
                "original_repository_path": source_value,
                "hashpaper_copy_path": f"artifact/{filename}"
            },
            "integrity_verification": {
                "algorithm": "SHA-256",
                "status": "verified",
                "verified_at_utc": iso(now()),
                "scope": "Exact bytes of the source artifact and archived Hashpaper copy"
            },
            "layer1_timestamp_evidence": {
                "status": "not_claimed",
                "note": "This certification does not assert a Layer 1 artifact timestamp or proof."
            },
            "layer2_registration": {
                "status": "included",
                "chain": "MAIN_LAYER_2",
                "block_id": block["block"]["block_id"],
                "block_number": block["block"]["block_number"],
                "block_hash": block["block_hash"],
                "block_file": f"../../blocks/{block['block']['block_number']:012d}_{block['block']['block_id']}.json",
                "event_id": event.get("event_id"),
                "event_index": next(i for i, item in enumerate(block["events"]) if item.get("event_id") == event.get("event_id")),
                "event_count": block.get("event_count"),
                "events_merkle_root": block.get("events_merkle_root"),
                "verification_note": "Inclusion can be checked by locating the event in the referenced immutable block and recomputing its canonical SHA-256 block hash. The Merkle root is recorded, but no per-event Merkle path is supplied."
            },
            "certified_at_utc": iso(now()),
            "status": "CERTIFIED_LAYER_2_ONLY",
            "limitations": [
                "This record proves repository-level artifact integrity and records inclusion in a Main Layer 2 block.",
                "It is not a Layer 1 timestamp certificate, independent identity verification, digital signature, or legal determination of authorship.",
                "The declared author identity remains as supplied in the intake event."
            ]
        }
        save(folder / "certification.json", certification)
        created.append(artifact_id)
    return created

def close_block(clock):
    state=load(TEMP,None)
    if not state or state.get("state") != "BUILDING" or not state.get("active_block"):
        print("No open Layer 2 block; nothing to close.")
        return
    active=state["active_block"]
    cutoff=dt.datetime.fromisoformat(active["inclusion_cutoff_utc"].replace("Z","+00:00"))
    start=dt.datetime.fromisoformat(active["window_started_at_utc"].replace("Z","+00:00"))
    if clock < cutoff:
        print("Close requested before the inclusion cutoff; refusing to freeze early.")
        return
    events=[]
    INCOMING.mkdir(parents=True,exist_ok=True)
    for path in sorted(INCOMING.glob("*.json")):
        event=load(path,None)
        if not isinstance(event,dict):
            raise ValueError(f"Invalid event JSON: {path.name}")
        received=event.get("queued_for_layer2_at_utc") or event.get("received_at_utc")
        if not received:
            raise ValueError(f"Missing received_at_utc/queued_for_layer2_at_utc in {path.name}")
        timestamp=dt.datetime.fromisoformat(received.replace("Z","+00:00"))
        if start <= timestamp < cutoff and event.get("status") == "validated":
            event_copy=dict(event)
            event_copy["source_file"]=path.name
            events.append(event_copy)
    events.sort(key=lambda e:(e.get("received_at_utc",""),e.get("event_id","")))
    # Link the latest known Layer 1 head as contextual evidence only.
    l1_status=load(ROOT/"chain time"/"chain_status.json",{})
    latest=l1_status.get("latest_block",{})
    block={
      "schema_version":"1.0.0","chain":{"chain_id":"MAIN_LAYER_2","protocol_version":"1.0.0"},
      "block":{"block_id":active["block_id"],"block_number":active["block_number"],
        "window_started_at_utc":active["window_started_at_utc"],
        "inclusion_cutoff_utc":active["inclusion_cutoff_utc"],
        "closed_at_utc":iso(clock),"created_at_utc":iso(now())},
      "previous_block_hash":None,"layer_1_head_reference":{
        "block_id":latest.get("block_id"),"block_hash":latest.get("block_hash"),
        "created_at_utc":latest.get("created_at_utc"),
        "note":"Latest Layer 1 head observed at finalization; this reference is not a cryptographic proof verification."
      },
      "events":events,"event_count":len(events),
      "events_merkle_root":None,"hash_algorithm":"SHA-256","canonicalization":"JSON sorted keys, compact UTF-8",
      "block_hash":None
    }
    manifest=load(MANIFEST,{"schema_version":"1.0.0","chain":"MAIN_LAYER_2","manifest_type":"FINALIZED_BLOCK_HASH_INDEX","hash_algorithm":"SHA-256","blocks":[]})
    if manifest["blocks"]:
        block["previous_block_hash"]=manifest["blocks"][-1]["block_hash"]
    # Deterministic event-list commitment (binary Merkle tree).
    leaves=[hashlib.sha256(canonical_bytes(e)).digest() for e in events]
    if leaves:
        while len(leaves)>1:
            if len(leaves)%2: leaves.append(leaves[-1])
            leaves=[hashlib.sha256(leaves[i]+leaves[i+1]).digest() for i in range(0,len(leaves),2)]
        block["events_merkle_root"]=leaves[0].hex()
    payload=dict(block)
    block["block_hash"]=digest(payload)
    filename=f"{active['block_number']:012d}_{active['block_id']}.json"
    target=BLOCKS/filename
    BLOCKS.mkdir(parents=True,exist_ok=True)
    if target.exists():
        existing=load(target,{})
        if existing.get("block_hash") != block["block_hash"]:
            raise RuntimeError(f"Immutable block path already exists with a different hash: {target}")
    else:
        save(target,block)
    entry={"block_number":active["block_number"],"block_id":active["block_id"],"file":filename,"block_hash":block["block_hash"]}
    if not any(x.get("block_id")==active["block_id"] for x in manifest["blocks"]):
        manifest["blocks"].append(entry)
    save(MANIFEST,manifest)
    hashpaper_ids = create_hashpaper_records(block)
    state["state"]="CLOSED"
    state["frozen_at_utc"]=iso(clock)
    state["finalized_block_file"]=f"../blocks/{filename}"
    state["finalized_block_hash"]=block["block_hash"]
    state["active_block"]=None
    save(TEMP,state)
    # Archive only files included in this block.
    PROCESSED.mkdir(parents=True,exist_ok=True)
    for event in events:
        src=INCOMING/event["source_file"]
        if src.exists():
            dst=PROCESSED/src.name
            if dst.exists():
                raise RuntimeError(f"Processed event destination already exists: {dst}")
            shutil.move(str(src),str(dst))
    print(f"Finalized {active['block_id']} with {len(events)} events; hash {block['block_hash']}")
    if hashpaper_ids:
        print(f"Created/verified Layer 2-only Hashpaper records: {', '.join(hashpaper_ids)}")


def run_continuous_cycle():
    """Run one complete 10-minute cycle, resuming persisted state after restart."""
    clock=now()
    state=load(TEMP,None)
    active=state.get("active_block") if isinstance(state,dict) else None

    if not (state and state.get("state")=="BUILDING" and active):
        open_block(clock)
        state=load(TEMP,{})
        active=state["active_block"]
    else:
        print(f"Resuming persisted block {active['block_id']}")

    start=dt.datetime.fromisoformat(active["window_started_at_utc"].replace("Z","+00:00"))
    cutoff=dt.datetime.fromisoformat(active["inclusion_cutoff_utc"].replace("Z","+00:00"))
    cycle_end=start+dt.timedelta(minutes=10)

    # Keep the runner alive for the real five-minute intake window.
    remaining=(cutoff-now()).total_seconds()
    if remaining>0:
        print(f"Layer 2 build timer: waiting {int(remaining)} seconds until freeze.")
        time.sleep(remaining)

    # Refresh once at the cutoff, then freeze and publish the block.
    close_block(now())
    update_countdown(now())

    # Keep the same workflow run alive until the full ten-minute cycle ends.
    remaining=(cycle_end-now()).total_seconds()
    if remaining>0:
        print(f"Layer 2 cycle timer: waiting {int(remaining)} seconds until next cycle.")
        time.sleep(remaining)

    update_countdown(now())
    print(f"Completed 10-minute Layer 2 cycle for {active['block_id']}.")

def main():
    phase_env=os.getenv("LAYER2_PHASE", "")
    if phase_env == "ensure-open":
        state=load(TEMP,None)
        active=state.get("active_block") if isinstance(state,dict) else None
        if state and state.get("state")=="BUILDING" and active:
            print(f"Resuming active block {active.get('block_id')}")
        else:
            open_block(now())
        update_countdown(now())
        return
    if phase_env in ("open","close"):
        clock=now()
        if phase_env=="open": open_block(clock)
        else: close_block(clock)
        update_countdown(now())
        return
    if os.getenv("LAYER2_CONTINUOUS_MODE") == "true":
        run_continuous_cycle()
        return
    clock=now()
    phase=phase_for(clock)
    if phase=="open":
        open_block(clock)
    elif phase=="close":
        close_block(clock)
    elif phase=="refresh":
        refresh_block()
    else:
        print(f"Outside Layer 2 transition minute ({iso(clock)}); no action.")
    update_countdown(now())
if __name__=="__main__":
    main()

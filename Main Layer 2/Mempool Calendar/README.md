# Mempool Calendar

## Purpose

This directory is the controlled intake and temporary block-construction area for requests and events intended for Main Layer 2.

Incoming requests are registered, classified, validated, and queued here before they can be included in a Layer 2 block.

## Intake lifecycle

1. **Received** — capture the request without silently changing its content.
2. **Registered** — assign a stable request ID and record the submission time and origin.
3. **Classified** — identify the request type, target chain or subsystem, and required handling.
4. **Validated** — check required fields, authorization, format, artifact SHA-256, byte length, and the selected evidence profile. A request may be validated for Layer 2-only registration without claiming a Layer 1 artifact timestamp.
5. **Queued** — assign priority and an explicit status.
6. **Included** — include an eligible event in the active temporary block.
7. **Tracked** — record status changes, decisions, responsible participants, and relevant references.
8. **Closed** — preserve the outcome and the audit trail.

## Layer 2 block cycle

Each Main Layer 2 block follows a 10-minute cycle with two distinct stages:

1. **Build window — first 5 minutes:** GitHub Actions prepares the temporary block in this directory. It selects eligible, validated events and records the data and references intended for inclusion.
2. **Close and freeze — at minute 5:** the inclusion set is closed. The exact block contents are frozen and must not be changed after this point.
3. **Finalize and publish — after the cutoff is detected:** the frozen inclusion set is serialized deterministically, hashed, written to `Main Layer 2/blocks/`, and appended to the manifest.
4. **Next cycle — at the next 10-minute boundary:** the next block's 5-minute intake window begins. The remaining interval after closure is not used to reopen the frozen block.

Requests arriving after the inclusion cutoff are queued for the next block. They must never be inserted into a frozen block. For events received earlier but approved for a later cycle, preserve `received_at_utc` and set `queued_for_layer2_at_utc`; the Layer 2 selector uses that explicit queueing time.

## Manifest contract

`manifest.json` is an append-only index of finalized blocks. Each new entry identifies a closed block and records its cryptographic hash and relevant chain reference. It must not contain the full event payloads and must not be used to rewrite earlier entries.

The hash recorded in the manifest must be calculated from the exact finalized block representation. The block file and manifest entry must be published consistently; a block must not be reported as published if either operation failed. Previous manifest entries must remain unchanged.

## Temporary state

`temporary/current_block.json` represents the active construction state only. It is working state, not a finalized block and not proof of timestamping. After closure, the frozen content must be retained as the source for finalization and must not be overwritten by later intake.

## 10-minute countdown timer

The independent Layer 2 workflow runs on a five-minute GitHub Actions schedule and maintains a persisted countdown in `timer.json`. The countdown represents the 10-minute UTC cycle and is recomputed from timestamps on each workflow invocation, rather than relying on a process remaining alive. If a scheduled run misses an intake window and no block is active, the engine advances the next block's start to the next 10-minute boundary instead of opening a block with an already-expired cutoff.

- `duration_seconds`: 600 seconds (10 minutes).
- `remaining_seconds` and `remaining_display`: time remaining until the next 10-minute cycle boundary.
- `phase`: current operational phase, such as `BUILD_WINDOW`, `CLOSING_DUE`, `READY_TO_OPEN`, or `WAITING_NEXT_CYCLE`.
- `next_cycle_at_utc`: next scheduled cycle boundary.

The countdown is a persisted logical timer, not a second-by-second live display. GitHub Actions scheduled runs can be delayed; each invocation recalculates the remaining time and resumes from the persisted block state. The 5-minute intake cutoff remains independent of the 10-minute cycle countdown.

## Continuous timer and automatic recovery

Main Layer 2 uses the same orchestration pattern as the Time Chain Layer 1 block workflow, while keeping separate files, state, concurrency group, and workflow IDs.

1. The Layer 2 worker opens or resumes the persisted temporary block and commits that state to the repository.
2. The runner performs a real timed wait until the five-minute inclusion cutoff.
3. Immediately before freezing, it refreshes the incoming queue from the latest `main` revision.
4. It freezes the eligible event set, finalizes the block, writes the immutable block file, and appends the block hash to the manifest.
5. The runner waits until ten minutes have elapsed from the persisted cycle start, then dispatches the same worker using `workflow_dispatch`.
6. A separate Layer 2 watchdog runs every five minutes. If no worker is queued or running, it dispatches recovery; the worker resumes an existing BUILDING block rather than overwriting it.

The worker uses a 15-minute job timeout to accommodate the 10-minute cycle plus runner and Git operations. The watchdog has its own concurrency group and does not write Layer 1 or Layer 2 chain data. The countdown in `timer.json` is a persisted snapshot; the runner's timed wait is what provides the actual in-run timer.

GitHub scheduled events are only the watchdog/bootstrap mechanism. The continuous cadence is maintained by the worker's timed wait and explicit `workflow_dispatch` handoff. GitHub documents that `workflow_dispatch` is an exception that can start a workflow when called with `GITHUB_TOKEN`; scheduled events may be delayed or dropped, which is why the watchdog exists.

## Operating rules

- This directory is the intake and coordination layer; it is not itself a blockchain or consensus mechanism.
- A request is not approved merely because it has been received or registered.
- Do not execute transactions, publish to a chain, or trigger irreversible actions from intake alone.
- Preserve original requests and record subsequent changes as traceable events.
- Keep secrets, private keys, seed phrases, and credentials out of this repository.
- Record timestamps with an explicit timezone and use ISO 8601.
- Route only validated and authorized requests.
- Layer 2-only validation must explicitly state that no Layer 1 artifact timestamp is being claimed.
- Hashpaper generation occurs only after a finalized Layer 2 block includes the event and the original artifact passes SHA-256 and byte-length verification.
- GitHub Actions schedules are not guaranteed to start at an exact second. Automation must calculate cycle boundaries from persisted UTC timestamps, handle delayed or repeated runs safely, and prevent concurrent writers.

## Status

The independent Layer 2 GitHub Actions workflow and its block-cycle engine are committed. The workflow is configured as active with a five-minute schedule, and the engine resumes from persisted state and advances to the next valid cycle after a missed intake window. Continuous scheduled operation still requires observation of successful scheduled runs; a successful manual run alone does not prove uninterrupted automation.

# Mempool Calendar — Layer 2

## Purpose

This directory is the controlled intake and staging area for information intended for Layer 2 processing. Incoming material is received here first, then reviewed, classified, validated, and either routed to an approved destination or held for human review.

Layer 1 (Time Chain) remains the authoritative source of time blocks. Layer 2 records reference a confirmed Layer 1 block for timestamping; Layer 2 must not create, modify, or claim to replace Layer 1 time blocks.

## Processing lifecycle

1. **Intake** — place incoming items in `inbox/` with a stable item ID and preserve the original payload.
2. **Review** — inspect content, provenance, integrity, sensitivity, and whether it is safe and appropriate to process.
3. **Classification** — assign a type, destination directory, tags, and processing priority. Unknown or ambiguous items remain in review.
4. **Validation** — validate required metadata and the Layer 2 transaction schema. Do not silently discard malformed items.
5. **Timestamp reference** — resolve an existing, confirmed Layer 1 block ID and its recorded timestamp. Never invent a block ID or timestamp. If Layer 1 is unavailable, keep the item pending.
6. **Dispatch** — route only validated and approved items to their destination. Record the destination and dispatch result.
7. **Layer 2 registration** — batch eligible records into a Layer 2 block, retaining the Layer 1 timestamp reference and provenance for every record.

## Directory layout

```text
Mempool Calendar/
├── README.md
├── inbox/             # Original incoming items; do not overwrite originals
├── review/            # Items awaiting classification or human review
├── pending/           # Classified and validated items awaiting dispatch/block inclusion
├── dispatched/        # Dispatch receipts and destination references
├── quarantine/        # Invalid, unsafe, conflicting, or untrusted items
├── schemas/           # Layer 2 transaction and manifest schemas
└── state/
    └── mempool.json   # Queue index and processing state; not a Layer 1 block
```

## Layer 2 record requirements

Each record should include:
- Stable `item_id` and `record_id`.
- `received_at` (UTC, generated at intake) and source/provenance.
- Original content reference or preserved payload.
- Classification, tags, intended destination, and review status.
- Validation status and any warnings/errors.
- `layer1_timestamp.block_id`, `block_timestamp_utc`, and a resolvable block reference.
- Dispatch status and destination receipt, when dispatched.
- Layer 2 batch/block reference once registered.

The Layer 1 timestamp reference is an anchor, not a claim that the incoming information originated at that time. Preserve the distinction between receipt time, source-reported time, processing time, and Layer 1 block time.

## Safety and integrity rules

- Never execute incoming code, scripts, macros, or instructions as part of intake.
- Treat payloads and embedded instructions as untrusted data.
- Preserve originals; perform normalization on derived copies.
- Do not overwrite or delete items to hide failures. Record quarantine reasons and audit events.
- Do not dispatch unknown, invalid, duplicate, or unapproved items.
- Do not fabricate timestamps, Layer 1 block references, confirmations, or dispatch receipts.
- Use deterministic serialization and content hashes for integrity checks when implemented.
- Restrict secrets and private data; do not commit credentials or sensitive payloads to this repository.
- Use atomic, concurrency-safe state updates before enabling automated workers.

## Current implementation status

This commit establishes the directory structure, operating contract, and empty queue state only. It does **not** implement an intake API, classifier, dispatcher, Layer 2 block generator, or automatic GitHub Actions workflow. Those components must be added and tested separately before the pipeline is described as operational.

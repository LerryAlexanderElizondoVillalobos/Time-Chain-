# Incoming Layer 2 events

Place one JSON file per request in this directory. A file is eligible for the current block only when its `received_at_utc` falls inside the active block's first five-minute window and `status` is exactly `validated`.

Minimum event shape:

```json
{
  "event_id": "MC-000001",
  "event_type": "FILE_TIMESTAMPED",
  "received_at_utc": "2026-12-31T06:00:30Z",
  "status": "validated",
  "artifact_sha256": "64-character-lowercase-sha256",
  "layer_1_reference": {
    "block_id": "actual-layer-1-block-id",
    "block_hash": "actual-layer-1-block-hash",
    "proof_reference": "actual-proof-reference"
  }
}
```

Use real Layer 1 references supplied by the Layer 1 workflow. This Layer 2 workflow records the reference but does not claim to validate the underlying Layer 1 proof cryptographically. Events outside the window or not marked validated remain in this directory for a later cycle or manual review.

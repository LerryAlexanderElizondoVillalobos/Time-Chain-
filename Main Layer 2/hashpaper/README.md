# hashpaper

## Purpose

The `hashpaper` directory is the Layer 2 document archive for files that have completed the timestamping workflow through Time Chain Layer 1.

For each accepted artifact, this directory stores:

1. The original file, preserved without content modification.
2. A certification record describing the artifact, its cryptographic hash, the Layer 1 timestamp evidence, and the Layer 2 block that registered the timestamping event.

## Relationship with Mempool Calendar

- `Mempool Calendar` receives and coordinates timestamping requests.
- Time Chain Layer 1 timestamps the artifact hash and returns its evidence/reference.
- A Layer 2 block records the verified timestamping event.
- `hashpaper` stores the artifact together with its certification record.

A file must not be described as timestamped or certified until the Layer 1 evidence has been received and verified and the Layer 2 record has been confirmed.

## Suggested organization

Each certified artifact should have its own directory, identified by a stable event or artifact ID:

```text
hashpaper/
└── MC-000001/
    ├── artifact/
    │   └── original-file.ext
    └── certification.json
```

The exact directory and filename convention can be formalized in a later schema.

## Certification record

The certification record should include, at minimum:

- Schema/version identifier.
- Unique event ID and artifact ID.
- Original filename and media type, when known.
- SHA-256 digest of the original file.
- Layer 1 timestamp value and time standard.
- Layer 1 block/reference and proof reference, when provided.
- Layer 2 block ID/hash and event reference.
- Certification creation timestamp.
- Verification status.

The certification record must distinguish between a timestamp claim, a returned Layer 1 proof, and a verified Layer 2 registration. Never invent missing proof fields or mark an incomplete operation as certified.

## Integrity and security rules

- Preserve the original artifact bytes; do not silently overwrite an existing artifact.
- Recompute SHA-256 when verifying that the stored artifact matches the certified digest.
- Keep certification metadata separate from the original artifact.
- Do not store passwords, private keys, seed phrases, tokens, or other secrets.
- Corrections or superseding certifications must create traceable new records; do not erase the historical record.
- Access control and backup policies must be defined before production use.

## Current implementation status

This directory establishes the archive and certification design. It does not, by itself, implement file movement, Layer 1 timestamping, proof verification, Layer 2 block generation, or automated certification.

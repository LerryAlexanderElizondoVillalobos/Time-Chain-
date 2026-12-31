# hashpaper

## Purpose

The `hashpaper` directory is the Layer 2 archive for digital artifacts whose bytes have been integrity-checked and whose registration in a finalized Main Layer 2 block has been confirmed.

Hashpaper supports two distinct evidence profiles:

1. **Layer 2-only certification:** verifies the original artifact's SHA-256 and byte length, preserves an exact copy, and records its inclusion in a finalized Main Layer 2 block. It makes no Layer 1 timestamp claim.
2. **Layer 1 + Layer 2 certification:** may be issued only when a genuine Layer 1 artifact-hash timestamp and its verifiable evidence are supplied and checked, followed by confirmed Layer 2 registration.

## Relationship with Mempool Calendar

- Mempool Calendar receives the original artifact and its metadata.
- Layer 2 validation recalculates SHA-256 and checks byte length against the submitted metadata.
- An eligible event is included in the next available Main Layer 2 block.
- After the block file and block hash are finalized, the Layer 2 engine copies the unchanged original into Hashpaper and writes `certification.json`.
- The certification identifies exactly which evidence profile applies.

Layer 1 evidence is optional for the Layer 2-only profile. Missing Layer 1 evidence must remain explicitly marked as not claimed; it must never be invented or inferred from a Layer 1 head reference.

## Directory structure

Each artifact has its own stable directory:

```text
hashpaper/
└── MC-AUTH-000001/
    ├── artifact/
    │   └── original-file.ext
    └── certification.json
```

## Certification record

A certification records:

- Schema/version, event ID, and artifact ID.
- Original filename, media type, SHA-256, and byte length.
- Integrity verification status and verification time.
- Evidence profile and limitations.
- Layer 1 timestamp evidence status (including an explicit not-claimed state where appropriate).
- Layer 2 block ID, block number, block hash, block file, event index, event count, and event Merkle root.
- Certification creation timestamp.

For the Layer 2-only profile, inclusion is checked by locating the event in the referenced immutable block and recomputing the canonical SHA-256 block hash. The block currently records an event Merkle root but does not publish a per-event Merkle path; the certification must not imply that such a path exists.

## Integrity and security rules

- Preserve the original artifact bytes; never silently overwrite an existing archived original.
- Recompute SHA-256 for both the source and archived copy.
- Keep certification metadata separate from the original artifact.
- A mismatch in hash or byte length must stop certification.
- Corrections or superseding certifications must create traceable new records.
- Do not store passwords, private keys, seed phrases, tokens, or other secrets.
- A Hashpaper record does not independently verify the author's identity, signature, legal ownership, or originality.

## Automation boundary

Hashpaper generation is performed by the independent Main Layer 2 engine in `layer2_engine/build_block.py`, after the Layer 2 block has been finalized. The Time Chain Layer 1 GitHub Actions workflows are not modified by this implementation.

The Layer 2 workflow must commit the finalized block, manifest, archived artifact, and certification together. A successful source-code commit alone is not proof that a particular artifact has been certified; the artifact must appear in a finalized block and its Hashpaper directory must contain a matching certification record.

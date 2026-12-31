# Mempool Calendar

## Purpose

This directory is the controlled intake point for requests intended for the project's blockchain-related workflows.

All incoming requests must be registered here before they are classified, validated, prioritized, routed, or processed by a downstream layer.

## Intake lifecycle

1. **Received** — capture the request without silently changing its content.
2. **Registered** — assign a stable request ID and record the submission time and origin.
3. **Classified** — identify the request type, target chain or subsystem, and required handling.
4. **Validated** — check required fields, authorization, format, and applicable policies.
5. **Queued** — assign priority and an explicit status.
6. **Routed** — direct an approved request to its designated workflow or layer.
7. **Tracked** — record status changes, decisions, responsible participants, and relevant references.
8. **Closed** — preserve the outcome and the audit trail.

## Operating rules

- This directory is the intake and coordination layer; it is not itself a blockchain or consensus mechanism.
- A request is not considered approved merely because it has been received or registered.
- Do not execute transactions, publish to a chain, or trigger irreversible actions from intake alone.
- Preserve the original request and record subsequent changes as traceable events.
- Keep secrets, private keys, seed phrases, and credentials out of this repository.
- Record timestamps with an explicit timezone and use a consistent machine-readable format (ISO 8601).
- Route only validated and authorized requests.

## Initial structure

The directory will be expanded in controlled stages. The first file establishes the purpose and operating contract. Supporting schemas, request records, indexes, automation, and reports should be added only after their formats and workflows are defined and tested.

## Status

**Foundation created.** The intake policy is documented. No request-processing automation or blockchain integration is implied by this document.

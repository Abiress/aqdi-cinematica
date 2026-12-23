---
id: skill_223
name: ADR Performance Matching
slug: adr-performance-matching
category: Casting and performance
version: 1.0.0
license: Apache-2.0
---

# ADR Performance Matching

## Purpose
Execute the **ADR Performance Matching** filmmaking workflow within **Casting and performance**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for ADR Performance Matching.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_223`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

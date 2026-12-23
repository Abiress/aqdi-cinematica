---
id: skill_424
name: Audio QC
slug: audio-qc
category: Music and final sound
version: 1.0.0
license: Apache-2.0
---

# Audio QC

## Purpose
Execute the **Audio QC** filmmaking workflow within **Music and final sound**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Audio QC.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_424`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

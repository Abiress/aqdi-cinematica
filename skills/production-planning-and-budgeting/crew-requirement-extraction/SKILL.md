---
id: skill_230
name: Crew Requirement Extraction
slug: crew-requirement-extraction
category: Production planning and budgeting
version: 1.0.0
license: Apache-2.0
---

# Crew Requirement Extraction

## Purpose
Execute the **Crew Requirement Extraction** filmmaking workflow within **Production planning and budgeting**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Crew Requirement Extraction.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_230`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

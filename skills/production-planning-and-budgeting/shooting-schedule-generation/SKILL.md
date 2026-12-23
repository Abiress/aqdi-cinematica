---
id: skill_240
name: Shooting Schedule Generation
slug: shooting-schedule-generation
category: Production planning and budgeting
version: 1.0.0
license: Apache-2.0
---

# Shooting Schedule Generation

## Purpose
Execute the **Shooting Schedule Generation** filmmaking workflow within **Production planning and budgeting**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Shooting Schedule Generation.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_240`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

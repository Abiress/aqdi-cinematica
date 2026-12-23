---
id: skill_201
name: Casting Brief Creation
slug: casting-brief-creation
category: Casting and performance
version: 1.0.0
license: Apache-2.0
---

# Casting Brief Creation

## Purpose
Execute the **Casting Brief Creation** filmmaking workflow within **Casting and performance**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Casting Brief Creation.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_201`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

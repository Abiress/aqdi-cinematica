---
id: skill_206
name: Audition Evaluation
slug: audition-evaluation
category: Casting and performance
version: 1.0.0
license: Apache-2.0
---

# Audition Evaluation

## Purpose
Execute the **Audition Evaluation** filmmaking workflow within **Casting and performance**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Audition Evaluation.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_206`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

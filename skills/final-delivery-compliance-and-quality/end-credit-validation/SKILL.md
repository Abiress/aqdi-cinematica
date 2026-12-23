---
id: skill_487
name: End Credit Validation
slug: end-credit-validation
category: Final delivery, compliance and quality
version: 1.0.0
license: Apache-2.0
---

# End Credit Validation

## Purpose
Execute the **End Credit Validation** filmmaking workflow within **Final delivery, compliance and quality**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for End Credit Validation.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_487`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

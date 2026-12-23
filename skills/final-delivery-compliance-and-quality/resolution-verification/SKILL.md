---
id: skill_480
name: Resolution Verification
slug: resolution-verification
category: Final delivery, compliance and quality
version: 1.0.0
license: Apache-2.0
---

# Resolution Verification

## Purpose
Execute the **Resolution Verification** filmmaking workflow within **Final delivery, compliance and quality**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Resolution Verification.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_480`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

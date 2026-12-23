---
id: skill_090
name: Documentary Fact Verification
slug: documentary-fact-verification
category: Research and authenticity
version: 1.0.0
license: Apache-2.0
---

# Documentary Fact Verification

## Purpose
Execute the **Documentary Fact Verification** filmmaking workflow within **Research and authenticity**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Documentary Fact Verification.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_090`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

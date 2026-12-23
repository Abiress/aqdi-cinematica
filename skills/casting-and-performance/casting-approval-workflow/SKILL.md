---
id: skill_225
name: Casting Approval Workflow
slug: casting-approval-workflow
category: Casting and performance
version: 1.0.0
license: Apache-2.0
---

# Casting Approval Workflow

## Purpose
Execute the **Casting Approval Workflow** filmmaking workflow within **Casting and performance**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Casting Approval Workflow.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_225`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

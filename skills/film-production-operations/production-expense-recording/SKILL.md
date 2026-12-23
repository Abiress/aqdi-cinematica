---
id: skill_296
name: Production Expense Recording
slug: production-expense-recording
category: Film production operations
version: 1.0.0
license: Apache-2.0
---

# Production Expense Recording

## Purpose
Execute the **Production Expense Recording** filmmaking workflow within **Film production operations**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Production Expense Recording.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_296`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

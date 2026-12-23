---
id: skill_300
name: Production Completion Audit
slug: production-completion-audit
category: Film production operations
version: 1.0.0
license: Apache-2.0
---

# Production Completion Audit

## Purpose
Execute the **Production Completion Audit** filmmaking workflow within **Film production operations**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Production Completion Audit.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_300`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

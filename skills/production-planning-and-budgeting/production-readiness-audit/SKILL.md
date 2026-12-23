---
id: skill_250
name: Production Readiness Audit
slug: production-readiness-audit
category: Production planning and budgeting
version: 1.0.0
license: Apache-2.0
---

# Production Readiness Audit

## Purpose
Execute the **Production Readiness Audit** filmmaking workflow within **Production planning and budgeting**.

## Inputs
- `project_id` (string, optional): Target project identifier.
- `payload` (object): Domain-specific parameters for Production Readiness Audit.

## Outputs
- `status` (string): Execution status (`completed` | `validated` | `blocked`).
- `skill_id` (string): `skill_250`
- `result` (object): Structured filmmaking artifact or validation report.

## Safety & Governance
- Preserve filmmaker creative authority.
- Never embed secrets or upload private scripts/media without explicit approval.

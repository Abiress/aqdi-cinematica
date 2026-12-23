# Security Policy

## Reporting a Vulnerability
Please report security vulnerabilities responsibly via GitHub Security Advisories or directly to the AQDI maintainers. Do not open public issues for undisclosed security vulnerabilities.

## Security Guarantees
- **No Embedded Secrets**: API keys are loaded strictly from environment variables and never committed.
- **Sandboxed Execution**: Skill scripts execute with path restrictions, resource limits, and audit logging.
- **Consent & Likeness Protection**: Biometric, voice cloning, and digital likeness operations require explicit consent records.
- **Human Approval Gates**: Publishing, distribution submissions, financial commitments, contract approvals, and external uploads require explicit human approval.
- **Original Media Preservation**: Media ingestion never overwrites original camera files and verifies SHA-256 checksums.

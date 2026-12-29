# Security Policy

## Reporting a Vulnerability

Please report suspected security vulnerabilities privately to the Duo-machina maintainers rather than opening a public GitHub issue.

Include:
- Affected version or commit SHA
- Reproduction steps or proof of concept
- Potential impact

## Security Baseline

QMS Engine enforces:
- Secure, HTTP-only session cookies and CSRF protection
- Django password hashing and login throttling / temporary lockout
- Append-only `AuditEvent` trail with SHA-256 hash chaining
- Server-side MIME type, extension, size limit, and SHA-256 checks for uploaded documents and evidence
- Least-privilege object storage access (MinIO / S3-compatible)
- Explicit separation of duties on document approvals and internal audit independence

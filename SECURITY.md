# Security Policy

## Reporting a Vulnerability

We take security seriously. If you discover a security vulnerability in Compliance OS, please report it responsibly.

**Please do NOT open a public issue for security vulnerabilities.**

Instead, email us directly at **security@pluggedspace.org** with:

- A description of the vulnerability
- Steps to reproduce it
- Affected versions
- Any potential impact

## What to expect

- We will acknowledge receipt of your report within **48 hours**.
- We will provide an initial assessment within **5 business days**.
- We will keep you informed of progress toward a fix.
- We will credit you for the discovery (unless you prefer to remain anonymous).

## Scope

The following are in scope:

- The Compliance OS Django application
- The Docker deployment configuration
- Authentication and authorization logic
- Data handling and storage

## Out of scope

- Third-party dependencies (report these to their respective maintainers)
- Issues in your own deployment configuration
- Social engineering attacks

## Security Best Practices for Deployments

- Always set a strong, unique `SECRET_KEY` in production.
- Set `DEBUG=False` in production.
- Restrict `ALLOWED_HOSTS` to your actual domain(s).
- Use HTTPS in front of the application.
- Keep the application and its dependencies up to date.
- Use strong database credentials.
- Do not commit `.env` files or API keys to version control.
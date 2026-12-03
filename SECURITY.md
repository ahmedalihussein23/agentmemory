# Security

AgentMemory stores data locally in SQLite and performs no network requests. Data is not encrypted by this MVP.

- Do not store passwords, API keys, or sensitive personal data.
- Keep the SQLite file in a user-controlled directory with restrictive permissions.
- Review data before sharing database files or JSON exports.
- Report vulnerabilities through GitHub's private security reporting when available.

No external security audit has been performed.

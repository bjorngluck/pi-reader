# Security policy

## Supported versions

| Version | Support |
|---------|---------|
| `main` | Current tree. Security fixes land here first |

## Reporting a vulnerability

**Please do not open a public GitHub issue for security vulnerabilities.**

Instead:

1. Email the maintainer via the address listed on [github.com/bjorngluck](https://github.com/bjorngluck), **or**
2. Use [GitHub private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing/privately-reporting-a-security-vulnerability) on [bjorngluck/pi-reader](https://github.com/bjorngluck/pi-reader) if enabled for the repository.

Include:

- Description of the issue and impact
- Steps to reproduce
- Affected commit if known
- Whether you plan a public write-up

## What stays off the public tree

- `wifi.json` and `reader.json`
- Pairing codes, reader keys, TLS private keys
- Live gateway hostnames and addresses

USB flash does not copy credentials. The gateway refuses key material in the environment.

Support for ordinary bugs and setup problems is [GitHub Issues](https://github.com/bjorngluck/pi-reader/issues).

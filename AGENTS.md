# Agent notes

These notes are for coding agents working in this repository. Operator setup stays in [CONTRIBUTING.md](CONTRIBUTING.md) and the [wiki](https://pi-reader-docs.hacknow.info/).

Read [docs/CONVENTIONS.md](docs/CONVENTIONS.md) before any firmware change. [docs/FIRMWARE_SPEC.md](docs/FIRMWARE_SPEC.md) is binding for firmware and OTA.

## Public-repo hygiene

Anything committed here is public. Use generic names in code, tests, docs, and commit messages.

- Hosts: `gateway.example.com`, `host-a.example.com`, `example.com`.
- Addresses: `192.0.2.10` and other RFC 5737 documentation addresses. The setup access point is `192.168.4.1`.
- The published wiki is `pi-reader-docs.hacknow.info`.
- Do not use real fleet hostnames, real addresses, or live gateway names.
- Do not add em dashes in new prose. Use a period, a comma, or parentheses.

## Docs

Operator pages live in `wiki/`. A user-visible change updates the matching wiki page in the same change. Run `python3 tools/check_secrets.py` before a commit that touches docs.

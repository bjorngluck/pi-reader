# Contributing to Pi Reader

Thanks for your interest in Pi Reader. The project is maintained by **Björn Glück** as the primary owner and approver. Contributions are welcome now that it is open source.

## How collaboration works

| You can | Maintainer |
|---------|------------|
| Open **Issues** (bugs, features, questions, support) | Triages, labels, prioritizes |
| Discuss in Issues / Discussions | Decides roadmap fit |
| Open **Pull Requests** | Reviews, requests changes, merges or closes |
| Fork and experiment | Fully encouraged under [MIT License](LICENSE) |

**Only the maintainer merges to `main`** and cuts releases. Opening a PR is a proposal.

## License

All contributions are offered under the **[MIT License](LICENSE)**. By submitting a PR you confirm you have the right to contribute the code and agree it may be distributed under the MIT license.

## Getting started

- Read the [README](README.md) and the [wiki](https://pi-reader-docs.hacknow.info/).
- Firmware changes start with [docs/CONVENTIONS.md](docs/CONVENTIONS.md). [docs/FIRMWARE_SPEC.md](docs/FIRMWARE_SPEC.md) is binding for firmware and OTA.
- Look for issues tagged `good first issue` or `help wanted`.

## Running tests

```
python3 -m unittest tests.fw.test_reader
python3 -m unittest discover -s tests/gateway
python3 tools/check_secrets.py
```

Host tests check firmware commands and gateway behavior. They cannot see whether the e-ink glass painted a page.

## Documentation

Operator docs live in **`wiki/`** (MkDocs, published at [pi-reader-docs.hacknow.info](https://pi-reader-docs.hacknow.info/)). Engineering notes live in **`docs/`**.

| Do | Don't |
|----|--------|
| Update the existing wiki page when a feature ships | Leave a user-visible change undocumented |
| Prefer the same PR as the code for operator-facing changes | Put PLAN or SPEC checklists in the operator nav |
| Keep example hosts as `gateway.example.com` | Put live hostnames, addresses, or secrets in docs |

Full wiki edit flow: [wiki/developers/contributing-docs.md](wiki/developers/contributing-docs.md).

## Issues

Support goes through [GitHub Issues](https://github.com/bjorngluck/pi-reader/issues).

**Good issues include:**
- Clear title and description
- Expected vs actual behavior
- Firmware version, commit, or gateway notes
- Steps to reproduce
- Relevant logs with secrets removed (`wifi.json`, `reader.json`, pairing codes, keys)

Security issues: see [SECURITY.md](SECURITY.md). Do not open a public issue for a vulnerability.

Feature requests are welcome and will be considered against the current reader.

Questions can also go to [GitHub Discussions](https://github.com/bjorngluck/pi-reader/discussions).

## Pull requests

1. Fork the repo and create a branch.
2. Prefer small, focused PRs.
3. Include a clear description of what and why. Link related issues.
4. Update tests and documentation where relevant. Update the matching wiki page for a user-visible change.
5. Run the host tests and `python3 tools/check_secrets.py`. For wiki edits run `mkdocs build --strict` when you can.
6. Be responsive to review comments.

### What we look for

- Fits the reader: pre-rendered pages, small firmware, no credentials in the flash
- Clean code, updated docs, and no secrets
- No change to locked panel sequences, the safe boot layer, setup save logic, or OTA unless the maintainer asked for it

## Questions and community

Open an [Issue](https://github.com/bjorngluck/pi-reader/issues) for support, or use [Discussions](https://github.com/bjorngluck/pi-reader/discussions).

If you want to fund development: [GitHub Sponsors](https://github.com/sponsors/bjorngluck) or [Buy me a coffee](https://www.buymeacoffee.com/bjorngluck). Wiki: [Support the project](https://pi-reader-docs.hacknow.info/support/).

Thank you for helping make Pi Reader better.

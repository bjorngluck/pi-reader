# TLS and pairing

The reader checks TLS with ISRG Root X1, then ISRG Root X2. Verification is never turned off. NTP runs before the handshake. If NTP fails, Check for updates is skipped.

HMAC stays on top of TLS. `GET /manifest.json`, `GET /files/<name>`, and `POST /report` need `X-Device` and `X-Signature`. `GET /health` and `POST /pair` are the exceptions.

Book routes use the user code in `X-Code`.

## Pair

1. On the gateway host: `python3 tools/publish.py pair` or `docker compose run --rm gateway pair`.
2. The code expires in 10 minutes.
3. Enter it on the phone setup form. The reader stores the code.
4. Check for updates redeems the code when the reader has no key, then stores the key in `reader.json`.

`wifi.json` and `reader.json` stay on the card. They are never published.

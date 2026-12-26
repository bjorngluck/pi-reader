# Sync and updates

Sync books and Check for updates turn the station on for that step only.

| Panel | Meaning |
|-------|---------|
| Not paired | No reader key yet. Put a pairing code in setup, then check again |
| No gateway saved | Setup did not store a gateway URL |
| Gateway not reached | TLS, DNS, or the gateway is down |
| Bad update | Manifest or hash check failed |
| Up to date | The published version is not newer |

The gateway being down fails the sync only. Books already on the card stay readable.

Uploaded logs need `gateway/deploy/local/logs` owned by uid 10001. If Docker created that folder as root, the reader shows Failed.

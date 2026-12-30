# Gateway

The gateway is an HTTPS update and book service. It serves a directory that `publish` wrote, stores books, merges reading places, and accepts uploaded logs.

Name in these docs: `gateway.example.com`. Port: `10443`.

The process always speaks TLS. It does not speak ACME. Drop `fullchain.pem` and `tls.key` into the certs mount.

- [TLS and pairing](tls-pairing.md)
- [Web pages](web.md)
- [Publish firmware](publish.md)
- [Run the gateway](../getting-started/gateway.md)

A GET or HEAD for `https://gateway.example.com:10443/` opens `/ui`. `/ui` answers only from a private or loopback address, and it stays off until a password is set.

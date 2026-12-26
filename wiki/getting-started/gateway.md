# Run the gateway

The gateway is the HTTPS update and book service. Default name in the docs: `gateway.example.com`. Default port: `10443`.

## Start Compose

```
mkdir -p gateway/deploy/local/certs gateway/deploy/local/releases gateway/deploy/local/logs
cp gateway/deploy/.env.example gateway/deploy/.env
# Drop fullchain.pem and tls.key into gateway/deploy/local/certs.
chown 10001:10001 gateway/deploy/local/logs
cd gateway/deploy
docker compose up -d --build
```

The logs folder must exist and be owned by uid 10001 before the container starts.

## Pair a reader

```
docker compose run --rm gateway pair
```

`pair` prints a one-time code that expires in 10 minutes. Put that code on the phone setup form. Check for updates redeems it when the reader has no key.

## Next

- [TLS and pairing](../gateway/tls-pairing.md)
- [Web pages](../gateway/web.md)
- [Publish firmware](../gateway/publish.md)
- Full service notes: [gateway/README.md](https://github.com/bjorngluck/pi-reader/blob/main/gateway/README.md)

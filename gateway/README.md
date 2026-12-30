# Gateway

HTTPS update and book service for one reader. It serves a directory that `publish` wrote, records `POST /report`, stores books and profiles, and swaps a one-time pairing code for a per-reader HMAC key.

The certificate is a wildcard (or any other certificate) dropped into `/certs` by something outside this process. This service does not speak ACME. When the cert or key file mtime changes, or the process receives SIGHUP, it reloads the TLS context.

The closed case has no SD slot and no USB, so this service is the field update and book path. USB flash (`./flash.sh`) is only for an open board, and it does not copy credentials. Books, `/ui` pages, upload, profiles, and progress are current.

Name: `gateway.example.com`. Default listen port: `10443`.

HMAC stays on top of TLS. `GET /manifest.json`, `GET /files/<name>`, and `POST /report` need `X-Device` and `X-Signature`. Unsigned calls get 401. `GET /health` and `POST /pair` are the exceptions: health carries no data, and pair is how a reader obtains its key.

## Layout inside the container

The image now holds renderer/render.py, bookfmt.py and the two DejaVu Serif fonts, so books can be converted inside the container.

| Mount | Mode | Contents |
| --- | --- | --- |
| `/certs` | read-only | `fullchain.pem` (leaf plus intermediates) and `tls.key`. External automation replaces these to rotate a wildcard. |
| `/releases` | read-write | `publish` output: `manifest.json` and `files/` |
| `/data` | read-write | Pairing codes, per-reader keys, and reports. Each file is mode 600. |

Non-secret settings (port, cert paths, log level) come from the environment or from one JSON file (`gateway/config.example.json`). Do not put key material in the environment. The process refuses `GATEWAY_SECRET`, `GATEWAY_TOKEN`, `GATEWAY_PASSWORD`, and `GATEWAY_HMAC_KEY`.

Logs go to stdout.

## Publish and pair

On the host, from a checkout:

```
python3 tools/publish.py pair
python3 tools/publish.py --src DIR --dest /srv/pi-reader/releases --key /srv/pi-reader/reader.key --channel dev
```

`DIR` is the tree to ship. Use `--src firmware`. The reader posts a pairing code to `/pair` during phone setup, then stores the returned key on the card. `./flash.sh` copies the setup code and the public roots. It does not copy `wifi.json` or `reader.json`.

In Compose, the same entrypoint:

```
docker compose run --rm gateway pair
docker compose run --rm gateway publish --channel dev
```

`pair` prints a one-time code that expires in 10 minutes. The reader posts that code to `/pair` and stores the returned key in its protected config. A code that is expired or already used is rejected. Publish counts up from the last published manifest by itself, `--version` is an optional override, and the reader only installs a higher number. Every publish is a full release and includes `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, and both root certs. The root certs land at the flash root. `--core` is accepted and changes nothing. `reader.json`, `wifi.json`, and `*.key` are never published.

## Run

```
mkdir -p gateway/deploy/local/certs gateway/deploy/local/releases gateway/deploy/local/logs
cp gateway/deploy/.env.example gateway/deploy/.env
# Drop fullchain.pem and tls.key into gateway/deploy/local/certs.
# chmod 600 the key. chmod 644 the certificate. chown 10001:10001 both.
chown 10001:10001 gateway/deploy/local/logs
cd gateway/deploy
docker compose config
docker compose up -d --build
docker compose ps
docker compose logs --tail 50 gateway
```

`.env` is only for Compose substitution of the bind address and the published port (`192.0.2.10` and `10443` in the example). It is not passed in as an env file. The container still listens on `GATEWAY_PORT` (default 10443).

The container runs as uid 10001, with a read-only root filesystem, `cap_drop: ALL`, and `no-new-privileges`. `/tmp` is a tmpfs. The image is `python:3.12-slim` and has no certificates or keys in its layers.

Uploaded reader logs are written to `gateway/deploy/local/logs`, mounted at `/data/logs`. That folder has to exist on the host and be owned by uid 10001 before the container starts. If Docker creates it as root, the process cannot write there, the startup log says `/data/logs is not writable`, and the reader shows Failed. The commands are `mkdir -p gateway/deploy/local/logs` and `chown 10001:10001 gateway/deploy/local/logs`.

`GET /health` returns an empty 200. The Compose healthcheck is a loopback probe of that path. The reader never uses that probe and never turns verification off.

To reload after a cert rotation: replace the files in `gateway/deploy/local/certs` (the mount is the whole directory, so automation can rename into place), or `docker kill -s HUP <container>`.

To stop: `docker compose down`

## Web pages

A GET or HEAD for `https://gateway.example.com:10443/` returns 302 to `/ui`. `/ui` is served on the gateway port. It answers only from a private or loopback address, and it stays off until a password is set. From `gateway/deploy`:

```
docker compose run --rm gateway web-passwd
```

The command asks for the password twice. It must be 8 or more characters, and both entries must match.

The pages are Books, Profiles, Upload, Jobs, Devices, Firmware, and Settings. A Light, Dark, and Auto switch sets the `theme` cookie. On a phone the page title and a menu button replace the bar.

Books shows each title as a cover. `/ui/book/TITLE` shows the cover, the text sizes, the file size, the page count, and the book id, then who is reading or has finished that book. Rename, Change cover, Add text size, and Delete open from buttons. Delete asks for confirmation. Rename and cover keep the book id, so reading places stay. The original upload is kept in `/data/sources` so another text size can be made. The books command also takes: rm FILE, mv OLD NEW, cover TITLE IMAGE, recover. GET /library (X-Code) lists name, byte size and cover id for the reader.

Profiles lists each profile. A profile page shows books still being read and books finished. Tapping a cover opens Move and Remove. Both ask for confirmation. Remove drops that profile's place for the book. The book file stays in the library.

`/ui/upload` takes an epub, a pdf with text, or a txt file, up to 32 MB. It also takes a title, a size from 12 to 30, and an optional png or jpg cover. `/ui/jobs` shows queued, running, done, and failed. The books folder (`/releases/books`) must be writable by uid 10001. A cover uploaded with a book, or `books add --cover IMAGE`, is also written into the book file for the reader shelf.

Devices shows one tile per reader that has posted progress: name, last sync, firmware version, free space, and the number of books on its card. A reader on firmware that does not send an id shows as Older reader. `/ui/device/ID` lists the books on that card, and can rename the reader or Forget this reader. A forgotten reader comes back the next time it syncs.

Settings saves a display timezone. The default is UTC. Times on the pages use that zone. Times sent to readers stay unchanged.

## Reverse proxy

The process always speaks TLS. A proxy in front of it can forward `gateway.example.com:10443` to the published port, or it can present the same certificate and connect onward to the gateway. Point the reader's gateway URL at `https://gateway.example.com:10443`. The reader checks the hostname without the port, against one of the two roots in its protected core (ISRG Root X1, then ISRG Root X2, unless those files have been swapped).

## systemd

For a checkout that is not using Compose:

```
[Unit]
Description=Pi Reader gateway

[Service]
ExecStart=/usr/bin/python3 -m gateway serve
WorkingDirectory=/srv/pi-reader
Environment=GATEWAY_PORT=10443
Environment=GATEWAY_CERT_FILE=/srv/pi-reader/certs/fullchain.pem
Environment=GATEWAY_KEY_FILE=/srv/pi-reader/certs/tls.key
Environment=GATEWAY_PUBLISH=/srv/pi-reader/releases
Environment=GATEWAY_DATA=/srv/pi-reader/data
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Those environment values are paths and a port. The key file itself stays on disk.

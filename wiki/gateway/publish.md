# Publish firmware

Publish the same tree you would flash, so the card and the gateway carry the same files.

```
python3 tools/publish.py --src firmware --dest gateway/deploy/local/releases --key gateway/deploy/local/code --channel dev
```

On the gateway host, run `tools/setup_gate.sh` once, then `tools/gate.py` before `tools/publish.py`.

Publish counts up from the last manifest. The reader only installs a higher number. Every publish is a full release and includes the core files. `wifi.json` and `reader.json` are never published.

A git push does not update the gateway. A publish does not flash a reader that is not checking for updates.

A normal manifest cannot replace `boot.py`, `update.py`, `setup_ap.py`, `tlsclient.py`, the two root certificates, `wifi.json`, or `reader.json`.

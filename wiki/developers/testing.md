# Testing

```
python3 -m unittest tests.fw.test_reader
python3 -m unittest discover -s tests/gateway
python3 tools/check_secrets.py
python3 tools/gate.py
```

`tools/gate.py` is the firmware gate: import, buffer, secret, unit tests, mpy-cross, and upgrade steps.

Host tests check that refresh commands were sent. They cannot see whether the glass painted the page.

Docs:

```
pip install -r requirements-docs.txt
mkdocs build --strict
```

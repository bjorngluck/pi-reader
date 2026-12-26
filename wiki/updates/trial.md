# Trial install and restore

A new image is a trial. Close the cover once so the reader writes a good sleep. Three boots without that sleep restore the previous files.

`boot.py` runs `update.boot` before the reader loads. Each file is downloaded to `name.new`, checked, and renamed onto the live name. `version.py` is written last. A power cut leaves the old or the new complete file.

`boot.py`, `update.py`, and `guard.py` are the safe boot layer. A broken reader build cannot stop that layer.

If the check finds the same or an older version, the panel shows Up to date.

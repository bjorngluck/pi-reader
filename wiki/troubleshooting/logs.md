# Logs

The reader appends one line to `/sd/log.txt` after the draw for that press. At 1 MB the file becomes `/sd/log.old`.

House, Settings, Upload log sends those files to the gateway. The screen shows Sent or Failed. The card keeps both files.

The gateway writes `gateway/deploy/local/logs/reader-YYYYMMDD-HHMMSS.log`. There is no web page for those files.

Strip Wi-Fi passwords, reader keys, and pairing codes before you paste a log into an issue.

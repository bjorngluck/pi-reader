# Check for updates

House, Settings, Check for updates runs one manual check. It does not run on boot and it does not run on a timer.

1. The station turns on for this step.
2. NTP runs first. If NTP fails, the check is skipped.
3. A stored pairing code is redeemed when the reader has no key.
4. The reader fetches `/manifest.json`.
5. A newer version is installed as a trial when each file hash matches.

The corner shows Wi-Fi once the station is up, including while the files copy. The station turns off when the step finishes.

USB flash stays the open-case path.

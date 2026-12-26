# First boot and Wi-Fi

When `/sd/wifi.json` or `/sd/config.json` has an `ssid` and a `password`, boot leaves the radio off and opens the book.

A card with neither waits before the radio starts, so USB stays up.

## Open setup

1. Press **Home** (house).
2. The panel shows the `pi-reader` network, the session password, and `http://192.168.4.1`.
3. On the phone, join that network and open the page.
4. Submit the home network, the gateway URL, and a pairing code.

Menu on the setup screen opens the book and leaves the radio off.

A successful join writes `wifi.json`. It does not set the clock and it does not post `/pair`. Pairing happens later, when Check for updates redeems a stored code.

The setup password stays the same across reboots of that setup session until a new setup starts.

If the join fails, the error stays on the panel and the phone page until a later attempt succeeds.

## After setup

House, Settings, Wi-Fi shows saved or not set. Confirm starts the existing setup screen. The setup network still starts only after House is pressed there.

Saving the form writes the typed network, gateway, and code, then joins. It does not call pairing.

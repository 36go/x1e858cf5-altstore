# olliE's Bench — AltStore Source

AltStore Classic source for three sideload builds:

| App | Version | Bundle ID |
|---|---|---|
| Instagram + Regram | 457.0.0 (1120547232) | `com.ollie.ig457` |
| WhatsApp + Watusi | 26.46.74 (1123376913) | `com.cracked.whatsapp.4317106` |
| Snapchat + Iris | 14.17.1 (14.17.1.0) | `com.iris.cracked.4316845` |

## Source URL

```
https://36go.github.io/bench-altstore/source.json
```

AltStore Classic: **Browse → Sources → + → paste the URL**.

AltStore PAL is only available in the EU, Japan, and Brazil. In Jordan use
AltStore Classic with AltServer on Windows or macOS.

## Install AltStore Classic (Windows)

1. Download AltServer from https://altstore.io and install it.
2. Connect the iPhone by USB, unlock it, and tap **Trust**.
3. Open AltServer in the Windows notification area, select the iPhone,
   then **Install AltStore**.
4. Enter the Apple ID and password when prompted.
5. On the iPhone: **Settings → General → VPN & Device Management** →
   trust the developer profile.
6. Open AltStore, sign in, and let it finish installing its mail plug-in.
7. Add the source URL above.
8. Install the apps.

AltServer must be running on the same network for Wi-Fi refresh. The free
Apple ID certificate expires every 7 days; AltStore refreshes it while
AltServer is reachable.

Free Apple ID limits: 3 active apps, 10 App IDs per 7 days. The Regram build
uses 10 bundle IDs on its own (main + 9 extensions), so install it first
after a weekly reset if you hit `9120`.

## Updates

AltStore only offers an update when the version or build number changes.
A rebuilt IPA with the same `CFBundleShortVersionString` and
`CFBundleVersion` is treated as the same release.

Release flow:

1. Rebuild the IPA and bump both fields in `Info.plist`:
   - `CFBundleShortVersionString` (marketing version)
   - `CFBundleVersion` (build number)
2. Create a new GitHub release and upload the new IPA, for example `v1.1`.
3. Regenerate the source with the new download base:

```bash
cd /home/windows/Desktop/iris
./venv/bin/python altstore/make_source.py \
  --download-base https://github.com/36go/bench-altstore/releases/download/v1.1
```

4. Commit and push `altstore/source.json` and `altstore/icons/`.
5. In AltStore, open the source and pull to refresh. The new version appears
   on the app page. Installed copies show **Update**.

The source is a catalog. It does not bypass Apple signing, the 7-day
certificate, or the App ID limit. Signing is still done by AltStore with the
Apple ID configured on the device.

## Regenerate

`make_source.py` reads each IPA's `Info.plist`, extracts the icon, reads the
privacy usage strings, and writes `source.json` plus `icons/`.

```bash
./venv/bin/python altstore/make_source.py
```

Defaults point at the current Pages URL and `v1.0` release. Override with
`--asset-base` and `--download-base` when the host or tag changes.

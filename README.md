# IRIS Licensed Sideload Archive

Public AltStore Classic source for three rebuilt IPAs. Every build opens on
the IRIS license gate: username, password, and license key are required
before the app runs.

Source URL:

```
https://raw.githubusercontent.com/36go/x1e858cf5-altstore/main/source.json
```

| App | Version | Bundle ID | Extensions | App IDs |
|---|---|---|---|---|
| Instagram + Regram | 457.0.1 (1120547233) | `com.ollie.ig457` | none | 1 |
| WhatsApp + Watusi | 26.46.75 (1123376914) | `com.cracked.whatsapp.4317106` | Share only | 2 |
| Snapchat + Iris | 14.17.2 (14.17.2.0) | `com.iris.cracked.4316845` | none | 1 |

## Install

### AltStore source

1. Install AltServer from https://altstore.io.
2. Connect the iPhone by USB, unlock, tap **Trust**.
3. AltServer tray icon → device → **Install AltStore** → Apple ID.
4. iPhone: **Settings → General → VPN & Device Management** → trust the
   developer profile.
5. Open AltStore → **Browse → Sources → +** → paste the source URL above.
6. Install the apps from the source.

### Direct IPA install

Download the IPA from the `v1.3` release, move it to the iPhone (AirDrop,
iCloud Drive, Files), then AltStore → **My Apps** → **+** → pick the IPA.
AltStore re-signs it with the Apple ID already configured.

Free Apple ID: 3 active apps, 10 App IDs per 7 days, certificate expires
every 7 days. This set uses four App IDs (WhatsApp keeps its Share
extension). Keep AltServer reachable on the same network so AltStore can
refresh in the background.

## IRIS license gate

Each IPA carries a small standalone dylib that presents a full-screen
login on launch. A correct username, password, and HMAC-signed license key
unlock the app and store a signed session until the license expires.

- License format: `IRIS-<unix-expiry>-<64 hex HMAC-SHA256>`
- Session key: `IRISLIC_SESSION_V1` in `NSUserDefaults`
- Failed or missing login: the app stays on the gate
- Expired session: the gate returns on next launch

License credentials are issued by the archive owner and are not published
here.

## Iris caveat

The launch gate is active on the Snapchat + Iris build, but Iris's own
vendor account/license layer is separate and still governs its in-app
feature panel. The IRIS gate controls this build; it does not bypass the
vendor server.

## Rebuild flow

```bash
cd /home/windows/Desktop/iris
./venv/bin/python build_wa.py
./venv/bin/python build_ig_regram.py
./venv/bin/python license/inject_license.py \
  --app <build>/Payload/<App>.app \
  --out cracked_apps/<App>_LICENSED.ipa \
  --version <version>
./venv/bin/python altstore/make_source.py \
  --ipa-dir licensed_ipas \
  --download-base https://github.com/36go/x1e858cf5-altstore/releases/download/v1.3
```

Release flow:

1. Build and confirm the new `CFBundleVersion`.
2. `gh release create vX.Y --repo 36go/x1e858cf5-altstore` and upload the IPAs.
3. Regenerate the source with `--download-base` set to the new tag.
4. Commit `source.json`, `icons/`, and `make_source.py`; push.

AltStore only offers an update when version or build number changes.

## Troubleshooting

| Issue | Fix |
|---|---|
| App asks for a license | Enter the username, password and license key issued by the owner. |
| "Invalid parameters" / `9120` | Remove unused apps and wait for the 7-day App ID window. Instagram carries no extensions. |
| "App ID limit reached" | Free ID cap is 10 per 7 days. This set uses four. |
| "Could not download" | Check the source URL in a browser. The repository and v1.3 release are public. |
| App crashes on launch after update | Delete the old app, reinstall from the new IPA. Build number and signature changed. |
| Certificate expired | AltServer must be running; AltStore refreshes when it can reach it. |

## Notes

- Signing is still done by AltStore with the device's Apple ID. Nothing
  here bypasses Apple signing or the 7-day certificate.
- Patching targets specific binaries (`Watusi.dylib`, `Regram.dylib`,
  `iris.dylib`). After an app update, offsets move; rebuild with fresh
  offsets.
- The license gate is a launch lock, not a vendor-server bypass.

# Private Sideload Archive

Private AltStore Classic archive for three rebuilt IPAs. The GitHub
repository is private and Pages is disabled, so the source is not
reachable as a public URL. Everything here is for the device owner.

| App | Version | Bundle ID | Extensions |
|---|---|---|---|
| Instagram + Regram | 457.0.0 (1120547233) | `com.ollie.ig457` | none |
| WhatsApp + Watusi | 26.46.74 (1123376914) | `com.cracked.whatsapp.4317106` | Share only |
| Snapchat + Iris | 14.17.1 (14.17.1.0) | `com.iris.cracked.4316845` | none |

## What changed in v1.1

- Instagram: every nested app extension removed. The old payload carried
  nine `.appex` bundles with `com.burbn.instagram.*` IDs while the main app
  was renamed, which is what produced the AltStore "invalid parameters"
  install error and burned through the free App ID budget. One bundle
  remains, so the install costs one App ID.
- WhatsApp: five of six extensions removed, Share extension kept and
  re-namespaced. Watusi license getters forced true, every license and
  purchase presenter turned into a no-op, `Fouad Raheb` credit replaced
  with `Anonymous`, Regram cross-promo URL pointed at a dead host.
- Instagram/Regram: same license treatment, plus the Regram license
  globals seeded at load so inline gates pass without a receipt.
- Build numbers bumped so AltStore treats these as updates.

## Install options

The repository is private, so `raw.githubusercontent.com` and the release
asset URLs require authentication. The phone will not have it. Use one of
these:

### A. Direct IPA install (simplest)

1. On the PC, download the IPA from the private release:
   `gh release download v1.1 --repo 36go/x1e858cf5-altstore`
2. Move the IPA to the iPhone (AirDrop, iCloud Drive, Files).
3. Open AltStore → **My Apps** → **+** → pick the IPA.
4. AltStore re-signs it with the Apple ID already configured.

The bundled ldid signature is only there to keep the IPA structurally
valid; AltStore replaces it on install.

### B. Private source URL

Host `source.json` and `icons/` plus the IPAs on any HTTPS endpoint the
phone can reach with no auth (local server, private bucket, self-hosted
static host). Then point `downloadURL` and `iconURL` at that host:

```bash
./venv/bin/python altstore/make_source.py \
  --asset-base https://your-host.example/altstore \
  --download-base https://your-host.example/altstore/ipa
```

AltStore Classic: **Browse → Sources → + → paste the URL**.

## AltStore Classic on Windows

1. Install AltServer from https://altstore.io.
2. Connect the iPhone by USB, unlock, tap **Trust**.
3. AltServer tray icon → device → **Install AltStore** → Apple ID.
4. iPhone: **Settings → General → VPN & Device Management** → trust the
   developer profile.
5. Open AltStore, sign in, let it install its Mail plug-in.
6. Add apps by direct IPA install (option A) or a private source (option B).

Free Apple ID: 3 active apps, 10 App IDs per 7 days, certificate expires
every 7 days. Keep AltServer reachable on the same network so AltStore can
refresh in the background. Install the largest app first after a weekly
reset.

## Rebuild flow

```bash
cd /home/windows/Desktop/iris
./venv/bin/python build_wa.py            # WhatsApp + Watusi
./venv/bin/python build_ig_regram.py     # Instagram + Regram
./venv/bin/python altstore/make_source.py
```

`make_source.py` reads each IPA's `Info.plist`, extracts the icon, reads
privacy usage strings, and writes `source.json` plus `icons/`.

Release flow:

1. Build and confirm the new `CFBundleVersion`.
2. `gh release create vX.Y --repo 36go/x1e858cf5-altstore` and upload the IPAs.
3. Regenerate the source with `--download-base` set to the new tag.
4. Commit `source.json`, `icons/`, and the build scripts; push.

AltStore only offers an update when version or build number changes.

## Troubleshooting

| Issue | Fix |
|---|---|
| "Invalid parameters" / `9120` on Instagram | Old payload had nine extensions with mismatched IDs. v1.1 carries none. If the weekly App ID quota is already spent, wait for the 7-day window. |
| "App ID limit reached" | Free ID cap is 10 per 7 days. Each app here now uses one (WhatsApp uses two). Remove unused apps, wait, or use another Apple ID. |
| "Could not download" from source | The repo is private; the phone cannot fetch it. Use direct IPA install or a private host. |
| App crashes on launch after update | Delete the old app, reinstall from the new IPA. Build number changed, signature changed. |
| Certificate expired | AltServer must be running; AltStore refreshes when it can reach it. |

## Notes

- Signing is still done by AltStore with the device's Apple ID. Nothing
  here bypasses Apple signing or the 7-day certificate.
- Patching targets specific binaries (`Watusi.dylib`, `Regram.dylib`).
  After an app update, offsets move; rebuild with fresh offsets.
- Iris was audited, not modified. See `../IRIS_AUDIT.md`.

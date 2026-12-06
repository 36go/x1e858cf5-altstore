#!/usr/bin/env python3
"""Build the AltStore Classic source.json for the bench IPAs.

Reads each .ipa's Info.plist, extracts the app icon, and writes a source
that AltStore can consume. Re-run after every rebuild; AltStore only sees
an update when version/buildVersion changes.
"""

import argparse
import json
import plistlib
import shutil
import zipfile
from datetime import datetime, timezone
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent

DEFAULT_ASSET_BASE = "https://raw.githubusercontent.com/36go/x1e858cf5-altstore/main"
DEFAULT_DOWNLOAD_BASE = "https://github.com/36go/x1e858cf5-altstore/releases/download/v1.1"
DEFAULT_REPO = "https://github.com/36go/x1e858cf5-altstore"

ORDER = [
    "com.ollie.ig457",
    "com.cracked.whatsapp.4317106",
    "com.iris.cracked.4316845",
]

# Entitlements verified from the code signature of every Mach-O in each IPA.
# application-identifier and team-identifier are excluded per AltStore docs.
ENTITLEMENTS = {
    "com.ollie.ig457": ["get-task-allow"],
    "com.cracked.whatsapp.4317106": [],
    "com.iris.cracked.4316845": [],
}

APPS = {
    "com.ollie.ig457": {
        "name": "Instagram + Regram",
        "subtitle": "Instagram 457.0.0 with Regram 7.3",
        "description": (
            "Instagram 457.0.0 with Regram 7.3. License gates closed, "
            "developer credit removed, nested extensions stripped so a "
            "free Apple ID installs it with a single App ID."
        ),
        "tintColor": "#E1306C",
    },
    "com.cracked.whatsapp.4317106": {
        "name": "WhatsApp + Watusi",
        "subtitle": "WhatsApp 26.46.74 with Watusi 1.1",
        "description": (
            "WhatsApp 26.46.74 with Watusi 1.1. License and purchase prompts "
            "closed, developer credit removed, Regram cross-promo disabled, "
            "extra extensions stripped for a clean sideload."
        ),
        "tintColor": "#25D366",
    },
    "com.iris.cracked.4316845": {
        "name": "Snapchat + Iris",
        "subtitle": "Snapchat 14.17.1 with Iris",
        "description": (
            "Snapchat 14.17.1 with Iris. "
            "All Iris features are included."
        ),
        "tintColor": "#FFFC00",
    },
}

ICON_CANDIDATES = [
    "Icon-60-Prod@2x.png",
    "AppIcon60x60@2x.png",
    "AppIcon60x60@3x.png",
    "Icon-60@2x.png",
    "Icon-60@3x.png",
]


def app_info(zf):
    """Return (app_dir, Info.plist dict) for the top-level .app in an IPA."""
    for name in zf.namelist():
        parts = name.split("/")
        if len(parts) == 3 and parts[0] == "Payload" and parts[1].endswith(".app") and parts[2] == "Info.plist":
            return parts[1], plistlib.loads(zf.read(name))
    raise SystemExit("no Payload/*.app/Info.plist found")


def pick_icon(zf, app_dir):
    names = set(zf.namelist())
    prefix = f"Payload/{app_dir}/"
    for candidate in ICON_CANDIDATES:
        if prefix + candidate in names:
            return candidate

    # Largest top-level PNG whose name looks like an app icon.
    best = None
    best_size = -1
    for info in zf.infolist():
        if not info.filename.startswith(prefix):
            continue
        rest = info.filename[len(prefix):]
        if "/" in rest or not rest.lower().endswith(".png"):
            continue
        low = rest.lower()
        if not (low.startswith("appicon") or low.startswith("icon")):
            continue
        if info.file_size > best_size:
            best, best_size = rest, info.file_size
    return best


def privacy(info):
    return {
        k: v
        for k, v in info.items()
        if k.startswith("NS") and k.endswith("UsageDescription") and isinstance(v, str)
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ipa-dir", type=Path, default=ROOT / "cracked_apps")
    parser.add_argument("--out-dir", type=Path, default=SCRIPT_DIR)
    parser.add_argument("--asset-base", default=DEFAULT_ASSET_BASE)
    parser.add_argument("--download-base", default=DEFAULT_DOWNLOAD_BASE)
    parser.add_argument("--repo", default=DEFAULT_REPO)
    parser.add_argument("--source-name", default="Anonymous's Bench")
    parser.add_argument("--source-id", default="com.anonymous.bench.source")
    args = parser.parse_args()

    icons_dir = args.out_dir / "icons"
    icons_dir.mkdir(parents=True, exist_ok=True)

    apps = []
    for ipa in sorted(args.ipa_dir.glob("*.ipa")):
        with zipfile.ZipFile(ipa) as zf:
            app_dir, info = app_info(zf)
            bundle_id = info["CFBundleIdentifier"]
            meta = APPS.get(bundle_id, {})
            name = meta.get("name") or info.get("CFBundleDisplayName") or info.get("CFBundleName") or app_dir[:-4]
            version = info.get("CFBundleShortVersionString", "0")
            build = info.get("CFBundleVersion", "0")
            min_os = info.get("MinimumOSVersion", "0")

            icon_name = pick_icon(zf, app_dir)
            icon_rel = f"icons/{bundle_id}.png"
            if icon_name:
                with zf.open(f"Payload/{app_dir}/{icon_name}") as src, open(args.out_dir / icon_rel, "wb") as dst:
                    shutil.copyfileobj(src, dst)

        mtime = datetime.fromtimestamp(ipa.stat().st_mtime, timezone.utc).date().isoformat()
        download_url = f"{args.download_base.rstrip('/')}/{ipa.name}"

        app = {
            "name": name,
            "bundleIdentifier": bundle_id,
            "developerName": "Anonymous",
            "subtitle": meta.get("subtitle", f"Version {version}"),
            "localizedDescription": meta.get("description", f"{name} {version}."),
            "iconURL": f"{args.asset_base.rstrip('/')}/{icon_rel}",
            "tintColor": meta.get("tintColor", "#F54F32"),
            "category": "social",
            "screenshots": [],
            "versions": [
                {
                    "version": version,
                    "buildVersion": str(build),
                    "date": mtime,
                    "localizedDescription": "Initial AltStore release.",
                    "downloadURL": download_url,
                    "size": ipa.stat().st_size,
                    "minOSVersion": str(min_os),
                }
            ],
            "appPermissions": {
                "entitlements": ENTITLEMENTS.get(bundle_id, []),
                "privacy": privacy(info),
            },
        }
        apps.append(app)
        print(f"{bundle_id}: {name} {version} ({build})  icon={icon_name or 'none'}  {ipa.stat().st_size:,} bytes")

    apps.sort(key=lambda a: ORDER.index(a["bundleIdentifier"]) if a["bundleIdentifier"] in ORDER else 999)

    source = {
        "name": args.source_name,
        "identifier": args.source_id,
        "subtitle": "Private sideload archive",
        "description": (
            "Private AltStore Classic source for Instagram + Regram, "
            "WhatsApp + Watusi, and Snapchat + Iris."
        ),
        "iconURL": apps[0]["iconURL"] if apps else "",
        "website": args.repo,
        "tintColor": "#F54F32",
        "nsfw": False,
        "featuredApps": [a["bundleIdentifier"] for a in apps],
        "apps": apps,
        "news": [
            {
                "title": "v1.1 rebuild",
                "identifier": "v1.1",
                "caption": (
                    "Instagram install fixed (extensions stripped), "
                    "license gates closed on Watusi and Regram, "
                    "branding cleaned."
                ),
                "date": datetime.now(timezone.utc).date().isoformat(),
                "tintColor": "#F54F32",
                "notify": False,
            }
        ],
    }

    out = args.out_dir / "source.json"
    out.write_text(json.dumps(source, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

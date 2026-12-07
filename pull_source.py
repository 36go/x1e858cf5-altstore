#!/usr/bin/env python3
"""Pull the live source.json from the L Store server and publish it to GitHub.

Run after adding or editing apps in the admin dashboard:

    python3 pull_source.py            # default: http://127.0.0.1:8080
    python3 pull_source.py --server https://lstore.killywilly.dev

Commits and pushes source.json when it changed.
"""

import argparse
import json
import subprocess
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", default="http://127.0.0.1:8080")
    ap.add_argument("--no-push", action="store_true")
    args = ap.parse_args()

    url = args.server.rstrip("/") + "/source.json"
    with urlopen(url, timeout=20) as resp:
        data = json.loads(resp.read().decode())

    out = HERE / "source.json"
    new_text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    old_text = out.read_text() if out.exists() else ""
    if new_text == old_text:
        print("source.json unchanged")
        return
    out.write_text(new_text)
    print(f"updated {out} ({len(data.get('apps', []))} apps)")

    if args.no_push:
        return
    subprocess.run(["git", "add", "source.json"], cwd=HERE, check=True)
    msg = "source.json: sync from L Store catalog"
    subprocess.run(["git", "commit", "-m", msg], cwd=HERE, check=False)
    subprocess.run(["git", "push"], cwd=HERE, check=False)


if __name__ == "__main__":
    main()

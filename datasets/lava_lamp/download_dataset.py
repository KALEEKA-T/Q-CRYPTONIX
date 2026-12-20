#!/usr/bin/env python3
"""Download the Q-CRYPTONIX lava-lamp benchmark clips from Wikimedia Commons.

No Kaggle account or API key is required. The script uses the public Commons API,
preserves the original .ogv files, and writes SHA-256 checksums.
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
FILES = [
    "Lava lamp (oT) 01 ies.ogv",
    "Lava lamp (oT) 02 ies.ogv",
    "Lava lamp (oT) 05 ies.ogv",
]
API = "https://commons.wikimedia.org/w/api.php"

def api_file_url(title: str) -> str:
    query = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "prop": "imageinfo",
        "iiprop": "url|size|sha1",
        "titles": "File:" + title,
    })
    request = urllib.request.Request(
        API + "?" + query,
        headers={"User-Agent": "Q-CRYPTONIX-Research/1.0 (educational benchmark downloader)"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    pages = payload["query"]["pages"]
    page = next(iter(pages.values()))
    if "imageinfo" not in page:
        raise RuntimeError(f"Commons did not return a downloadable file for {title}")
    info = page["imageinfo"][0]
    return info["url"]

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    checksums = []
    for title in FILES:
        filename = title.replace(" ", "_")
        destination = RAW / filename
        if not destination.exists():
            url = api_file_url(title)
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Q-CRYPTONIX-Research/1.0"},
            )
            print(f"Downloading {title} ...")
            with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as out:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
            time.sleep(1)
        checksums.append(f"{sha256(destination)}  raw/{filename}")
        print(f"Ready: {destination} ({destination.stat().st_size:,} bytes)")
    (ROOT / "checksums.sha256").write_text("\n".join(checksums) + "\n", encoding="utf-8")
    print("\nDataset download complete. See README.md for attribution and research limitations.")

if __name__ == "__main__":
    main()

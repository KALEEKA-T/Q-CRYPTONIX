#!/usr/bin/env python3
"""Download attributed lava-lamp benchmark clips from Wikimedia Commons.

No Kaggle account or API key is required. Downloads are resumable at the
file level, retried on rate limits/transient errors, and SHA-256 hashed.
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.error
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
USER_AGENT = "Q-CRYPTONIX-Research/1.1 (educational benchmark downloader)"


def open_with_retry(url: str, *, timeout: int, attempts: int = 6):
    """Open a Commons URL with exponential backoff for 429/5xx responses."""
    for attempt in range(attempts):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            return urllib.request.urlopen(request, timeout=timeout)
        except urllib.error.HTTPError as exc:
            retryable = exc.code == 429 or 500 <= exc.code < 600
            if not retryable or attempt == attempts - 1:
                raise
            retry_after = exc.headers.get("Retry-After")
            delay = int(retry_after) if retry_after and retry_after.isdigit() else min(15 * (2 ** attempt), 120)
            print(f"Commons returned HTTP {exc.code}; retrying in {delay}s ({attempt + 1}/{attempts})...")
            time.sleep(delay)
        except (urllib.error.URLError, TimeoutError):
            if attempt == attempts - 1:
                raise
            delay = min(10 * (2 ** attempt), 120)
            print(f"Network error; retrying in {delay}s ({attempt + 1}/{attempts})...")
            time.sleep(delay)
    raise RuntimeError(f"Unable to retrieve {url}")


def api_file_url(title: str) -> str:
    query = urllib.parse.urlencode({
        "action": "query", "format": "json", "prop": "imageinfo",
        "iiprop": "url|size|sha1", "titles": "File:" + title,
    })
    with open_with_retry(API + "?" + query, timeout=45) as response:
        payload = json.load(response)
    pages = payload["query"]["pages"]
    page = next(iter(pages.values()))
    if "imageinfo" not in page:
        raise RuntimeError(f"Commons did not return a downloadable file for {title}")
    return page["imageinfo"][0]["url"]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_file(title: str, destination: Path) -> None:
    url = api_file_url(title)
    temporary = destination.with_suffix(destination.suffix + ".part")
    temporary.unlink(missing_ok=True)
    print(f"Downloading {title} ...")
    try:
        with open_with_retry(url, timeout=180) as response, temporary.open("wb") as out:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)
        if temporary.stat().st_size == 0:
            raise RuntimeError(f"Downloaded empty file for {title}")
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    checksums = []
    for title in FILES:
        filename = title.replace(" ", "_")
        destination = RAW / filename
        if not destination.exists() or destination.stat().st_size == 0:
            download_file(title, destination)
        checksums.append(f"{sha256(destination)}  raw/{filename}")
        print(f"Ready: {destination} ({destination.stat().st_size:,} bytes)")
        time.sleep(5)  # Be polite to Wikimedia Commons.
    (ROOT / "checksums.sha256").write_text("\n".join(checksums) + "\n", encoding="utf-8")
    print("\nDataset download complete. See README.md for attribution and research limitations.")


if __name__ == "__main__":
    main()

"""Download a NEW raw-data snapshot; never overwrite the reviewed snapshot."""

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

SOURCES = [
    ("worldbank_gdp_2019.json", "World Bank",
     "https://api.worldbank.org/v2/country/all/indicator/NY.GDP.PCAP.PP.KD?date=2019&format=json&per_page=400"),
    ("who_life_expectancy_2019.json", "World Health Organization",
     "https://ghoapi.azureedge.net/api/WHOSIS_000001?%24filter=TimeDim%20eq%202019&%24format=json"),
    ("worldbank_countries.json", "World Bank country metadata",
     "https://api.worldbank.org/v2/country/all?format=json&per_page=400"),
]


def download(url):
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": "CountryLongevityCourseProject/1.0", "Accept": "application/json"})
            with urlopen(request, timeout=60) as response:
                content = response.read()
            payload = json.loads(content)
            if isinstance(payload, list):
                if len(payload) != 2 or not isinstance(payload[0], dict) or "pages" not in payload[0]:
                    raise ValueError("Unexpected World Bank response")
                if int(payload[0]["pages"]) != 1 or int(payload[0]["total"]) != len(payload[1]):
                    raise ValueError("Incomplete World Bank pagination; review the request")
            elif isinstance(payload, dict) and payload.get("value"):
                if payload.get("@odata.nextLink"):
                    raise ValueError("WHO response has another page; review pagination")
            else:
                raise ValueError("Empty or unrecognized API response")
            return content
        except (OSError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="A new empty directory")
    args = parser.parse_args()
    if args.output.exists() and any(args.output.iterdir()):
        parser.error("The output directory must be empty; the frozen snapshot is not overwritten.")
    downloaded = [(name, publisher, url, download(url)) for name, publisher, url in SOURCES]
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = {
        "retrieved_on": datetime.now(ZoneInfo("Europe/Sofia")).date().isoformat(),
        "reference_year": 2019, "files": []}
    for name, publisher, url, content in downloaded:
        (args.output / name).write_bytes(content)
        manifest["files"].append({"file": name, "publisher": publisher, "url": url,
                                  "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)})
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Saved a new snapshot to {args.output.resolve()}. Review and version it before using it.")


if __name__ == "__main__":
    main()

"""공식 응답을 기준 파일 해시와 대조한다."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def compare(entry):
    if entry["sha256"] is None:
        return entry["id"], "NO_BASELINE"
    try:
        request = urllib.request.Request(entry["url"], headers={"User-Agent": "Codex research"})
        with urllib.request.urlopen(request, timeout=20) as response:
            observed = hashlib.file_digest(response, "sha256").hexdigest()
    except (OSError, urllib.error.URLError) as error:
        return entry["id"], f"FETCH_FAILED ({error})"
    return entry["id"], "MATCH" if observed == entry["sha256"] else f"CHANGED ({observed})"


def main():
    games = json.loads((ROOT / "sources/games.json").read_text())
    evidence = json.loads((ROOT / "sources/deployment-evidence.json").read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game", choices=["all", *(game["id"] for game in games)])
    target = parser.parse_args().game
    subset = [row for row in evidence if target in ("all", row["game_id"])]
    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(compare, subset))
    for key, result in results:
        print(key, result)
    return int(any(result != "MATCH" for _, result in results))


if __name__ == "__main__":
    raise SystemExit(main())

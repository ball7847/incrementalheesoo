"""해시가 이미 기록된 공식 배포 파일을 로컬 검증 캐시에 복구한다."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from http.client import IncompleteRead
import json
from pathlib import Path
import time
import urllib.request
from urllib.error import HTTPError, URLError

ROOT = Path(__file__).resolve().parents[1]


def fetch(entry, directory):
    game, key = entry["id"].split("/", 1)
    if "/" in key or key in ("", ".", ".."):
        raise ValueError(f"안전하지 않은 파일 키 {key}")
    file = directory / f"{game}-live-{key}"
    expected = entry["sha256"]
    if file.is_file() and hashlib.sha256(file.read_bytes()).hexdigest() == expected:
        return
    request = urllib.request.Request(entry["url"], headers={"User-Agent": "Codex research"})
    # Remote original-file availability is external to our model tests.
    # Retry transient transport problems only; never retry or waive SHA mismatch.
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                data = response.read()
            break
        except HTTPError as error:
            if error.code not in {429, 500, 502, 503, 504} or attempt == 2:
                raise
        except (URLError, TimeoutError, ConnectionError, IncompleteRead):
            if attempt == 2:
                raise
        time.sleep(0.5 * (attempt + 1))
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"배포가 변경됨 {entry['id']}; 고정된 공식 커밋에서 동일 해시를 확보해야 함")
    temporary = file.with_suffix(file.suffix + ".part")
    temporary.write_bytes(data)
    temporary.replace(file)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    evidence = json.loads((ROOT / "sources/deployment-evidence.json").read_text())
    parser.add_argument("game", choices=["all", *sorted({entry["game_id"] for entry in evidence})])
    parser.add_argument("--directory", type=Path, default=ROOT.parent / "work")
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    rows = [row for row in evidence if args.game in ("all", row["game_id"])]
    with ThreadPoolExecutor(max_workers=12) as pool:
        list(pool.map(lambda row: fetch(row, args.directory), rows))
    print(f"SHA-256 확인 {len(rows)}개")


if __name__ == "__main__":
    main()

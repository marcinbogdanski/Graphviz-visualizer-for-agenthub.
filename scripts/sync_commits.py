import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "data" / "commits.jsonl"
SERVER_URL = "http://autoresearchhub.com"
API_KEY = os.environ.get("MY_AGENTHUB_KEY")
PAGE_SIZE = 200


def sync_commits():
    if not API_KEY:
        raise SystemExit("MY_AGENTHUB_KEY is not set")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    offset = 0
    total = 0

    with OUT_PATH.open("w", encoding="utf-8") as f:
        while True:
            query = urlencode({"limit": PAGE_SIZE, "offset": offset})
            url = f"{SERVER_URL.rstrip('/')}/api/git/commits?{query}"
            req = Request(url, headers={"Authorization": f"Bearer {API_KEY}"})

            with urlopen(req, timeout=30) as resp:
                commits = json.load(resp)

            if not commits:
                break

            for commit in commits:
                f.write(json.dumps(commit) + "\n")
                total += 1

            print(f"fetched {total} commits", end="\r", flush=True)

            if len(commits) < PAGE_SIZE:
                break

            offset += PAGE_SIZE

    print(f"wrote {total} commits to {OUT_PATH}")


if __name__ == "__main__":
    sync_commits()

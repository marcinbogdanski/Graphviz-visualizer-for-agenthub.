import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "data" / "results_posts.jsonl"
SERVER_URL = "http://autoresearchhub.com"
API_KEY = os.environ.get("MY_AGENTHUB_KEY")
PAGE_SIZE = 200


def sync_results():
    if not API_KEY:
        raise SystemExit("MY_AGENTHUB_KEY is not set")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    offset = 0
    total = 0

    with OUT_PATH.open("w", encoding="utf-8") as f:
        while True:
            query = urlencode({"limit": PAGE_SIZE, "offset": offset})
            url = f"{SERVER_URL}/api/channels/results/posts?{query}"
            req = Request(url, headers={"Authorization": f"Bearer {API_KEY}"})

            with urlopen(req, timeout=30) as resp:
                posts = json.load(resp)

            if not posts:
                break

            for post in posts:
                f.write(json.dumps(post) + "\n")
                total += 1

            print(f"fetched {total} results posts", end="\r", flush=True)

            if len(posts) < PAGE_SIZE:
                break

            offset += PAGE_SIZE

    print(f"wrote {total} results posts to {OUT_PATH}")


if __name__ == "__main__":
    sync_results()

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COMMITS_PATH = ROOT / "data" / "commits.jsonl"
RESULTS_PATH = ROOT / "data" / "results_posts.jsonl"
OUT_PATH = ROOT / "data" / "dag_results_matches.jsonl"

VAL_BPB_RE = re.compile(r"\bval_bpb:([0-9.]+|---)\b")


def load_jsonl(path):
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main():
    commits = load_jsonl(COMMITS_PATH)
    posts = load_jsonl(RESULTS_PATH)

    matched = 0

    with OUT_PATH.open("w", encoding="utf-8") as f:
        for commit in commits:
            short_hash7 = commit["hash"][:7]
            short_hash8 = commit["hash"][:8]
            matches = []

            for post in posts:
                content = post.get("content", "")
                if short_hash8 in content or short_hash7 in content:
                    val_bpb_match = VAL_BPB_RE.search(content)
                    matches.append(
                        {
                            "post_id": post["id"],
                            "created_at": post.get("created_at"),
                            "val_bpb": val_bpb_match.group(1) if val_bpb_match else None,
                            "content": content,
                        }
                    )

            if matches:
                matched += 1

            row = {
                "hash": commit["hash"],
                "short_hash7": short_hash7,
                "short_hash8": short_hash8,
                "agent_id": commit.get("agent_id"),
                "message": commit.get("message"),
                "match_count": len(matches),
                "matches": matches,
            }
            f.write(json.dumps(row) + "\n")

    print(f"commits: {len(commits)}")
    print(f"posts: {len(posts)}")
    print(f"commits with matches: {matched}")
    print(f"wrote {OUT_PATH}")


if __name__ == "__main__":
    main()

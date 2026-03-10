import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COMMITS_PATH = ROOT / "data" / "commits.jsonl"
DOT_PATH = ROOT / "data" / "commits.dot"


def short_hash(value):
    return value[:8]


def clean_label(value):
    return value.replace("\\", "\\\\").replace('"', '\\"')


def load_commits():
    commits = []
    with COMMITS_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                commits.append(json.loads(line))
    return commits


def make_dot():
    commits = load_commits()

    lines = []
    lines.append("digraph commits {")
    lines.append('  rankdir="LR";')
    lines.append('  node [shape=box, style="rounded"];')

    for commit in commits:
        commit_hash = commit["hash"]
        agent = commit.get("agent_id") or "seed"
        message = commit.get("message") or ""
        label = f"{short_hash(commit_hash)}\\n{agent}\\n{message}"
        lines.append(f'  "{commit_hash}" [label="{clean_label(label)}"];')

    for commit in commits:
        parent_hash = commit.get("parent_hash")
        commit_hash = commit["hash"]
        if parent_hash:
            lines.append(f'  "{parent_hash}" -> "{commit_hash}";')

    lines.append("}")
    DOT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {DOT_PATH}")


if __name__ == "__main__":
    make_dot()

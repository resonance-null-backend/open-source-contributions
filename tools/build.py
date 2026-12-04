"""Render and validate the public upstream PR record."""

import argparse
from collections import Counter
import json
from datetime import datetime
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
LEZO = ROOT / "benchmark-lezo"
BASELINE = LEZO / "history" / "2026-11-26" / "snapshot.json"
STATES = ("MERGED", "OPEN", "CLOSED")
OWNERS = {"resonance-null", "resonance-null-backend"}
CLOSE_NOTE = "https://github.com/qdrant/qdrant-client/pull/1654#issuecomment-7275445966"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(snapshot):
    rows = snapshot["pull_requests"]
    observed = datetime.fromisoformat(snapshot["observed_at_utc"])
    seen = set()
    for row in rows:
        url = row["url"]
        repo = row["repository"]
        state = row["state"]
        require(url == f"https://github.com/{repo}/pull/{row['number']}", f"Unexpected URL {url}")
        require(repo.count("/") == 1 and repo.split("/")[0].lower() not in OWNERS, url)
        require(state in STATES and url.lower() not in seen, f"Bad state or duplicate {url}")
        seen.add(url.lower())
        created = datetime.fromisoformat(row["created_at"])
        require(created <= observed, f"Creation after observation {url}")
        if state == "MERGED":
            require(bool(re.fullmatch(r"[a-f0-9]{40}", row["merge_commit"] or "")), f"No merge commit {url}")
            require(created <= datetime.fromisoformat(row["merged_at"]) <= observed, f"Invalid merge time {url}")
        else:
            require(row["merge_commit"] is None and row["merged_at"] is None, f"False merge {url}")
        if state == "CLOSED":
            require(created <= datetime.fromisoformat(row["closed_at"]) <= observed, f"Invalid close time {url}")


def label(row):
    return f"[{row['repository']} #{row['number']}]({row['url']})"


def title(row):
    return escape(" ".join(row["title"].split())).translate(str.maketrans({
        "[": "&#91;", "]": "&#93;", "*": "&#42;", chr(96): "&#96;", "|": "&#124;"
    }))


def commit(row):
    sha = row["merge_commit"]
    return f"[{sha[:12]}](https://github.com/{row['repository']}/commit/{sha})"


def status(row):
    if row["state"] == "MERGED":
        return f"Merged {row['merged_at']} · {commit(row)}"
    if row["state"] == "CLOSED":
        return f"Closed without direct merge {row['closed_at']}"
    return "Open"


def chronology(snapshot, previous):
    rows = snapshot["pull_requests"]
    by_url = {row["url"].lower(): row for row in rows}
    old = {row["url"].lower(): row for row in previous["pull_requests"]}
    counts = Counter(row["state"] for row in rows)
    repositories = {row["repository"].lower() for row in rows}
    added = [row for row in rows if row["url"].lower() not in old]
    moved = [(old[key], row) for key, row in by_url.items() if key in old and old[key]["state"] != row["state"]]
    missing = [row for key, row in old.items() if key not in by_url]
    lines = [
        "# Public PR chronology", "",
        "[Benchmark Lezo](README.md) · [Українською](README.uk.md) · [Direct merges](MERGED.md)", "",
        f"Observed **{snapshot['observed_at_utc']}**. **{len(rows)}** public pull requests across **{len(repositories)}** external repositories.",
        f"**{counts['MERGED']} merged**, **{counts['OPEN']} open**, **{counts['CLOSED']} closed without a direct merge**.", "",
        "Ordered by submission time in UTC. Each row links to the original GitHub conversation.",
        "The [original journal](history/2026-11-26/PR_LOG.md#closure-outcomes) preserves source links and outcomes for older closed pull requests.", "",
        "## Since 26 November 2026", "",
        f"**{len(added)}** PRs are new to the public inventory, **{len(moved)}** changed state, and **{len(missing)}** are missing from the current search.", "",
    ]
    for before, after in sorted(moved, key=lambda pair: pair[1]["merged_at"] or pair[1]["closed_at"] or pair[1]["created_at"]):
        note = f" · [maintainer comment]({CLOSE_NOTE})" if after["url"].endswith("qdrant-client/pull/1654") else ""
        lines.append(f"- {label(after)} · {before['state'].lower().capitalize()} → {status(after)}{note}")
    for row in missing:
        row_with_number = {**row, "number": row["url"].rsplit("/", 1)[-1]}
        lines.append(f"- {label(row_with_number)} · absent from current search")
    month = None
    for row in sorted(rows, key=lambda record: (record["created_at"], record["url"].lower())):
        created = datetime.fromisoformat(row["created_at"])
        period = created.strftime("%B %Y")
        if period != month:
            month = period
            lines.extend(["", f"## {month}", ""])
        lines.append(f"- {label(row)} · {title(row)}")
        lines.append(f"  - Opened {row['created_at']} · {status(row)}")
    return "\n".join(lines + [""])


def merged(snapshot):
    rows = sorted(
        (row for row in snapshot["pull_requests"] if row["state"] == "MERGED"),
        key=lambda row: row["merged_at"],
        reverse=True,
    )
    lines = [
        "# Direct upstream merges", "",
        "[All PRs](CHRONOLOGY.md) · [Benchmark Lezo](README.md) · [Українською](README.uk.md)", "",
        f"**{len(rows)}** authored PRs with a GitHub merge event and an exact merge commit.",
        f"Observed {snapshot['observed_at_utc']}.", "",
        "| Merged (UTC) | PR | Change | Commit |",
        "| --- | --- | --- | --- |",
        *[f"| {row['merged_at']} | {label(row)} | {title(row)} | {commit(row)} |" for row in rows],
        "",
        "[Other upstream outcomes](README.md#other-upstream-outcomes) covers separate commits and credit in a maintainer's merged fix.",
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare generated Markdown with the snapshot")
    args = parser.parse_args()
    snapshot, previous = read(LEZO / "snapshot.json"), read(BASELINE)
    validate(snapshot)
    outputs = {"CHRONOLOGY.md": chronology(snapshot, previous), "MERGED.md": merged(snapshot)}
    for name, content in outputs.items():
        path = LEZO / name
        if args.check:
            require(path.read_text(encoding="utf-8") == content, f"Refresh {name} with tools/build.py")
        else:
            path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()

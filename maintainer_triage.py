#!/usr/bin/env python3
"""Summarize what needs a maintainer's attention in a GitHub repository.

Fetches open issues and pull requests from the GitHub REST API and groups
them into a short Markdown report:

- needs a first response (no comments yet)
- unlabeled (no labels, hard to route)
- stale (no activity for N days)

Standard library only. Works unauthenticated for public repositories;
set GITHUB_TOKEN to raise the rate limit or read private repositories.

Usage:
    python3 maintainer_triage.py owner/repo [--stale-days 30]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

API_ROOT = "https://api.github.com"


def fetch_open_items(owner: str, repo: str, token: str | None = None) -> list[dict]:
    """Return all open issues and pull requests for owner/repo."""
    items: list[dict] = []
    page = 1
    while True:
        url = (
            f"{API_ROOT}/repos/{owner}/{repo}/issues"
            f"?state=open&per_page=100&page={page}"
        )
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "maintainer-triage",
                **({"Authorization": f"Bearer {token}"} if token else {}),
            },
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            batch = json.load(response)
        if not batch:
            return items
        items.extend(batch)
        page += 1


def parse_time(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=timezone.utc
    )


def classify(items: list[dict], stale_days: int, now: datetime) -> dict[str, list[dict]]:
    """Group open items by the kind of maintainer attention they need."""
    groups: dict[str, list[dict]] = {
        "needs_first_response": [],
        "unlabeled": [],
        "stale": [],
    }
    for item in items:
        if item.get("comments", 0) == 0:
            groups["needs_first_response"].append(item)
        if not item.get("labels"):
            groups["unlabeled"].append(item)
        updated = parse_time(item["updated_at"])
        if (now - updated).days >= stale_days:
            groups["stale"].append(item)
    return groups


def kind_of(item: dict) -> str:
    return "PR" if "pull_request" in item else "issue"


def render(owner: str, repo: str, items: list[dict], groups: dict[str, list[dict]],
           stale_days: int) -> str:
    lines = [
        f"# Maintainer triage: {owner}/{repo}",
        "",
        f"{len(items)} open item(s) total.",
        "",
    ]
    sections = [
        ("needs_first_response", "Needs a first response"),
        ("unlabeled", "Unlabeled"),
        ("stale", f"Stale (no activity for {stale_days}+ days)"),
    ]
    for key, title in sections:
        group = groups[key]
        lines.append(f"## {title} ({len(group)})")
        lines.append("")
        if not group:
            lines.append("- none")
        for item in group:
            lines.append(
                f"- [{kind_of(item)} #{item['number']}] {item['title']} "
                f"({item['html_url']})"
            )
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repository", help="owner/repo, e.g. octocat/hello-world")
    parser.add_argument("--stale-days", type=int, default=30,
                        help="days without activity before an item is stale")
    args = parser.parse_args(argv)

    if "/" not in args.repository:
        parser.error("repository must look like owner/repo")
    owner, repo = args.repository.split("/", 1)

    try:
        items = fetch_open_items(owner, repo, os.environ.get("GITHUB_TOKEN"))
    except Exception as exc:  # network, 404, rate limit: report, don't crash
        print(f"error: could not fetch {owner}/{repo}: {exc}", file=sys.stderr)
        return 1

    groups = classify(items, args.stale_days, datetime.now(timezone.utc))
    print(render(owner, repo, items, groups, args.stale_days))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

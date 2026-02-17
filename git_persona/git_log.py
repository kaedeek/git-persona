from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
import re

from git import GitCommandError, InvalidGitRepositoryError, NoSuchPathError, Repo

from .analyzer import CommitRecord

# --since の相対期間指定 (90d, 4w, 12h など)
SINCE_PATTERN = re.compile(r"^(?P<value>\d+)(?P<unit>[dwmyh])$", re.IGNORECASE)


def parse_since_expression(
    since: str | None, now: datetime | None = None
) -> datetime | None:
    if since is None:
        return None

    since = since.strip()
    if not since:
        return None

    match = SINCE_PATTERN.match(since)
    if not match:
        raise ValueError("Invalid --since format. Use values like 90d, 4w, or 12h.")

    value = int(match.group("value"))
    unit = match.group("unit").lower()
    reference = now or datetime.now(tz=timezone.utc)
    if reference.tzinfo is None:
        reference = reference.replace(tzinfo=timezone.utc)

    if unit == "h":
        delta = timedelta(hours=value)
    elif unit == "d":
        delta = timedelta(days=value)
    elif unit == "w":
        delta = timedelta(weeks=value)
    elif unit == "m":
        delta = timedelta(days=value * 30)
    else:
        delta = timedelta(days=value * 365)

    return reference - delta


def collect_commits(path: str | Path = ".", since: str | None = None) -> list[CommitRecord]:
    try:
        repo = Repo(Path(path), search_parent_directories=True)
    except (NoSuchPathError, InvalidGitRepositoryError) as exc:
        raise ValueError(f"Not a git repository: {path}") from exc

    if repo.bare:
        raise ValueError(f"Repository is bare and cannot be analyzed: {path}")

    threshold = parse_since_expression(since)
    commits: list[CommitRecord] = []

    try:
        # HEAD が無い初期リポジトリでは空配列として扱う
        git_commits = list(repo.iter_commits("HEAD"))
    except GitCommandError as exc:
        if "bad revision 'HEAD'" in str(exc):
            return []
        raise

    for commit in git_commits:
        committed_at = commit.committed_datetime
        if committed_at.tzinfo is None:
            committed_at = committed_at.replace(tzinfo=timezone.utc)
        else:
            committed_at = committed_at.astimezone(timezone.utc)

        if threshold and committed_at < threshold:
            continue

        stats = commit.stats.total or {}
        commits.append(
            CommitRecord(
                message=(commit.message or "").strip(),
                committed_at=committed_at,
                insertions=int(stats.get("insertions", 0)),
                deletions=int(stats.get("deletions", 0)),
            )
        )

    commits.sort(key=lambda c: c.committed_at)
    return commits

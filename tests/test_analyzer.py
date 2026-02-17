from __future__ import annotations

from datetime import datetime, timedelta, timezone

from git_persona.analyzer import CommitRecord, analyze_commits


def _commit(message: str, dt: datetime, changed: int = 20) -> CommitRecord:
    return CommitRecord(message=message, committed_at=dt, insertions=changed, deletions=0)


def test_analyze_empty_commits() -> None:
    metrics = analyze_commits([])
    assert metrics.total_commits == 0
    assert metrics.persona_type == "観測データ不足の探索者"
    assert metrics.peak_time_window == "N/A"


def test_analyze_detects_night_bug_hunter() -> None:
    base = datetime(2026, 1, 10, 23, 0, tzinfo=timezone.utc)
    commits = []
    for i in range(16):
        commits.append(_commit("fix: patch issue", base + timedelta(minutes=i * 5), changed=40))

    metrics = analyze_commits(commits)
    assert metrics.persona_type == "深夜型バグハンター"
    assert metrics.fix_rate > 90
    assert metrics.night_activity_rate == 100.0
    assert metrics.burst_count >= 1


def test_analyze_detects_refactor_persona() -> None:
    base = datetime(2026, 1, 1, 10, 0, tzinfo=timezone.utc)
    commits = []
    for i in range(20):
        commits.append(
            _commit(
                "refactor: split modules",
                base + timedelta(days=i),
                changed=120,
            )
        )

    metrics = analyze_commits(commits)
    assert metrics.persona_type == "安全志向リファクタ職人"
    assert metrics.refactor_rate > 95
    assert metrics.revert_rate == 0.0

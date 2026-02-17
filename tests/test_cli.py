from __future__ import annotations

from datetime import datetime, timezone
import json

from git_persona.analyzer import CommitRecord
from git_persona.cli import run


def _sample_collector(path: str, since: str | None) -> list[CommitRecord]:
    _ = (path, since)
    return [
        CommitRecord(
            message="fix: sample",
            committed_at=datetime(2026, 2, 1, 23, tzinfo=timezone.utc),
            insertions=10,
            deletions=5,
        ),
        CommitRecord(
            message="refactor: sample",
            committed_at=datetime(2026, 2, 2, 10, tzinfo=timezone.utc),
            insertions=30,
            deletions=2,
        ),
    ]


def test_cli_json_output(capsys) -> None:
    code = run(["--json", "--no-color"], collector=_sample_collector)
    captured = capsys.readouterr()

    assert code == 0
    data = json.loads(captured.out)
    assert data["total_commits"] == 2
    assert "persona_type" in data


def test_cli_reports_collector_error(capsys) -> None:
    def _broken_collector(path: str, since: str | None):
        _ = (path, since)
        raise ValueError("boom")

    code = run(["--no-color"], collector=_broken_collector)
    captured = capsys.readouterr()

    assert code == 1
    assert "boom" in captured.out

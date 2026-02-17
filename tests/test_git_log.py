from __future__ import annotations

from datetime import datetime, timezone

import pytest

from git_persona.git_log import parse_since_expression


def test_parse_since_expression_days() -> None:
    now = datetime(2026, 2, 17, 0, 0, tzinfo=timezone.utc)
    threshold = parse_since_expression("10d", now=now)
    assert threshold == datetime(2026, 2, 7, 0, 0, tzinfo=timezone.utc)


def test_parse_since_expression_hours() -> None:
    now = datetime(2026, 2, 17, 12, 0, tzinfo=timezone.utc)
    threshold = parse_since_expression("6h", now=now)
    assert threshold == datetime(2026, 2, 17, 6, 0, tzinfo=timezone.utc)


def test_parse_since_expression_invalid() -> None:
    with pytest.raises(ValueError):
        parse_since_expression("abc")

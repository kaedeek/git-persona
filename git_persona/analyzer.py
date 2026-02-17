from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from statistics import mean, median
import re
from typing import Sequence

# コミットメッセージの分類に使うキーワード群
FIX_PATTERN = re.compile(r"\b(fix|hotfix|bug|bugfix)\b", re.IGNORECASE)
REFACTOR_PATTERN = re.compile(r"\b(refactor|cleanup|restructure)\b", re.IGNORECASE)
REVERT_PATTERN = re.compile(r"\b(revert|rollback)\b", re.IGNORECASE)


@dataclass(frozen=True)
class CommitRecord:
    message: str
    committed_at: datetime
    insertions: int
    deletions: int

    @property
    def changed_lines(self) -> int:
        return max(self.insertions, 0) + max(self.deletions, 0)


@dataclass(frozen=True)
class PersonaMetrics:
    total_commits: int
    analysis_days: int
    first_commit: str | None
    last_commit: str | None
    peak_time_window: str
    hourly_histogram: list[int]
    avg_changed_lines: float
    median_changed_lines: float
    max_changed_lines: int
    fix_rate: float
    refactor_rate: float
    revert_rate: float
    burst_count: int
    burst_tendency: str
    night_activity_rate: float
    orientation: str
    persona_type: str
    burnout_stars: int

    def to_dict(self) -> dict[str, object]:
        return {
            "total_commits": self.total_commits,
            "analysis_days": self.analysis_days,
            "first_commit": self.first_commit,
            "last_commit": self.last_commit,
            "peak_time_window": self.peak_time_window,
            "hourly_histogram": self.hourly_histogram,
            "avg_changed_lines": round(self.avg_changed_lines, 2),
            "median_changed_lines": round(self.median_changed_lines, 2),
            "max_changed_lines": self.max_changed_lines,
            "fix_rate": round(self.fix_rate, 2),
            "refactor_rate": round(self.refactor_rate, 2),
            "revert_rate": round(self.revert_rate, 2),
            "burst_count": self.burst_count,
            "burst_tendency": self.burst_tendency,
            "night_activity_rate": round(self.night_activity_rate, 2),
            "orientation": self.orientation,
            "persona_type": self.persona_type,
            "burnout_stars": self.burnout_stars,
        }


def analyze_commits(commits: Sequence[CommitRecord]) -> PersonaMetrics:
    # コミットが無い場合はゼロ値で返す
    if not commits:
        return PersonaMetrics(
            total_commits=0,
            analysis_days=0,
            first_commit=None,
            last_commit=None,
            peak_time_window="N/A",
            hourly_histogram=[0] * 24,
            avg_changed_lines=0.0,
            median_changed_lines=0.0,
            max_changed_lines=0,
            fix_rate=0.0,
            refactor_rate=0.0,
            revert_rate=0.0,
            burst_count=0,
            burst_tendency="低",
            night_activity_rate=0.0,
            orientation="判定不可",
            persona_type="観測データ不足の探索者",
            burnout_stars=1,
        )

    ordered = sorted(commits, key=lambda c: c.committed_at)
    total = len(ordered)
    first = ordered[0].committed_at
    last = ordered[-1].committed_at
    analysis_days = max(1, (last.date() - first.date()).days + 1)

    hourly = [0] * 24
    changed_lines = []
    fix_count = 0
    refactor_count = 0
    revert_count = 0
    night_count = 0

    # 1パスで主要な統計量を集計する
    for commit in ordered:
        hour = commit.committed_at.hour
        hourly[hour] += 1
        changed_lines.append(commit.changed_lines)
        message = commit.message or ""
        if FIX_PATTERN.search(message):
            fix_count += 1
        if REFACTOR_PATTERN.search(message):
            refactor_count += 1
        if REVERT_PATTERN.search(message):
            revert_count += 1
        if hour >= 22 or hour < 6:
            night_count += 1

    avg_lines = mean(changed_lines)
    median_lines = median(changed_lines)
    max_lines = max(changed_lines)
    fix_rate = _to_rate(fix_count, total)
    refactor_rate = _to_rate(refactor_count, total)
    revert_rate = _to_rate(revert_count, total)
    night_rate = _to_rate(night_count, total)
    burst_count = _count_bursts(ordered)
    burst_tendency = _burst_tendency(burst_count)
    peak_window = _peak_window(hourly)
    orientation = _orientation(avg_lines, burst_count, revert_rate)
    persona_type = _classify_persona(
        night_rate=night_rate,
        fix_rate=fix_rate,
        refactor_rate=refactor_rate,
        revert_rate=revert_rate,
        avg_lines=avg_lines,
        burst_count=burst_count,
        total=total,
    )
    burnout_stars = _burnout_stars(
        night_rate=night_rate,
        burst_tendency=burst_tendency,
        fix_rate=fix_rate,
        avg_lines=avg_lines,
    )

    return PersonaMetrics(
        total_commits=total,
        analysis_days=analysis_days,
        first_commit=first.isoformat(),
        last_commit=last.isoformat(),
        peak_time_window=peak_window,
        hourly_histogram=hourly,
        avg_changed_lines=avg_lines,
        median_changed_lines=median_lines,
        max_changed_lines=max_lines,
        fix_rate=fix_rate,
        refactor_rate=refactor_rate,
        revert_rate=revert_rate,
        burst_count=burst_count,
        burst_tendency=burst_tendency,
        night_activity_rate=night_rate,
        orientation=orientation,
        persona_type=persona_type,
        burnout_stars=burnout_stars,
    )


def _to_rate(count: int, total: int) -> float:
    if total <= 0:
        return 0.0
    return (count / total) * 100.0


def _count_bursts(commits: Sequence[CommitRecord]) -> int:
    if len(commits) < 3:
        return 0

    # 10分以内の間隔が連続した最小3コミットの塊を1 burstとして数える
    burst_count = 0
    in_streak = False
    for idx in range(1, len(commits)):
        gap = commits[idx].committed_at - commits[idx - 1].committed_at
        if gap <= timedelta(minutes=10):
            if idx >= 2:
                prev_gap = commits[idx - 1].committed_at - commits[idx - 2].committed_at
                if prev_gap <= timedelta(minutes=10) and not in_streak:
                    burst_count += 1
                    in_streak = True
        else:
            in_streak = False
    return burst_count


def _burst_tendency(burst_count: int) -> str:
    if burst_count >= 5:
        return "高"
    if burst_count >= 2:
        return "中"
    return "低"


def _peak_window(hourly: Sequence[int]) -> str:
    if not hourly or all(v == 0 for v in hourly):
        return "N/A"

    # 3時間の移動窓で最大値を取る区間をピーク時間帯として採用
    best_start = 0
    best_score = -1
    for start in range(24):
        score = hourly[start] + hourly[(start + 1) % 24] + hourly[(start + 2) % 24]
        if score > best_score:
            best_score = score
            best_start = start

    end = (best_start + 3) % 24
    return f"{best_start:02d}:00-{end:02d}:00"


def _orientation(avg_lines: float, burst_count: int, revert_rate: float) -> str:
    experiment_score = min(100.0, (avg_lines / 500.0) * 40.0 + burst_count * 10.0 + revert_rate)
    stability_score = 100.0 - experiment_score
    return "安定志向" if stability_score >= experiment_score else "実験志向"


def _classify_persona(
    *,
    night_rate: float,
    fix_rate: float,
    refactor_rate: float,
    revert_rate: float,
    avg_lines: float,
    burst_count: int,
    total: int,
) -> str:
    # READMEで示した判定方針に合わせたルールベース判定
    if total < 15:
        return "観測データ不足の探索者"
    if night_rate > 40 and fix_rate > 30:
        return "深夜型バグハンター"
    if night_rate > 35 and refactor_rate > 20:
        return "深夜型リファクタ戦士"
    if refactor_rate > 25 and revert_rate < 5 and avg_lines < 300:
        return "安全志向リファクタ職人"
    if burst_count >= 5 and avg_lines < 200:
        return "爆速プロトタイパ"
    if avg_lines > 800 and revert_rate > 5:
        return "危険な全書き換え魔"
    if fix_rate < 15 and refactor_rate < 10 and avg_lines < 120:
        return "サイレント修正型"
    return "レガシー守護者"


def _burnout_stars(
    *,
    night_rate: float,
    burst_tendency: str,
    fix_rate: float,
    avg_lines: float,
) -> int:
    score = 1
    if night_rate > 40:
        score += 2
    elif night_rate > 25:
        score += 1

    if burst_tendency == "高":
        score += 2
    elif burst_tendency == "中":
        score += 1

    if fix_rate > 35:
        score += 1
    if avg_lines > 400:
        score += 1
    return min(score, 5)

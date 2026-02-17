from __future__ import annotations

import argparse
import json
from typing import Callable, Sequence

from rich.console import Console

from .analyzer import PersonaMetrics, analyze_commits
from .git_log import collect_commits


def build_parser() -> argparse.ArgumentParser:
    # READMEで説明したCLIオプションを定義
    parser = argparse.ArgumentParser(
        prog="git-persona",
        description="Analyze git history and estimate coding persona traits.",
    )
    parser.add_argument("--path", default=".", help="Path to git repository.")
    parser.add_argument("--since", help="Analyze only a recent window, e.g. 90d.")
    parser.add_argument("--json", action="store_true", help="Output as JSON.")
    parser.add_argument("--no-color", action="store_true", help="Disable color output.")
    parser.add_argument("--detail", action="store_true", help="Show detailed statistics.")
    return parser


def _burnout_bar(stars: int) -> str:
    # 1-5 を "*" と "-" の固定幅バーへ変換
    stars = max(1, min(5, stars))
    return ("*" * stars) + ("-" * (5 - stars))


def _render_summary(metrics: PersonaMetrics) -> list[str]:
    lines = [
        f"あなたは: {metrics.persona_type}",
        "",
        f"ピーク時間帯: {metrics.peak_time_window}",
        f"fix率: {metrics.fix_rate:.1f}%",
        f"revert率: {metrics.revert_rate:.1f}%",
        f"平均変更行数: {metrics.avg_changed_lines:.0f}",
        f"burst傾向: {metrics.burst_tendency}",
        f"志向: {metrics.orientation}",
        "",
        f"危険度(燃え尽き指数): {_burnout_bar(metrics.burnout_stars)}",
    ]
    return lines


def _render_detail(metrics: PersonaMetrics) -> list[str]:
    lines = [
        "",
        "--- Commit Statistics ---",
        "",
        f"総コミット数: {metrics.total_commits}",
        f"解析期間: {metrics.analysis_days}日",
        "",
        "時間帯分布:",
    ]
    for start in range(0, 24, 4):
        # 可読性重視で4時間単位にまとめて表示
        end = start + 3
        bucket_count = sum(metrics.hourly_histogram[start : start + 4])
        bar = "#" * min(40, bucket_count)
        lines.append(f"{start:02d}-{end:02d}: {bar}")

    lines.extend(
        [
            "",
            f"平均変更行数: {metrics.avg_changed_lines:.2f}",
            f"中央値: {metrics.median_changed_lines:.2f}",
            f"最大: {metrics.max_changed_lines}",
            "",
            f"fix率: {metrics.fix_rate:.2f}%",
            f"revert率: {metrics.revert_rate:.2f}%",
            f"refactor率: {metrics.refactor_rate:.2f}%",
            "",
            f"Burst検出回数: {metrics.burst_count}",
            f"深夜活動率: {metrics.night_activity_rate:.2f}%",
        ]
    )
    return lines


def run(
    argv: Sequence[str] | None = None,
    collector: Callable[[str, str | None], list] = collect_commits,
) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    console = Console(no_color=args.no_color)

    try:
        commits = collector(args.path, args.since)
    except Exception as exc:
        # 呼び出し側で扱いやすいように終了コード1を返す
        console.print(f"Error: {exc}")
        return 1

    metrics = analyze_commits(commits)
    if args.json:
        # JSONモードでは機械可読を優先し、他の装飾を出さない
        console.print(json.dumps(metrics.to_dict(), ensure_ascii=False, indent=2))
        return 0

    for line in _render_summary(metrics):
        console.print(line)

    if args.detail:
        for line in _render_detail(metrics):
            console.print(line)

    return 0


def main() -> int:
    return run()

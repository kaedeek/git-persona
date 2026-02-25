# Git Persona – Commit人格診断ツール

あなたの `git log` には、すでに性格が出ています。
Git Persona は、コミット履歴を統計解析し、エンジニアとしての“人格傾向”を診断するCLIツールです。

[English](README-EN.md)

---

## 概要

Git Persona は、ローカルリポジトリの履歴を解析し、以下の観点から行動特性を可視化します。

* コミット時間帯分布
* fix / refactor / revert 比率
* 1コミットあたりの平均変更行数
* burst（短時間大量コミット）傾向
* 深夜活動率
* 安定志向 vs 実験志向

最終的に、統計値に基づいて人格タイプを判定します。

例:

```
あなたは: 深夜型リファクタ戦士

ピーク時間帯: 23:00–01:30
fix率: 38%
revert率: 4%
平均変更行数: 276
burst傾向: 高

危険度(燃え尽き指数): ★★★☆☆
```

---

## 主な人格タイプ

* 深夜型バグハンター
* 安全志向リファクタ職人
* 爆速プロトタイパ
* 危険な全書き換え魔
* サイレント修正型
* レガシー守護者

※ 判定ロジックはヒューリスティックベースです。

---

## インストール

### 方法1: pip経由（予定）

```
pip install git-persona
```

### 方法2: ソースから実行

```
git clone https://github.com/morihoumatu/git-persona.git
cd git-persona
pip install -r requirements.txt
python main.py
```

---

## 使い方

リポジトリ直下で実行:

```
git-persona
```

または:

```
python main.py --path /path/to/repo
```

オプション:

```
--since 90d          直近90日を解析
--json               JSON出力
--no-color           カラー出力無効
--detail             詳細統計表示
```

---

## 判定アルゴリズム概要

Git Persona は以下の統計を算出します:

* 時間帯ヒストグラム（0-23時）
* commitメッセージ解析（fix / hotfix / refactor / revert などのキーワード）
* `--numstat` による変更行数取得
* 連続コミット間隔分析（burst検出）

人格タイプは、複数スコアを組み合わせたルールベースで決定します。

例:

```
if 夜間率 > 40% and fix率 > 30%:
    type = "深夜型バグハンター"
```

---

## 技術スタック

* Python 3.10+
* GitPython
* Rich (CLI装飾)
* argparse
* statistics

---

## 出力例（詳細モード）

```
--- Commit Statistics ---

総コミット数: 842
解析期間: 180日

時間帯分布:
00-03: ████████████
12-15: ███
21-24: ███████████████

平均変更行数: 312
中央値: 94
最大: 5402

fix率: 41%
revert率: 3%
refactor率: 19%

Burst検出回数: 27
```

---

## 免責事項

* 診断は統計的推定です。
* 人格を断定するものではありません。
* チーム評価ツールとしての使用は推奨しません。

---

## 今後の拡張予定

* LLMによるコミットメッセージ心理分析
* 燃え尽き予測モデル
* チーム比較モード
* GitHub Actions対応
* Web UI版

---

## コントリビューション

Issue / PR歓迎します。

```
git checkout -b feature/your-feature
```

---

## ライセンス

MIT License

---

## なぜ作ったか

コードには性格が出ます。
履歴には、もっと出ます。

Git Persona は、履歴を笑いに変えるためのツールです。

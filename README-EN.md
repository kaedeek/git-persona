# Git Persona – Commit Personality Analyzer

Your `git log` already reveals your personality.  
Git Persona is a CLI tool that statistically analyzes your commit history and diagnoses your “engineer personality traits.”

[Japanese](README.md)

---

## Overview

Git Persona analyzes a local repository’s history and visualizes behavioral tendencies from the following perspectives:

- Distribution of commit times
- Ratio of fix / refactor / revert commits
- Average lines changed per commit
- Burst tendency (many commits in a short time)
- Late-night activity rate
- Stability-oriented vs. experimental tendencies

Finally, it determines a personality type based on statistical values.

Example:

```
You are: Late-Night Refactoring Warrior

Peak hours: 23:00–01:30
Fix rate: 38%
Revert rate: 4%
Average lines changed: 276
Burst tendency: High

Risk level (Burnout Index): ★★★☆☆
```


---

## Main Personality Types

- Late-Night Bug Hunter  
- Safety-Oriented Refactoring Artisan  
- Rapid Prototyper  
- Dangerous Rewrite Maniac  
- Silent Fixer  
- Legacy Guardian  

*Classification logic is heuristic-based.*

---

## Installation

### Method 1: Via pip (planned)

```
pip install git-persona
```


### Method 2: Run from source

```
git clone https://github.com/morihoumatu/git-persona.git
cd git-persona
pip install -r requirements.txt
python main.py
```


---

## Usage

Run in the repository root:

```
git-persona
```


Or:

```
python main.py --path /path/to/repo
```


Options:


```
--since 90d Analyze the last 90 days
--json Output as JSON
--no-color Disable colored output
--detail Show detailed statistics
```


---

## Classification Algorithm Overview

Git Persona calculates the following statistics:

- Time-of-day histogram (0–23 hours)
- Commit message analysis (keywords such as fix / hotfix / refactor / revert)
- Line changes via `--numstat`
- Interval analysis between consecutive commits (burst detection)

Personality type is determined by rule-based scoring combining multiple metrics.

Example:

```
if 夜間率 > 40% and fix率 > 30%:
    type = "深夜型バグハンター"
```

---

## Tech Stack

- Python 3.10+  
- GitPython  
- Rich (CLI styling)  
- argparse  
- statistics  

---

## Output Example (Detailed Mode)

```
--- Commit Statistics ---

Total commits: 842
Analysis period: 180 days

Time distribution:
00-03: ████████████
12-15: ███
21-24: ███████████████

Average lines changed: 312
Median: 94
Max: 5402

Fix rate: 41%
Revert rate: 3%
Refactor rate: 19%

Burst detections: 27
```


---

## Disclaimer

- This diagnosis is a statistical estimation.  
- It does not determine actual personality.  
- Not recommended for team evaluation purposes.  

---

## Future Plans

- LLM-based psychological analysis of commit messages  
- Burnout prediction model  
- Team comparison mode  
- GitHub Actions support  
- Web UI version  

---

## Contributing

Issues and PRs are welcome.

```
git checkout -b feature/your-feature
```


---

## License

MIT License

---

## Why This Exists

Code reveals personality.  
History reveals even more.  

Git Persona is a tool to turn your commit history into something you can laugh about.
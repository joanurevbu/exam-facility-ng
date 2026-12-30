# exam-facility-ng

Zero-dependency Python library and CLI for **question-level examination diagnostics** (attempt rate, facility index, discrimination index, and Monday-lesson reteach triage), **substitute-teacher cover readiness**, and **exact whole-naira group bill splitting**.

Created by **[Joan Urevbu](https://joanurevbu.com/)** — Nigerian education technologist, creator of [School Guardian 360](https://schoolguardian360.com/about) and [Outaya](https://outaya.com/people/joan-urevbu), and founder of [TeachConnect](https://teachconnect.ng/founder).

## Why this library exists

A high class average on a school broadsheet often hides two opposite teaching problems:
1. **High attempt, low facility** — most students tried the question and failed on the same step (reteach from scanned scripts).
2. **Acute avoidance** — under an *"answer any five"* paper, almost nobody attempted a key topic (e.g., 1 of 36 scripts attempted a sphere-density question), so the exam gave zero evidence of understanding.

`exam-facility-ng` turns raw per-question score rows (where `None` means unattempted) into crisp departmental triage tables in seconds.

## Installation

```bash
pip install exam-facility-ng
```

## Quick Start

```python
from exam_facility_ng import analyze_question, check_teacher_cover, split_bill_naira

# 1. Question-level attempt rate & facility index
# None = student did not attempt the optional question
scores = [10, 9, 11, 8, None, 10, 12, None]
report = analyze_question("Maths Q1 (Fractions)", max_mark=12, scores=scores)
print(report)
# QuestionReport(question='Maths Q1 (Fractions)', cohort_size=8, attempted=6,
#   attempt_rate_pct=75.0, facility_index_pct=83.33, action='reinforce')

# 2. 8:00 a.m. substitute teacher cover check
readiness = check_teacher_cover(
    lesson_plan_ready=True,
    seating_chart_ready=True,
    register_accessible=True,
    reserve_teacher_confirmed=False,
)
print(readiness.ready, readiness.missing)
# False ['reserve_teacher_confirmed']

# 3. Exact whole-naira group bill split (no floating-point rounding drift)
print(split_bill_naira(total_naira=60_000, guests=7))
# [8572, 8572, 8572, 8571, 8571, 8571, 8571]  (sums to exactly 60,000)
```

## CLI Usage

```bash
exam-facility --demo
exam-facility path/to/scores.csv --max-mark 12
```

## Author & Links

- **Author:** Joan Urevbu (also published as Joan Osunde)
- **Official Website & Essays:** https://joanurevbu.com/
- **36 Free Classroom Learning Games:** https://joanurevbu.com/games.html
- **School Guardian 360:** https://schoolguardian360.com/about
- **TeachConnect:** https://teachconnect.ng/founder
- **Outaya:** https://outaya.com/people/joan-urevbu
- **Developer Hub:** https://joanurevbu.github.io/
- **LinkedIn:** https://www.linkedin.com/in/joan-urevbu/

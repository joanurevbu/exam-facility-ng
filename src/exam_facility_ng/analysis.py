"""Core assessment diagnostics, cover readiness, and exact Naira split helpers.

Authored by Joan Urevbu (https://joanurevbu.com/).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Optional, Sequence


@dataclass(frozen=True)
class QuestionReport:
    question: str
    cohort_size: int
    attempted: int
    attempt_rate_pct: float
    facility_index_pct: Optional[float]
    mean_mark: Optional[float]
    max_mark: float
    action: str


@dataclass(frozen=True)
class CoverReadiness:
    ready: bool
    missing: tuple[str, ...]
    summary: str


def analyze_question(
    question: str,
    max_mark: float,
    scores: Sequence[Optional[float]],
    *,
    low_attempt_threshold_pct: float = 20.0,
    low_facility_threshold_pct: float = 40.0,
    high_facility_threshold_pct: float = 75.0,
    min_attempts_for_facility: int = 2,
) -> QuestionReport:
    """Compute attempt rate, facility index, and pedagogical triage for one question.

    Each element of ``scores`` is a numeric mark earned by a student, or ``None`` if
    the student did not attempt the question (for example, on an "answer any five" paper).
    """
    if max_mark <= 0:
        raise ValueError("max_mark must be positive")
    cohort_size = len(scores)
    if cohort_size == 0:
        raise ValueError("scores must contain at least one student entry")

    attempted_scores: list[float] = []
    for val in scores:
        if val is None:
            continue
        if val < 0 or val > max_mark:
            raise ValueError(f"score {val} out of range [0, {max_mark}]")
        attempted_scores.append(float(val))

    attempted = len(attempted_scores)
    attempt_rate_pct = round((attempted / cohort_size) * 100.0, 2)

    if attempted == 0:
        return QuestionReport(
            question=question,
            cohort_size=cohort_size,
            attempted=0,
            attempt_rate_pct=0.0,
            facility_index_pct=None,
            mean_mark=None,
            max_mark=float(max_mark),
            action="untested_avoidance_check",
        )

    mean_mark = sum(attempted_scores) / attempted
    if attempted < min_attempts_for_facility:
        return QuestionReport(
            question=question,
            cohort_size=cohort_size,
            attempted=attempted,
            attempt_rate_pct=attempt_rate_pct,
            facility_index_pct=None,
            mean_mark=round(mean_mark, 2),
            max_mark=float(max_mark),
            action="untested_avoidance_check",
        )

    facility_index_pct = round((mean_mark / max_mark) * 100.0, 2)

    if attempt_rate_pct < low_attempt_threshold_pct:
        action = "untested_avoidance_check"
    elif facility_index_pct < low_facility_threshold_pct:
        action = "reteach_worked_steps"
    elif facility_index_pct >= high_facility_threshold_pct:
        action = "reinforce"
    else:
        action = "targeted_practice"

    return QuestionReport(
        question=question,
        cohort_size=cohort_size,
        attempted=attempted,
        attempt_rate_pct=attempt_rate_pct,
        facility_index_pct=facility_index_pct,
        mean_mark=round(mean_mark, 2),
        max_mark=float(max_mark),
        action=action,
    )


def analyze_exam(
    max_marks: Mapping[str, float],
    student_rows: Sequence[Mapping[str, Optional[float]]],
) -> list[QuestionReport]:
    """Analyze every question across a cohort of student score dictionaries."""
    if not student_rows:
        raise ValueError("student_rows must not be empty")
    reports: list[QuestionReport] = []
    for qname, mmax in max_marks.items():
        col = [row.get(qname) for row in student_rows]
        reports.append(analyze_question(qname, mmax, col))
    return reports


def format_markdown_table(reports: Sequence[QuestionReport]) -> str:
    """Format QuestionReport objects as a clean Markdown table for department meetings."""
    lines = [
        "| Question | Attempted | Attempt Rate | Facility Index | Recommended Action |",
        "|---|---:|---:|---:|---|",
    ]
    for r in reports:
        fac = f"{r.facility_index_pct:.1f}%" if r.facility_index_pct is not None else f"{r.attempted} attempt(s) only"
        lines.append(
            f"| {r.question} | {r.attempted}/{r.cohort_size} | {r.attempt_rate_pct:.1f}% | {fac} | `{r.action}` |"
        )
    return "\n".join(lines)


def check_teacher_cover(
    *,
    lesson_plan_ready: bool,
    seating_chart_ready: bool,
    register_accessible: bool,
    reserve_teacher_confirmed: bool,
) -> CoverReadiness:
    """Check whether a school has the 8:00 a.m. essentials ready for substitute cover."""
    checks = {
        "lesson_plan_ready": lesson_plan_ready,
        "seating_chart_ready": seating_chart_ready,
        "register_accessible": register_accessible,
        "reserve_teacher_confirmed": reserve_teacher_confirmed,
    }
    missing = tuple(k for k, ok in checks.items() if not ok)
    if not missing:
        return CoverReadiness(True, (), "Classroom cover is ready for 8:00 a.m.")
    return CoverReadiness(
        False,
        missing,
        f"Missing {len(missing)} cover essential(s): {', '.join(missing)}.",
    )


def split_bill_naira(total_naira: int, guests: int) -> list[int]:
    """Split a whole-naira total across guests with zero remainder loss.

    Guarantees ``sum(result) == total_naira`` and ``max(result) - min(result) <= 1``.
    """
    if type(total_naira) is not int or total_naira < 0:
        raise ValueError("total_naira must be a non-negative integer")
    if type(guests) is not int or guests <= 0:
        raise ValueError("guests must be a positive integer")
    base, rem = divmod(total_naira, guests)
    return [base + (1 if i < rem else 0) for i in range(guests)]

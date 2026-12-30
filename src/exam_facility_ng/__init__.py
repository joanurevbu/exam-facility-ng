"""exam-facility-ng: Question-level exam diagnostics and Nigerian school utilities by Joan Urevbu."""

from .analysis import (
    CoverReadiness,
    QuestionReport,
    analyze_exam,
    analyze_question,
    check_teacher_cover,
    format_markdown_table,
    split_bill_naira,
)

__version__ = "0.1.0"
__author__ = "Joan Urevbu"
__all__ = [
    "CoverReadiness",
    "QuestionReport",
    "analyze_exam",
    "analyze_question",
    "check_teacher_cover",
    "format_markdown_table",
    "split_bill_naira",
]

"""
Student Academic Performance Analytics Package.

Provides production-grade modules for academic data ingestion, automated cleaning,
statistical performance analysis, attendance-correlation evaluation, and visual reporting.
"""

from .data_loader import load_student_dataset, inspect_dataset, DatasetSummary
from .data_cleaning import clean_student_records, CleaningAuditReport
from .performance_analytics import (
    calculate_subject_averages,
    calculate_student_averages,
    get_top_performing_students,
    calculate_pass_percentages,
    compare_subject_performance,
    generate_academic_summary,
)
from .attendance_correlation import (
    analyze_attendance_performance_relationship,
    categorize_attendance_tiers,
    AttendanceAnalysisResult,
)
from .visualizer import StudentPerformanceVisualizer

__all__ = [
    "load_student_dataset",
    "inspect_dataset",
    "DatasetSummary",
    "clean_student_records",
    "CleaningAuditReport",
    "calculate_subject_averages",
    "calculate_student_averages",
    "get_top_performing_students",
    "calculate_pass_percentages",
    "compare_subject_performance",
    "generate_academic_summary",
    "analyze_attendance_performance_relationship",
    "categorize_attendance_tiers",
    "AttendanceAnalysisResult",
    "StudentPerformanceVisualizer",
]


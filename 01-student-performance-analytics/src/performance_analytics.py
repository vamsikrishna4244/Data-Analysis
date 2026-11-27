"""
Academic Performance Analytics Module.

Computes subject-wise and student-wise performance metrics, letter grades,
rankings, pass rates, comparative subject difficulty, and cohort-level summaries.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Any
import numpy as np
import pandas as pd

DEFAULT_SUBJECTS = ["math_score", "science_score", "english_score", "history_score"]


@dataclass(frozen=True)
class AcademicSummary:
    """Cohort-wide academic summary statistics."""
    total_students: int
    overall_mean_score: float
    overall_median_score: float
    overall_pass_percentage: float
    distinction_percentage: float
    highest_average_student: str
    highest_average_score: float
    lowest_average_score: float
    subject_rankings_by_mean: list[tuple[str, float]]

    def to_dict(self) -> dict[str, Any]:
        """Convert academic summary to dictionary."""
        return {
            "total_students": self.total_students,
            "overall_mean_score": self.overall_mean_score,
            "overall_median_score": self.overall_median_score,
            "overall_pass_percentage": self.overall_pass_percentage,
            "distinction_percentage": self.distinction_percentage,
            "highest_average_student": self.highest_average_student,
            "highest_average_score": self.highest_average_score,
            "lowest_average_score": self.lowest_average_score,
            "subject_rankings_by_mean": self.subject_rankings_by_mean,
        }


def assign_letter_grade(score: float) -> str:
    """Map numeric score percentage to standard letter grade.

    A: [90, 100], B: [80, 89.9], C: [70, 79.9], D: [50, 69.9], F: < 50
    """
    if score >= 90.0:
        return "A"
    if score >= 80.0:
        return "B"
    if score >= 70.0:
        return "C"
    if score >= 50.0:
        return "D"
    return "F"


def calculate_student_averages(
    df: pd.DataFrame,
    subject_columns: list[str] | None = None,
    pass_threshold: float = 50.0,
) -> pd.DataFrame:
    """Calculate overall average score, total score, letter grade, and pass status for each student.

    Parameters
    ----------
    df : pd.DataFrame
        Cleaned student records DataFrame.
    subject_columns : list[str] | None
        List of subject columns to include. Defaults to DEFAULT_SUBJECTS.
    pass_threshold : float
        Minimum score required to pass (default 50.0).

    Returns
    -------
    pd.DataFrame
        DataFrame with added columns: 'total_score', 'average_score', 'grade', 'passed_all_subjects', 'passed_overall'.
    """
    res = df.copy()
    subjects = subject_columns or [col for col in DEFAULT_SUBJECTS if col in res.columns]

    if not subjects:
        raise ValueError("No subject columns found in DataFrame to compute averages.")

    res["total_score"] = res[subjects].sum(axis=1).round(1)
    res["average_score"] = res[subjects].mean(axis=1).round(2)
    res["grade"] = res["average_score"].apply(assign_letter_grade)

    # Passed overall based on mean score
    res["passed_overall"] = res["average_score"] >= pass_threshold

    # Passed every individual subject
    all_passed_mask = (res[subjects] >= pass_threshold).all(axis=1)
    res["passed_all_subjects"] = all_passed_mask

    # Academic rank (1 = highest score)
    res["class_rank"] = res["average_score"].rank(ascending=False, method="min").astype(int)

    return res


def calculate_subject_averages(
    df: pd.DataFrame,
    subject_columns: list[str] | None = None,
) -> pd.DataFrame:
    """Compute comprehensive descriptive statistics across all subjects.

    Parameters
    ----------
    df : pd.DataFrame
        Student records DataFrame.
    subject_columns : list[str] | None
        Subject columns to evaluate.

    Returns
    -------
    pd.DataFrame
        Summary table with index=subjects and columns:
        [mean, median, std, min, q25, q75, max, iqr].
    """
    subjects = subject_columns or [col for col in DEFAULT_SUBJECTS if col in df.columns]
    if not subjects:
        raise ValueError("No subject columns found to compute statistics.")

    records = []
    for subj in subjects:
        series = df[subj].dropna()
        q25 = float(series.quantile(0.25))
        q75 = float(series.quantile(0.75))
        records.append({
            "subject": subj,
            "mean": round(float(series.mean()), 2),
            "median": round(float(series.median()), 2),
            "std": round(float(series.std()), 2),
            "min": round(float(series.min()), 2),
            "q25": round(q25, 2),
            "q75": round(q75, 2),
            "max": round(float(series.max()), 2),
            "iqr": round(q75 - q25, 2),
        })

    summary_df = pd.DataFrame(records).set_index("subject")
    return summary_df


def get_top_performing_students(
    df: pd.DataFrame,
    n: int = 10,
    by: str = "average_score",
    ascending: bool = False,
) -> pd.DataFrame:
    """Retrieve top-performing students by overall average or specific subject.

    Parameters
    ----------
    df : pd.DataFrame
        Student records DataFrame. If 'average_score' is missing, it will be calculated.
    n : int
        Number of top students to return (default 10).
    by : str
        Column to rank by (default 'average_score').
    ascending : bool
        Sort ascending or descending (default False for top performers).

    Returns
    -------
    pd.DataFrame
        Top N student records.
    """
    working_df = df
    if by == "average_score" and "average_score" not in working_df.columns:
        working_df = calculate_student_averages(working_df)

    if by not in working_df.columns:
        raise ValueError(f"Ranking column '{by}' not present in DataFrame.")

    return working_df.sort_values(by=by, ascending=ascending).head(n).reset_index(drop=True)


def calculate_pass_percentages(
    df: pd.DataFrame,
    subject_columns: list[str] | None = None,
    pass_threshold: float = 50.0,
) -> dict[str, float]:
    """Calculate pass percentages for individual subjects and overall performance.

    Parameters
    ----------
    df : pd.DataFrame
        Student records DataFrame.
    subject_columns : list[str] | None
        List of subject columns.
    pass_threshold : float
        Passing cutoff score (default 50.0).

    Returns
    -------
    dict[str, float]
        Dictionary mapping subjects and overall metrics to their pass percentages.
    """
    subjects = subject_columns or [col for col in DEFAULT_SUBJECTS if col in df.columns]
    total_students = len(df)
    if total_students == 0:
        return {}

    pass_rates: dict[str, float] = {}
    for subj in subjects:
        passed = (df[subj] >= pass_threshold).sum()
        pass_rates[f"{subj}_pass_rate"] = round((passed / total_students) * 100, 2)

    # Overall pass (by average score)
    if "average_score" in df.columns:
        avg_series = df["average_score"]
    else:
        avg_series = df[subjects].mean(axis=1)

    overall_passed = (avg_series >= pass_threshold).sum()
    pass_rates["overall_pass_rate"] = round((overall_passed / total_students) * 100, 2)

    # Passed every single subject
    all_passed = (df[subjects] >= pass_threshold).all(axis=1).sum()
    pass_rates["all_subjects_passed_rate"] = round((all_passed / total_students) * 100, 2)

    return pass_rates


def compare_subject_performance(
    df: pd.DataFrame,
    subject_columns: list[str] | None = None,
    pass_threshold: float = 50.0,
) -> pd.DataFrame:
    """Compare performance across subjects, evaluating relative difficulty and variance.

    Parameters
    ----------
    df : pd.DataFrame
        Student records DataFrame.
    subject_columns : list[str] | None
        Subject columns to evaluate.
    pass_threshold : float
        Cutoff score for subject pass rate.

    Returns
    -------
    pd.DataFrame
        Comparison DataFrame indexed by subject, ranked from highest mean score to lowest.
    """
    subjects = subject_columns or [col for col in DEFAULT_SUBJECTS if col in df.columns]
    stats_df = calculate_subject_averages(df, subjects)
    pass_rates = calculate_pass_percentages(df, subjects, pass_threshold)

    stats_df["pass_rate_pct"] = [
        pass_rates.get(f"{subj}_pass_rate", 0.0) for subj in stats_df.index
    ]
    # Difficulty index: Inverse ranking of mean score (lowest mean = hardest subject)
    stats_df = stats_df.sort_values(by="mean", ascending=False)
    stats_df["difficulty_rank"] = range(len(stats_df), 0, -1)  # 1 = hardest

    return stats_df


def generate_academic_summary(
    df: pd.DataFrame,
    subject_columns: list[str] | None = None,
    pass_threshold: float = 50.0,
    distinction_threshold: float = 75.0,
) -> AcademicSummary:
    """Generate high-level cohort academic performance summary.

    Parameters
    ----------
    df : pd.DataFrame
        Student records DataFrame.
    subject_columns : list[str] | None
        Subject columns.
    pass_threshold : float
        Passing cutoff score.
    distinction_threshold : float
        Distinction cutoff score (default 75.0).

    Returns
    -------
    AcademicSummary
        Dataclass containing cohort academic statistics.
    """
    subjects = subject_columns or [col for col in DEFAULT_SUBJECTS if col in df.columns]
    processed_df = calculate_student_averages(df, subjects, pass_threshold)

    total_students = len(processed_df)
    overall_mean = float(processed_df["average_score"].mean())
    overall_median = float(processed_df["average_score"].median())

    pass_pct = float((processed_df["average_score"] >= pass_threshold).mean() * 100)
    dist_pct = float((processed_df["average_score"] >= distinction_threshold).mean() * 100)

    top_student_row = processed_df.loc[processed_df["average_score"].idxmax()]
    student_name = f"{top_student_row.get('first_name', '')} {top_student_row.get('last_name', '')}".strip()
    if not student_name:
        student_name = str(top_student_row.get("student_id", "Unknown"))

    highest_avg = float(top_student_row["average_score"])
    lowest_avg = float(processed_df["average_score"].min())

    subject_means = [
        (subj, round(float(processed_df[subj].mean()), 2))
        for subj in subjects
    ]
    subject_means.sort(key=lambda x: x[1], reverse=True)

    return AcademicSummary(
        total_students=total_students,
        overall_mean_score=round(overall_mean, 2),
        overall_median_score=round(overall_median, 2),
        overall_pass_percentage=round(pass_pct, 2),
        distinction_percentage=round(dist_pct, 2),
        highest_average_student=student_name,
        highest_average_score=round(highest_avg, 2),
        lowest_average_score=round(lowest_avg, 2),
        subject_rankings_by_mean=subject_means,
    )


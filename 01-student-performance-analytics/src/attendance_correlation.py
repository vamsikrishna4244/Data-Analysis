"""
Attendance & Academic Outcome Correlation Analysis Module.

Investigates empirical relationships between student attendance records and
academic performance across individual subjects and overall GPA tiers.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class AttendanceAnalysisResult:
    """Statistical summary of attendance versus academic performance."""
    total_samples: int
    pearson_correlation_overall: float
    spearman_correlation_overall: float
    r_squared: float
    regression_slope: float
    regression_intercept: float
    subject_correlations: dict[str, float]
    tier_summary: dict[str, dict[str, float]]

    def to_dict(self) -> dict[str, Any]:
        """Convert results to dictionary."""
        return {
            "total_samples": self.total_samples,
            "pearson_correlation_overall": self.pearson_correlation_overall,
            "spearman_correlation_overall": self.spearman_correlation_overall,
            "r_squared": self.r_squared,
            "regression_slope": self.regression_slope,
            "regression_intercept": self.regression_intercept,
            "subject_correlations": self.subject_correlations,
            "tier_summary": self.tier_summary,
        }

    def format_report(self) -> str:
        """Format attendance correlation analysis into a text report."""
        lines = [
            "===========================================================",
            "        ATTENDANCE VS. ACADEMIC PERFORMANCE ANALYSIS      ",
            "===========================================================",
            f"Sample Size:                  {self.total_samples:,} students",
            f"Pearson Correlation (r):      {self.pearson_correlation_overall:+.3f}",
            f"Spearman Correlation (rho):   {self.spearman_correlation_overall:+.3f}",
            f"Coefficient of Determ. (R^2): {self.r_squared:.3f}",
            f"Fitted Trend Line:            Score = {self.regression_intercept:.2f} + {self.regression_slope:.3f} * Attendance",
            "-----------------------------------------------------------",
            "Subject-Wise Correlations with Attendance:",
        ]
        for subj, corr in self.subject_correlations.items():
            lines.append(f"  - {subj:<24}: r = {corr:+.3f}")
        lines.append("-----------------------------------------------------------",)
        lines.append("Attendance Tier Breakdown (Tier | Count | Mean Score | Pass Rate %):")
        for tier, stats in self.tier_summary.items():
            count = int(stats.get("count", 0))
            mean_score = stats.get("mean_score", 0.0)
            pass_rate = stats.get("pass_rate", 0.0)
            lines.append(f"  - {tier:<20} | N={count:>3} | Mean: {mean_score:>5.1f} | Pass: {pass_rate:>5.1f}%")
        lines.append("===========================================================")
        return "\n".join(lines)


def categorize_attendance_tiers(
    df: pd.DataFrame,
    attendance_col: str = "attendance_rate",
) -> pd.DataFrame:
    """Segment students into standardized attendance tier categories.

    Tiers:
    - Critical Risk (< 75.0%)
    - Moderate (75.0% - 84.9%)
    - Good (85.0% - 94.9%)
    - Excellent (>= 95.0%)

    Parameters
    ----------
    df : pd.DataFrame
        Student records DataFrame.
    attendance_col : str
        Attendance percentage column name.

    Returns
    -------
    pd.DataFrame
        DataFrame with an added 'attendance_tier' column.
    """
    res = df.copy()
    if attendance_col not in res.columns:
        raise ValueError(f"Attendance column '{attendance_col}' not found in DataFrame.")

    bins = [-np.inf, 74.99, 84.99, 94.99, np.inf]
    labels = ["Critical Risk (<75%)", "Moderate (75-85%)", "Good (85-95%)", "Excellent (>=95%)"]
    res["attendance_tier"] = pd.cut(res[attendance_col], bins=bins, labels=labels)
    return res


def analyze_attendance_performance_relationship(
    df: pd.DataFrame,
    attendance_col: str = "attendance_rate",
    score_col: str = "average_score",
    subject_columns: list[str] | None = None,
    pass_threshold: float = 50.0,
) -> AttendanceAnalysisResult:
    """Compute empirical correlations, linear regression parameters, and tier comparisons.

    Parameters
    ----------
    df : pd.DataFrame
        Student records DataFrame.
    attendance_col : str
        Column name for attendance.
    score_col : str
        Column name for student average score.
    subject_columns : list[str] | None
        List of subject columns to correlate individually.
    pass_threshold : float
        Score threshold for passing.

    Returns
    -------
    AttendanceAnalysisResult
        Comprehensive correlation and tier breakdown results.
    """
    subjects = subject_columns or ["math_score", "science_score", "english_score", "history_score"]
    clean_subjs = [s for s in subjects if s in df.columns]

    # Calculate average_score if not already present
    working_df = df.copy()
    if score_col not in working_df.columns:
        working_df[score_col] = working_df[clean_subjs].mean(axis=1)

    # Valid subset with non-null attendance and scores
    valid_df = working_df.dropna(subset=[attendance_col, score_col]).copy()
    total_samples = len(valid_df)
    if total_samples < 2:
        raise ValueError("Insufficient non-null samples to evaluate correlation (minimum 2 required).")

    x = valid_df[attendance_col].to_numpy(dtype=float)
    y = valid_df[score_col].to_numpy(dtype=float)

    # Pearson & Spearman correlations
    pearson_r = float(valid_df[attendance_col].corr(valid_df[score_col], method="pearson"))
    try:
        spearman_rho = float(valid_df[attendance_col].corr(valid_df[score_col], method="spearman"))
    except (ImportError, ModuleNotFoundError):
        # Native rank-based Pearson correlation mathematically equivalent to Spearman rho without external dependencies
        spearman_rho = float(valid_df[attendance_col].rank().corr(valid_df[score_col].rank(), method="pearson"))

    # Linear regression fit (y = slope * x + intercept)
    x_mean = float(np.mean(x))
    y_mean = float(np.mean(y))
    ss_xx = float(np.sum((x - x_mean) ** 2))
    ss_xy = float(np.sum((x - x_mean) * (y - y_mean)))

    if ss_xx > 0:
        slope = ss_xy / ss_xx
        intercept = y_mean - (slope * x_mean)
        y_pred = intercept + slope * x
        ss_res = float(np.sum((y - y_pred) ** 2))
        ss_tot = float(np.sum((y - y_mean) ** 2))
        r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    else:
        slope = 0.0
        intercept = y_mean
        r2 = 0.0

    # Subject-wise correlations
    subj_corrs: dict[str, float] = {}
    for subj in clean_subjs:
        if subj in valid_df.columns:
            r_val = valid_df[attendance_col].corr(valid_df[subj], method="pearson")
            subj_corrs[subj] = round(float(r_val), 3)

    # Attendance tier breakdowns
    tier_df = categorize_attendance_tiers(valid_df, attendance_col=attendance_col)
    tier_summary: dict[str, dict[str, float]] = {}

    for tier_label, group in tier_df.groupby("attendance_tier", observed=False):
        t_count = len(group)
        if t_count > 0:
            m_score = float(group[score_col].mean())
            p_rate = float((group[score_col] >= pass_threshold).mean() * 100)
        else:
            m_score = 0.0
            p_rate = 0.0
        tier_summary[str(tier_label)] = {
            "count": float(t_count),
            "mean_score": round(m_score, 2),
            "pass_rate": round(p_rate, 2),
        }

    return AttendanceAnalysisResult(
        total_samples=total_samples,
        pearson_correlation_overall=round(pearson_r, 3),
        spearman_correlation_overall=round(spearman_rho, 3),
        r_squared=round(max(0.0, r2), 3),
        regression_slope=round(slope, 3),
        regression_intercept=round(intercept, 2),
        subject_correlations=subj_corrs,
        tier_summary=tier_summary,
    )


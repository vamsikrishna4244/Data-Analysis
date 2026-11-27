"""
Data Cleaning & Normalization Pipeline Module.

Cleans messy, inconsistent academic records through schema normalization,
deduplication, categorical standardization, string cleaning, numeric bounds auditing,
and configurable missing-value imputation.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal
import re
import numpy as np
import pandas as pd


@dataclass
class CleaningAuditReport:
    """Audit report tracking all transformations and remediations performed during cleaning."""
    initial_rows: int
    final_rows: int
    duplicate_rows_removed: int = 0
    duplicate_ids_removed: int = 0
    missing_values_before: dict[str, int] = field(default_factory=dict)
    missing_values_imputed: dict[str, int] = field(default_factory=dict)
    out_of_bounds_corrected: dict[str, int] = field(default_factory=dict)
    categoricals_standardized: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert audit report into dictionary."""
        return {
            "initial_rows": self.initial_rows,
            "final_rows": self.final_rows,
            "duplicate_rows_removed": self.duplicate_rows_removed,
            "duplicate_ids_removed": self.duplicate_ids_removed,
            "missing_values_before": self.missing_values_before,
            "missing_values_imputed": self.missing_values_imputed,
            "out_of_bounds_corrected": self.out_of_bounds_corrected,
            "categoricals_standardized": self.categoricals_standardized,
        }

    def format_report(self) -> str:
        """Format cleaning audit into a comprehensive readable string."""
        lines = [
            "===========================================================",
            "                 DATA CLEANING AUDIT REPORT                ",
            "===========================================================",
            f"Initial Record Count:       {self.initial_rows:,}",
            f"Final Validated Count:      {self.final_rows:,}",
            f"Net Records Retained:       {(self.final_rows / max(1, self.initial_rows)) * 100:.1f}%",
            f"Exact Duplicate Rows Dropped: {self.duplicate_rows_removed}",
            f"Duplicate Student IDs Dropped: {self.duplicate_ids_removed}",
            "-----------------------------------------------------------",
            "Categorical Standardizations:",
        ]
        for col, count in self.categoricals_standardized.items():
            lines.append(f"  - {col:<24}: {count:>4} entries normalized")
        lines.append("Out-of-Bounds Values Rectified ([0, 100] bounds):")
        for col, count in self.out_of_bounds_corrected.items():
            lines.append(f"  - {col:<24}: {count:>4} values rectified")
        lines.append("Missing Value Imputations:")
        for col, count in self.missing_values_imputed.items():
            lines.append(f"  - {col:<24}: {count:>4} values imputed")
        lines.append("===========================================================")
        return "\n".join(lines)


def _standardize_gender(val: Any) -> str:
    """Normalize inconsistent gender entries into standardized categories."""
    if pd.isna(val):
        return "Unknown"
    cleaned = str(val).strip().lower()
    if cleaned in ["female", "f"]:
        return "Female"
    if cleaned in ["male", "m"]:
        return "Male"
    if cleaned in ["other", "non-binary", "nb"]:
        return "Other"
    return "Unknown"


def _standardize_grade(val: Any) -> str:
    """Normalize inconsistent grade formats into 'Grade 10', 'Grade 11', etc."""
    if pd.isna(val):
        return "Grade 10"
    cleaned = str(val).strip().lower()
    match = re.search(r"(\d+)", cleaned)
    if match:
        grade_num = match.group(1)
        return f"Grade {grade_num}"
    return "Grade 10"


def _standardize_yes_no(val: Any) -> str:
    """Normalize boolean yes/no string flags."""
    if pd.isna(val):
        return "No"
    cleaned = str(val).strip().lower()
    if cleaned in ["yes", "y", "true", "1"]:
        return "Yes"
    return "No"


def _parse_attendance_val(val: Any) -> float:
    """Convert string percentages or floats into numeric attendance rates."""
    if pd.isna(val):
        return np.nan
    val_str = str(val).strip().rstrip("%").strip()
    try:
        num = float(val_str)
        # If represented as proportion <= 1.0 (e.g. 0.85 instead of 85%), scale to percentage
        if 0.0 < num <= 1.0:
            num = num * 100.0
        return num
    except (ValueError, TypeError):
        return np.nan


def clean_student_records(
    df: pd.DataFrame,
    id_column: str = "student_id",
    imputation_strategy: Literal["median", "mean", "drop", "none"] = "median",
    out_of_bounds_action: Literal["clamp", "nan", "drop"] = "clamp",
    output_path: Path | str | None = None,
) -> tuple[pd.DataFrame, CleaningAuditReport]:
    """Execute complete data cleaning and validation pipeline on student records.

    Parameters
    ----------
    df : pd.DataFrame
        Input raw student records DataFrame.
    id_column : str
        Primary key column for student ID deduplication (default 'student_id').
    imputation_strategy : 'median' | 'mean' | 'drop' | 'none'
        Strategy for missing score and attendance values (default 'median').
    out_of_bounds_action : 'clamp' | 'nan' | 'drop'
        Handling of scores outside [0, 100] (default 'clamp').
    output_path : Path | str | None
        Optional path to write cleaned CSV.

    Returns
    -------
    tuple[pd.DataFrame, CleaningAuditReport]
        Cleaned DataFrame and detailed audit report.
    """
    initial_rows = len(df)
    clean_df = df.copy()

    audit = CleaningAuditReport(
        initial_rows=initial_rows,
        final_rows=initial_rows,
        missing_values_before=df.isnull().sum().to_dict(),
    )

    # 1. Deduplication: exact duplicate rows
    dups_exact = int(clean_df.duplicated().sum())
    if dups_exact > 0:
        clean_df = clean_df.drop_duplicates().reset_index(drop=True)
        audit.duplicate_rows_removed = dups_exact

    # 2. Deduplication: duplicate student IDs
    if id_column in clean_df.columns:
        dups_id = int(clean_df.duplicated(subset=[id_column]).sum())
        if dups_id > 0:
            clean_df = clean_df.drop_duplicates(subset=[id_column], keep="first").reset_index(drop=True)
            audit.duplicate_ids_removed = dups_id

    # 3. Text cleaning: names
    for name_col in ["first_name", "last_name"]:
        if name_col in clean_df.columns:
            clean_df[name_col] = clean_df[name_col].astype(str).str.strip().str.title()

    # 4. Categorical standardizations
    if "gender" in clean_df.columns:
        original = clean_df["gender"].copy()
        clean_df["gender"] = clean_df["gender"].apply(_standardize_gender)
        audit.categoricals_standardized["gender"] = int((original != clean_df["gender"]).sum())

    if "grade_level" in clean_df.columns:
        original = clean_df["grade_level"].copy()
        clean_df["grade_level"] = clean_df["grade_level"].apply(_standardize_grade)
        audit.categoricals_standardized["grade_level"] = int((original != clean_df["grade_level"]).sum())

    if "extra_curricular" in clean_df.columns:
        original = clean_df["extra_curricular"].copy()
        clean_df["extra_curricular"] = clean_df["extra_curricular"].apply(_standardize_yes_no)
        audit.categoricals_standardized["extra_curricular"] = int((original != clean_df["extra_curricular"]).sum())

    # 5. Parse attendance values (handle '%' strings, floats, proportions)
    if "attendance_rate" in clean_df.columns:
        clean_df["attendance_rate"] = clean_df["attendance_rate"].apply(_parse_attendance_val)

    # 6. Numeric conversions for scores and metrics
    score_columns = [col for col in ["math_score", "science_score", "english_score", "history_score"] if col in clean_df.columns]
    for col in score_columns + [c for c in ["attendance_rate", "study_hours_weekly"] if c in clean_df.columns]:
        clean_df[col] = pd.to_numeric(clean_df[col], errors="coerce")

    # 7. Out-of-bounds auditing and rectification ([0, 100] for scores and attendance)
    bounded_cols = score_columns + ([c for c in ["attendance_rate"] if c in clean_df.columns])
    for col in bounded_cols:
        invalid_mask = (clean_df[col] < 0.0) | (clean_df[col] > 100.0)
        invalid_count = int(invalid_mask.sum())
        if invalid_count > 0:
            audit.out_of_bounds_corrected[col] = invalid_count
            if out_of_bounds_action == "clamp":
                clean_df[col] = clean_df[col].clip(lower=0.0, upper=100.0)
            elif out_of_bounds_action == "nan":
                clean_df.loc[invalid_mask, col] = np.nan
            elif out_of_bounds_action == "drop":
                clean_df = clean_df.loc[~invalid_mask].reset_index(drop=True)

    # 8. Study hours bounds (non-negative)
    if "study_hours_weekly" in clean_df.columns:
        neg_hours = (clean_df["study_hours_weekly"] < 0.0)
        if neg_hours.sum() > 0:
            audit.out_of_bounds_corrected["study_hours_weekly"] = int(neg_hours.sum())
            clean_df["study_hours_weekly"] = clean_df["study_hours_weekly"].clip(lower=0.0)

    # 9. Missing values imputation
    numeric_impute_cols = score_columns + [c for c in ["attendance_rate", "study_hours_weekly"] if c in clean_df.columns]
    if imputation_strategy == "drop":
        clean_df = clean_df.dropna(subset=numeric_impute_cols).reset_index(drop=True)
    elif imputation_strategy in ["median", "mean"]:
        for col in numeric_impute_cols:
            n_missing = int(clean_df[col].isnull().sum())
            if n_missing > 0:
                fill_val = clean_df[col].median() if imputation_strategy == "median" else clean_df[col].mean()
                clean_df[col] = clean_df[col].fillna(round(float(fill_val), 1))
                audit.missing_values_imputed[col] = n_missing

    # Ensure clean float rounding
    for col in numeric_impute_cols:
        clean_df[col] = clean_df[col].round(1)

    audit.final_rows = len(clean_df)

    if output_path:
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        clean_df.to_csv(out_p, index=False)

    return clean_df, audit


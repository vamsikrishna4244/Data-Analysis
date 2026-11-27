"""Unit tests for data_cleaning module."""

from pathlib import Path
import pytest
import numpy as np
import pandas as pd
from src.data_cleaning import (
    clean_student_records,
    _standardize_gender,
    _standardize_grade,
    _standardize_yes_no,
    _parse_attendance_val,
    CleaningAuditReport,
)


def test_standardize_gender() -> None:
    """Test gender normalization for variations and unknown inputs."""
    assert _standardize_gender("female ") == "Female"
    assert _standardize_gender("F") == "Female"
    assert _standardize_gender("MALE") == "Male"
    assert _standardize_gender("m") == "Male"
    assert _standardize_gender("Other") == "Other"
    assert _standardize_gender("nb") == "Other"
    assert _standardize_gender(None) == "Unknown"
    assert _standardize_gender(np.nan) == "Unknown"
    assert _standardize_gender("Unspecified") == "Unknown"


def test_standardize_grade() -> None:
    """Test grade normalization for strings, numbers, and missing values."""
    assert _standardize_grade("Grade 10") == "Grade 10"
    assert _standardize_grade("11") == "Grade 11"
    assert _standardize_grade("GRADE 12 ") == "Grade 12"
    assert _standardize_grade("Gr 10") == "Grade 10"
    assert _standardize_grade(None) == "Grade 10"
    assert _standardize_grade("NoNumber") == "Grade 10"


def test_standardize_yes_no() -> None:
    """Test boolean string normalization."""
    assert _standardize_yes_no("yes") == "Yes"
    assert _standardize_yes_no("Y") == "Yes"
    assert _standardize_yes_no("1") == "Yes"
    assert _standardize_yes_no("true") == "Yes"
    assert _standardize_yes_no("no") == "No"
    assert _standardize_yes_no("N") == "No"
    assert _standardize_yes_no(None) == "No"


def test_parse_attendance_val() -> None:
    """Test attendance string, float, and proportion conversion."""
    assert _parse_attendance_val("92.5%") == 92.5
    assert _parse_attendance_val("85 %") == 85.0
    assert _parse_attendance_val(0.88) == 88.0
    assert _parse_attendance_val(75.5) == 75.5
    assert np.isnan(_parse_attendance_val(None))
    assert np.isnan(_parse_attendance_val("invalid_string"))


def test_clean_student_records_pipeline(tmp_path: Path) -> None:
    """Test end-to-end data cleaning pipeline with anomalies."""
    raw_df = pd.DataFrame({
        "student_id": ["STU-1", "STU-2", "STU-2", "STU-3", "STU-4"],
        "first_name": [" alice ", "bob", "bob", "charlie", "diana"],
        "last_name": ["smith", "jones", "jones", "brown", "white"],
        "gender": ["female ", "M", "M", "Other", "Unknown"],
        "grade_level": ["grade 10", "11", "11", "Gr 12", "10"],
        "math_score": [85.0, -10.0, -10.0, np.nan, 95.0],
        "science_score": [90.0, 120.0, 120.0, 75.0, 80.0],
        "english_score": [80.0, 70.0, 70.0, 85.0, 90.0],
        "history_score": [88.0, 65.0, 65.0, 78.0, 82.0],
        "attendance_rate": ["95%", 110.0, 110.0, -5.0, np.nan],
        "study_hours_weekly": [12.0, -2.0, -2.0, 8.0, 15.0],
        "extra_curricular": ["yes", "n", "n", "YES", "no"],
    })

    out_file = tmp_path / "cleaned.csv"
    cleaned, audit = clean_student_records(
        raw_df,
        id_column="student_id",
        imputation_strategy="median",
        out_of_bounds_action="clamp",
        output_path=out_file,
    )

    # Check deduplication
    assert len(cleaned) == 4  # Dropped 1 duplicate STU-2
    assert audit.duplicate_rows_removed == 1
    assert out_file.exists()

    # Check text normalization
    assert cleaned.loc[cleaned["student_id"] == "STU-1", "first_name"].values[0] == "Alice"
    assert cleaned.loc[cleaned["student_id"] == "STU-1", "gender"].values[0] == "Female"
    assert cleaned.loc[cleaned["student_id"] == "STU-2", "gender"].values[0] == "Male"
    assert cleaned.loc[cleaned["student_id"] == "STU-2", "grade_level"].values[0] == "Grade 11"

    # Check out-of-bounds clamping
    # STU-2 had math -10.0 -> clamped to 0.0, science 120.0 -> clamped to 100.0
    stu2_row = cleaned[cleaned["student_id"] == "STU-2"].iloc[0]
    assert stu2_row["math_score"] == 0.0
    assert stu2_row["science_score"] == 100.0
    assert stu2_row["attendance_rate"] == 100.0
    assert stu2_row["study_hours_weekly"] == 0.0

    # Check imputation for STU-3 (missing math) and STU-4 (missing attendance)
    assert not cleaned["math_score"].isnull().any()
    assert not cleaned["attendance_rate"].isnull().any()

    # Audit report formatting
    audit_dict = audit.to_dict()
    assert audit_dict["initial_rows"] == 5
    assert audit_dict["final_rows"] == 4
    rep_str = audit.format_report()
    assert "DATA CLEANING AUDIT REPORT" in rep_str


def test_clean_student_records_drop_imputation() -> None:
    """Test cleaning with drop imputation strategy."""
    raw_df = pd.DataFrame({
        "student_id": ["STU-1", "STU-2"],
        "math_score": [80.0, np.nan],
        "science_score": [70.0, 75.0],
        "attendance_rate": [90.0, 85.0],
    })
    cleaned, _ = clean_student_records(raw_df, imputation_strategy="drop")
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["student_id"] == "STU-1"


def test_clean_student_records_drop_oob() -> None:
    """Test cleaning with out_of_bounds_action='drop'."""
    raw_df = pd.DataFrame({
        "student_id": ["STU-1", "STU-2"],
        "math_score": [80.0, 150.0],
    })
    cleaned, _ = clean_student_records(raw_df, out_of_bounds_action="drop")
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["student_id"] == "STU-1"


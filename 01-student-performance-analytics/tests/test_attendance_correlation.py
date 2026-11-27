"""Unit tests for attendance_correlation module."""

import pytest
import numpy as np
import pandas as pd
from src.attendance_correlation import (
    categorize_attendance_tiers,
    analyze_attendance_performance_relationship,
    AttendanceAnalysisResult,
)


@pytest.fixture
def mock_cohort() -> pd.DataFrame:
    """Fixture providing cohort with synthetic attendance-score trend."""
    return pd.DataFrame({
        "student_id": [f"S{i}" for i in range(1, 9)],
        "math_score": [50.0, 60.0, 70.0, 75.0, 80.0, 85.0, 92.0, 98.0],
        "science_score": [52.0, 58.0, 68.0, 74.0, 82.0, 86.0, 90.0, 95.0],
        "english_score": [55.0, 62.0, 72.0, 76.0, 78.0, 84.0, 88.0, 92.0],
        "history_score": [51.0, 59.0, 69.0, 75.0, 79.0, 85.0, 91.0, 96.0],
        "attendance_rate": [60.0, 72.0, 78.0, 82.0, 88.0, 91.0, 96.0, 99.0],
    })


def test_categorize_attendance_tiers(mock_cohort: pd.DataFrame) -> None:
    """Test attendance tier assignment."""
    tiered = categorize_attendance_tiers(mock_cohort)
    assert "attendance_tier" in tiered.columns

    # S1 (60%) -> Critical Risk (<75%)
    assert str(tiered.iloc[0]["attendance_tier"]) == "Critical Risk (<75%)"
    # S3 (78%) -> Moderate (75-85%)
    assert str(tiered.iloc[2]["attendance_tier"]) == "Moderate (75-85%)"
    # S5 (88%) -> Good (85-95%)
    assert str(tiered.iloc[4]["attendance_tier"]) == "Good (85-95%)"
    # S7 (96%) -> Excellent (>=95%)
    assert str(tiered.iloc[6]["attendance_tier"]) == "Excellent (>=95%)"

    with pytest.raises(ValueError, match="Attendance column 'invalid_col' not found"):
        categorize_attendance_tiers(mock_cohort, attendance_col="invalid_col")


def test_analyze_attendance_performance_relationship(mock_cohort: pd.DataFrame) -> None:
    """Test statistical correlation and regression outputs."""
    result = analyze_attendance_performance_relationship(mock_cohort)

    assert isinstance(result, AttendanceAnalysisResult)
    assert result.total_samples == 8
    # High positive correlation expected
    assert result.pearson_correlation_overall > 0.95
    assert result.spearman_correlation_overall > 0.95
    assert result.r_squared > 0.90
    assert result.regression_slope > 0.0

    # Test dictionary export and format report
    d = result.to_dict()
    assert d["total_samples"] == 8
    assert "pearson_correlation_overall" in d

    rep = result.format_report()
    assert "ATTENDANCE VS. ACADEMIC PERFORMANCE ANALYSIS" in rep
    assert "Critical Risk" in rep


def test_analyze_attendance_insufficient_samples() -> None:
    """Test error handling when fewer than 2 valid samples exist."""
    tiny_df = pd.DataFrame({
        "attendance_rate": [80.0],
        "math_score": [75.0],
    })
    with pytest.raises(ValueError, match="Insufficient non-null samples"):
        analyze_attendance_performance_relationship(tiny_df)


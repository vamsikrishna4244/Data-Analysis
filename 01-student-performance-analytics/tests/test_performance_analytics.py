"""Unit tests for performance_analytics module."""

import pytest
import pandas as pd
from src.performance_analytics import (
    assign_letter_grade,
    calculate_student_averages,
    calculate_subject_averages,
    get_top_performing_students,
    calculate_pass_percentages,
    compare_subject_performance,
    generate_academic_summary,
    AcademicSummary,
)


@pytest.fixture
def mock_clean_df() -> pd.DataFrame:
    """Fixture providing clean academic records."""
    return pd.DataFrame({
        "student_id": ["S1", "S2", "S3", "S4"],
        "first_name": ["Alice", "Bob", "Charlie", "Diana"],
        "last_name": ["A", "B", "C", "D"],
        "math_score": [95.0, 45.0, 75.0, 85.0],
        "science_score": [90.0, 40.0, 80.0, 88.0],
        "english_score": [92.0, 55.0, 70.0, 82.0],
        "history_score": [88.0, 48.0, 72.0, 80.0],
        "attendance_rate": [98.0, 68.0, 84.0, 92.0],
    })


def test_assign_letter_grade() -> None:
    """Test letter grade boundary mappings."""
    assert assign_letter_grade(95.0) == "A"
    assert assign_letter_grade(90.0) == "A"
    assert assign_letter_grade(85.0) == "B"
    assert assign_letter_grade(75.0) == "C"
    assert assign_letter_grade(60.0) == "D"
    assert assign_letter_grade(45.0) == "F"


def test_calculate_student_averages(mock_clean_df: pd.DataFrame) -> None:
    """Test student averages, letter grades, pass flags, and ranks."""
    res = calculate_student_averages(mock_clean_df, pass_threshold=50.0)

    assert "total_score" in res.columns
    assert "average_score" in res.columns
    assert "grade" in res.columns
    assert "passed_overall" in res.columns
    assert "passed_all_subjects" in res.columns
    assert "class_rank" in res.columns

    # Alice: (95+90+92+88)/4 = 365/4 = 91.25 -> grade A, rank 1
    alice = res[res["student_id"] == "S1"].iloc[0]
    assert alice["average_score"] == 91.25
    assert alice["grade"] == "A"
    assert alice["passed_overall"] is True or alice["passed_overall"] == 1
    assert alice["passed_all_subjects"] is True or alice["passed_all_subjects"] == 1
    assert alice["class_rank"] == 1

    # Bob: (45+40+55+48)/4 = 188/4 = 47.0 -> grade F, failed overall & not all passed
    bob = res[res["student_id"] == "S2"].iloc[0]
    assert bob["average_score"] == 47.0
    assert bob["grade"] == "F"
    assert bob["passed_overall"] is False or bob["passed_overall"] == 0
    assert bob["passed_all_subjects"] is False or bob["passed_all_subjects"] == 0


def test_calculate_student_averages_no_subjects() -> None:
    """Test error when no subject columns are present."""
    empty_df = pd.DataFrame({"colA": [1, 2]})
    with pytest.raises(ValueError, match="No subject columns found"):
        calculate_student_averages(empty_df, subject_columns=[])


def test_calculate_subject_averages(mock_clean_df: pd.DataFrame) -> None:
    """Test subject statistics computation."""
    stats = calculate_subject_averages(mock_clean_df)
    assert len(stats) == 4
    assert set(stats.columns) == {"mean", "median", "std", "min", "q25", "q75", "max", "iqr"}

    # Math scores: 95, 45, 75, 85 -> mean = 300 / 4 = 75.0
    assert stats.loc["math_score", "mean"] == 75.0
    assert stats.loc["math_score", "min"] == 45.0
    assert stats.loc["math_score", "max"] == 95.0


def test_get_top_performing_students(mock_clean_df: pd.DataFrame) -> None:
    """Test retrieving top students."""
    top_2 = get_top_performing_students(mock_clean_df, n=2)
    assert len(top_2) == 2
    assert top_2.iloc[0]["student_id"] == "S1"  # Alice
    assert top_2.iloc[1]["student_id"] == "S4"  # Diana

    with pytest.raises(ValueError, match="Ranking column 'invalid_col' not present"):
        get_top_performing_students(mock_clean_df, by="invalid_col")


def test_calculate_pass_percentages(mock_clean_df: pd.DataFrame) -> None:
    """Test pass percentages calculation."""
    pass_rates = calculate_pass_percentages(mock_clean_df, pass_threshold=50.0)
    # math: 95, 45, 75, 85 -> 3 passed out of 4 = 75%
    assert pass_rates["math_score_pass_rate"] == 75.0
    # overall pass: 3 students average >= 50 (Alice, Charlie, Diana) -> 75%
    assert pass_rates["overall_pass_rate"] == 75.0
    # all subjects passed: Alice, Charlie, Diana pass all -> 75%
    assert pass_rates["all_subjects_passed_rate"] == 75.0

    # Empty DataFrame check
    empty_rates = calculate_pass_percentages(pd.DataFrame(columns=["math_score"]))
    assert empty_rates == {}


def test_compare_subject_performance(mock_clean_df: pd.DataFrame) -> None:
    """Test comparative subject rankings."""
    comp = compare_subject_performance(mock_clean_df, pass_threshold=50.0)
    assert "difficulty_rank" in comp.columns
    assert "pass_rate_pct" in comp.columns
    assert len(comp) == 4


def test_generate_academic_summary(mock_clean_df: pd.DataFrame) -> None:
    """Test cohort summary generation and dataclass conversions."""
    summary = generate_academic_summary(mock_clean_df)
    assert isinstance(summary, AcademicSummary)
    assert summary.total_students == 4
    assert summary.highest_average_student == "Alice A"
    assert summary.highest_average_score == 91.25

    d = summary.to_dict()
    assert d["total_students"] == 4
    assert "overall_mean_score" in d


"""Unit tests for data_loader module."""

from pathlib import Path
import pytest
import pandas as pd
from src.data_loader import load_student_dataset, inspect_dataset, DatasetSummary


@pytest.fixture
def sample_csv(tmp_path: Path) -> Path:
    """Create a temporary valid CSV for loader testing."""
    df = pd.DataFrame({
        "student_id": ["S1", "S2", "S3", "S1"],
        "first_name": ["Alice", "Bob", "Charlie", "Alice"],
        "math_score": [85.0, None, 92.0, 85.0],
        "attendance_rate": [95.0, 80.0, None, 95.0],
    })
    csv_path = tmp_path / "students_sample.csv"
    df.to_csv(csv_path, index=False)
    return csv_path


def test_load_student_dataset_success(sample_csv: Path) -> None:
    """Test successful loading of valid CSV."""
    df = load_student_dataset(sample_csv)
    assert len(df) == 4
    assert list(df.columns) == ["student_id", "first_name", "math_score", "attendance_rate"]


def test_load_student_dataset_expected_columns(sample_csv: Path) -> None:
    """Test schema validation with expected columns."""
    df = load_student_dataset(sample_csv, expected_columns=["student_id", "math_score"])
    assert len(df) == 4

    with pytest.raises(ValueError, match="missing required columns"):
        load_student_dataset(sample_csv, expected_columns=["student_id", "nonexistent_col"])


def test_load_student_dataset_not_found(tmp_path: Path) -> None:
    """Test error on non-existent file."""
    with pytest.raises(FileNotFoundError):
        load_student_dataset(tmp_path / "missing.csv")


def test_load_student_dataset_invalid_extension(tmp_path: Path) -> None:
    """Test error on unsupported file extension."""
    bad_file = tmp_path / "data.docx"
    bad_file.write_text("dummy", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported file format"):
        load_student_dataset(bad_file)


def test_load_student_dataset_empty_file(tmp_path: Path) -> None:
    """Test error on empty CSV."""
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        load_student_dataset(empty_csv)


def test_inspect_dataset(sample_csv: Path) -> None:
    """Test comprehensive dataset inspection metrics."""
    df = pd.read_csv(sample_csv)
    summary = inspect_dataset(df, id_column="student_id")

    assert isinstance(summary, DatasetSummary)
    assert summary.total_rows == 4
    assert summary.total_columns == 4
    assert summary.duplicate_rows_count == 1
    assert summary.duplicate_ids_count == 1
    assert summary.missing_values["math_score"] == 1
    assert summary.missing_values["attendance_rate"] == 1
    assert summary.missing_percentages["math_score"] == 25.0

    # Test dictionary export and format report
    d = summary.to_dict()
    assert d["total_rows"] == 4
    rep = summary.format_report()
    assert "DATASET INSPECTION & HYGIENE REPORT" in rep
    assert "student_id" in rep


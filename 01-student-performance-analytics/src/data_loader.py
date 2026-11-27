"""
Data Loader & Dataset Inspection Module.

Handles robust ingestion of student academic datasets, schema validation,
and comprehensive structural inspection (dimensions, column dtypes, missing values, duplicates).
"""

from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Any
import pandas as pd


@dataclass(frozen=True)
class DatasetSummary:
    """Summary of structural attributes and hygiene metrics of a dataset."""
    total_rows: int
    total_columns: int
    column_names: list[str]
    data_types: dict[str, str]
    missing_values: dict[str, int]
    missing_percentages: dict[str, float]
    duplicate_rows_count: int
    duplicate_ids_count: int
    memory_usage_bytes: int

    def to_dict(self) -> dict[str, Any]:
        """Convert dataclass summary into serializable dictionary."""
        return {
            "total_rows": self.total_rows,
            "total_columns": self.total_columns,
            "column_names": self.column_names,
            "data_types": self.data_types,
            "missing_values": self.missing_values,
            "missing_percentages": self.missing_percentages,
            "duplicate_rows_count": self.duplicate_rows_count,
            "duplicate_ids_count": self.duplicate_ids_count,
            "memory_usage_bytes": self.memory_usage_bytes,
        }

    def format_report(self) -> str:
        """Format the summary into an easy-to-read ASCII diagnostic report."""
        lines = [
            "===========================================================",
            "             DATASET INSPECTION & HYGIENE REPORT          ",
            "===========================================================",
            f"Total Records (Rows):      {self.total_rows:,}",
            f"Total Attributes (Columns): {self.total_columns:,}",
            f"Memory Footprint:          {self.memory_usage_bytes / 1024:.2f} KB",
            f"Exact Duplicate Rows:      {self.duplicate_rows_count} ({(self.duplicate_rows_count / max(1, self.total_rows)) * 100:.1f}%)",
            f"Duplicate Student IDs:     {self.duplicate_ids_count}",
            "-----------------------------------------------------------",
            "Column Diagnostics (Name | Dtype | Missing Count | Missing %):",
        ]
        for col in self.column_names:
            dtype = self.data_types.get(col, "unknown")
            missing = self.missing_values.get(col, 0)
            pct = self.missing_percentages.get(col, 0.0)
            lines.append(f"  - {col:<20} | {dtype:<10} | {missing:>4} missing | {pct:>5.1f}%")
        lines.append("===========================================================")
        return "\n".join(lines)


def load_student_dataset(
    filepath: str | Path,
    expected_columns: list[str] | None = None,
) -> pd.DataFrame:
    """Load a student dataset from CSV with path and schema validation.

    Parameters
    ----------
    filepath : str | Path
        Path to the CSV file.
    expected_columns : list[str] | None
        Optional list of required column names. If provided and any are missing,
        raises a ValueError.

    Returns
    -------
    pd.DataFrame
        Loaded pandas DataFrame.

    Raises
    ------
    FileNotFoundError
        If the target CSV file does not exist.
    ValueError
        If the file is not a valid CSV or is missing expected columns.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found at: {path.resolve()}")
    if path.suffix.lower() not in [".csv", ".tsv", ".txt"]:
        raise ValueError(f"Unsupported file format '{path.suffix}'. Expected .csv, .tsv, or .txt.")

    try:
        df = pd.read_csv(path)
    except Exception as exc:
        raise ValueError(f"Failed to parse CSV file at {path}: {exc}") from exc

    if df.empty:
        raise ValueError(f"Loaded dataset at {path} is empty (0 records).")

    if expected_columns:
        missing_cols = [col for col in expected_columns if col not in df.columns]
        if missing_cols:
            raise ValueError(
                f"Dataset at {path} is missing required columns: {missing_cols}"
            )

    return df


def inspect_dataset(df: pd.DataFrame, id_column: str = "student_id") -> DatasetSummary:
    """Perform comprehensive structural inspection of a student DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame to inspect.
    id_column : str
        Name of primary key identifier column (default 'student_id').

    Returns
    -------
    DatasetSummary
        Summary containing dimensions, dtypes, missingness, and duplicate counts.
    """
    total_rows, total_columns = df.shape
    col_names = list(df.columns)
    data_types = {col: str(dtype) for col, dtype in df.dtypes.items()}

    missing_counts = df.isnull().sum().to_dict()
    missing_pcts = {
        col: round((count / max(1, total_rows)) * 100, 2)
        for col, count in missing_counts.items()
    }

    duplicate_rows = int(df.duplicated().sum())

    if id_column in df.columns:
        duplicate_ids = int(df.duplicated(subset=[id_column]).sum())
    else:
        duplicate_ids = 0

    memory_bytes = int(df.memory_usage(deep=True).sum())

    return DatasetSummary(
        total_rows=total_rows,
        total_columns=total_columns,
        column_names=col_names,
        data_types=data_types,
        missing_values=missing_counts,
        missing_percentages=missing_pcts,
        duplicate_rows_count=duplicate_rows,
        duplicate_ids_count=duplicate_ids,
        memory_usage_bytes=memory_bytes,
    )


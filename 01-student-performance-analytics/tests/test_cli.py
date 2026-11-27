"""Unit tests for the CLI runner module."""

from pathlib import Path
import pytest
from src.cli import run_inspect, run_clean, run_analyze, run_visualize, run_demo, main


@pytest.fixture
def test_data_paths(tmp_path: Path) -> tuple[Path, Path, Path]:
    """Create test data files for CLI tests."""
    from src.generate_dataset import generate_synthetic_student_data
    raw = tmp_path / "raw.csv"
    clean = tmp_path / "clean.csv"
    viz = tmp_path / "viz"
    generate_synthetic_student_data(num_records=50, output_path=raw)
    return raw, clean, viz


def test_cli_subcommands(test_data_paths: tuple[Path, Path, Path], capsys: pytest.CaptureFixture[str]) -> None:
    """Test inspect, clean, analyze, visualize functions."""
    raw, clean, viz = test_data_paths

    # Inspect
    run_inspect(raw)
    captured = capsys.readouterr().out
    assert "DATASET INSPECTION & HYGIENE REPORT" in captured

    # Clean
    run_clean(raw, clean)
    captured = capsys.readouterr().out
    assert "DATA CLEANING AUDIT REPORT" in captured
    assert clean.exists()

    # Analyze
    run_analyze(clean)
    captured = capsys.readouterr().out
    assert "COHORT PERFORMANCE SUMMARY" in captured
    assert "ATTENDANCE VS. ACADEMIC PERFORMANCE ANALYSIS" in captured

    # Visualize
    run_visualize(clean, viz)
    captured = capsys.readouterr().out
    assert "Generated Charts:" in captured
    assert (viz / "subject_averages.png").exists()


def test_cli_main_argparse(monkeypatch: pytest.MonkeyPatch, test_data_paths: tuple[Path, Path, Path], capsys: pytest.CaptureFixture[str]) -> None:
    """Test argument parser dispatching for all subcommands."""
    raw, clean, viz = test_data_paths

    # inspect
    monkeypatch.setattr("sys.argv", ["cli.py", "inspect", "--data", str(raw)])
    main()
    captured = capsys.readouterr().out
    assert "DATASET INSPECTION & HYGIENE REPORT" in captured

    # clean
    monkeypatch.setattr("sys.argv", ["cli.py", "clean", "--raw", str(raw), "--out", str(clean)])
    main()
    captured = capsys.readouterr().out
    assert "DATA CLEANING AUDIT REPORT" in captured

    # analyze
    monkeypatch.setattr("sys.argv", ["cli.py", "analyze", "--data", str(clean)])
    main()
    captured = capsys.readouterr().out
    assert "COHORT PERFORMANCE SUMMARY" in captured

    # visualize
    monkeypatch.setattr("sys.argv", ["cli.py", "visualize", "--data", str(clean), "--out-dir", str(viz)])
    main()
    captured = capsys.readouterr().out
    assert "Generated Charts:" in captured


def test_cli_demo(capsys: pytest.CaptureFixture[str]) -> None:
    """Test run_demo execution."""
    run_demo()
    captured = capsys.readouterr().out
    assert "STUDENT PERFORMANCE ANALYTICS PIPELINE COMPLETE" in captured


"""
Streamlit Community Cloud Entry Point.
Routes directly to the Project 01 Student Academic Performance Analytics dashboard.
"""

from __future__ import annotations

import runpy
import sys
from pathlib import Path

# Add project directory to sys.path
project_dir = Path(__file__).resolve().parent / "01-student-performance-analytics"
if str(project_dir) not in sys.path:
    sys.path.insert(0, str(project_dir))

target_script = project_dir / "streamlit_app.py"
runpy.run_path(str(target_script), run_name="__main__")

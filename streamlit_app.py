"""
Default Streamlit entry point for Streamlit Community Cloud deployment.
Streamlit Cloud looks for `streamlit_app.py` by default.
Routes directly to the Project 01 Student Academic Performance Analytics dashboard.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project subfolder is in Python module search path
project_dir = Path(__file__).resolve().parent / "01-student-performance-analytics"
if str(project_dir) not in sys.path:
    sys.path.insert(0, str(project_dir))

# Import main dashboard from project 01 streamlit app
import streamlit_app

# Execute dashboard unconditionally
streamlit_app.main()

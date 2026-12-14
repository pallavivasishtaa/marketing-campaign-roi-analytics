"""
run_pipeline.py
---------------
Convenience runner that executes all Python and SQL modules in sequence:
  1. 01_generate_raw_dataset.py  (Module 1: Raw synthetic data)
  2. 02_clean_and_preprocess.py  (Module 2: Data cleaning & dim_date)
  3. 03_setup_and_query_sql.py   (Module 3: SQLite DB & SQL queries)
  4. 04_calculate_kpis.py        (Module 4: KPI calculation & parity check)
"""

import os
import subprocess
import sys

SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts")
PIPELINE = [
    "01_generate_raw_dataset.py",
    "02_clean_and_preprocess.py",
    "03_setup_and_query_sql.py",
    "04_calculate_kpis.py",
    "05_generate_html_dashboard.py",
]


def main() -> None:
    for script in PIPELINE:
        path = os.path.join(SCRIPTS_DIR, script)
        print(f"\n{'=' * 60}\nRunning {script}...\n{'=' * 60}")
        subprocess.run([sys.executable, path], check=True)
    print("\nAll Python & SQL pipeline modules completed successfully.")


if __name__ == "__main__":
    main()

"""Run the updated v2 browser integration suite."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name("browser_v2.py")),run_name="__main__")

"""Generate the five figures and all reported model results, then check them."""
import subprocess
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Please run without -O or PYTHONOPTIMIZE.")
for name in ("polymer_baseline.csv", "scenario_parameters.csv", "format_inputs.csv"):
    if not (root / "data" / name).is_file():
        raise SystemExit(f"Missing data/{name}. Please download the complete repository.")
for script in ("reproduce_primary_results.py", "verify.py"):
    subprocess.run([sys.executable, str(root / "scripts" / script)], cwd=root, check=True)

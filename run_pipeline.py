"""Run the complete reproducible QuickCart analytics pipeline."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
STEPS = [
    ROOT / "02-data" / "generate_data.py",
    ROOT / "02-data" / "load_to_db.py",
    ROOT / "03-etl-and-analysis" / "python" / "etl_pipeline.py",
    ROOT / "04-experiment" / "elasticity_model.py",
    ROOT / "04-experiment" / "incentive_analysis.py",
    ROOT / "05-product-strategy" / "pricing_recommendation_engine.py",
]

for step in STEPS:
    print(f"\n=== {step.relative_to(ROOT)} ===")
    subprocess.run([sys.executable, str(step)], cwd=ROOT, check=True)

print("\nPipeline complete. So what? Every portfolio claim can be rebuilt from one command.")

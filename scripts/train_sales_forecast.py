"""Run the offline sales experiment from any current directory."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-base", type=Path, help="data/eval/sales_forecast or /private/tmp")
    args = parser.parse_args()
    from data.pipelines.sales_forecast.pipeline import run_experiment
    directory = run_experiment(ROOT, args.output_base)
    print(f"Experiment computed: {directory}")
    print("K2 interpreted as R² by user assumption (DEC-001); business viability remains undetermined.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

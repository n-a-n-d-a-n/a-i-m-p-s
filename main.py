"""Run a controlled classifier comparison on one held-out test split."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import sklearn
from sklearn.model_selection import train_test_split

from backend.core.distortions import apply_distortion
from backend.core.evaluation import evaluate
from backend.core.model import load_dataset, train_models
from backend.core.visualization import plot_results

SEED = 42
MODELS = ("Random Forest", "Logistic Regression", "SVM")
DISTORTIONS = {
    "combined": ("noise", "drift", "dist_shift", "imbalance"),
    **{name: (name,) for name in (
        "noise", "drift", "dist_shift", "imbalance", "missing",
        "label_noise", "outlier", "corruption",
    )},
}


def valid_level(value):
    level = float(value)
    if not math.isfinite(level) or not 0 <= level <= 1:
        raise argparse.ArgumentTypeError("levels must be finite numbers from 0 to 1")
    return level


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="AI Model Performance Simulator")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--dataset", default="iris", choices=["iris", "wine", "breast_cancer"])
    source.add_argument("--csv", help="CSV with numeric features and a final class column")
    parser.add_argument("--levels", nargs="+", type=valid_level,
                        default=[0.0, 0.1, 0.2, 0.3, 0.4])
    parser.add_argument("--distortion", default="combined", choices=tuple(DISTORTIONS))
    parser.add_argument("--save", type=Path, default=Path("results.png"), help="Plot path")
    parser.add_argument("--report", type=Path, help="Optional machine-readable JSON report")
    parser.add_argument("--no-show", action="store_true", help="Save without opening a window")
    args = parser.parse_args(argv)
    if args.report and args.report.resolve() == args.save.resolve():
        parser.error("the report and plot require different paths")
    if args.csv and any(path and path.resolve() == Path(args.csv).resolve()
                        for path in (args.save, args.report)):
        parser.error("an output would overwrite the input CSV")
    return args


def format_auc(value):
    return f"{value:.3f}" if value is not None else "N/A"


def run_experiment(X, y, levels, distortion):
    train_x, test_x, train_y, test_y = train_test_split(
        X, y, test_size=0.2, random_state=SEED, stratify=y
    )
    models = train_models(train_x, train_y, selected_models=MODELS)
    rows = []
    state = np.random.get_state()
    try:
        for level in sorted(set(levels)):
            # Start each level from the same draws so adding another level
            # never changes the result of a previously reported experiment.
            np.random.seed(SEED)
            settings = {f"{key}_level": level for key in DISTORTIONS[distortion]}
            features, labels = apply_distortion(test_x.copy(), test_y.copy(), **settings)
            rows.append({
                "level": level,
                "samples": len(labels),
                "metrics": {name: evaluate(model, features, labels)
                            for name, model in models.items()},
            })
    finally:
        np.random.set_state(state)
    return {
        "distortion": distortion, "seed": SEED, "sklearn_version": sklearn.__version__,
        "train_samples": len(train_y), "test_samples": len(test_y), "results": rows,
    }


def main(argv=None):
    args = parse_args(argv)
    try:
        X, y, name = load_dataset(name=args.dataset, csv_path=args.csv)
        report = run_experiment(X, y, args.levels, args.distortion)
    except (ValueError, OSError) as exc:
        raise SystemExit(f"Cannot run experiment: {exc}") from exc
    report["dataset"] = Path(name).name
    rows = report["results"]
    print(f"{report['dataset']} | {args.distortion} | {len(y)} samples | {X.shape[1]} features")
    print(f"{'Level':>7}  {'N':>5}  {'Classifier':<20} {'Accuracy':>9} {'Macro F1':>9} {'ROC-AUC':>9}")
    for row in rows:
        for model, m in row["metrics"].items():
            print(f"{row['level']:7g}  {row['samples']:5}  {model:<20} "
                  f"{m['accuracy']:9.3f} {m['f1']:9.3f} {format_auc(m['roc_auc']):>9}")

    args.save.parent.mkdir(parents=True, exist_ok=True)
    series = [[row["metrics"][model] for row in rows] for model in MODELS]
    plot_results([row["level"] for row in rows], *series, save_path=args.save,
                 show=not args.no_show, distortion=args.distortion)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(f"Report saved to {args.report}")


if __name__ == "__main__":
    main()

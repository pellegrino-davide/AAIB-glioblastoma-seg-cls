"""Generate the team's official shared patient-level split.

Run ONCE (locally or on Colab) and commit the output
`data/splits/splits.csv` to `main`, so all team models are
evaluated on the exact same patients without data leakage.

Verified schema of `training_metadata.xlsx`:
- `ID`: patient folder name inside `training_images/`
- `MGMT value`: 0, 1, or NaN (600 labelled patients out of 1384)
- `Cohort ID`: center of origin (8 centers)

Example:
    python -m scripts.create_splits --seed 42 --val-ratio 0.15 --test-ratio 0.15
"""

from __future__ import annotations

import argparse
from pathlib import Path

from src.config import ProjectPaths
from src.utils.seed import set_seed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create shared patient-level train/val/test splits."
    )
    parser.add_argument("--seed", type=int, default=42, help="Seed for reproducibility.")
    parser.add_argument("--val-ratio", type=float, default=0.15, help="Validation set fraction.")
    parser.add_argument("--test-ratio", type=float, default=0.15, help="Internal test set fraction.")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output CSV file path (default: data/splits/splits.csv).",
    )
    return parser.parse_args()


def _safe_stratify_key(series):
    """Group any overly rare strata (< 3 samples) to avoid errors during splitting."""
    counts = series.value_counts()
    rare = counts[counts < 3].index
    return series.where(~series.isin(rare), other="RARE_STRATUM")


def main() -> None:
    import pandas as pd
    from sklearn.model_selection import train_test_split

    args = parse_args()
    set_seed(args.seed)
    paths = ProjectPaths.from_env()
    output_path = args.output or (paths.splits_dir / "splits.csv")

    if not paths.metadata_path.exists():
        raise FileNotFoundError(
            f"Metadata not found at {paths.metadata_path}. "
            "Set DATA_DIR in the .env file or mount Google Drive on Colab."
        )

    df = pd.read_excel(paths.metadata_path)
    df["patient_id"] = df["ID"].astype(str).str.strip()
    df["cohort_id"] = df["Cohort ID"].astype(int)
    df["mgmt_label"] = df["MGMT value"]  # 0.0, 1.0 or NaN
    df["has_mgmt"] = df["mgmt_label"].notna()

    # Check the presence of the seg.nii.gz mask for each patient
    df["has_seg"] = df["patient_id"].apply(
        lambda pid: (paths.images_dir / pid / "seg.nii.gz").exists()
    )

    # Composite stratification key: center + mask presence + MGMT status (0 / 1 / missing)
    mgmt_cat = df["mgmt_label"].fillna(-1).astype(int).astype(str)
    strat_key = (
        df["cohort_id"].astype(str)
        + "_seg"
        + df["has_seg"].astype(int).astype(str)
        + "_mgmt"
        + mgmt_cat
    )
    strat_key = _safe_stratify_key(strat_key)

    holdout_ratio = args.val_ratio + args.test_ratio
    train_idx, holdout_idx = train_test_split(
        df.index,
        test_size=holdout_ratio,
        random_state=args.seed,
        stratify=strat_key,
    )

    holdout_strat = _safe_stratify_key(strat_key.loc[holdout_idx])
    relative_test_ratio = args.test_ratio / holdout_ratio
    val_idx, test_idx = train_test_split(
        holdout_idx,
        test_size=relative_test_ratio,
        random_state=args.seed,
        stratify=holdout_strat,
    )

    df["split"] = ""
    df.loc[train_idx, "split"] = "train"
    df.loc[val_idx, "split"] = "val"
    df.loc[test_idx, "split"] = "test"

    out_cols = ["patient_id", "cohort_id", "has_seg", "has_mgmt", "mgmt_label", "split"]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df[out_cols].to_csv(output_path, index=False)

    print(f"Split saved to: {output_path}")
    print("\nSummary by split:")
    summary = df.groupby("split").agg(
        patients=("patient_id", "count"),
        with_seg=("has_seg", "sum"),
        with_mgmt=("has_mgmt", "sum"),
        mgmt_pos=("mgmt_label", lambda s: int((s == 1).sum())),
        mgmt_neg=("mgmt_label", lambda s: int((s == 0).sum())),
    )
    print(summary)


if __name__ == "__main__":
    main()

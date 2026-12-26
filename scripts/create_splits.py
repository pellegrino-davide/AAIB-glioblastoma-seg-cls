"""Genera lo split ufficiale e condiviso del gruppo a livello di paziente.

Da eseguire UNA VOLTA SOLA (in locale o su Colab) e committare l'output
`data/splits/splits.csv` su `main`, così tutti i modelli del gruppo vengono
valutati sugli stessi pazienti senza data leakage.

Schema verificato di `training_metadata.xlsx`:
- `ID`: nome della cartella del paziente dentro `training_images/`
- `MGMT value`: 0, 1 oppure NaN (600 pazienti etichettati su 1384)
- `Cohort ID`: centro di provenienza (8 centri)

Esempio:
    python -m scripts.create_splits --seed 42 --val-ratio 0.15 --test-ratio 0.15
"""

from __future__ import annotations

import argparse
from pathlib import Path

from src.config import ProjectPaths
from src.utils.seed import set_seed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Crea split train/val/test condivisi a livello di paziente."
    )
    parser.add_argument("--seed", type=int, default=42, help="Seed per riproducibilità.")
    parser.add_argument("--val-ratio", type=float, default=0.15, help="Frazione validation set.")
    parser.add_argument("--test-ratio", type=float, default=0.15, help="Frazione internal test set.")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Path file CSV di output (default: data/splits/splits.csv).",
    )
    return parser.parse_args()


def _safe_stratify_key(series):
    """Raggruppa eventuali strati troppo rari (< 3 campioni) per evitare errori nello split."""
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
            f"Metadata non trovato in {paths.metadata_path}. "
            "Imposta DATA_DIR nel file .env o monta Google Drive su Colab."
        )

    df = pd.read_excel(paths.metadata_path)
    df["patient_id"] = df["ID"].astype(str).str.strip()
    df["cohort_id"] = df["Cohort ID"].astype(int)
    df["mgmt_label"] = df["MGMT value"]  # 0.0, 1.0 o NaN
    df["has_mgmt"] = df["mgmt_label"].notna()

    # Controlla la presenza della maschera seg.nii.gz per ciascun paziente
    df["has_seg"] = df["patient_id"].apply(
        lambda pid: (paths.images_dir / pid / "seg.nii.gz").exists()
    )

    # Chiave di stratificazione composta: centro + presenza maschera + stato MGMT (0 / 1 / missing)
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

    print(f"Split salvato in: {output_path}")
    print("\nRiepilogo per split:")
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

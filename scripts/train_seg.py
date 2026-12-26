"""Entrypoint per il training dei modelli di segmentazione (Task 1a e 1b).

Esempio:
    python -m scripts.train_seg --config configs/segmentation.yaml
"""

from __future__ import annotations

import argparse

from src.config import ProjectPaths, load_yaml_config
from src.utils.seed import set_seed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Training modello di segmentazione glioblastoma.")
    parser.add_argument("--config", type=str, default="configs/segmentation.yaml")
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    set_seed(args.seed)
    paths = ProjectPaths.from_env()
    cfg = load_yaml_config(args.config)

    print(f"[train_seg] Esperimento: {cfg.get('experiment_name')}")
    print(f"[train_seg] Data dir: {paths.data_dir} | Checkpoints dir: {paths.checkpoints_dir}")
    raise NotImplementedError(
        "Collegare Dataset/DataLoader, modello di segmentazione e salvataggio history (loss + Dice per appendice)."
    )


if __name__ == "__main__":
    main()

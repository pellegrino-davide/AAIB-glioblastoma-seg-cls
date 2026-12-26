"""Entrypoint for training segmentation models (Task 1a and 1b).

Example:
    python -m scripts.train_seg --config configs/segmentation.yaml
"""

from __future__ import annotations

import argparse

from src.config import ProjectPaths, load_yaml_config
from src.utils.seed import set_seed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train glioblastoma segmentation model.")
    parser.add_argument("--config", type=str, default="configs/segmentation.yaml")
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    set_seed(args.seed)
    paths = ProjectPaths.from_env()
    cfg = load_yaml_config(args.config)

    print(f"[train_seg] Experiment: {cfg.get('experiment_name')}")
    print(f"[train_seg] Data dir: {paths.data_dir} | Checkpoints dir: {paths.checkpoints_dir}")
    raise NotImplementedError(
        "Connect Dataset/DataLoader, segmentation model, and history saving (loss + Dice for the appendix)."
    )


if __name__ == "__main__":
    main()

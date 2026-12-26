"""Entrypoint for training MGMT classification models (Task 2 and Task 3).

Supports both the supervised baseline on the 600 labelled patients and
semi-supervised / self-supervised approaches leveraging unlabelled patients.

Example:
    python -m scripts.train_cls --config configs/classification.yaml
"""

from __future__ import annotations

import argparse

from src.config import ProjectPaths, load_yaml_config
from src.utils.seed import set_seed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train MGMT methylation status classifier.")
    parser.add_argument("--config", type=str, default="configs/classification.yaml")
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    set_seed(args.seed)
    paths = ProjectPaths.from_env()
    cfg = load_yaml_config(args.config)

    print(f"[train_cls] Experiment: {cfg.get('experiment_name')}")
    print(f"[train_cls] Data dir: {paths.data_dir} | Checkpoints dir: {paths.checkpoints_dir}")
    raise NotImplementedError(
        "Connect the MGMT classification pipeline and history saving (loss + balanced accuracy for the appendix)."
    )


if __name__ == "__main__":
    main()

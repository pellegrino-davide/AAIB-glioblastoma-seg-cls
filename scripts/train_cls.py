"""Entrypoint per il training dei modelli di classificazione MGMT (Task 2 e Task 3).

Supporta sia baseline supervised sui 600 pazienti etichettati sia approcci
semi-supervised / self-supervised che sfruttano i pazienti unlabelled.

Esempio:
    python -m scripts.train_cls --config configs/classification.yaml
"""

from __future__ import annotations

import argparse

from src.config import ProjectPaths, load_yaml_config
from src.utils.seed import set_seed


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Training classificatore stato metilazione MGMT.")
    parser.add_argument("--config", type=str, default="configs/classification.yaml")
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    set_seed(args.seed)
    paths = ProjectPaths.from_env()
    cfg = load_yaml_config(args.config)

    print(f"[train_cls] Esperimento: {cfg.get('experiment_name')}")
    print(f"[train_cls] Data dir: {paths.data_dir} | Checkpoints dir: {paths.checkpoints_dir}")
    raise NotImplementedError(
        "Collegare pipeline classificazione MGMT e salvataggio history (loss + balanced accuracy per appendice)."
    )


if __name__ == "__main__":
    main()

"""Entrypoint per l'analisi di Explainable AI (Task 4) su segmentazione e classificazione.

Esempio:
    python -m scripts.run_xai --task classification --checkpoint checkpoints/cls_best.pt
"""

from __future__ import annotations

import argparse
from pathlib import Path

from src.config import ProjectPaths


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Esegue analisi XAI e salva mappe/figure per il report.")
    parser.add_argument("--task", choices=["segmentation", "classification"], required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    paths = ProjectPaths.from_env()
    out_dir = args.output_dir or (paths.outputs_dir / "xai" / args.task)

    print(f"[run_xai] Task: {args.task} | Checkpoint: {args.checkpoint} | Output: {out_dir}")
    raise NotImplementedError("Collegare i metodi XAI definiti in src/xai/.")


if __name__ == "__main__":
    main()

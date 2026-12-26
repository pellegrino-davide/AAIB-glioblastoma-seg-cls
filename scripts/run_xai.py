"""Entrypoint for Explainable AI (Task 4) analysis on segmentation and classification.

Example:
    python -m scripts.run_xai --task classification --checkpoint checkpoints/cls_best.pt
"""

from __future__ import annotations

import argparse
from pathlib import Path

from src.config import ProjectPaths


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run XAI analysis and save maps/figures for the report.")
    parser.add_argument("--task", choices=["segmentation", "classification"], required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    paths = ProjectPaths.from_env()
    out_dir = args.output_dir or (paths.outputs_dir / "xai" / args.task)

    print(f"[run_xai] Task: {args.task} | Checkpoint: {args.checkpoint} | Output: {out_dir}")
    raise NotImplementedError("Connect the XAI methods defined in src/xai/.")


if __name__ == "__main__":
    main()

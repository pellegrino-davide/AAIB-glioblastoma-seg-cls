"""End-to-end inference pipeline for the 24-hour window on the blind test set.

Upon submitting the report + code, a test set without masks and MGMT labels
will be provided. This script must:
1. Load the MRI scans from the test set applying the exact same preprocessing as in training.
2. Generate and save the segmentation masks in the same format/convention as the training set.
3. Generate and save the MGMT predictions (0/1) in the same format as the training metadata file.

Example:
    python -m scripts.predict_test \\
        --test-dir /path/to/test_images \\
        --seg-ckpt checkpoints/seg_best.pt \\
        --cls-ckpt checkpoints/cls_best.pt \\
        --output-dir outputs/test_submission
"""

from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="End-to-end inference on the test set (24h delivery).")
    parser.add_argument("--test-dir", type=Path, required=True, help="Folder containing test MRI scans.")
    parser.add_argument("--seg-ckpt", type=Path, required=True, help="Final segmentation model checkpoint.")
    parser.add_argument("--cls-ckpt", type=Path, required=True, help="Final classification model checkpoint.")
    parser.add_argument("--output-dir", type=Path, required=True, help="Folder where masks and predictions will be saved.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    print(f"[predict_test] Test dir: {args.test_dir}")
    print(f"[predict_test] Output dir: {args.output_dir}")
    raise NotImplementedError(
        "Implement and test on the validation set BEFORE submitting the report."
    )


if __name__ == "__main__":
    main()

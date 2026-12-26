"""Pipeline di inferenza end-to-end per la finestra di 24 ore sul test set cieco.

Al momento della consegna di report + codice, verrà fornito un test set privo di maschere
e label MGMT. Questo script deve:
1. Caricare le scansioni MRI dal test set applicando lo stesso identico preprocessing del training.
2. Generare e salvare le maschere di segmentazione nello stesso formato/convenzione del training set.
3. Generare e salvare le predizioni MGMT (0/1) nello stesso formato del file metadata del training set.

Esempio:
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
    parser = argparse.ArgumentParser(description="Inferenza end-to-end sul test set (consegna entro 24h).")
    parser.add_argument("--test-dir", type=Path, required=True, help="Cartella con le MRI di test.")
    parser.add_argument("--seg-ckpt", type=Path, required=True, help="Checkpoint modello di segmentazione finale.")
    parser.add_argument("--cls-ckpt", type=Path, required=True, help="Checkpoint modello di classificazione finale.")
    parser.add_argument("--output-dir", type=Path, required=True, help="Cartella dove salvare maschere e predizioni.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    print(f"[predict_test] Test dir: {args.test_dir}")
    print(f"[predict_test] Output dir: {args.output_dir}")
    raise NotImplementedError(
        "Implementare e testare sul validation set PRIMA della consegna del report."
    )


if __name__ == "__main__":
    main()

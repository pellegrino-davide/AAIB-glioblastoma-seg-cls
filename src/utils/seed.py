"""Utilities for fixing random seeds and ensuring reproducibility across team experiments."""

from __future__ import annotations

import os
import random


def set_seed(seed: int = 42) -> None:
    """Set the random seed for Python, NumPy, and (if installed) PyTorch / TensorFlow."""
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)

    try:
        import numpy as np

        np.random.seed(seed)
    except ImportError:
        pass

    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass

    try:
        import tensorflow as tf

        tf.random.set_seed(seed)
    except ImportError:
        pass

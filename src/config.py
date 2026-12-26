"""Centralized management of paths and YAML/.env configurations.

Allows running the exact same code both locally (macOS/Windows/Linux) and
on Google Colab without modifying the code:
- Locally: reads `.env` (if present) or defaults to `./data`, `./checkpoints`, `./outputs`.
- On Google Colab: if Google Drive is mounted and `/content/drive/MyDrive/AAIB_Project`
  exists (and environment variables have not been manually set), it automatically
  uses that folder for persistent data, checkpoints, and outputs.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_COLAB_DRIVE_DIR = Path("/content/drive/MyDrive/AAIB_Project")


def is_colab() -> bool:
    """Return True if the code is running inside a Google Colab runtime."""
    return "COLAB_RELEASE_TAG" in os.environ or Path("/content/drive").exists()


def _load_dotenv_if_available() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    env_path = PROJECT_ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path)


@dataclass(frozen=True)
class ProjectPaths:
    root: Path
    data_dir: Path
    images_dir: Path
    metadata_path: Path
    splits_dir: Path
    checkpoints_dir: Path
    outputs_dir: Path

    @classmethod
    def from_env(cls) -> ProjectPaths:
        _load_dotenv_if_available()

        use_colab_drive = is_colab() and DEFAULT_COLAB_DRIVE_DIR.exists()

        default_data = str(DEFAULT_COLAB_DRIVE_DIR) if use_colab_drive else "data"
        default_ckpts = (
            str(DEFAULT_COLAB_DRIVE_DIR / "checkpoints") if use_colab_drive else "checkpoints"
        )
        default_outputs = (
            str(DEFAULT_COLAB_DRIVE_DIR / "outputs") if use_colab_drive else "outputs"
        )

        def _resolve(var_name: str, default_val: str) -> Path:
            raw = os.getenv(var_name, default_val)
            path = Path(raw).expanduser()
            return path if path.is_absolute() else (PROJECT_ROOT / path).resolve()

        data_dir = _resolve("DATA_DIR", default_data)
        return cls(
            root=PROJECT_ROOT,
            data_dir=data_dir,
            images_dir=data_dir / "training_images",
            metadata_path=data_dir / "training_metadata.xlsx",
            splits_dir=(PROJECT_ROOT / "data" / "splits").resolve(),
            checkpoints_dir=_resolve("CHECKPOINTS_DIR", default_ckpts),
            outputs_dir=_resolve("OUTPUTS_DIR", default_outputs),
        )


def load_yaml_config(config_path: str | Path) -> dict[str, Any]:
    """Load a YAML configuration file."""
    try:
        import yaml
    except ImportError as exc:
        raise ImportError(
            "PyYAML is not installed. Install dependencies with `pip install -r requirements.txt`."
        ) from exc

    path = Path(config_path)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

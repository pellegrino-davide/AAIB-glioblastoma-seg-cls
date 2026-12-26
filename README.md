# AAIB-glioblastoma-seg-cls

**(AAIB Final Assignment)** — Automatic glioblastoma tumor segmentation, (semi-)supervised MGMT promoter methylation classification, and Explainable AI (XAI) analysis on multi-parametric pre-operative MRI scans (T1, T1ce, T2, FLAIR).

---

## Project Objectives

1. **Tumor Segmentation**
   - **1a**: Total tumor volume
   - **1b**: Tumor subregions (*necrotic core*, *enhancing tumor*, *FLAIR signal hyperintensity*)
   - *Metrics*: Dice, IoU, Hausdorff Distance (HD), 95th percentile HD (HD95)
2. **MGMT Promoter Methylation Classification** (binary: methylated `1` vs unmethylated `0`)
   - *Metrics*: Balanced accuracy, F1 score, Sensitivity, Specificity, ROC & AUC, Confusion matrix
3. **Exploiting Unlabelled Patients** for the classification task (only 600/1384 patients have an MGMT label; not all have segmentation masks)
4. **Explainability Analysis (XAI)** on both tasks (segmentation and classification)

---

## Repository Structure

```text
AAIB-glioblastoma-seg-cls/
├── configs/              # YAML files for experiment configuration and hyperparameters
├── data/                 # Local data (IGNORED by Git) + data/splits/ (TRACKED in Git)
├── checkpoints/          # Saved model weights (IGNORED by Git)
├── outputs/              # Logs, metrics, predictions, and generated figures (IGNORED by Git)
├── notebooks/            # EDA, visualizations, and figure generation for the report only
├── report/               # Sources and final figures for the report (~6 pages, two-column)
├── scripts/              # Executable CLI scripts (splits, training, XAI, 24h inference)
├── src/                  # Shared Python package
│   ├── config.py         # Path management (.env) and YAML configurations
│   ├── data/             # Dataset, DataLoader, preprocessing, augmentations
│   ├── models/           # Segmentation, classification, and SSL models
│   ├── training/         # Training loops, losses, history saving
│   ├── metrics/          # Official evaluation metrics
│   ├── xai/              # Explainability methods
│   └── utils/            # Seed, NIfTI I/O, export
├── .env.example          # Local environment variable template (data/checkpoint/output paths)
├── pyproject.toml        # Package and linter (ruff) configuration
├── requirements.txt      # Python dependencies (local)
└── requirements-colab.txt # Only dependencies missing on Google Colab
```

---

## Initial Setup (Local vs Google Colab)

### Option A — Google Colab + Google Drive (without downloading data locally)
1. Place (or link as a shortcut) `training_images` and `training_metadata.xlsx` inside the `MyDrive/AAIB_Project` folder on Google Drive.
2. Open [`notebooks/00_colab_setup_template.ipynb`](notebooks/00_colab_setup_template.ipynb) on Colab: it mounts Drive, clones/updates the repo (using **Colab Secrets** `GITHUB_TOKEN` if private), and installs only `requirements-colab.txt` + `pip install -e . --no-deps`.
3. `src.config.ProjectPaths.from_env()` **automatically** detects `/content/drive/MyDrive/AAIB_Project` for data, checkpoints, and outputs.

### Option B — Local (VSCode on your PC)

1. **Clone the repository and create the virtual environment**
   ```bash
   git clone https://github.com/pellegrino-davide/AAIB-glioblastoma-seg-cls.git
   cd AAIB-glioblastoma-seg-cls
   python3 -m venv .venv
   source .venv/bin/activate        # On Windows PowerShell: .venv\Scripts\Activate.ps1
   ```

2. **Install dependencies and the local package in editable mode**
   > Before installing, decide as a group on the Deep Learning framework (PyTorch+MONAI or TensorFlow) and uncomment it in `requirements.txt`.
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   pip install -e .
   ```

3. **Configure local paths**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` (ignored by Git) if data or checkpoints are stored on an external drive or in another folder. See [`data/README.md`](data/README.md) for the verified dataset structure.

---

## Team Git Workflow

- `main` always stays clean and working.
- For each new feature/experiment, create a dedicated branch:
  ```bash
  git checkout -b feat/task-name   # e.g., feat/eda-splits, feat/seg-unet3d, feat/cls-ssl, feat/xai
  ```
- Open a **Pull Request** on GitHub before merging into `main`.
- **Never commit** MRI images (`.nii`, `.nii.gz`), checkpoints (`.pt`, `.pth`, `.h5`), `outputs/` folders, or `.env` files.
- Dataset splits (`data/splits/splits.csv`) must be generated once at the patient level and committed to `main` so that everyone compares models on the exact same data.

---

## Delivery & Exam Checklist

- [ ] **Report** (~6 pages, two-column + appendix):
  - [ ] Introduction (with references), Materials and Methods, Results, Discussion and Conclusions
  - [ ] Detailed description of preprocessing, models, training, handling of unlabelled patients, and XAI
  - [ ] Appendix: *loss & Dice* curves (segmentation), *loss & balanced accuracy* curves (classification), *data augmentation* examples
  - [ ] Visual segmentation examples (*original, true mask, predicted mask*) + critically discussed XAI results
- [ ] **Code + final working model** submitted 1 week before the oral defense
- [ ] **Inference on the blind test set (within 24h)** via `scripts/predict_test.py` in the same format as the training set

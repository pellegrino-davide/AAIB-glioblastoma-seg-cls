# Data Folder (`data/`)

This folder is **ignored by Git** (except `data/README.md` and `data/splits/`), so large MRI volumes are not uploaded to GitHub.

## Verified Dataset Structure

The dataset can reside **on Google Drive** (`/content/drive/MyDrive/AAIB_Project`, ideal for Colab without taking up local disk space) or **locally** inside `data/` (or in another path configured in `.env` via `DATA_DIR`):

```text
<DATA_DIR>/
├── training_metadata.xlsx    # 1384 rows; columns: ID, MGMT value (0/1/NaN), Cohort ID (1..8)
└── training_images/
    ├── 1/
    │   ├── t1.nii.gz
    │   ├── t1ce.nii.gz
    │   ├── t2.nii.gz
    │   ├── flair.nii.gz
    │   └── seg.nii.gz        # Present only for patients with segmentation
    ├── 2/
    └── ...
```

- **On Google Colab**: if the data (or their Drive shortcuts) are located in `/content/drive/MyDrive/AAIB_Project`, `ProjectPaths.from_env()` detects them **automatically** after mounting Drive (and also saves `checkpoints/` and `outputs/` there so they are not lost when the session ends).
- **Locally**: copy `.env.example` to `.env` and set `DATA_DIR` to the local data folder.
- **Shared splits (`data/splits/splits.csv`)**: **tracked in Git** and generated once with `python -m scripts.create_splits`.

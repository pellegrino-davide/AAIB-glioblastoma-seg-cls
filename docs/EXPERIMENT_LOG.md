# AAIB Glioblastoma Project — Experiment & Progress Log

> **Dual-Audience Document (Humans + AI Agents)**  
> This file is the single source of truth for everything designed, executed, verified, and decided in `AAIB-glioblastoma-seg-cls`. Every team member (and any AI coding assistant working on this repo) should read the **Master Index** and **Verified Project Facts** before starting a new task, and append a structured entry after every meaningful analysis, preprocessing pipeline, training run, or XAI study.

---

## How to Use & Update This Log

### Rules for Contributors & AI Agents
1. **Assign the next sequential ID**: `EXP-003`, `EXP-004`, ... (never renumber past entries).
2. **Use `EXP-002` as the canonical template** for how to document an experiment, EDA run, or modeling iteration (a blank copy-paste skeleton is also provided in [Appendix: Entry Template](#appendix-entry-template)).
3. **Update the Master Index table** at the top whenever you add an entry or change an entry's `Status` (`Planned` → `Ready to Run` → `In Progress` → `Completed` / `Superseded`).
4. **Never invent metrics**: if a notebook or script has been authored but not yet executed on the full dataset, mark `Status: Ready to Run` and leave `[TBD]` placeholders. Replace placeholders with exact verified numbers after execution.
5. **Log decisions, not just numbers**: explicitly record *why* a choice was made (preprocessing, split strategy, loss, architecture, SSL method, XAI method) — this directly feeds the final ~6-page paper report and oral defense.
6. **Keep references clickable & reproducible**: always list the exact Git branch/commit, script or notebook path, YAML config, split file, and output directory.

---

## Master Experiment Index

| ID | Date (YYYY-MM-DD) | Author(s) | Branch / Ref | Scope / Task | Status | Entrypoint | Key Outcome / Headline |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [EXP-000](#exp-000--repository-architecture-colabdrive-setup--scaffolding) | 2026-12-26 | Davide Pellegrino | `main` (`b214620`) | Infra / Setup | `Completed` | `src/config.py`, `configs/*.yaml` | Repo scaffolded; Colab ↔ GitHub ↔ Drive auto-detection verified; all files standardized to English. |
| [EXP-001](#exp-001--basic-dataset-exploration--colab-verification) | 2026-12-26 | Davide Pellegrino | `main` (`59c3a0b`) | EDA (Basic) | `Completed` | `notebooks/01_eda_dataset.ipynb` | Verified 1,384 patients, 8 cohorts, 4/4 MRI for all, 1,180 masks (`{0,1,2,4}` on `ID=1`), 600 MGMT labels (313 pos / 287 neg); flagged `>1e6` raw intensities & cohort MGMT imbalance. |
| [EXP-002](#exp-002--deep-dive-eda-integrity-masks-domain-shift--mgmt-probes-reference-template) | 2026-12-26 | Davide Pellegrino | `main` (`8137a77`) | EDA (Deep-Dive) | `Completed` | `notebooks/02_eda_deep_dive.ipynb` | **Reference Template Entry.** Audited all 6,716 NIfTI headers (0 errors, 100% LPS `240×240×155`), verified `{0,1,2,4}` semantics across 1,180 masks (`96.9%` fit in `128³`), caught `20` negative-value volumes & `1` duplicate file, and proved strong multi-center domain shift (`76.5%` cohort acc; MGMT intensity shortcut drops `0.545→0.435` AUC out-of-cohort). |

---

## Verified Project Facts & Open Decisions (Living Snapshot)

### Verified Dataset Facts (from `EXP-001` & `EXP-002`)
- **Total patients**: `1,384` across `8` clinical centers (`Cohort ID` 1–8).
- **Modalities & File Hygiene**: `1,384 / 1,384` (100%) have all 4 co-registered MRI files (`t1.nii.gz`, `t1ce.nii.gz`, `t2.nii.gz`, `flair.nii.gz`). One patient (`ID=813`, Cohort 7) has an extra duplicate file `flair (1).nii.gz` → always load by exact filename, never globbing.
- **Geometric Integrity (`6,716` files)**: `0` load failures; 100% have `shape=(240, 240, 155)`, `zooms=(1.0, 1.0, 1.0)` mm, `LPS` orientation, and `0` intra-patient affine mismatches (`>1e-3`).
- **Numerical Integrity (`1,384 × 4` MRI volumes)**: `0` `NaN`, `0` `Inf`, `0` nearly-empty volumes, **20 volumes contain negative intensity values** → clamp `< 0` before foreground normalization.
- **Annotation availability matrix**:
  - Both `seg.nii.gz` and `MGMT`: **`523`**
  - `seg.nii.gz` only (unlabelled MGMT): **`657`** (total with `seg.nii.gz` = **`1,180`**)
  - `MGMT` only (no `seg.nii.gz`): **`77`** (total with `MGMT` = **`600`**; `313` methylated `1` / `287` unmethylated `0`, i.e., `52.2%` positive)
  - Neither `seg.nii.gz` nor `MGMT` (MRI only): **`127`**
- **Segmentation Mask Semantics (`n = 1,180`)**: 100% exact integers strictly in `{0, 1, 2, 4}` (`0` unexpected labels):
  - `0` = Background (`98.93%` of all voxels)
  - `1` = **Necrotic Core** (`0.161%` of voxels; hypointense on `T1/T1ce`; absent in `41 / 1,180 = 3.47%` of masks)
  - `2` = **FLAIR Signal Hyperintensity / Edema** (`0.670%` of voxels; hyperintense on `FLAIR`; absent in `1 / 1,180 = 0.08%`)
  - `4` = **Enhancing Tumor** (`0.239%` of voxels; bright rim on `T1ce`, `z = +2.06`; absent in `33 / 1,180 = 2.80%`)
  - Whole Tumor (`> 0`): `1.070%` of voxels, `0` empty masks, median volume `88.27 cm³` (range `2.81–361.78 cm³`).
- **Spatial Extents**: Brain foreground bbox p99 = `(152, 190, 152)` mm (~51% empty padding removable by foreground cropping). Tumor bbox p95 = `(93, 121, 91)` mm; **`96.9%` of tumors fit completely inside `128³`** (`71.7%` in `96³`, `99.9%` in `160³`).
- **Multi-Center Domain Shift & Shortcut Hazard**:
  - MGMT prevalence varies significantly across cohorts ($\chi^2 = 18.73, p = 0.00216$; Cohort 7 `62.2%`, Cohort 8 `44.2%`, Cohort 4 `39.5%`, Cohort 6 `0` labels).
  - Simple intensity + through-plane sharpness (`grad_z / grad_xy`) stats predict `Cohort ID` with **`76.5%` accuracy (`57.0%` balanced acc vs. `14.3%` chance)**; Cohorts 4/5/6 and FLAIR/T2 scans exhibit strong 2D thick-slice Z-resampling blur (`median grad_z/grad_xy = 0.67` on FLAIR vs. `1.01` on T1ce).
  - Raw intensity stats alone get `0.5453` ROC-AUC on mixed-cohort CV for MGMT but collapse to `0.4348` on leave-cohort-out CV → **direct proof of scanner/cohort shortcut risk**.

### Open Team Decisions
- [ ] **Deep Learning Framework**: PyTorch + MONAI (recommended for 3D MRI) vs. TensorFlow/Keras (still commented out in `requirements.txt` and `requirements-colab.txt`).
- [ ] **Official Shared Splits (`data/splits/splits.csv`)**: Not yet generated; finalize split strategy (stratified mixed-cohort vs. adding an external/held-out cohort check) after `EXP-002` completes.
- [ ] **Preprocessing Specification**: Confirm clipping quantiles, per-volume foreground z-score normalization, foreground cropping, and `patch_size` based on `EXP-002` results.
- [ ] **Task 3 Strategy (Unlabelled Patients)**: Select semi-supervised / self-supervised / multi-task method (e.g., pseudo-labeling, encoder pretraining on all 1,384 scans, or shared seg+cls encoder).
- [ ] **Task 4 Strategy (XAI)**: Select explainability methods for both 3D segmentation and MGMT classification (e.g., 3D Grad-CAM, Integrated Gradients, Occlusion Sensitivity).

---

## Experiment Log

---

### EXP-000 — Repository Architecture, Colab/Drive Setup & Scaffolding

- **Date**: `2026-12-26`
- **Author(s)**: Davide Pellegrino
- **Git Branch / Commit**: `main` (`212cc96`, `b214620`)
- **Task(s)**: Infrastructure / Project Setup
- **Status**: `Completed`
- **Entrypoint(s)**: `src/config.py`, `notebooks/00_colab_setup_template.ipynb`, `scripts/create_splits.py`
- **Configs / Inputs**: `configs/base.yaml`, `configs/segmentation.yaml`, `configs/classification.yaml`, `requirements.txt`, `requirements-colab.txt`
- **Outputs / Artifacts**: Repository skeleton, `.env.example`, `.gitignore` (excludes raw NIfTI data, checkpoints, and heavy outputs while tracking `data/splits/`).

#### Summary of Work
- Established modular codebase layout (`src/data`, `src/models`, `src/training`, `src/metrics`, `src/xai`, `src/utils`, `scripts/`, `configs/`, `notebooks/`, `report/`).
- Implemented `ProjectPaths.from_env()` in `src/config.py` to auto-detect `/content/drive/MyDrive/AAIB_Project` on Google Colab vs. local `.env` paths without code changes.
- Created baseline YAML configs aligned with assignment requirements (`Assignment_26-27.pdf`) and stub CLI scripts (`train_seg.py`, `train_cls.py`, `run_xai.py`, `predict_test.py`) plus a working patient-level stratified split script (`scripts/create_splits.py`).
- Standardized all code comments, docstrings, configs, and notebooks to English.

---

### EXP-001 — Basic Dataset Exploration & Colab Verification

- **Date**: `2026-12-26`
- **Author(s)**: Davide Pellegrino
- **Git Branch / Commit**: `main` (`59c3a0b`)
- **Task(s)**: EDA (Dataset Verification & Sanity Check)
- **Status**: `Completed`
- **Entrypoint(s)**: `notebooks/01_eda_dataset.ipynb`
- **Configs / Inputs**: `/content/drive/MyDrive/AAIB_Project/training_metadata.xlsx`, `/content/drive/MyDrive/AAIB_Project/training_images/`
- **Outputs / Artifacts**: Executed notebook `notebooks/01_eda_dataset.ipynb` (inline tables + 1 axial visualization of `ID=1`).

#### Key Quantitative Findings
- **Colab ↔ GitHub ↔ Google Drive pipeline**: Verified end-to-end (`DATA_DIR`, `IMAGES_DIR`, `METADATA_PATH` all resolved automatically).
- **Cohort & MGMT Breakdown**:

| Cohort ID | Total Patients | MGMT Labelled | MGMT = 1 (Methylated) | MGMT = 0 (Unmethylated) | Methylated % (of labelled) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | 1 | 0 | 1 | 0.0% |
| 2 | 37 | 17 | 8 | 9 | 47.1% |
| 3 | 28 | 27 | 13 | 14 | 48.1% |
| 4 | 401 | 43 | 17 | 26 | 39.5% |
| 5 | 123 | 52 | 26 | 26 | 50.0% |
| 6 | 108 | 0 | 0 | 0 | N/A |
| 7 | 267 | 254 | 158 | 96 | 62.2% |
| 8 | 416 | 206 | 91 | 115 | 44.2% |
| **Total** | **1,384** | **600** | **313** | **287** | **52.2%** |

- **Mask vs. MGMT Matrix**: `Both=523`, `Seg only=657`, `MGMT only=77`, `Neither=127`; `1,384/1,384` have all 4 MRI files.
- **Single-Patient Inspection (`ID=1`)**:
  - All 5 volumes have `shape=(240, 240, 155)` and `zooms=(1.0, 1.0, 1.0)`.
  - Raw max intensities: `T1=150,107.86`, `T1ce=2,120,537.00`, `T2=4,563,633.00`, `FLAIR=612,366.44`.
  - `seg.nii.gz` labels on `ID=1`: `0` (`8,855,875` vox), `1` (`6,398` vox), `2` (`43,489` vox), `4` (`22,238` vox).

#### Engineering Implications & Gaps Identified
1. Raw MRI intensity ranges reach `>10^6` and are non-standardized across modalities → per-patient/per-modality outlier clipping + normalization is mandatory.
2. Mask labels follow BraTS `{0, 1, 2, 4}` (skipping `3`) on `ID=1`, but must be verified across all `1,180` masks and anatomically mapped to the 3 assignment subregions.
3. Strong MGMT prevalence shift across cohorts creates a shortcut-learning hazard if centers also differ in image intensity/contrast/resolution.
4. Only 1 patient was inspected geometrically and visually → triggered **`EXP-002`**.

---

### EXP-002 — Deep-Dive EDA: Integrity, Masks, Domain Shift & MGMT Probes *(Reference Template)*

> **Template Notice:** Future entries (`EXP-003`, `EXP-004`, ...) should mirror this exact section layout so both teammates and AI agents can parse results, decisions, and handoffs reliably.

- **Date**: `2026-12-26`
- **Author(s)**: Davide Pellegrino
- **Git Branch / Commit**: `main` (`8137a77`)
- **Task(s)**: EDA (Supports Tasks 1a, 1b, 2, 3, 4 & Blind Test Generalization)
- **Status**: `Completed`
- **Entrypoint(s)**: `notebooks/02_eda_deep_dive.ipynb`
- **Configs / Inputs**:
  - `training_metadata.xlsx` (`1,384` rows)
  - `training_images/<ID>/{t1,t1ce,t2,flair,seg}.nii.gz`
  - Runtime settings: `USE_CACHE=True`, `NUM_WORKERS=4`, `RANDOM_SEED=42`, `INTENSITY_SAMPLE_PER_COHORT=None` (full dataset)
- **Outputs / Artifacts** *(saved under `<OUTPUTS_DIR>/eda_deep_dive/`)*:
  - Cached tables: `patient_inventory.csv`, `header_audit.csv`, `seg_stats.csv`, `mri_intensity_stats.csv`, `tumor_spatial_heatmap.npz`
  - Auto-generated report: `eda_deep_dive_summary.md`
  - Figures (`figures/`):
    - `01_cohort_regimes_and_mgmt_shift.png`
    - `02_tumor_volumes_and_bbox.png`
    - `03_tumor_spatial_heatmap.png`
    - `04_label_anatomical_verification.png`
    - `05_multicenter_domain_shift.png`
    - `06_mgmt_morphology_comparison.png`
    - `07_multicenter_multiplane_gallery.png`
    - `08_edge_cases_gallery.png`

#### 1. Objective & Hypotheses
- **Objective**: Perform an exhaustive, dataset-wide technical, statistical, and visual audit to lock down preprocessing, label mapping, patch/ROI geometry, split stratification, and domain-shift mitigation before training any model.
- **Key Questions / Hypotheses**:
  1. Are all `6,716` NIfTI files geometrically identical (`(240, 240, 155)`, `1×1×1 mm`, consistent orientation & intra-patient affines) and free of `NaN`/`Inf`/negative values?
  2. Do all `1,180` masks strictly use `{0, 1, 2, 4}` corresponding to `{BG, Necrotic Core, FLAIR Hyperintensity, Enhancing Tumor}`, and how often is a subregion completely absent (`0` voxels)?
  3. Does a `128³` patch/ROI crop cover almost all tumors without truncation, and how much empty background can be removed by brain foreground cropping?
  4. Is there measurable multi-center domain shift (intensity scale, contrast, or thick-slice Z-resampling blur) across Cohorts 1–8 that could induce **shortcut learning** on MGMT classification?
  5. Do simple tumor morphological/volumetric features show univariate correlation or cohort-confounded signal with `MGMT value` on the `523` fully-annotated patients?

#### 2. Method & Experimental Setup
- **Section 1 (3-Way Missingness)**: Multithreaded folder audit (`ThreadPoolExecutor`) cross-tabulating `Cohort ID × has_seg × has_mgmt`, plus $\chi^2$ homogeneity test of MGMT prevalence across cohorts (`n >= 10`).
- **Section 2 (Header Audit)**: Lazy header inspection (`nib.load`) across all `1,384 × 4` MRI files + `1,180` masks (`shape`, `zooms`, `axcodes`, `dtype`, max affine deviation vs. `T1`).
- **Section 3 (Mask Deep Dive)**: Full voxel scan of all `1,180` masks for unique values, subregion volumes ($\text{cm}^3$), empty-subregion rates, 3D bounding boxes, 3D connected components (`scipy.ndimage.label`), mean 3D spatial frequency heatmap, and anatomical verification of labels `{1, 2, 4}` via foreground z-scored `T1ce`/`FLAIR` intensity profiles (`n = 30`) + visual overlays.
- **Section 4 (Intensity & Domain Shift)**: Per-patient, per-modality foreground (`> 0`) quantiles (`p1..p99.9, max`), `NaN`/`Inf`/negative counts, joint brain bounding box, through-plane sharpness ratio (`grad_z / grad_xy`), and a 5-fold Stratified CV `RandomForestClassifier` predicting `Cohort ID` from raw vs. clipped+z-scored vs. sharpness features.
- **Section 5 (MGMT Tabular Probes)**: Mann–Whitney U tests (`MGMT=1` vs. `MGMT=0`) on 12 morphological/spatial features (`n = 523`) + `LogisticRegression` ROC-AUC and Balanced Accuracy under **Stratified 5-Fold CV (mixed cohorts)** vs. **Stratified Group 5-Fold CV (held-out cohorts)**.
- **Section 6 (Visual Gallery)**: Multi-plane (`axial + sagittal`) grid across all 8 cohorts + edge-case gallery (smallest, largest, missing subregion, most multifocal, unsegmented).

#### 3. Quantitative Results & Observations

##### 3.1 Geometric & Numerical Integrity (`n = 1,384` patients, `6,716` files)
| Check | Result | Notes / Action Needed |
| :--- | :--- | :--- |
| Header load failures | `0 / 6,716` | All NIfTI files readable and intact |
| Unique volume shapes | `(240, 240, 155)` (`6,716 / 6,716`) | 100% uniform spatial grid |
| Unique voxel spacings (`zooms`) | `(1.0, 1.0, 1.0)` mm (`6,716 / 6,716`) | 100% isotropic `1 mm³` resampling |
| Unique orientations (`axcodes`) | `LPS` (`6,716 / 6,716`) | 100% consistent across all 8 cohorts |
| Intra-patient affine mismatches (`>1e-3`) | `0 / 6,716` | Perfect intra-patient co-registration |
| Unexpected extra files in patient folders | `1` (`ID=813`, Cohort 7: `flair (1).nii.gz`) | Always load exact filenames, never glob |
| Volumes with `NaN` / `Inf` / Nearly empty | `0` / `0` / `0` | Clean numeric values |
| Volumes with negative values | `20` volumes | Clamp values `< 0` to `0` before foreground z-score |
| Brain foreground bbox p99 / max `(X, Y, Z)` mm | p99 `(152, 190, 152)` / max `(167, 208, 155)` | Foreground cropping removes ~51% empty padding |

##### 3.2 Three-Way Annotation Availability (`Cohort ID × has_seg × has_mgmt`)
| Cohort ID | Total | Both (Seg+MGMT) | Seg Only | MGMT Only | Neither | Seg % | MGMT % | MGMT=1 % |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | 1 | 3 | 0 | 0 | 100.0% | 25.0% | 0.0% |
| 2 | 37 | 15 | 18 | 2 | 2 | 89.2% | 45.9% | 47.1% |
| 3 | 28 | 24 | 1 | 3 | 0 | 89.3% | 96.4% | 48.1% |
| 4 | 401 | 36 | 312 | 7 | 46 | 86.8% | 10.7% | 39.5% |
| 5 | 123 | 44 | 50 | 8 | 21 | 76.4% | 42.3% | 50.0% |
| 6 | 108 | 0 | 65 | 0 | 43 | 60.2% | 0.0% | N/A |
| 7 | 267 | 220 | 13 | 34 | 0 | 87.3% | 95.1% | 62.2% |
| 8 | 416 | 183 | 195 | 23 | 15 | 90.9% | 49.5% | 44.2% |

##### 3.3 Segmentation Masks (`n = 1,180`)
| Metric | Whole Tumor (`>0`) | Label 1 (Necrotic) | Label 2 (FLAIR) | Label 4 (Enhancing) |
| :--- | :---: | :---: | :---: | :---: |
| Exact integer & valid label set `{0,1,2,4}` | `1,180 / 1,180` (`0` unexpected) | — | — | — |
| Zero-voxel patients (`count` / `%`) | `0` (`0.00%`) | `41` (`3.47%`) | `1` (`0.08%`) | `33` (`2.80%`) |
| Global voxel share (`%` of volume; BG=`98.93%`) | `1.0700%` | `0.1614%` | `0.6697%` | `0.2388%` |
| Volume median / p95 / max (cm³) | `88.27` / `197.64` / `361.78` | `7.35` / `51.75` / `189.15` | `51.82` / `140.81` / `216.41` | `17.17` / `58.13` / `111.25` |
| Anatomical verification (mean z on `T1ce` / `FLAIR`, `n=30`) | — | `-0.36` / `+2.20` (`T1=-0.67`) | `-0.10` / `+1.83` | `+2.06` / `+2.34` |

- **3D Tumor Bounding Box**: p95 = `(93, 121, 91)` mm, max = `(132, 162, 138)` mm; fraction fitting completely inside **`128³` = `96.9%`** (`96³` = `71.7%`, `160³` = `99.9%`).
- **Multifocality (`n_components_wt`)**: median = `3`, p95 = `33`, max = `148` connected components.

##### 3.4 Intensity Scale, Multi-Center Domain Shift & MGMT Confounding Probes
- **Raw intensity spread (across all 1,384 patients)**: `p50` spans `35–84,982` (`FLAIR`), `40–65,130` (`T1`), `30–412,104` (`T1ce`), `56–778,940` (`T2`); `p95(max / p99)` = `2.61–2.71` (`FLAIR/T1/T1ce`) and `1.75` (`T2`).
- **Through-plane sharpness (`median grad_z / grad_xy`)**: `T1ce = 1.01`, `T1 = 0.97`, **`T2 = 0.75`**, **`FLAIR = 0.67`** → confirms frequent thick-slice 2D axial acquisition upsampled to `1 mm` on `FLAIR`/`T2`.

| Probe / Experiment | Metric | Value | Interpretation |
| :--- | :--- | :---: | :--- |
| MGMT prevalence homogeneity across cohorts ($\chi^2$) | `chi2 / p-value` | `18.73` / `p = 0.00216` | Statistically significant cohort-level label shift |
| Cohort predictability — Raw intensity stats | Acc / Bal. Acc (`chance=0.143`) | `0.7529` / `0.5761` | Strong raw scanner intensity-scale shift |
| Cohort predictability — Post clip+z-score stats | Acc / Bal. Acc (`chance=0.143`) | `0.6725` / `0.4502` | Normalization lowers shift, but contrast-shape shift remains |
| Cohort predictability — Post-norm + `grad_z/grad_xy` | Acc / Bal. Acc (`chance=0.143`) | `0.7645` / `0.5698` | Through-plane blur strongly identifies clinical center |
| MGMT probe (Morphology, Mixed-Cohort 5-fold CV) | ROC-AUC / Bal. Acc | `0.5069` / `0.5291` | Simple volumetric/spatial stats near chance (only `centroid_x` `p=0.0255`, weak `r=-0.11`) |
| MGMT probe (Morphology, Held-Out-Cohort 5-fold CV) | ROC-AUC / Bal. Acc | `0.4693` / `0.4700` | No trivial morphological shortcut |
| MGMT probe (Raw Intensities, Mixed vs. Held-Out CV) | ROC-AUC (`Mixed` → `Held-Out`) | `0.5453` → `0.4348` | **Direct proof of intensity-based cohort shortcut learning** |

#### 4. Qualitative / Visual Findings
- **Label Semantics (`04_label_anatomical_verification.png`)**: Visually confirmed on `ID=1` and `ID=6` — `Label 1` sits strictly inside the dark necrotic core on `T1ce`, `Label 4` traces the bright contrast-enhancing ring on `T1ce`, and `Label 2` delineates the surrounding hyperintense peritumoral edema on `FLAIR`.
- **Multi-Center / Multi-Plane Gallery (`07_multicenter_multiplane_gallery.png`)**: Sagittal views clearly separate sharp isotropic 3D centers (Cohorts 1, 3, 7, 8 on `T1ce`) from pronounced **thick-slice 2D Z-axis staircasing/blurring** (Cohorts 4, 5, 6 on `T1ce`, and `FLAIR` across Cohorts 2, 4, 5, 6, 8). Cohort 6 (`ID=521`) also exhibits notably low gray-white matter contrast on `T1ce`.
- **Edge Cases (`08_edge_cases_gallery.png`)**:
  - Smallest tumor (`ID=384`, Cohort 4, `2.8 cm³`) is highly localized → requires foreground/tumor-centered patch sampling during training.
  - Largest tumor (`ID=578`, Cohort 6, `361.8 cm³`) spans a large hemispheric volume → requires sliding-window inference at test time.
  - `ID=132` (Cohort 4, `105.3 cm³`) is an edema-only mask (`{0, 2}`, missing both Label 1 and Label 4).
  - Unsegmented scan (`ID=1254`, Cohort 2) shows crisp diagnostic quality with a clear frontal tumor, validating usability for Task 3 unlabelled training.

#### 5. Engineering & Modeling Decisions Triggered
- **Label remapping**: Remap `{0, 1, 2, 4} → {0, 1, 2, 3}` internally (`0=BG, 1=Necrotic, 2=FLAIR/Edema, 3=Enhancing`) for model training, and **invert `3 → 4`** when exporting blind test masks so output format matches the training set.
- **Intensity preprocessing**: Clamp negative voxels (`< 0 → 0`), compute foreground mask (`> 0`), clip foreground intensities per patient & modality at `[p0.5, p99.5]`, apply per-patient per-modality z-score normalization on foreground voxels, and keep background strictly `0`.
- **Spatial preprocessing & `patch_size`**: Crop to brain foreground bounding box (removes ~51% empty voxels); keep `patch_size = [128, 128, 128]` (covers `96.9%` of tumors completely) with tumor-oversampled random crops during training and overlapping sliding-window inference at test time. For Task 2 ROI cropping, crop around the **entire whole-tumor bounding box** (never just the largest connected component, given multifocality).
- **Empty-subregion metric policy**: Explicitly handle absent subregions (`41` missing L1, `33` missing L4, `1` missing L2): if both GT and prediction are empty, Dice/IoU = `1.0` and HD/HD95 = `0.0` (or report separately); if only one is empty, Dice/IoU = `0.0` and exclude/cap undefined HD/HD95 with explicit reporting in the paper.
- **Domain-shift & shortcut mitigation**: Apply strong intensity/contrast/gamma + anisotropic Z-blur augmentations during training (especially for MGMT classification), use **stratified splits by `(cohort_id, has_seg, mgmt_label)`**, evaluate MGMT both on internal test and via **leave-cohort-out check**, and inspect XAI maps explicitly for scanner/border artifacts.
- **File loading safety**: Always open exact filenames (`t1.nii.gz`, `t1ce.nii.gz`, `t2.nii.gz`, `flair.nii.gz`, `seg.nii.gz`) to ignore extra files like `ID=813/flair (1).nii.gz`.

#### 6. Risks, Limitations & Open Questions
- Cohort 6 (`108` patients) has `0` MGMT labels and distinct T1ce contrast/blur; Cohort 1 has only `4` patients (`1` labelled) → small/unlabelled cohorts require care during stratified splitting and leave-cohort-out evaluation.
- Tabular morphology alone gives near-chance MGMT AUC (`~0.51`), consistent with BraTS/RSNA literature showing MGMT prediction from pre-operative MRI is inherently challenging → Task 3 (unlabelled pretraining / semi-supervised learning) and careful regularization/augmentation will be critical to avoid overfitting.
- Runtime lesson learned: avoid returning full 3D volumes from `ThreadPoolExecutor` futures (caused a Colab 12.7 GB OOM at `578/1180` masks in the first draft); fixed by in-place lock-protected accumulation and streaming 1 modality at a time (`c893735`).

#### 7. Next Steps (Actionable Handoff)
1. Decide team Deep Learning framework (**PyTorch + MONAI** strongly recommended for 3D MRI patch sampling, sliding-window inference, Dice/HD95, and 3D augmentations) and uncomment dependencies in `requirements.txt` and `requirements-colab.txt`.
2. Finalize and run `scripts/create_splits.py` to generate and commit `data/splits/splits.csv` to `main` (log as **`EXP-003`**).
3. Implement shared preprocessing, label remapping (`{0,1,2,4} ↔ {0,1,2,3}`), and augmentation pipeline in `src/data/` based on the exact decisions in Section 5 above.
4. Build and benchmark Task 1a/1b segmentation baseline (log as **`EXP-004`**).

---

## Appendix: Entry Template

Copy everything inside the block below when adding a new experiment (`EXP-XXX`), paste it above this Appendix, and add a matching row to the **Master Experiment Index**.

```markdown
### EXP-XXX — Short Descriptive Title

- **Date**: `YYYY-MM-DD`
- **Author(s)**: Name(s)
- **Git Branch / Commit**: `feat/branch-name` (`<short-sha>`)
- **Task(s)**: e.g., `Task 1a/1b (Segmentation)` | `Task 2 (MGMT Classification)` | `Task 3 (SSL)` | `Task 4 (XAI)` | `Preprocessing / Splits`
- **Status**: `Planned` | `Ready to Run` | `In Progress` | `Completed` | `Superseded`
- **Entrypoint(s)**: `scripts/...` or `notebooks/...`
- **Configs / Inputs**: `configs/...`, `data/splits/splits.csv`, pretrained checkpoint (if any)
- **Outputs / Artifacts**: `<OUTPUTS_DIR>/...`, `<CHECKPOINTS_DIR>/...`, saved figures/tables

#### 1. Objective & Hypotheses
- What specific question, baseline, or improvement is this experiment testing?

#### 2. Method & Experimental Setup
- Architecture, preprocessing, augmentations, loss, optimizer, LR schedule, batch size, epochs, hardware (e.g., Colab T4/L4/A100), seed, and any key changes vs. the previous experiment.

#### 3. Quantitative Results & Observations
| Split / Subset | Metric 1 | Metric 2 | Metric 3 | Notes |
| :--- | :---: | :---: | :---: | :--- |
| Validation | — | — | — | — |
| Internal Test | — | — | — | — |

#### 4. Qualitative / Visual Findings
- Inspection of segmentation overlays, confusion matrices, failure modes, or XAI attribution maps.

#### 5. Engineering & Modeling Decisions Triggered
- Concrete conclusions kept or discarded for the pipeline and the final paper report.

#### 6. Risks, Limitations & Open Questions
- Overfitting, cohort bias, runtime/memory bottlenecks, edge cases observed.

#### 7. Next Steps (Actionable Handoff)
1. Next concrete experiment or code change for the team / AI agent.
```

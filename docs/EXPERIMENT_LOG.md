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
| [EXP-002](#exp-002--deep-dive-eda-integrity-masks-domain-shift--mgmt-probes-reference-template) | 2026-12-26 | Davide Pellegrino | `main` | EDA (Deep-Dive) | `Ready to Run` | `notebooks/02_eda_deep_dive.ipynb` | **Reference Template Entry.** Full 1,384-patient header/intensity/domain-shift audit, 1,180-mask stats/bboxes/heatmaps, label semantics check, MGMT radiomic probes & multi-plane gallery. |

---

## Verified Project Facts & Open Decisions (Living Snapshot)

### Verified Dataset Facts (from `EXP-001`)
- **Total patients**: `1,384` across `8` clinical centers (`Cohort ID` 1–8).
- **Modalities**: `1,384 / 1,384` (100%) have all 4 co-registered MRI files (`t1.nii.gz`, `t1ce.nii.gz`, `t2.nii.gz`, `flair.nii.gz`).
- **Annotation availability matrix**:
  - Both `seg.nii.gz` and `MGMT`: **`523`**
  - `seg.nii.gz` only (unlabelled MGMT): **`657`** (total with `seg.nii.gz` = **`1,180`**)
  - `MGMT` only (no `seg.nii.gz`): **`77`** (total with `MGMT` = **`600`**; `313` methylated `1` / `287` unmethylated `0`, i.e., `52.2%` positive)
  - Neither `seg.nii.gz` nor `MGMT` (MRI only): **`127`**
- **Sample technical check (`ID=1`)**: `shape=(240, 240, 155)`, `zooms=(1.0, 1.0, 1.0)` mm, `seg.nii.gz` labels `{0, 1, 2, 4}` (BraTS convention — `3` absent), raw MRI max intensities up to `4,563,633` (`T2`) and `2,120,537` (`T1ce`).
- **Observed cohort-level MGMT imbalance**: Cohort 6 has `0/108` MGMT labels; Cohort 7 is `62.2%` methylated (`158/254`), whereas Cohort 8 is `44.2%` (`91/206`) and Cohort 4 is `39.5%` (`17/43`).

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

- **Date**: `2026-12-26` *(update with execution date once run on Colab)*
- **Author(s)**: Davide Pellegrino
- **Git Branch / Commit**: `main` *(update with commit hash after execution)*
- **Task(s)**: EDA (Supports Tasks 1a, 1b, 2, 3, 4 & Blind Test Generalization)
- **Status**: `Ready to Run` *(change to `Completed` once executed on Colab and `[TBD]` fields are filled)*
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
> *Instructions after running `notebooks/02_eda_deep_dive.ipynb` on Colab: paste exact values from `eda_deep_dive_summary.md` (Cell 7.1) into the tables below and change `Status` to `Completed`.*

##### 3.1 Geometric & Numerical Integrity (`n = 1,384` patients)
| Check | Result | Notes / Action Needed |
| :--- | :--- | :--- |
| Header load failures | `[TBD]` | Expected `0` |
| Unique volume shapes | `[TBD]` | Expected `(240, 240, 155)` |
| Unique voxel spacings (`zooms`) | `[TBD]` | Expected `(1.0, 1.0, 1.0)` mm |
| Unique orientations (`axcodes`) | `[TBD]` | Check whether all cohorts match |
| Intra-patient affine mismatches (`>1e-3`) | `[TBD]` | Expected `0` |
| Volumes with `NaN` / `Inf` / Negative | `[TBD]` | Check if clipping/masking `<0` needed |
| Brain foreground bbox p99 `(X, Y, Z)` mm | `[TBD]` | Guides foreground cropping |

##### 3.2 Segmentation Masks (`n = 1,180`)
| Metric | Whole Tumor (`>0`) | Label 1 (Necrotic) | Label 2 (FLAIR) | Label 4 (Enhancing) |
| :--- | :---: | :---: | :---: | :---: |
| Exact integer & valid label set `{0,1,2,4}` | `[TBD]` | — | — | — |
| Zero-voxel patients (`count` / `%`) | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` |
| Global voxel share (`%` of volume) | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` |
| Volume median / p95 / max ($\text{cm}^3$) | `[TBD]` | `[TBD]` | `[TBD]` | `[TBD]` |
| Anatomical verification (mean z on `T1ce` / `FLAIR`) | — | `[TBD]` | `[TBD]` | `[TBD]` |

- **3D Tumor Bounding Box**: p95 = `[TBD]` mm, max = `[TBD]` mm; fraction fitting inside `128³` = `[TBD]%` (`96³` = `[TBD]%`, `160³` = `[TBD]%`).
- **Multifocality**: median / max connected components = `[TBD]`.

##### 3.3 Multi-Center Domain Shift & MGMT Confounding Probes
| Probe / Experiment | Metric | Value | Interpretation |
| :--- | :--- | :---: | :--- |
| MGMT prevalence homogeneity across cohorts ($\chi^2$) | `chi2 / p-value` | `[TBD]` | Confirms whether cohort MGMT shift is statistically significant |
| Cohort predictability — Raw intensity stats | Balanced Acc (5-fold CV) | `[TBD]` | Quantifies raw scanner scaling differences |
| Cohort predictability — Post clip+z-score stats | Balanced Acc (5-fold CV) | `[TBD]` | Quantifies residual intensity-distribution shift |
| Cohort predictability — Post-norm + `grad_z/grad_xy` | Balanced Acc (5-fold CV) | `[TBD]` | Quantifies residual resolution/blur shift |
| MGMT probe (Morphology, Mixed-Cohort 5-fold CV) | ROC-AUC / Bal. Acc | `[TBD]` | Baseline morphological predictability |
| MGMT probe (Morphology, Held-Out-Cohort 5-fold CV) | ROC-AUC / Bal. Acc | `[TBD]` | Generalization across unseen centers |
| MGMT probe (Raw Intensities, Mixed vs. Held-Out CV) | ROC-AUC / Bal. Acc | `[TBD]` | Direct check for intensity-based shortcut learning |

#### 4. Qualitative / Visual Findings
- **Label Semantics (`04_label_anatomical_verification.png`)**: `[TBD — confirm Label 1 = Necrotic Core, Label 2 = FLAIR Hyperintensity, Label 4 = Enhancing Tumor]`
- **Multi-Center / Multi-Plane Gallery (`07_multicenter_multiplane_gallery.png`)**: `[TBD — note any centers with thick-slice staircasing on sagittal views, bias fields, or contrast anomalies]`
- **Edge Cases (`08_edge_cases_gallery.png`)**: `[TBD — note visual observations on smallest/largest/multifocal/unsegmented cases]`

#### 5. Engineering & Modeling Decisions Triggered
> *Convert observations above into explicit, report-ready decisions after execution.*
- **Label remapping**: `[TBD — e.g., remap {0, 1, 2, 4} -> {0, 1, 2, 3} internally and invert back to {0, 1, 2, 4} when saving blind test predictions]`
- **Intensity normalization**: `[TBD — e.g., foreground-only clipping at [p0.5, p99.5] followed by per-patient per-modality z-score; zero background kept at 0]`
- **Spatial preprocessing & `patch_size`**: `[TBD — e.g., crop to brain foreground bbox; confirm 128x128x128 patch size and sliding-window inference]`
- **Empty-subregion metric policy**: `[TBD — define exact handling of empty GT/pred subregions for Dice, IoU, HD, and HD95]`
- **Domain-shift / shortcut mitigation**: `[TBD — e.g., intensity/contrast/blur augmentations + report both stratified test and leave-center-out validation]`

#### 6. Risks, Limitations & Open Questions
- Cohort 6 (`108` patients) has `0` MGMT labels; Cohort 1 has only `4` patients (`1` labelled) → small cohorts require careful handling during stratified splitting and group CV.
- If `INTENSITY_SAMPLE_PER_COHORT` is set during a quick test run, make sure to re-run with `INTENSITY_SAMPLE_PER_COHORT = None` before finalizing numbers for the report.

#### 7. Next Steps (Actionable Handoff)
1. Execute `notebooks/02_eda_deep_dive.ipynb` on Google Colab (`INTENSITY_SAMPLE_PER_COHORT = None`) and update `EXP-002` above with the generated summary.
2. Decide team Deep Learning framework (`PyTorch + MONAI` vs. `TensorFlow`) and uncomment dependencies in `requirements.txt` and `requirements-colab.txt`.
3. Finalize and run `scripts/create_splits.py` to commit `data/splits/splits.csv` to `main` (log as **`EXP-003`**).
4. Implement shared preprocessing & augmentation pipeline in `src/data/` verified against the findings of `EXP-002`.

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

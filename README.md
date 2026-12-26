# AAIB-glioblastoma-seg-cls

**(AAIB Final Assignment)** — Automatic glioblastoma tumor segmentation, (semi-)supervised MGMT promoter methylation classification, and Explainable AI (XAI) analysis on multi-parametric pre-operative MRI scans (T1, T1ce, T2, FLAIR).

---

## Obiettivi del progetto

1. **Tumor Segmentation**
   - **1a**: Total tumor volume
   - **1b**: Tumor subregions (*necrotic core*, *enhancing tumor*, *FLAIR signal hyperintensity*)
   - *Metriche*: Dice, IoU, Hausdorff Distance (HD), 95° percentile HD (HD95)
2. **MGMT Promoter Methylation Classification** (binary: methylated `1` vs unmethylated `0`)
   - *Metriche*: Balanced accuracy, F1 score, Sensitivity, Specificity, ROC & AUC, Confusion matrix
3. **Exploiting Unlabelled Patients** per il task di classificazione (solo 600/1384 pazienti hanno la label MGMT; non tutti hanno le maschere)
4. **Explainability Analysis (XAI)** su entrambi i task (segmentazione e classificazione)

---

## Struttura della repository

```text
AAIB-glioblastoma-seg-cls/
├── configs/              # File YAML per configurazione esperimenti e iperparametri
├── data/                 # Dati locali (IGNORATI da Git) + data/splits/ (TRACCIATI su Git)
├── checkpoints/          # Pesi dei modelli salvati (IGNORATI da Git)
├── outputs/              # Log, metriche, predizioni e figure generate (IGNORATI da Git)
├── notebooks/            # Solo EDA, visualizzazioni e generazione figure per il report
├── report/               # Sorgenti e figure finali per il report (~6 pagine, doppia colonna)
├── scripts/              # Script CLI eseguibili (split, training, XAI, inferenza 24h)
├── src/                  # Package Python condiviso
│   ├── config.py         # Gestione path (.env) e configurazioni YAML
│   ├── data/             # Dataset, DataLoader, preprocessing, augmentations
│   ├── models/           # Modelli di segmentazione, classificazione e SSL
│   ├── training/         # Loop di training, loss, salvataggio history
│   ├── metrics/          # Metriche ufficiali di valutazione
│   ├── xai/              # Metodi di explainability
│   └── utils/            # Seed, I/O NIfTI, export
├── .env.example          # Template variabili locali (path dati/checkpoint/output)
├── pyproject.toml        # Configurazione package e linter (ruff)
├── requirements.txt      # Dipendenze Python (locale)
└── requirements-colab.txt # Solo dipendenze mancanti su Google Colab
```

---

## Setup iniziale (Locale vs Google Colab)

### Opzione A — Google Colab + Google Drive (senza scaricare i dati in locale)
1. Metti (o collega come shortcut) `training_images` e `training_metadata.xlsx` nella cartella `MyDrive/AAIB_Project` su Google Drive.
2. Apri [`notebooks/00_colab_setup_template.ipynb`](notebooks/00_colab_setup_template.ipynb) su Colab: monta Drive, clona/aggiorna la repo (usando **Colab Secrets** `GITHUB_TOKEN` se privata) e installa solo `requirements-colab.txt` + `pip install -e . --no-deps`.
3. `src.config.ProjectPaths.from_env()` rileva **automaticamente** `/content/drive/MyDrive/AAIB_Project` per dati, checkpoint e output.

### Opzione B — Locale (VSCode sul proprio PC)

1. **Clona la repository e crea l'ambiente virtuale**
   ```bash
   git clone https://github.com/pellegrino-davide/AAIB-glioblastoma-seg-cls.git
   cd AAIB-glioblastoma-seg-cls
   python3 -m venv .venv
   source .venv/bin/activate        # Su Windows PowerShell: .venv\Scripts\Activate.ps1
   ```

2. **Installa le dipendenze e il package locale in modalità editable**
   > Prima di installare, scegliete in gruppo il framework Deep Learning (PyTorch+MONAI oppure TensorFlow) e decommentatelo in `requirements.txt`.
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   pip install -e .
   ```

3. **Configura i path locali**
   ```bash
   cp .env.example .env
   ```
   Modifica `.env` (ignorato da Git) se i dati o i checkpoint si trovano su un disco esterno o in un'altra cartella. Vedi [`data/README.md`](data/README.md) per la struttura verificata del dataset.

---

## Workflow Git di gruppo

- `main` resta sempre pulito e funzionante.
- Per ogni nuova funzionalità/esperimento crea un branch dedicato:
  ```bash
  git checkout -b feat/nome-task   # es. feat/eda-splits, feat/seg-unet3d, feat/cls-ssl, feat/xai
  ```
- Apri una **Pull Request** su GitHub prima di mergiare su `main`.
- **Mai committare** immagini MRI (`.nii`, `.nii.gz`), checkpoint (`.pt`, `.pth`, `.h5`), cartelle `outputs/` o file `.env`.
- Gli split del dataset (`data/splits/splits.csv`) vanno generati una volta sola a livello di paziente e committati su `main` così che tutti confrontino i modelli sugli stessi dati.

---

## Checklist Consegna & Esame

- [ ] **Report** (~6 pagine, doppia colonna + appendice):
  - [ ] Introduzione (con riferimenti), Materiali e Metodi, Risultati, Discussione e Conclusioni
  - [ ] Descrizione dettagliata del pre-processing, modelli, training, gestione pazienti unlabelled e XAI
  - [ ] Appendice: curve *loss & Dice* (segmentazione), *loss & balanced accuracy* (classificazione), esempi di *data augmentation*
  - [ ] Esempi visivi di segmentazione (*originale, true mask, predicted mask*) + risultati XAI commentati criticamente
- [ ] **Codice + modello finale funzionante** consegnati 1 settimana prima della discussione orale
- [ ] **Inferenza sul test set cieco (entro 24h)** tramite `scripts/predict_test.py` nello stesso formato del training set

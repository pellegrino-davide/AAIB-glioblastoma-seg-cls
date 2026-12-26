# Cartella Dati (`data/`)

Questa cartella è **ignorata da Git** (tranne `data/README.md` e `data/splits/`), così da non caricare su GitHub i volumi MRI pesanti.

## Struttura verificata del dataset

Il dataset può risiedere **su Google Drive** (`/content/drive/MyDrive/AAIB_Project`, ideale per Colab senza occupare spazio locale) oppure **in locale** dentro `data/` (o in un altro path configurato in `.env` tramite `DATA_DIR`):

```text
<DATA_DIR>/
├── training_metadata.xlsx    # 1384 righe; colonne: ID, MGMT value (0/1/NaN), Cohort ID (1..8)
└── training_images/
    ├── 1/
    │   ├── t1.nii.gz
    │   ├── t1ce.nii.gz
    │   ├── t2.nii.gz
    │   ├── flair.nii.gz
    │   └── seg.nii.gz        # Presente solo per i pazienti con segmentazione
    ├── 2/
    └── ...
```

- **Su Google Colab**: se i dati (o i loro shortcut Drive) si trovano in `/content/drive/MyDrive/AAIB_Project`, `ProjectPaths.from_env()` li rileva **automaticamente** dopo aver montato Drive (e salva anche `checkpoints/` e `outputs/` lì, così non vanno persi a fine sessione).
- **In locale**: copia `.env.example` in `.env` e imposta `DATA_DIR` verso la cartella locale dei dati.
- **Split condivisi (`data/splits/splits.csv`)**: sono **tracciati su Git** e generati una sola volta con `python -m scripts.create_splits`.

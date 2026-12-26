# Notebooks (`notebooks/`)

Regole del gruppo per evitare conflitti di merge su Git:
1. Usare i notebook solo per **EDA**, **ispezione visiva** (esempi di augmentation, maschere, XAI) e **generazione figure per il report**.
2. Mettere tutta la logica riusabile (preprocessing, dataset, modelli, metriche, XAI) dentro `src/` e importarla qui.
3. Preferire nomi numerati e chiari, ad esempio:
   - `01_eda_dataset.ipynb`
   - `02_check_augmentation.ipynb`
   - `03_report_figures.ipynb`
4. Prima di fare commit, pulire gli output molto pesanti se non strettamente necessari.

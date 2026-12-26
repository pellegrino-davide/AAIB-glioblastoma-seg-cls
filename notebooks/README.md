# Notebooks (`notebooks/`)

Team rules to avoid Git merge conflicts:
1. Use notebooks only for **EDA**, **visual inspection** (augmentation examples, masks, XAI), and **generating figures for the report**.
2. Put all reusable logic (preprocessing, dataset, models, metrics, XAI) inside `src/` and import it here.
3. Prefer numbered and clear filenames, for example:
   - `01_eda_dataset.ipynb`
   - `02_check_augmentation.ipynb`
   - `03_report_figures.ipynb`
4. Before committing, clear very large outputs if not strictly necessary.

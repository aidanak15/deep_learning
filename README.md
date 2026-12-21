# Leakage-Free Data Preparation and MLP-Based Intrusion Detection

This project classifies CIC-IDS2017 network flows as benign (0) or attack (1). It compares Logistic Regression, HistGradientBoosting and a PyTorch MLP. A second experiment measures how often identical feature vectors occur in both training and test data when duplicates are retained.

## Reproduce the experiment

Use the project root as the working directory. The reference run used macOS, Python 3.12.2, CPU execution, 8 GB of RAM and two PyTorch CPU threads. Allow roughly 20–30 minutes for a complete run on comparable hardware, based on the recorded cell times. Runtime varies with CPU, memory pressure and disk speed. Keep several GB of disk space available for intermediate arrays.

1. Obtain the CIC-IDS2017 MachineLearningCSV.zip archive from the Canadian Institute for Cybersecurity at the University of New Brunswick. Extract the eight original CSV files directly into `data/raw/MachineLearningCVE/`. Keep the original file names and row order. Split indices refer to the concatenated files in sorted filename order.
2. From the project root, prepare the environment on macOS.

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   python -m pip check
   mkdir -p results figures data/processed data/models data/leaky
   python -c "from pathlib import Path; assert len(list(Path('data/raw/MachineLearningCVE').glob('*.csv'))) == 8"
   ```

3. Open the project folder in VS Code with Python and Jupyter support. Open `DLC_Assignment_1.ipynb` and select the project’s .venv kernel. If the kernel is missing, install ipykernel in that environment.
4. Run all cells from the top in a fresh kernel. The notebook regenerates local arrays, model checkpoints, figures and results. Use a separate working copy when comparing a rerun with the submitted outputs.

## Execution order

| Task | Procedure | Key output |
|---|---|---|
| 1 | Audit labels, duplicate rows, conflicts, invalid values and redundant features | results/final_audit_table.csv |
| 2 | Clean features, remove conflicting groups, deduplicate and split rows | results/split_manifest.npz |
| 3 | Tune both baselines on 200,000 stratified training examples and refit on the full training split | results/baseline_results.csv |
| 4 | Train three MLPs and retain each best validation checkpoint | results/mlp_seed_results.csv |
| 5 | Select thresholds on validation data, evaluate frozen models and inspect errors | results/final_test_results.csv |
| 6 | Retain duplicates and fit preprocessing globally for the leakage experiment | results/leakage_comparison.csv |

## Evaluation protocol

The clean experiment excludes Destination Port and redundant features. It adds two missing-window indicators and removes conflicting feature groups before a stratified 70/15/15 split with seed 42. Median imputation, constant feature removal and standardization use the training split. A log1p transformation precedes standardization.

The MLP has 64 inputs, hidden layers of 64 and 32 units, ReLU activations, dropout of 0.2 and one output logit. Training uses weighted binary cross-entropy, a batch size of 4,096 and a maximum of 20 epochs. Early stopping monitors validation average precision with patience 3. The seeds are 42, 123 and 2026. The best validation AP selected seed 123 in the reference run.

Each decision threshold maximizes validation F1. The notebook reports average precision (AP) using average_precision_score in the columns labelled PR-AUC (AP). All three models use the same clean test split. Timing measurements depend on hardware and input preparation.

## Reference checks

- The eight files contain 2,830,743 flows. The clean split retains 2,199,160 flows with 64 final features.
- The manifest contains train_idx, val_idx, test_idx and seed. The respective split sizes are 1,539,412, 329,874 and 329,874.
- No identical cleaned feature vectors were found across the clean splits. In the leaky test set, 103,775 of 424,612 rows matched training features (24.44%).
- The leaky run changes the population, class distribution, preprocessing and threshold. The comparison cannot isolate the causal effect of duplicates. Random splits also do not establish performance on future attack campaigns.

The figures directory contains the learning curves, confusion matrices, per-attack recall and leakage comparison. The results directory contains the supporting tables and split manifest. Keep raw data, processed arrays, trained weights, the virtual environment and temporary files outside the submission archive.

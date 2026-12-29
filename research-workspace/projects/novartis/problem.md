# Novartis survival prediction

Predict which patients experience breast cancer progression earlier, using clinical information available by day 99. The labeled registry contains 1,146 patients and 606 progression events.

Use one patient-level five-fold split, stratified by PROGRESS, with shuffle enabled, seed 123, and the original row order of train.csv. The target is an unrounded arithmetic mean Harrell C-index strictly above 0.73 across the five folds. Each patient contributes one held-out risk prediction.

Fit preprocessing, loss terms, and supervised corrections within the training fold. Patient identifiers are for alignment. Develop new methods independently with the local data and project code. This task runs locally and does not submit to Kaggle.

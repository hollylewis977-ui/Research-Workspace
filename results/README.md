# Published results

This archive contains a snapshot of completed local research. Follow the [workspace profiles](../research-workspace/environments/) for the evaluation and execution settings.

## Novartis

- [Committed rounds](novartis/rounds.csv) gives the completion time, result summary, and next action for each archived round. The [queue log](novartis/queue-log.csv) gives the task, phase, and outcome.
- [Round metrics](novartis/round-metrics.csv) and [benchmark metrics](novartis/benchmark-metrics.csv) present aggregate tables in long form. Each row identifies the source table, row number, fold or other labels, metric, and value.
- [Horizon blend scores](novartis/horizon-scores.json) compare the stored reference and the fixed-weight 180-, 365-, and 730-day blend on the same five folds. Use the [project brief](../research-workspace/projects/novartis/problem.md) to interpret those numbers.

## Mathematics

The [exact calculation records](math/exact-checks.json) include execution outcomes and the output of the worked Hessian example. The [example script](../research-workspace/examples/math-paper-skills/check_examples.py) reproduces the calculation.

The published results describe research runs. Clinical inputs, patient-linked predictions, raw events, live queue state, and Git backups are stored locally.

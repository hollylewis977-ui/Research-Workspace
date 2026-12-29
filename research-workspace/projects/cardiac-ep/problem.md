# Cardiac electrophysiology

Study how accurately a model can continue a synthetic cardiac voltage and calcium trajectory after observations stop at 500 ms. Compare pure neural ODE branches with and without a learned memory state.

The first experiment predicts 502â€“1000 ms at 2 ms intervals from observations through 500 ms. Training cases may provide targets through 1000 ms. The second experiment fine-tunes each branch separately, initializes it with the same observation window, and rolls it forward autonomously. The first quantified long window extends to 2000 ms.

Keep observation, training supervision, model selection, and test scoring distinct. The synthetic two-dimensional data do not establish patient-specific physiology. The original protocol in the [historical records](../../evidence/cardiac/records.zip) retains the detailed historical definitions.

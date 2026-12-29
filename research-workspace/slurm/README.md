# Slurm workflow

Use this workflow for an authorized experiment on a remote cluster. The [NeuralODE scripts](neuralode/) show the original layout for training, evaluation, forecasting, visualization, and CPU tests. Their partition, paths, GPU requests, and experiment settings describe the original cluster. Use the selected project's settings when preparing a new job.

## From a research round to a cluster job

1. **Read the project scope.** Open its brief, source map, and latest journal entry. Confirm the SSH host alias, remote code and data paths, Slurm partition, resource budget, and expected result files. Use the host alias configured by the researcher.
2. **Write a batch script.** Keep the maintained script in the research repository's `slurm/` directory. Follow the appropriate NeuralODE example. Record the exact run command, source revision or digest, inputs, and output paths. Check the script before transferring it.
3. **Submit and record the job ID.** Copy the script to the approved remote project using SSH-based transfer. Submit it with `sbatch --parsable` over SSH and record the returned job ID with the local round. On reconnect, use that ID to find the existing job.
4. **Wait for the job.** Use `squeue` while the job is queued or running and `sacct` to check its terminal state and exit code. A queue worker records the job ID and sets the round outcome to `waiting` with a specific next action. A later round can check the same job. Submit only within the project's approved budget.
5. **Collect evidence and continue.** Copy the expected logs, metrics, and result files into the project's evidence locations. Check the exit status, file completeness, and scientific acceptance criteria. Append the job ID, result, evidence links, and next research action to the project's `CURRENT_STATE.md`. For an automated round, return the evidence in the structured result so the host queue can commit the entry. Continue from the recorded next action while authorized rounds remain.

For a live cluster run, the agent needs a reachable SSH alias, remote paths, and a permitted job budget. For repeated background rounds, select the relevant queue profile and configure the task's runtime limits. The host queue handles research continuity and the remote Slurm scheduler handles compute jobs.

The ten examples are from [NeuralODE at revision bc5a44d](https://github.com/hollylewis977-ui/NeuralODE/tree/bc5a44db3845a09e4dc4a2336ea5299bd12f78b8/slurm). [Slurm submission reference](https://slurm.schedmd.com/sbatch.html) · [Slurm accounting reference](https://slurm.schedmd.com/sacct.html)

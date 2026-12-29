# Research workspace

This agent runs research rounds and carries the last decision into the next experiment. Each project has its own research question, code repository, evidence and execution settings.

## Open a project

- **Novartis survival prediction.** Open the [current round summary](projects/novartis/CURRENT_STATE.md) to see the latest result and next experiment. The [source map](projects/novartis/SOURCE_MAP.md) links to EMMS, the competition data and the five-fold scores.
- **Cardiac electrophysiology.** Open the [project memory](projects/cardiac-ep/CURRENT_STATE.md) for the latest handoff. The [source map](projects/cardiac-ep/SOURCE_MAP.md) identifies the forecast experiments and their original records.

## Check the queue

From this folder, inspect the local Novartis queue with `python tools/research_queue.py status`. To inspect the cardiac task list, use `python tools/research_queue.py --config environments/cardiac-ep/queue.json list`. The [task guide](problems/readme.md) explains where a round writes its results.

## Continue after a result

The project journal is the handoff between Codex calls. A worker returns the outcome, evidence links, and next action. After validating the result, the runner appends a dated entry to `projects/<project>/CURRENT_STATE.md`.

When the task remains eligible, the runner builds a fresh packet for Codex. It includes the original task and acceptance criteria, current task state, the source map, and a recent excerpt from the journal. The next worker checks the evidence it needs and turns the recorded next action into another bounded research step. The same sequence applies to local runs and results collected from an authorized Slurm job. For an interactive session, ask the agent to continue from the last verified journal entry.

Read the [full continuation workflow](../README.md#how-the-agent-keeps-a-study-moving) for the diagram and a worked comparison. Use the [task guide](problems/readme.md) to locate task definitions and their evidence.

## Slurm workflow

Use the [standard batch template](slurm/job.sbatch) to run an authorized project command in a Slurm allocation.

```mermaid
flowchart TD
    A["Select an authorized project and prepare job.sbatch"] --> B["Submit over SSH with sbatch and save the job ID"]
    B --> C["Check the same job with squeue or sacct"]
    C --> D{"Has the job finished?"}
    D -->|"Queued or running"| E["Wait and check again later"]
    E --> C
    D -->|"Finished"| F["Retrieve the logs and available outputs"]
    F --> G["Check the exit code and assess the result"]
    G --> H["Append the outcome, evidence links, and next action to CURRENT_STATE.md"]
    H --> I["Continue from the recorded next action"]
```

1. **Prepare the job.** Read the project brief, source map, and last journal entry. Obtain the SSH connection details, remote code and data paths, permitted resources, and expected result files from the project's private configuration. Use the default template or adjust its Slurm options for the approved run.
2. **Submit and track.** Transfer the script over the configured SSH connection. Submit it with `sbatch --parsable job.sbatch <command> [arguments...]`. For a GPU job, supply the cluster's approved GPU and partition flags to `sbatch`. Save the job ID and check it with `squeue` or `sacct`. A waiting round records the ID so the next round can inspect the same job.
3. **Collect and continue.** Retrieve the logs and expected outputs after the job finishes. Check the exit code and compare the result with the acceptance criteria. Add the job ID, conclusion, evidence links, and next action to `CURRENT_STATE.md`. Queue workers include those details in the structured result so the host runner can update the journal.

Use the project's approved remote paths and credentials through private configuration. [Slurm submission reference](https://slurm.schedmd.com/sbatch.html) · [Slurm accounting reference](https://slurm.schedmd.com/sacct.html)

## Where things live

- [projects](projects/) holds four notes per project: the question, current memory, evidence and source map.
- [environments](environments/) holds each project's queue and workspace profiles. [problems](problems/) holds its task definitions and acceptance criteria.
- [agents](agents/) contains research and verification instructions. [templates](templates/) provides document and result formats. [tools](tools/) runs and checks the agent. Experiment code belongs in the repository linked by each project.
- `artifacts/` holds local experiment outputs and round records. The runner creates it when needed. `runs/` holds process locks, logs and runtime dependencies.
- [Cardiac evidence](evidence/cardiac/README.md) and [Novartis evidence](evidence/novartis/README.md) index the historical supporting material.

GitHub Actions checks the source inventory in [MANIFEST.sha256](MANIFEST.sha256). After changing workspace source files, run `python tools/update_manifest.py write` and then `python tools/update_manifest.py check` from this folder.

## Optional tools

Mathematical research and manuscript writing tools are available. [Tool index](archive/math-framework/README.md)

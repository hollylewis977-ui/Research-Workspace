# Research Workspace

**English** · [简体中文](README.zh-CN.md)

Research Workspace is a framework for autonomous experimentation with Codex. Researchers define the question, evaluation criteria, and execution limits. Codex then uses the evidence from each round to select, run, and evaluate the next experiment without requiring a new prompt. A persistent project journal links decisions to their supporting evidence so researchers can review the work and resume it across sessions.

[Quick start](#quick-start) · [Research rounds](#how-the-agent-keeps-a-study-moving) · [Conversation prompts](#use-it-in-a-conversation) · [Slurm](#run-a-cluster-experiment) · [Writing](#write-from-verified-results)

## Quick start

Clone the workspace and open the repository root in your coding agent. The project setup command uses Python. Automated research rounds also require an authenticated Codex CLI and the dependencies of the research project you intend to run.

```console
git clone https://github.com/hollylewis977-ui/Research-Workspace.git
cd Research-Workspace
```

### Start a project

```console
python research-workspace/tools/cardiac_workspace.py new-project river-flow --question "Which method best predicts next-day river flow?"
```

This creates four notes under `research-workspace/projects/river-flow/`.

- `problem.md` states the question, scope, and acceptance criteria.
- `SOURCE_MAP.md` points to code, inputs, configuration, and reproduction commands.
- `claim-map.md` states what the evidence supports and what remains open.
- `CURRENT_STATE.md` records completed work and the next action in date order.

Link an existing research repository, or create a sibling repository named after the project when starting from scratch. Put training and evaluation entry points under `scripts/`, model implementations under `models/`, experiment settings under `configs/`, tests under `tests/`, and reusable results under `results/`. Add a workspace and queue profile when the project needs automated rounds. [Host agent instructions](research-workspace/AGENTS.md#start-a-project)

### Inspect a queue

From the repository root, list the tasks in the bundled Novartis profile. This command shows the registered task IDs and their states without starting an experiment.

```console
cd research-workspace
python tools/research_queue.py --config environments/novartis/queue.json list
```

## How a research round works

```mermaid
flowchart TD
    A["Start with a question or reopen a project"] --> B["Read the project brief, source map, and latest journal entry"]
    B --> C{"How should the task run?"}
    C -->|"Interactive"| D["Work through the task in the current session"]
    C -->|"Automated"| E["Run a bounded Codex round from a task profile"]
    D --> F["Save the result and its evidence"]
    E --> F
    F --> G["Compare the result with the acceptance criteria"]
    G --> H["Append the outcome, evidence link, and next action"]
    H -->|"Continue the study"| B
```

The brief defines the question and what would count as progress. The source map points to the real code, inputs, and commands. Evidence can be a test log, a prediction file, or another artifact that supports the reported result. Each journal entry should make clear what changed and why the next action follows.

## How the agent keeps a study moving

Once a round ends, the next Codex invocation starts from the project's recorded state. Each round has its own task packet, so the journal and linked evidence carry the study forward across sessions.

```mermaid
flowchart TD
    A["Codex returns the result, evidence links, and next action"] --> B{"Does the result pass the runner checks?"}
    B -->|"Yes"| C["Append the result to CURRENT_STATE.md"]
    B -->|"No"| D["Keep the attempt for inspection"]
    C --> E{"Is another round eligible?"}
    E -->|"Yes"| F["Build a fresh packet from the task, recent journal, and next action"]
    F --> G["Invoke Codex again"]
    G --> H["Read the evidence and choose a focused follow-up"]
    H --> A
    E -->|"No"| I["Record the completion, blocker, or budget limit"]
```

1. **Return a result Codex can build on.** The worker saves the primary evidence and returns a structured result. It names the tested change, the comparator or acceptance criterion, the outcome, and a concrete next action. A negative result should identify the tested route and what it ruled out.
2. **Commit the decision.** The runner checks the round ID, packet hash, acceptance entries, and referenced evidence files. It then appends the completion time, summary, next action, and result link to `CURRENT_STATE.md`. Accepted evidence and measured outcomes remain separate from claims that still require review.
3. **Rebuild the context for the next call.** Before another eligible round, the runner reads the fixed task and project brief, source map, claim notes, current task state, and a bounded excerpt of the project journal. The packet points Codex to the underlying evidence when an older run or a specific comparison matters.
4. **Make the next decision from the evidence.** Codex checks the prior result against the project's original goal. It can reproduce a result, isolate the cause of a regression, revise a hypothesis, or run the next comparison. Keep the evaluation fixed when comparing candidates and record any change of scope explicitly.
5. **Decide whether to continue.** A `continue` result makes the task eligible for another round within its limits. A `waiting` result records an external dependency, such as a Slurm job ID, and schedules a later check. Completion requires the stated acceptance criteria. A blocker, repeated lack of progress, or an exhausted budget can stop the loop.

The workspace accumulates research memory in files. A new Codex call uses those files as context, with its reasoning grounded in the saved results and their limitations. [Queue instructions](research-workspace/agents/core/queue-core.md)

## Use it in a conversation

Open the repository with your agent and ask it to read [AGENTS.md](AGENTS.md). Give it the project, the task, and any constraints that affect the result.

- “Create a river-flow project to compare two next-day forecasting methods. Use mean absolute error on a held-out month.”
- “Review the latest river-flow result. Check the split, compare it with the baseline, and link the evidence.”
- “Continue river-flow from the last journal entry. Run the next comparison on the same split.”

A project can start with just a question and a source map. Add a queue profile when you want it to run bounded rounds outside the interactive session.

## What it does

- **Resume a study.** Read the final dated entry in the project journal, follow its evidence link, and pick up the next action.
- **Run experiments.** Link a separate code repository and define commands, data locations, acceptance criteria, and resource limits in project-specific profiles.
- **Verify and record results.** Check a result against the original task and its evidence. The Novartis profile appends committed results to the project journal and keeps lightweight recovery state.
- **Schedule repeated rounds.** Inspect, run, pause, or resume a task through the host queue.

## Example projects

| Project | What it demonstrates | Entry point |
| --- | --- | --- |
| Novartis | A local, patient-level five-fold survival prediction study with a locked scoring protocol | [Project brief](research-workspace/projects/novartis/problem.md) |
| Cardiac electrophysiology | Neural ODE surrogate evaluation with an observation window and a held-out forecast horizon | [Project brief](research-workspace/projects/cardiac-ep/problem.md) |

The clinical and cardiac profiles point to separate research repositories and data. This checkout contains their task definitions and fresh journals. Link your own inputs and verify your execution permissions before running those profiles.

## Run a cluster experiment

Use the [standard Slurm template](research-workspace/slurm/job.sbatch) for an authorized batch job. The [Slurm workflow](research-workspace/README.md#slurm-workflow) covers SSH submission, job tracking, collecting evidence, and updating the project journal.

## Record a result someone can check

Keep the journal short enough to scan. Give each entry a date and a run ID or result name. Record the comparison, the exact evaluation conditions, and a link to the underlying evidence. Report the size of a gain or regression on the evaluation that produced it.

An inconclusive run can still be recorded with its inputs, the observed outcome, and the smallest follow-up that would resolve the question. The journal points to retained evidence, while the evidence files preserve the measurements or derivation themselves.

## Write from verified results

To draft a results section, start with a claim in `claim-map.md`, follow its journal entry to the saved measurements, and check the comparator and evaluation conditions. Cite the evidence alongside the claim. Label exploratory findings and explain how the study design limits the conclusion. [Writing guide](research-workspace/agents/instructions/paper-writing.md)

## Repository layout

```text
.
├── AGENTS.md                Entry point and project routing
├── CODEX.md                 Researcher's development preferences
└── research-workspace/
    ├── agents/              Research and verification protocols
    ├── environments/        Workspace and queue profiles
    ├── examples/            Worked examples
    ├── problems/            Task definitions and acceptance criteria
    ├── projects/            Project briefs, source maps, claims, and journals
    ├── slurm/               Standard Slurm job template
    ├── templates/           Project and task templates
    └── tools/               Project setup, execution, recovery, and checks
```

Run outputs belong in the project's artifact directory and can be cited from its journal. This checkout starts with fresh project journals and includes a separate [published results archive](results/README.md) with aggregate benchmark scores and completed Novartis round summaries. Clinical inputs, patient-linked rows, raw worker events, live state, and repository backups stay with their original workspace.

## Development

The repository checks its source manifest and runs the host test suite on Windows and Linux.

```console
cd research-workspace
python tools/update_manifest.py check
python -m unittest discover -s tools/tests
```

## Optional tools and license

Mathematical research and manuscript writing tools are also available. [Tool index](research-workspace/archive/math-framework/README.md)

Research Workspace is distributed under the MIT license. Upstream notices are included with the bundled components. [License](LICENSE)

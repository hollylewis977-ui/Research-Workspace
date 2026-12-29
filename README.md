# Research Workspace

Research Workspace is a file-based research agent for projects that span more than one conversation or experiment. It keeps the research question, code location, evaluation rules, evidence, and next decision together. Use it interactively with an agent or run bounded research rounds with the Codex CLI.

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

The brief defines the question and what would count as progress. The source map points to the real code, inputs, and commands. Evidence can be a test log, a prediction file, a derivation, or a counterexample whose assumptions have been checked. Each journal entry should make clear what changed and why the next action follows.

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
- **Develop mathematical arguments.** Record a statement, lemma dependencies, proof draft, and verification ledger. The same workspace supports counterexample checks, exact computation, paper study, and manuscript writing.
- **Schedule repeated rounds.** Inspect, run, pause, or resume a task through the host queue. The standalone mathematics tools also support the original Linux/macOS workflow.

## Example projects

| Project | What it demonstrates | Entry point |
| --- | --- | --- |
| Mathematics | Finite-tree proof review and exact Hessian calculations, with proof and writing workflows | [Math index](research-workspace/archive/math-framework/README.md) |
| Novartis | A local, patient-level five-fold survival prediction study with a locked scoring protocol | [Project brief](research-workspace/projects/novartis/problem.md) |
| Cardiac electrophysiology | Neural ODE surrogate evaluation with an observation window and a held-out forecast horizon | [Project brief](research-workspace/projects/cardiac-ep/problem.md) |

The mathematical example is self-contained. The clinical and cardiac profiles point to separate research repositories and data. This checkout contains their task definitions and fresh journals. Link your own inputs and verify your execution permissions before running those profiles.

## Quick start

Use Python 3.11 or later. The mathematics launcher follows the original Conda `graphlab` workflow. The queue requires an authenticated Codex CLI for execution. The preview below prints context locally.

```console
conda create -n graphlab python=3.11 -y
python research-workspace/agents/math/workbench.py example
python research-workspace/tools/research_queue.py --config research-workspace/environments/math/queue.json packet tree-proof
```

The example checks 60 cases with exact rational arithmetic and two negative controls. For the proof workflow, read the [finite-tree example](research-workspace/examples/tree-edge-count/README.md). The [host guide](research-workspace/README.md) links to paper study, writing, conjecture tracking, and the original math environment.

## Start a project

```console
python research-workspace/tools/cardiac_workspace.py new-project river-flow --question "Which method best predicts next-day river flow?"
```

This creates four notes under `research-workspace/projects/river-flow/`.

- `problem.md` states the question, scope, and acceptance criteria.
- `SOURCE_MAP.md` points to code, inputs, configuration, and reproduction commands.
- `claim-map.md` states what the evidence supports and what remains open.
- `CURRENT_STATE.md` records completed work and the next action in date order.

Link an existing research repository, or create a sibling repository named after the project when starting from scratch. Put training and evaluation entry points under `scripts/`, model implementations under `models/`, experiment settings under `configs/`, tests under `tests/`, and reusable results under `results/`. Add a workspace and queue profile when the project needs automated rounds. [Host agent instructions](research-workspace/AGENTS.md#start-a-project)

## Record a result someone can check

Keep the journal short enough to scan. Give each entry a date and a run ID or result name. Record the comparison, the exact evaluation conditions, and a link to the underlying evidence. Report the size of a gain or regression on the evaluation that produced it. For a mathematical check, state the covered cases and the remaining proof obligation.

A completed entry from the included example could read:

> **Exact Hessian calculation.** All 60 rational-arithmetic cases and both negative controls passed. The check covers the tested matrices and parameter values. Next, audit the derivation of the identity for arbitrary dimension. [Run output](results/math/exact-checks.json) · [Reproduction script](research-workspace/examples/math-paper-skills/check_examples.py)

An inconclusive run can still be recorded with its inputs, the observed outcome, and the smallest follow-up that would resolve the question. The journal points to retained evidence, while the evidence files preserve the measurements or derivation themselves.

## Repository layout

```text
.
├── AGENTS.md                Entry point and project routing
├── CODEX.md                 Researcher's development preferences
└── research-workspace/
    ├── agents/              Research, mathematical, and verification protocols
    ├── environments/        Workspace and queue profiles
    ├── examples/            Worked proofs and reproducible calculations
    ├── problems/            Task definitions and acceptance criteria
    ├── projects/            Project briefs, source maps, claims, and journals
    ├── templates/           Project, proof, and task templates
    └── tools/               Project setup, execution, recovery, and checks
```

Run outputs belong in the project's artifact directory and can be cited from its journal. This checkout starts with fresh project journals and includes a separate [published results archive](results/README.md) with aggregate benchmark scores, completed Novartis round summaries, and mathematics run records. Clinical inputs, patient-linked rows, raw worker events, live state, and repository backups stay with their original workspace.

## Development and provenance

The repository checks its source manifest and runs the host test suite on Windows and Linux.

```console
cd research-workspace
python tools/update_manifest.py check
python -m unittest discover -s tools/tests
```

The mathematical modules preserve the original [graph-geometry-research-workspace](https://github.com/coker412/graph-geometry-research-workspace) files in the host layout, with a command to restore their standalone structure. Run `python agents/math/workbench.py verify` to check the installed modules. Original licenses are included. [License](LICENSE)

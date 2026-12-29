# Research Workspace

Research Workspace is a file-based research agent for projects that span more than one conversation or experiment. It keeps the research question, code location, evaluation rules, evidence, and next decision together. Use it interactively with an agent or run bounded research rounds with the Codex CLI.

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

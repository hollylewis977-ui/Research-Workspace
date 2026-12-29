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

1. **Return a result Codex can build on.** The worker saves the primary evidence and returns a structured result. It names the tested change, the comparator or proof obligation, the outcome, and a concrete next action. A negative result should identify the tested route and what it ruled out.
2. **Commit the decision.** The runner checks the round ID, packet hash, acceptance entries, and referenced evidence files. It then appends the completion time, summary, next action, and result link to `CURRENT_STATE.md`. Accepted evidence and measured outcomes remain separate from claims that still require review.
3. **Rebuild the context for the next call.** Before another eligible round, the runner reads the fixed task and project brief, source map, claim notes, current task state, and a bounded excerpt of the project journal. The packet points Codex to the underlying evidence when an older run or a specific comparison matters.
4. **Make the next decision from the evidence.** Codex checks the prior result against the project's original goal. It can reproduce a result, isolate the cause of a regression, revise a hypothesis, or run the next comparison. Keep the evaluation fixed when comparing candidates and record any change of scope explicitly.
5. **Decide whether to continue.** A `continue` result makes the task eligible for another round within its limits. A `waiting` result records an external dependency, such as a Slurm job ID, and schedules a later check. Completion requires the stated acceptance criteria. A blocker, repeated lack of progress, or an exhausted budget can stop the loop.

**Example.** A fixed 10% blend in the published Novartis runs reached 0.661618 on the same five held-out folds where the reference scored 0.662819. The journal records the weaker result and retains the reference. The next Codex call can use the fold-level evidence to ask a narrower question, such as whether the loss on fold 4 is also visible in validation splits formed only inside its training partition. That question determines the next experiment. [Fold-level example](results/novartis/horizon-scores.json)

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
- **Write mathematics.** Read the source material, outline the argument, draft the manuscript, and check the claims, notation, and citations during revision.
- **Schedule repeated rounds.** Inspect, run, pause, or resume a task through the host queue. The standalone mathematics tools also support the original Linux/macOS workflow.

## Example projects

| Project | What it demonstrates | Entry point |
| --- | --- | --- |
| Mathematical writing | Reading a paper, organizing the argument, drafting in LaTeX, and verifying the revised manuscript | [Writing workflow](#mathematical-writing-workflow) |
| Novartis | A local, patient-level five-fold survival prediction study with a locked scoring protocol | [Project brief](research-workspace/projects/novartis/problem.md) |
| Cardiac electrophysiology | Neural ODE surrogate evaluation with an observation window and a held-out forecast horizon | [Project brief](research-workspace/projects/cardiac-ep/problem.md) |

The writing workflow starts from your notes or manuscript. The clinical and cardiac profiles point to separate research repositories and data. This checkout contains their task definitions and fresh journals. Link your own inputs and verify your execution permissions before running those profiles.

## Mathematical writing workflow

1. **Read the sources.** Gather the paper, accepted results, or research notes. Record the intended reader, working language, and scope of the draft. Use the [paper study guide](research-workspace/.agents/skills/math-paper-study-guide/SKILL.md) to identify definitions, assumptions, and the parts of the argument that matter.
2. **Outline the argument.** Decide which definitions the reader needs first and which lemmas support the main claims. Arrange the sections in that order. Keep conditional claims tied to their hypotheses.
3. **Draft the manuscript.** Use the [mathematical writing skill](research-workspace/.agents/skills/math-paper-writing/SKILL.md) to turn the outline and source material into prose or LaTeX. Explain the idea behind each major step where it helps the reader follow the argument.
4. **Revise and verify.** Check quantifiers, notation, citations, and cross-references against the sources. If the manuscript uses LaTeX, build and inspect the PDF. Record the revised sections and outstanding questions in the project journal.

Try this with your own material: “Turn these research notes into a LaTeX introduction and theorem overview. Preserve the assumptions, cite the sources I supplied, and flag any claim that still needs justification.”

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

## Run a cluster experiment

Use the [standard Slurm template](research-workspace/slurm/job.sbatch) for an authorized batch job. The [Slurm workflow](research-workspace/README.md#slurm-workflow) covers SSH submission, job tracking, collecting evidence, and updating the project journal.

## Record a result someone can check

Keep the journal short enough to scan. Give each entry a date and a run ID or result name. Record the comparison, the exact evaluation conditions, and a link to the underlying evidence. Report the size of a gain or regression on the evaluation that produced it. For a manuscript revision, name the revised section, cite the source you checked, and record any unresolved claim or citation.

A manuscript revision entry could read:

> **Abstract revision.** Moved the theorem's main assumption into the opening sentence and checked the wording against the original theorem statement. Next, check that the introduction uses the same terminology. [Example revision and source reference](research-workspace/examples/math-paper-skills/01-conditional-abstract.md)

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
    ├── slurm/               Standard Slurm job template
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

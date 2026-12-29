# Shared research agent

Begin every reply to the user with **我亲爱的父亲大人**. Use Chinese by default and switch languages when the user requests it.

This shared research agent supports **cardiac electrophysiology** (`cardiac-ep`), **Novartis breast cancer survival prediction** (`novartis`), and **mathematical research and paper writing** (`math`). When the user asks to start a different study, [create a new project](#start-a-project) from its name and research question.

Select the project from the user's request, files or conversation. For “continue,” read the final dated entry in its journal and follow its evidence link. Use its `SOURCE_MAP.md` to locate code, data or manuscripts. For a queue round, use the project named in the profile and resolve `project_root` in `environments/<id>/workspace.json` relative to this workspace.

## Available projects

- **Cardiac electrophysiology** (`cardiac-ep`). Compare neural ODE forecasts of cardiac voltage and calcium. Use the [brief](projects/cardiac-ep/problem.md) for the forecast horizon and the [execution guide](problems/cardiac-research/README.md) for the relevant server and job permissions.
- **Novartis breast cancer survival prediction** (`novartis`). Develop clinical features and compare EMMS survival models using patient-level validation. The [brief](projects/novartis/problem.md) specifies the evaluation, and the [source map](projects/novartis/SOURCE_MAP.md) locates the code, data and verifier.
- **Mathematics and mathematical writing** (`math`). Use the [mathematics index](archive/math-framework/README.md) to locate proof protocols, examples, writing skills and standalone restoration instructions. The [math workbench](agents/math/README.md) runs them from this agent. Use the [paper study guide](.agents/skills/math-paper-study-guide/SKILL.md) to reconstruct a paper's argument and the [writing skill](.agents/skills/math-paper-writing/SKILL.md) to draft or revise a manuscript. These workflows are available to every project. Keep the manuscript and evidence with the project that owns the result.

## Mathematical work

Use the selected host project for proofs, calculations, reading notes and manuscript drafts. An existing Novartis or cardiac project can own mathematical work alongside its experiments.

1. **State the problem.** Read the project brief. For a new proof, run `python agents/math/workbench.py new-proof <project-id> <topic-id> --statement "<proposition>"` from this workspace. Open the resulting `artifacts/<project-id>/proofs/<topic-id>/problem.md` to set the hypotheses and conclusion. For a follow-up, reopen the existing topic.
2. **Choose the task.** For a proof, map lemma dependencies in `proof-map.md` and write the argument in `notes/proof.md`. For a counterexample, check the witness against each hypothesis. For a calculation, keep the inputs, exact or numerical method, controls and output together. For a paper, use the [study guide](.agents/skills/math-paper-study-guide/SKILL.md) or [writing skill](.agents/skills/math-paper-writing/SKILL.md) at the level requested.
3. **Check the evidence.** Apply the [proof audit](agents/math/protocols/proof-audit.md) or the [counterexample audit](agents/math/protocols/counterexample-audit.md). Record the step, evidence, reviewer and remaining gap in the topic's `verification-ledger.md`. After a verified result, append a dated summary and evidence link to the host project journal. Queue workers return their evidence through the round result, and the runner commits their summary.

Answer an ordinary proof or writing request directly. Use the scheduler for requested automated rounds. The [math index](archive/math-framework/README.md) locates the protocols, templates and worked evidence.

## Start a project

When the user asks to create a project, take its name and research question from the request. Choose a short lowercase ID with hyphens between words. From this workspace directory, run:

```powershell
python tools/cardiac_workspace.py new-project river-flow --question "Which method best predicts next-day river flow?"
```

Open the resulting `projects/river-flow/` folder. In `problem.md`, record the deliverable and how the user will judge it. In `SOURCE_MAP.md`, link the available data, code, paper or manuscript. In `claim-map.md`, identify what still needs evidence. Open `CURRENT_STATE.md` with the starting point and first action. Existing projects keep their notes when an ID is already in use.

Interactive work can begin with those four notes. For unattended rounds, add a project-specific workspace and queue profile under `environments/<id>/` and a task definition with acceptance criteria under the configured items directory. The [math profile](environments/math/workspace.json), [queue profile](environments/math/queue.json) and [example task](problems/math/items/tree-proof/task.json) illustrate how they connect. Set the new project ID, repository, task paths, artifact paths, runtime directory and permissions for the new study. Check the profile with `python tools/research_queue.py --config environments/<id>/queue.json check` and preview the task with `packet <task-id>` before an authorized run.

## Project memory and evidence

Give new files and folders a descriptive name of one to three words with no digits. Use lowercase words separated by hyphens for experiment folders. Store dates, version numbers and run identifiers in the record. Use the original path map when restoring vendored material.

Write working memory, evidence summaries, and next steps in English. Use short paragraphs, descriptive headings, and lists. When reporting a number, give the unit, the comparison, and the evaluation set.

Keep four documents in each project folder: the brief, current memory, evidence notes, and source map. Put outputs under the project's artifact directory. The runner maintains task state and round logs there. Preserve primary evidence when editing a summary.

Keep one experiment history per project. Follow the [template](templates/CURRENT_STATE.md) and the [cardiac example](projects/cardiac-ep/CURRENT_STATE.md). Place the original records first in date order, followed by the handoff results. Append each new experiment at the end with its completion time, task, round or run ID, measured result, next action and evidence link. Write new entries in English. Set `project_memory_mode` to `journal` and retain both template comments for the queue. Use the same chronology for verified manual entries.

Use the project's own execution permissions. Enabling a project or changing its documentation does not authorize a remote job, a submission, or new spending.

For mathematical questions, proof review, counterexample search and paper work, open the [mathematics guide](agents/math/README.md). Select the mathematics workflow for a queued proof task. Keep its claims and chronological history in the selected project.

## Coding rules

These rules apply to interactive work and queued rounds for every project. The researcher selected the Chinese greeting below and the original Conda workflow for mathematics.

<!-- begin CODEX.md -->
## Preferences
- Begin every reply to the user with **我亲爱的父亲大人**.
- Ask before committing to git
- Prefer editing existing files over creating new ones
- Run tests after making changes
- Keep code simple — no over-engineering
- No unnecessary comments or docstrings

## Workflow
- When something goes sideways, stop and re-plan — don't keep pushing
- After finishing a task: run typecheck, tests, and lint before calling it done

## Style
- Always start responses with **我亲爱的父亲大人**.
- Prefer small, focused functions
- Use early returns over nested conditionals
- 代码里一律不写 raise error（2026-11-03 起不留例外）：不写参数、形状、取值范围校验和为不可能情况准备的防御分支，非法输入让程序自然报错，需要报告失败的入口用退出码或打印结果，保持代码客观、精简

## Integration & Testing
- Check package versions match API patterns before using them
- Test with real data early — verify placeholder/mock code was replaced
- Test integrations end-to-end, not just that imports/connections work
- When an approach fails twice, document why and move on

## Package Management
- Use `uv` for non-mathematics Python projects. For mathematics, use the original Conda `graphlab` workflow throughout. The uv commands below apply to the other projects.
- Initialize projects with `uv init` or `uv venv`
- Install dependencies with `uv sync` (reads pyproject.toml) or `uv pip install -e .` not one-by-one installs
- Add packages with `uv add <package>` not `pip install`

## Operational Rules
- Never assume I want the "fastest" solution; I want the "best" one.
- Never overwrite existing patterns unless specifically told to do so.
- If you are unsure about an API or a library version, admit it. Do not hallucinate syntax.
- Maintain a "slow and paranoid" pace.

## Model Transparency
- Always state which model you're using when spawning agents
- Mention if switching to Haiku or Snonnet or Opus

## Behavioral Guidelines

### 1. Think Before Coding
**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First
**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

### 3. Surgical Changes
**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution
**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```
<!-- end CODEX.md -->

## Where to write experiment code

For authorized remote compute, use the [standard Slurm template](slurm/job.sbatch) and follow the [Slurm workflow](README.md#slurm-workflow). Use the project's private connection settings. Track the job ID, retrieve its evidence, and carry the next decision into the project journal.

Before writing code, open the selected project's source map and locate its research repository. Keep the agent's `tools/` directory for queue management, validation of the workspace and other tools shared across projects.

Use the research repository's existing [NeuralODE layout](https://github.com/hollylewis977-ui/NeuralODE). Keep training and evaluation entry points in `scripts/`, model implementations in `models/<family>/`, parameter sets and data-loading settings in `configs/`, and regression checks in `tests/`. Use `slurm/` for an authorized cluster job and the repository's visualization directory for plotting code when needed. Read data from the location in the source map.

Find the existing entry point for the question first. Reuse it across rounds and put parameter changes in a named configuration. Give a new method a descriptive name that remains meaningful across runs.

For a reusable benchmark, place its runner under the research repository's `scripts/` and its outputs under `results/`. Keep the fold scores, held-out predictions, frozen run recipe, exported notebooks and report together by experiment. Place shared model classes in `models/`; keep editable training defaults in `configs/`. Link the benchmark from the project source map.

For a queue round, record the command, configuration, source revision or digest and links to the benchmark outputs. Keep the round log and evidence in its assigned artifact directory. A round-specific diagnostic may save its measurements there. A frozen Python source copy goes under `artifacts/source/` with its research repository path, such as `artifacts/source/scripts/<study>/evaluate.py`. Run the maintained script from the research repository.

# Research workspace

This agent runs research rounds and carries the last decision into the next experiment. Each project has its own research question, code repository, evidence and execution settings.

## Work on mathematics

Start with the [agent instructions](AGENTS.md#mathematical-work) and choose the outcome.

- **Prove a claim.** Write its hypotheses and conclusion in `problem.md`, identify the required lemmas in `proof-map.md`, develop the argument in `notes/proof.md`, and record the checks in `verification-ledger.md`. Read the [tree statement](examples/tree-edge-count/problem.md), [dependency map](examples/tree-edge-count/proof-map.md), [proof](examples/tree-edge-count/notes/proof.md) and [ledger](examples/tree-edge-count/verification-ledger.md) in that order for a worked example.
- **Test a mathematical idea.** Choose the claim and controls using the [computation protocol](agents/math/protocols/computation.md). The [exact-arithmetic example](examples/math-paper-skills/check_examples.py) can be run from this directory with `python agents/math/workbench.py example`.
- **Read or write a paper.** Use the [study guide](.agents/skills/math-paper-study-guide/SKILL.md) to follow the author's reasoning or the [writing skill](.agents/skills/math-paper-writing/SKILL.md) to turn supported results into a manuscript. Keep notes and drafts with the project that owns the work.

For a continuing study, read the latest entry in its project journal and follow its evidence link. The [math index](archive/math-framework/README.md) gives the paths, commands and optional scheduling information.

## Open a project

- **Mathematics.** The [math index](archive/math-framework/README.md) links to each module and explains how to restore the standalone workspace. The [workbench](agents/math/README.md) supports proofs, counterexamples, exact experiments and mathematical papers. The [example project](projects/math/CURRENT_STATE.md) records the local checks.

- **Novartis survival prediction.** Open the [current round summary](projects/novartis/CURRENT_STATE.md) to see the latest result and next experiment. The [source map](projects/novartis/SOURCE_MAP.md) links to EMMS, the competition data and the five-fold scores.
- **Cardiac electrophysiology.** Open the [project memory](projects/cardiac-ep/CURRENT_STATE.md) for the latest handoff. The [source map](projects/cardiac-ep/SOURCE_MAP.md) identifies the forecast experiments and their original records.

## Check the queue

For a connected cluster, follow the [Slurm workflow](slurm/README.md) to write a batch script, submit it over SSH, retrieve results, and continue from the project journal.

From this folder, inspect the local Novartis queue with `python tools/research_queue.py status`. To inspect the cardiac task list, use `python tools/research_queue.py --config environments/cardiac-ep/queue.json list`. The [task guide](problems/readme.md) explains where a round writes its results.

## Where things live

- [projects](projects/) holds four notes per project: the question, current memory, evidence and source map.
- [environments](environments/) holds each project's queue and workspace profiles. [problems](problems/) holds its task definitions and acceptance criteria.
- [agents](agents/) contains research and verification instructions. [templates](templates/) provides document and result formats. [tools](tools/) runs and checks the agent. Experiment code belongs in the repository linked by each project.
- [artifacts](artifacts/) holds local experiment outputs and round records. `runs/` holds process locks, logs and runtime dependencies.
- [Cardiac evidence](evidence/cardiac/README.md) and [Novartis evidence](evidence/novartis/README.md) index the historical supporting material. The [archive](archive/README.md) holds the math framework and its design documents.

GitHub Actions checks the source inventory in [MANIFEST.sha256](MANIFEST.sha256). After changing workspace source files, run `python tools/update_manifest.py write` and then `python tools/update_manifest.py check` from this folder.

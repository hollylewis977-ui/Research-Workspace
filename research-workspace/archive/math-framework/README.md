# Mathematics in the shared research agent

Start with the question you want to answer. The links below open the files used by the main agent on Windows.

Read the [host README](../../README.md#work-on-mathematics) for the supported tasks and the [host AGENTS.md](../../AGENTS.md#mathematical-work) for how to carry one out. All 184 original framework files retain their contents. The [path map](../../agents/math/layout.json) records each original location and its location in this agent.

- **Develop a proof or find a counterexample.** Use the [proof audit](../../agents/math/protocols/proof-audit.md) or [counterexample audit](../../agents/math/protocols/counterexample-audit.md). The [tree example](../../examples/tree-edge-count/README.md) shows how a statement, proof map, draft and verification record fit together.
- **Run a mathematical experiment.** The [computation protocol](../../agents/math/protocols/computation.md) explains how to select inputs and controls. The [Hessian example](../../examples/math-paper-skills/check_examples.py) checks identities with exact rational arithmetic.
- **Read or write a paper.** Open the [study guide](../../.agents/skills/math-paper-study-guide/SKILL.md) to reconstruct an argument, or the [writing skill](../../.agents/skills/math-paper-writing/SKILL.md) to draft, revise and check a manuscript.
- **Start or resume a study.** Use the [host project instructions](../../AGENTS.md#start-a-project) and the selected project's chronological journal. [Mathematics templates](../../templates/math/) supply proof-specific material such as a conjecture brief or an independent research packet. The [math source map](../../projects/math/SOURCE_MAP.md) links to the current example task and its queue.

## Run from the host workspace

The commands below assume the current directory is `research-workspace`. From this README's directory, run `cd ../..` first.

Mathematical calculations use the upstream Conda environment `graphlab` (created with Python 3.11). To inspect the interpreter selected on this machine, run `python agents/math/workbench.py python -- -c "import sys; print(sys.version, sys.executable)"`. The original environment and optional native scheduler are documented in the [setup guide](../../docs/math/setup.md).

```powershell
python -X utf8 agents/math/workbench.py proof
python agents/math/workbench.py example
python agents/math/workbench.py verify
python tools/research_queue.py --config environments/math/queue.json packet tree-proof
```

These commands display the worked proof, run the exact-arithmetic checks, verify every installed file against the pinned distribution, and preview a proof-review task. For a recorded calculation, run `python tools/cardiac_workspace.py --config environments/math/workspace.json run exact-check`. The experiment directory at `artifacts/math/experiments/` hold the command, source hashes and output.

To work on your own proposition, run `python agents/math/workbench.py new-proof <project-id> <topic-id> --statement "<proposition>"`. Its statement, dependency map, draft and verification ledger stay together under `artifacts/<project-id>/proofs/<topic-id>/`. The [host proof templates](../../templates/proof/) define those four records.

## Where the original files live

- **Orientation and research rules.** The [original English README](../../docs/math/overview.md), [Chinese README](../../docs/math/chinese.md) and [original AGENTS.md](../../docs/math/research.md) retain their standalone instructions. The agent's [core guidance](../../agents/math/core/), [research instructions](../../agents/math/instructions/) and [task protocols](../../agents/math/protocols/) sit alongside the host workbench.
- **Working material.** The [original templates](../../templates/math/), [reference library](../../library/math/) and [shared research guides](../../shared/math/) preserve their subdirectories. The two worked examples live under [examples](../../examples/), and the paper skills under [.agents/skills](../../.agents/skills/).
- **Automation.** The [native tools and tests](../../tools/math/), [conjecture definitions](../../problems/math/native/) and [native launch files](../../environments/math/native/) retain their original code. Use the host queue profile for Windows rounds. For original commands that resolve paths relative to their own scripts, use an assembled standalone workspace. Internal links in the original manuals use that same layout.

## Restore a standalone workspace

Use a **new destination directory**. The [restoration command](../../agents/math/workbench.py) accepts four editions. These examples run from the host root.

```powershell
python agents/math/workbench.py restore ../math-standalone
python agents/math/workbench.py restore ../math-upstream --edition upstream
python agents/math/workbench.py restore ../math-local --edition local
python agents/math/workbench.py restore ../graph-full --edition full
```

- **Integrated** reassembles all 184 files from their distributed locations in the host agent. It checks each file before writing it at its original relative path and restoring its Unix file mode.
- **Upstream** restores the original mathematical research framework at revision `b3b9a47934323f6a12686010c027d5cd97971fb1`, including its English and Chinese READMEs, native scheduler, setup tools and optional Rethlas wrappers.
- **Local** restores the saved Windows working files from `graph-geometry-research-workspace`, including the edited READMEs and Novartis code, configuration and results. Its earlier clinical experiments use the data and repositories described in that edition. This local snapshot is stored on this machine.
- **Full** restores those same working files and the separately saved `.git/` directory. Use this edition on the machine holding the two snapshots to recover the original repository and its uncommitted work together.

For a persistent native runtime, `python agents/math/workbench.py init` prints its location under `artifacts/math/framework/` and initializes it if missing. It preserves existing native research. In a restored workspace, open `README.md` or `README.zh-CN.md`. Use `TEACHER_QUEUE_QUICKSTART.md` for the original Linux/macOS scheduler and `TEACHER_SETUP_README.md` for environment requirements.

The [snapshot inventory](../../evidence/math/README.md) identifies the source files and the earlier archive.

# Mathematical research

For a proof request, state the proposition with its quantifiers, definitions and hypotheses. Identify the first implication that still needs justification. For an experiment, name a calculation that could resolve that step or expose a counterexample. For each result, record the exact inputs, arithmetic, boundary cases and reproducible evidence.

Use the [geometry protocol](protocols/geometry-scope.md) for normalization, regularity and scope, the [computation protocol](protocols/computation.md) for exact or numerical checks, the [proof audit](protocols/proof-audit.md) for dependencies and the [counterexample audit](protocols/counterexample-audit.md) for a proposed witness. Keep drafts, independent review and formal verification distinct. A finite check supports precisely the cases tested. Write the outcome and remaining obligations in the selected project's existing journal.

For a persistent proof record, follow the [host workflow](../../AGENTS.md#mathematical-work). The [four host proof templates](../../templates/proof/) connect the statement, map, draft and ledger. When resuming, follow the last evidence link in the owning project's journal.

## Papers

Use the [study guide](../../.agents/skills/math-paper-study-guide/SKILL.md) to reconstruct a paper's definitions and proof dependencies. The [writing skill](../../.agents/skills/math-paper-writing/SKILL.md) supports mathematical exposition, LaTeX, PDF inspection and editorial checks. Preserve the verification status of results when drafting.

## Run locally

Use the original Conda environment `graphlab` for mathematical computation. The original bootstrap creates it with `python=3.11`. From the host root, run `python agents/math/workbench.py python -- path/to/calculation.py` for a mathematical script. The launcher reuses an active `graphlab`, otherwise uses `conda run -n graphlab` when Conda is available, and warns before using the native `python3` fallback when Conda is unavailable. For a recorded example, its output identifies the actual interpreter. [Original environment guide](../../docs/math/setup.md)

From the host workspace root, run `python agents/math/workbench.py example` for the exact Hessian calculation or `python -X utf8 agents/math/workbench.py proof` for the worked tree proof. To preserve an experiment log, run `python tools/cardiac_workspace.py --config environments/math/workspace.json run exact-check`. To preview an automated proof task, run `python tools/research_queue.py --config environments/math/queue.json packet tree-proof`. The Windows queue uses the host project journal and its existing commit/recovery rules. Any host task can select these protocols with `"workflow": "mathematics"` in its task definition.

## Standalone workspace

The [mathematics index](../../archive/math-framework/README.md) maps each host module and documents the restore commands. From the host root, run `python agents/math/workbench.py restore ../math-standalone` to assemble a fresh workspace with the current host modules. Run `python agents/math/workbench.py init` to locate the persistent native runtime. Use its queue guide for Linux or macOS scheduling and its setup guide for optional Rethlas verification.

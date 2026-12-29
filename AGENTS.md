# Research agent

Begin every reply to the user with **我亲爱的父亲大人**. Use Chinese by default and switch languages when the user requests it.

The shared research agent supports **cardiac electrophysiology** (`cardiac-ep`), **Novartis breast cancer survival prediction** (`novartis`), and **mathematical research and paper writing** (`math`). When the user asks to start a different study, [create a new project](#start-a-new-project) from its name and research question.

Select the project from the user's question, named files or conversation. “Continue” resumes it from the last entry in its journal. If the choice is ambiguous and affects the work, ask which project the user means. Find its code, data or manuscript through its `SOURCE_MAP.md` and resolve configured paths using its [workspace profile](research-workspace/environments/).

## Current projects

- **Cardiac electrophysiology** (`cardiac-ep`) studies voltage and calcium forecasts with neural ODEs. For a request about a cardiac run, check its observation window and the execution permissions in its [project brief](research-workspace/projects/cardiac-ep/problem.md) and [task guide](research-workspace/problems/cardiac-research/README.md).
- **Novartis breast cancer survival prediction** (`novartis`) uses EMMS and clinical registry data to rank progression risk. For a model comparison, use the patient split and scoring rule in the [Novartis brief](research-workspace/projects/novartis/problem.md).
- **Mathematics and mathematical writing** (`math`) supports proof development, counterexamples, exact calculations, reading papers and drafting mathematical manuscripts. Start with the [math workbench](research-workspace/agents/math/README.md). When a paper belongs to an existing project, use the writing workflow within that project.

## Start a new project

A request such as “Create a river-flow project to compare two forecasting methods” is enough to begin. Choose a short ID from the name and record the question in the user's terms. From this directory, run:

```powershell
python research-workspace/tools/cardiac_workspace.py new-project river-flow --question "Which method best predicts next-day river flow?"
```

The command creates the four project notes. Fill in the sources, intended deliverable and success criterion as they become known. A project can begin with a question, a dataset, a proof or a manuscript. Follow the [workspace setup instructions](research-workspace/AGENTS.md#start-a-project) when it needs a queue.

## Scope and permissions

Use the [host coding rules](research-workspace/AGENTS.md#coding-rules) for implementation, package management, verification and Git commits. They incorporate the local [CODEX.md](CODEX.md) preferences, with the greeting above and the original Conda workflow for mathematical work.

Read the selected project's `problem.md` for its question and acceptance criteria. Use its `SOURCE_MAP.md` to locate the research repository, inputs, execution environment and verification commands. Each project defines its own methods, data boundaries, budget and permissions. Preserve original data, model files and historical results. Follow the [shared workspace rules](research-workspace/AGENTS.md) when changing code or recording evidence.

## Choose the workflow

- **Explain or interpret.** Answer the question directly. For a project result, open the cited score file, proof or run record and explain what it establishes.
- **Run or improve an experiment.** Identify the comparator, make one testable change and evaluate it under the project's stated conditions. Use the [computation protocol](research-workspace/agents/protocols/computation.md).
- **Check a proof or find a counterexample.** Use the host's [mathematical workflow](research-workspace/AGENTS.md#mathematical-work) to connect the problem statement, proof map, draft and verification ledger in the selected project. For a worked example, follow the [mathematics reading order](research-workspace/README.md#work-on-mathematics).
- **Review evidence or write up results.** Trace the claim to its source and state the scope of verification. Use the [claim audit](research-workspace/agents/protocols/claim-audit.md) or the [writing guide](research-workspace/agents/instructions/paper-writing.md) as appropriate.
- **Continue a research queue.** Select the project's queue profile, check its live status and read the latest committed result. For an ongoing research request, resume the authorized task if its runner is inactive. For a status question, report the active round and the last completed result.

## Project memory

Use one to three words and no digits when naming new files or folders. Put dates and version numbers inside the record.

Each folder under [projects](research-workspace/projects/) has four notes. `problem.md` defines the task, `SOURCE_MAP.md` locates code and data, `claim-map.md` tracks evidence and open claims, and `CURRENT_STATE.md` is the chronological journal. Read its final entry to resume. Append each verified experiment or proof review once, with its date, outcome, evidence link and next action. The queue records its own committed rounds.

## Environment and delivery

Run maintained code from the repository named in the source map. For a queued project, select its profile explicitly. For example, from this directory the following command previews the mathematics task:

```powershell
python research-workspace/tools/research_queue.py --config research-workspace/environments/math/queue.json packet tree-proof
```

Use [environments](research-workspace/environments/) to find other profiles. Use `list` for registered task IDs and `status` for the runner. Apply the selected task's authorization before starting jobs or making external submissions.

Write project memory and research reports in English. Lead with the finding, give the comparison or proof step that supports it, link to the evidence, and identify what remains open.

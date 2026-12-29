# Cardiac research queue

The [cardiac queue profile](../../environments/cardiac-ep/queue.json) selects the [cardiac tasks](items/) and links them to the [project memory](../../projects/cardiac-ep/CURRENT_STATE.md). Each task's `task.json` records its scope, enabled status, budget and acceptance criteria.

From the workspace root, inspect registration with `python tools/research_queue.py --config environments/cardiac-ep/queue.json list`. Run cardiac training, evaluation, analysis and tests only within an authorized Slurm allocation on the host authorized by the project owner. Inside an authorized allocation use the queue's foreground `run` command so the job covers the full execution. Check the selected task's resource and execution limits before launching it.

The runner stores cardiac round records under `artifacts/cardiac-ep/queue/<task>/` and process status under `runs/cardiac-ep-queue/`. The queue guide in the [evidence guide](../../evidence/cardiac/README.md) preserves earlier commands and decisions.

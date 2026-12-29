# Research tasks

A task defines the question, permitted work and acceptance criteria. Select a queue profile to see which tasks the agent can run.

- [Mathematics tasks](math/items/) use the [mathematics queue](../environments/math/queue.json) and the [embedded proof protocols](../agents/math/protocols/).
- [Novartis tasks](novartis/items/) use the [local research queue](../environments/novartis/queue.json). The [one-round profile](../environments/novartis/one-round.json) uses the same tasks, results and lock with a one-round budget.
- [Cardiac tasks](cardiac-research/items/) use the [cardiac queue](../environments/cardiac-ep/queue.json). Read the [execution guide](cardiac-research/README.md) for the server and job requirements.

The file `state.json` under `artifacts/<project>/queue/<task>/` tracks the active round and lets the worker resume. Novartis appends its research history only to the [project journal](../projects/novartis/CURRENT_STATE.md). The evidence links open individual results and saved outputs. Other queue profiles may also maintain a task-level progress file and verification ledger.

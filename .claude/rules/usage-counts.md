# Usage counts

A task notification's `tool_uses` is not a turn count, because a turn can hold several tool calls.

- Record the figure as "tool uses N", never as turns.
- Say an agent hit or passed its turn cap only when the agent reports it hit maxTurns, or was cut off at the cap with the work incomplete; a planned early stop is not a cap breach. If the agent's own report says it hit maxTurns, that report wins over the planned-stop wording.
- Count a turn-cap breach toward any failure-count stop only on that same evidence; any other failure still counts as before.
- A high tool-use count alone is not a cap breach and is not a failure.

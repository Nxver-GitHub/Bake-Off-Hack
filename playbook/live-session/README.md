# Files used in the live agent session

These are source files from Surya Pugazhenthi's hackathon workspace with evidence of use in the retained live session. Selection is based on injected project context, successful file-access calls, and successful launches of named agent types. A file merely mentioned by another prompt is not counted as read.

| File | Evidence of live-session use |
|---|---|
| [Operator charter](OPERATOR_CHARTER.md) | The original project `CLAUDE.md` text appears in the context injected into the live session. It is archived under a different filename here. |
| [Event rules](EVENT_RULES.md) | The orchestrator successfully read this file at 14:30 PST and consulted its fast-data-path section at 14:47 PST on the event day. The private MotherDuck share locator and participant ID are redacted. |
| [Data-map template](DATA.md) | A growth-analysis task searched this file at 17:28 PST while preparing for the unattended horizon. The retained file is an unfilled template; it is not a populated description of the event database. |
| [Operations analyst prompt](agents/ops-analyst.md) | Successful `ops-analyst` launches covered a demand-drop diagnosis, a revised bake table, and the later production analysis that ran Monte Carlo demand draws. |
| [Growth analyst prompt](agents/growth-analyst.md) | A successful `growth-analyst` launch prepared an analysis for the unattended horizon. |

Times above refer to December 11, 2026, in the event's Pacific time zone. Raw session logs, tool outputs, task identifiers, and generated business-state files remain private.

## How to interpret the files

The charter and agent definitions preserve the instructions that were available to the agent. That establishes their presence or invocation; it does not establish that every instruction was followed or that every referenced file was opened. In particular, the charter describes proposed automatic action and prediction-scoring loops, while the actual event workflow used human-submitted answers and manual decision reviews. See [the retrospective](../../APPROACH.md) for confirmed behavior.

These copies are reference documentation. They are not installed as this repository's active `CLAUDE.md`, agent configuration, or skills. The original prompts retain references to workspace files and tools that are intentionally absent from the public release.

## Files not added

No live-play read or invocation was established for the full strategy research notes, the original strategy/concepts/protocols/guardrails/runbook/scenario documents, the loader/pricing/reviewer agent definitions, or the `/deep-research` and `/grill-me` skill definitions. Those files are excluded from this archive. Night-before research and interview preparation are still described in the retrospective as preparation.

The concise [decision principles](../STRATEGY.md) and [operating boundaries](../GUARDRAILS.md) elsewhere in this public repository are retrospective summaries, not copies of the original live-session files.

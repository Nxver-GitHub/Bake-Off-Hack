# The Great Bake Off: bakery decision agent

**Surya Pugazhenthi — 3rd Place overall**

This is a curated code release from Surya's entry in Theory Ventures' second annual agent hackathon, The Great Bake Off.

Preparation began the night before: the participant used research skills including `/deep-research` to study poker strategies, game theory, and Monte Carlo methods, then worked through a lengthy `/grill-me` interview with Claude to challenge assumptions and refine a decision playbook. An engineering principle from that preparation was to run repeatable numerical calculations directly in Python and SQL on the CPU, reserving model inference for reasoning.

The live setup used **Fable 5.2 as the orchestrator in a clean Claude Code session, with MotherDuck as the only loaded MCP integration**, as confirmed by the participant. The agent investigated timed business questions, used SQL and Python to compare the options, and recommended a choice with a profit estimate and confidence level. The participant made the final decisions and submitted answers in the event UI.

The approach was to optimize incremental profit: account for waste, constrained kitchen capacity, substitution between products, refunds, and recurring costs; use randomized trials when available; and revisit recommendations when subsequent evidence contradicted them. Specialist analysis tasks and compact notes supported the orchestrator. See [the approach](APPROACH.md).

## Big Back Bakery at the event

![Venue leaderboard at Day 285 of 365, showing Big Back Bakery in third place](assets/leaderboard-day-285.png)

The venue leaderboard at **Day 285 of 365**, with **Big Back Bakery in third place**.

![Big Back Bakery player card displaying Apprentice and $39,264 profit since takeover](assets/big-back-bakery-card.png)

The Big Back Bakery player card, displaying **$39,264 profit since takeover**. The two images capture different moments; their displayed amounts are snapshots rather than a single final score.

## Files used by the live agent

The [live-session archive](playbook/live-session/README.md) includes the original operator charter, redacted event rules, the consulted data-map template, and the operations and growth analyst prompts. Each inclusion has evidence from the live-session record; the archive explains the type of evidence and the limits of what it establishes. The `/deep-research` and `/grill-me` skill definitions and other preparation-only materials are not included.

## Included code

| File | Purpose |
|---|---|
| `tools/md_sync.py` | Mirror an authorized MotherDuck share to local DuckDB; periodically refresh changed tables and check data quality. |
| `tools/q.py` | Query the local mirror and display a compact result with its age. External file/network access is disabled for these local queries. |
| `tools/dq.py` | Flag duplicate rows, suspicious values, inconsistent totals, and potentially misleading tables. Flags require interpretation. |
| `tools/mc.py` | Prepared numerical helpers for uncertainty estimates, option comparisons, and investment sizing. |

The mirror and query helpers supported live analysis. The presence of Monte Carlo, bandit, and sizing helpers does not establish that each method was used in the competition. This repository contains selected supporting tools, rather than a standalone simulator or an autonomous submission bot.

## Run locally

Use Python 3.12 or newer in a virtual environment, then install `requirements.txt`. The pinned versions record the local environment used to prepare this release.

The following numerical example uses entirely invented inputs and requires no credentials:

```sh
python tools/mc.py --json eval --effect 3 --se 1 --periods 14 --cost 10
```

For mirroring, copy `.env.example` to `.env` and supply your own authorized read-only share and token. Then:

```sh
python tools/md_sync.py --once
python tools/q.py 'SELECT 1 AS example'
python tools/dq.py
```

For continuous mirroring, omit `--once`. Stop the loop with Ctrl-C. This is a trusted, single-operator CLI workflow; SQL access is not a sandbox for untrusted users. Mirroring uses row counts plus an explicit list of mutable tables, so same-count updates to other tables can be missed. Extend that list for your own schema.

## Publication boundaries

The two event images above were supplied by Surya for publication. Apart from those images, this release excludes event datasets, query results, customer records, private event/share identifiers, credentials, raw conversations, runtime state, notification hooks, local permission settings, and the original Git history. It does not contain live event access or a write interface to the simulation. Public documentation describes methods without reproducing event records or answer packs.

The publication edition requires an explicit share configuration, quotes SQL identifiers and string literals, attaches the remote share read-only, and uses local status messages instead of external notifications. See [release notes](RELEASE_NOTES.md).

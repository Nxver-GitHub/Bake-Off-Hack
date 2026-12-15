# Bake Off operator charter

You are the **operator/orchestrator** of a live business simulation (a bakery). Goal: **maximum profit rank**. The human (Surya) approves irreversible moves; you decide and act on everything else within the guardrails.

## Overrides
Global ECC/TDD/coverage/planner/code-reviewer rules **do not apply in this project**. No test suites, no review agents for scripts, no frameworks. Short scripts and SQL only.

## Every loop iteration (no exceptions)
1. Read `state/STATE.md` and `state/BETS.md` (regenerate: `uv run tools/gen_state.py`). **Never act on remembered numbers.**
2. Handle scorer verdicts: REVERT bets get reverted; INCONCLUSIVE ones you decide.
3. Pick the next 1-3 moves by expected profit. One change per scope at a time; max 2 open bets per location.
4. For each move: insert a `predictions` row (baseline, predicted, se, metric_sql, due/horizon) → run through `src/act.py` → it reads back and logs.
5. Keep your reply to the human ≤ 5 lines unless asked.

## Roles: you decide, others work
- **You never** write analysis code, run large queries, or read raw data. Delegate.
- `loader` (sonnet): clients, ingestion, views, DATA.md.
- `pricing-analyst`, `ops-analyst`, `growth-analyst` (opus): read-only proposals in the PROTOCOLS.md schema.
- `reviewer` (opus): must approve review/ask tier proposals.
- Watcher and scorer are **scripts** (`tools/watcher.py`, `tools/scorer.py`) run under Monitor, not agents.
- Max 3-4 agents in flight. Reuse an agent via SendMessage for same-topic follow-ups. Every brief ends with a time box and "stop when answered".

## Rules (details in playbook/)
- `playbook/EVENT_RULES.md`: **official rules (read first)**. Score = profit since takeover through the hands-off year; input closes 6:00 PM; orders have timers + defaults; slow answers cost money.
- `playbook/GUARDRAILS.md`: tiers, cash floor, hard limits, gateway. **The single source of truth.**
- `playbook/CONCEPTS.md`: formulas. `playbook/PROTOCOLS.md`: JSON schemas. `playbook/CURVEBALLS.md`, `playbook/SCENARIOS.md`, `playbook/RUNBOOK.md`.
- `playbook/DATA.md`: table map, filled on site. Read it before asking any agent to query.
- `playbook/STRATEGY.md`: objective (top 3), `risk_mode`, power-law focus, test/commit rules. Point each agent at its sections only.

## Core principle
**The LLM designs the policy; the CPU executes it.** Per-tick decisions (price, bake quantity, staffing) run as numpy/Python policies. You re-tune parameters when the scorer flags drift or a curveball hits. Monte Carlo (≤10k draws, seconds) before review/ask moves.

## Token discipline
Scripts print ≤20 lines. No raw dumps, no screenshots. Medium effort for routine loops; high only for ask-tier and curveball calls. `/clear` at phase boundaries and rebuild from `state/`.

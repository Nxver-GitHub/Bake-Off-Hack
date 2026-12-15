# EVENT RULES (official, from the event app) — overrides any assumption elsewhere

## Verbatim
- One bakery each · No teams.
- 2:00 PM **Play starts**. One game day every **39.5 seconds**.
- 6:00 PM **Input closes**. Unanswered orders keep their defaults.
- Results: scores revealed later (no live leaderboard known).
- **Your score = Profit since takeover**, counted from the day you take over to the end of the **hands-off year**.
- Each **order** comes with your bakery's records in **MotherDuck**. Read them yourself, or let agents read them through the **MotherDuck MCP**.
- The bakery keeps trading while you decide, so **slow answers cost money**.
- Miss the timer and the **default answer is used**.

## Connection (verified 2026-12-11)
- MCP server: `motherduck` (https://api.motherduck.com/mcp, OAuth sign-in via `/mcp`).
- Attach: `ATTACH IF NOT EXISTS 'md:_share/REDACTED' AS bakery;`
- Our team: **`REDACTED_PARTICIPANT_ID`** (`SELECT team FROM bakery.main.lobby;`).
- Read-only share. If the MCP says "can't reach the server": `/mcp` → motherduck → Reconnect (venue Wi-Fi is slow).

## How orders work (from the tour)
- The bakery runs itself; it sends an **order** when it needs a decision. Orders are answered by the **human in the web UI** (click the bake on the counter → order card → pick an option → Answer). Agents do not submit answers.
- An order card has: game date (e.g. "1 MAY 2032"), title, context ("Butter costs went up 20%"), a named advisor and their question, a **timer in real minutes** (seen: 7:58, 9:59, 43:39), and **2-4 multiple-choice options**. Tags seen: Rising, Golden, Dough.
- Example: "Raise the price of croissants?" → Raise by 50¢ / Keep the price / Cheaper butter. Others: "Free cookie with every coffee?", "Open on Sundays?".
- Answered orders "box up and leave". Tickets panel lists open orders, soonest first. The loaf icon opens the most urgent; the **bell holds deadlines and news from the organizers** (check it).
- Organizer (verbal): **agents get 15 minutes to look at the data** before play.

## Fast data path
- `uv run tools/md_sync.py` runs in the background all game (Monitor): mirrors the share to `data/mirror.duckdb` every 60 s (only changed tables), pushes the phone when new tables appear.
- Agents query the mirror with `uv run tools/q.py "SQL"` (local, ms, ≤20 rows, prints data age). Use the motherduck MCP only if the mirror is stale (> 3 min) or md_sync is down.
- Write reusable analysis as SQL in `data/views.sql` so each order reruns it instantly.

## Data is booby-trapped (organizers plant false/garbage data)
Automatic: `tools/dq.py` runs after every sync → `state/DQ.md` (decoy tables, duplicates, negatives, outliers, bad dates, price×qty≠revenue, null-heavy columns, repeated keys). **Read DQ.md before any analysis; never use a flagged table/column unfiltered.**
Judgment rules (scripts can't catch plausible lies):
1. **Two independent sources or it isn't a fact.** E.g. sales total from line items vs daily summary vs cash/ledger. Disagreement > 2% → find out which one is wrong before using either.
2. **Canonical table wins.** If `sales` and `sales_v2`/`sales_backup`/`sales_old` exist, pick the one that reconciles with money (cash, ledger, P&L) and say why in one line.
3. **Domain sanity.** Bakery prices ~$1-15, margins 40-80%, croissant cost < price, staff wages plausible, no 24/7 hours. Out-of-range values are suspect, not insights.
4. **Don't trust labels.** Column names, comments, docs and order-card claims ("butter costs went up 20%") get verified against the data when the data exists.
5. **Look for step changes.** A metric that jumps on one date (units ×10, price ×100 = cents/dollars) is a unit error or planted data until proven otherwise.
6. **Robust stats.** Use medians/trimmed means and dedupe before summing; report how many rows were excluded and why.
7. Every recommendation states the data it relied on and any DQ flags touching it. If a key input is suspect, say so and lower confidence.

## Our workflow per order (replaces the act.py gateway for answering)
1. Human pastes the order card text into the session (title, context, question, options, timer).
2. Operator has an analyst query MotherDuck and estimate, for EACH option, Δprofit through the end of the hands-off year (with se). Use existing views; `mc.py eval` if uncertain.
3. Reply in ≤ 4 lines: **recommended option**, expected Δprofit vs the next best, confidence, one-line reason. Flag if the default is unknown.
4. Human clicks the answer. Operator logs it in `decision_log` (order, options, choice, predicted Δ).
- Answer early: the old setting keeps trading until we answer (~1.5 game days per real minute). Easy orders in < 2 min; use the timer only for genuinely hard ones.
- Watch for traps: cheaper inputs that hurt demand/quality, promos that cannibalize, non-incremental revenue (read the wording literally).

## 15-minute data window (= RUNBOOK phase 1b)
Loader writes `state/BUSINESS.md` (≤ 40 lines): tables + row counts, date range, products with price/cost/units/margin, locations, staff/hours, cost lines, any "orders"/"events"/"news" tables. Then build 3-5 views the per-order analysis will need (daily P&L, per-product margin and volume, price history, weekday pattern).

## What this means for us
1. **Hard cutoff is 6:00 PM, not 7:00.** All T-minus times (GUARDRAILS Endgame) count back from 6:00. 4 h ≈ 365 game days, so 1 real minute ≈ 1.5 game days.
2. **The work is answering orders.** An order = a decision with a timer and a default. Per order: read the default, decide if we can beat it, answer before the timer. If we can't beat the default with evidence, let the default stand (don't burn time).
3. **Speed is money.** Target: answer within ~1 game day (≤ 40 s) for routine orders. Precompute policies (prices, bake quantities, staffing) with scripts so answers are lookups, not fresh analysis. Deep analysis only for big, slow-timer orders.
4. **The hands-off year is scored.** After 6:00 the bakery runs on whatever is in place. So the settings standing at 6:00 must be good for a full unattended year (all seasons): no temporary promos, test prices, markdowns or bake-down left active. This replaces "end inventory worth 0 / bake down".
5. **Data lives in MotherDuck** (organizers' DB, read-only). Our local `data/bakery.duckdb` holds only our own logs/predictions.
6. **No leaderboard known → stay `risk_mode = ev`.**

## Ask at the help desk
- What does an order look like (format, timer length, where the default is shown)? How do we submit an answer (MCP tool, API, UI)?
- During the hands-off year, do our last answers persist, or does everything revert to defaults?
- Is "takeover" day 0 at 2:00 PM? Does the hands-off year start at 6:00 PM?

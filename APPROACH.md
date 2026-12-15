# Approach to the hackathon

**Surya Pugazhenthi — 3rd Place overall**

The goal was to finish with high profit in a bakery simulation. Decisions arrived as timed questions with multiple choices and defaults; the business continued trading while an answer was being considered. The scoring horizon included an unattended period, so decisions had to make sense beyond the next few simulated days.

## Night-before research and `/grill-me` preparation

Preparation began the night before the hackathon. The participant used research skills including `/deep-research` to investigate poker strategies, game theory, and Monte Carlo methods. The research explored how to evaluate uncertain opportunities, manage downside, and think about risk when the objective is a top tournament finish.

The participant then worked through a lengthy interview with Claude using `/grill-me`, challenging assumptions and examining tradeoffs to refine a decision playbook. The process connected the research to practical choices about what evidence to request, how to compare options, and when uncertainty warranted caution.

The preparation also established a division of work: use the model to frame and interpret decisions, and run repeatable numerical calculations directly in Python and SQL on the CPU. The aim was to reduce repeated model inference for computational work. The runtime examples and measurement limits are described below.

## The live workflow

The participant used Fable 5.2 to orchestrate a clean Claude Code session, with MotherDuck as the only loaded MCP integration. Local Python scripts and shell commands complemented the MCP connection. Earlier preparation files contained other possible integrations and workflows; those are not evidence that they were used in the live setup.

1. Read the question, options, default, and deadline literally.
2. Identify the relevant tables and verify units, dates, and accounting definitions.
3. Calculate the expected incremental profit of each option against the current setting or default.
4. Recommend an answer, explain uncertainty, and let the participant make and submit the final decision.
5. Log the recommendation and prediction, then review selected outcomes as more evidence became available.

Specialist analysis tasks helped with data orientation, production planning, and the unattended horizon. Short notes and reusable queries reduced repeated discovery. The implemented workflow was more pragmatic than the original preparation plan: the retained records show manual decision logging and reviews, rather than a populated automatic prediction-scoring system.

## What mattered

**Reason with the model; calculate with code.** The orchestrator framed questions, chose analyses, and interpreted findings. SQL and Python handled aggregation and numerical comparisons. A local mirror reduced dependence on repeated remote queries, while data-age reporting made staleness visible.

This division reserved model inference for reasoning and used CPU computation for repeatable calculations. It was an efficiency choice; no controlled token-cost or latency benchmark was retained. An operations subagent did run a NumPy Monte Carlo analysis with 10,000 demand draws to compare feasible bake quantities. That was numerical decision support, with the participant still submitting final choices.

**Profit over attractive activity metrics.** More orders, clicks, or redemptions do not necessarily mean more profit. Comparisons accounted for ingredient costs, waste, packaging, postage, refunds, fees, and discounts granted to customers who would have bought anyway.

**Treat sell-outs as incomplete demand observations.** If an item sells out, recorded sales only bound demand from below. Production recommendations considered whole-batch sizes, kitchen constraints, substitution, and the cost of leftovers. A full shelf and a sold-out shelf require different interpretations.

**Prefer experiments to intuition.** Randomized treatment and holdout records were particularly useful for loyalty and promotional questions. A loyalty pilot provided evidence for continuation; another product trial did not provide a sufficiently convincing case to change the recipe. Segmented evidence also mattered for checkout and delivery decisions.

**Correct mistakes explicitly.** The live notes record revised conclusions after missed refund records, a rushed targeting recommendation, and a mistaken explanation for a demand increase. Logging predictions made those revisions inspectable and useful for subsequent decisions.

**Keep human judgment in the loop.** The participant submitted the answers, challenged assumptions, and could override recommendations. One expansion recommendation was declined because its downside and operational assumptions were too uncertain.

## Limits of the retrospective

Third place is the participant-reported competition result. The retained local snapshot does not cover the full unattended scoring period, and it cannot isolate each decision's contribution to that rank. Historical before/after comparisons are suggestive; they are not randomized estimates. The code release therefore makes no numerical claim about final profit, attributable uplift, or model superiority.

The preparation included more ambitious automation, statistical scoring, and risk-sizing plans. Those are useful design ideas, but they should not be presented as fully executed features of the competition entry.

## Game theory and poker-inspired preparation

Preparation explored tournament incentives, expected value, exploration versus exploitation, Monte Carlo uncertainty estimates, and fractional Kelly sizing. The poker connection was managing uncertain edges and downside while pursuing a top finish. Monte Carlo is a numerical method, rather than itself a game-theoretic strategy.

The retained runtime evidence supports Monte Carlo production analysis. It does not establish that a Kelly bankroll policy, Thompson-sampling controller, or rank-dependent risk switch governed live decisions. With no live leaderboard, the written default was to use expected value. Those distinctions matter when describing the approach in an interview.

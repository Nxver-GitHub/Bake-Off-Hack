"""Monte Carlo decision helper. Zero LLM tokens; prints <= 6 lines.

  eval   Distribution of a move's total profit impact.
         uv run tools/mc.py eval --effect 12 --se 5 --periods 20 --noise 30 --cost 50
         uv run tools/mc.py eval --data "3.1,-1.2,4.0,2.2" --periods 20   # bootstrap observed per-period deltas
  bandit Which option to test/run next (Thompson sampling on Normal posteriors).
         uv run tools/mc.py bandit --arm p4.00=110,8 --arm p4.50=118,12 --arm p5.00=105,20
  size   Half-Kelly sizing of an investment, capped by cash above the floor.
         uv run tools/mc.py size --edge 0.15 --sd 0.40 --cash 12000 --floor 4000

Decision rule (playbook/STRATEGY.md): reversible moves decide on the MEAN,
irreversible / ask-tier moves decide on P10 (must be > 0).
"""
from __future__ import annotations

import argparse
import json

import numpy as np


def _summary(x: np.ndarray) -> dict:
    p10, p50, p90 = np.percentile(x, [10, 50, 90])
    return {"mean": round(float(x.mean()), 2), "p10": round(float(p10), 2),
            "p50": round(float(p50), 2), "p90": round(float(p90), 2),
            "p_loss": round(float((x < 0).mean()), 3), "draws": int(x.size)}


def cmd_eval(a, rng) -> dict:
    """Total impact = sum over periods of (per-period effect + noise) - cost.
    Parameter uncertainty: effect ~ N(effect, se) once per draw (or bootstrap mean of --data)."""
    if a.data:
        obs = np.array([float(v) for v in a.data.split(",") if v.strip()])
        if obs.size < 3:
            raise SystemExit("MC_ERROR need >= 3 observations in --data")
        idx = rng.integers(0, obs.size, size=(a.draws, obs.size))
        effect = obs[idx].mean(axis=1)                      # bootstrap of the mean
        noise_sd = a.noise if a.noise is not None else float(obs.std(ddof=1))
    else:
        if a.effect is None or a.se is None:
            raise SystemExit("MC_ERROR give --effect and --se, or --data")
        effect = rng.normal(a.effect, a.se, a.draws)
        noise_sd = a.noise or 0.0
    total = effect * a.periods - a.cost
    if noise_sd > 0:                                        # sum of per-period noise
        total = total + rng.normal(0, noise_sd * np.sqrt(a.periods), a.draws)
    out = _summary(total)
    out["verdict_reversible"] = "go" if out["mean"] > 0 else "no"
    out["verdict_irreversible"] = "go" if out["p10"] > 0 else "no"
    return out


def cmd_bandit(a, rng) -> dict:
    names, mus, ses = [], [], []
    for arm in a.arm:
        name, _, rest = arm.partition("=")
        mu, se = (float(v) for v in rest.split(","))
        names.append(name); mus.append(mu); ses.append(max(se, 1e-9))
    draws = rng.normal(np.array(mus), np.array(ses), size=(a.draws, len(names)))
    p_best = np.bincount(draws.argmax(axis=1), minlength=len(names)) / a.draws
    best = int(np.argmax(mus))
    # expected regret of committing now to the arm with best mean (value of more testing)
    regret = float((draws.max(axis=1) - draws[:, best]).mean())
    return {"p_best": {n: round(float(p), 3) for n, p in zip(names, p_best)},
            "thompson_pick": names[int(rng.normal(mus, ses).argmax())],
            "best_mean": names[best], "regret_if_commit_now": round(regret, 2),
            "commit": bool(p_best[best] >= a.commit_at)}


def cmd_size(a, rng) -> dict:
    if a.sd <= 0:
        raise SystemExit("MC_ERROR --sd must be > 0")
    room = max(a.cash - a.floor, 0.0)
    kelly = a.edge / a.sd ** 2                              # continuous Kelly fraction
    frac = max(min(kelly * a.kelly_frac, 1.0), 0.0)
    return {"kelly_full": round(kelly, 3), "fraction_used": round(frac, 3),
            "invest": round(frac * room, 2), "room_above_floor": round(room, 2),
            "note": "edge<=0: do not invest" if a.edge <= 0 else "ok"}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--draws", type=int, default=10_000)
    p.add_argument("--json", action="store_true", help="print one JSON line")
    sub = p.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("eval")
    e.add_argument("--effect", type=float, help="estimated per-period profit delta")
    e.add_argument("--se", type=float, help="standard error of that estimate")
    e.add_argument("--data", help="comma list of observed per-period deltas (bootstrap)")
    e.add_argument("--periods", type=int, default=1, help="periods remaining the move stays on")
    e.add_argument("--noise", type=float, default=None, help="per-period outcome noise sd")
    e.add_argument("--cost", type=float, default=0.0, help="one-off cost of the move")
    b = sub.add_parser("bandit")
    b.add_argument("--arm", action="append", required=True, help="name=mean,se (repeat)")
    b.add_argument("--commit-at", type=float, default=0.90, help="commit when P(best) >= this")
    s = sub.add_parser("size")
    s.add_argument("--edge", type=float, required=True, help="expected return per $ invested")
    s.add_argument("--sd", type=float, required=True, help="sd of return per $")
    s.add_argument("--cash", type=float, required=True)
    s.add_argument("--floor", type=float, required=True, help="cash floor (GUARDRAILS)")
    s.add_argument("--kelly-frac", type=float, default=0.5)
    a = p.parse_args()
    rng = np.random.default_rng(a.seed)
    out = {"eval": cmd_eval, "bandit": cmd_bandit, "size": cmd_size}[a.cmd](a, rng)
    if a.json:
        print(json.dumps(out))
    else:
        for k, v in out.items():
            print(f"{k}: {v}")


if __name__ == "__main__":
    main()

"""Extended Monte Carlo study of staged financing mechanisms for collaborative digital twins.

Mechanisms
  KIA        keep-it-all, everything released at funding close
  AON        all-or-nothing, everything released at funding close if goal met
  VOTE       staged, release on backer vote (no bond)                      (DAICO-like)
  VOTE+B     staged, vote, team posts bond kappa*b with every claim
  EVID       staged, release against recomputable KPI evidence, no bond
  DTVF       staged, recomputable KPI evidence + bond (proposed)
Team types: honest, strategic (cheats iff one-stage gain > 0), naive (always cheats on a failed stage).
Accounting follows TwinVerifiedFinancing: advance a and M milestone budgets b, all equal to 1/(M+1).
"""
import json
from pathlib import Path

import numpy as np

RESULTS = Path(__file__).resolve().parent / "results"

BASE = dict(N=20000, M=4, pi_good=0.6, p_good=0.88, p_bad=0.55, f_mu=-0.05, f_sigma=0.35, gamma=0.5,
            V=3.0, q_vote=0.35, eps_vote=0.10, q_kpi=0.90, eps_kpi=0.03, kappa=0.15, lam=1.0,
            delta=0.2, naive_share=0.0, salvage=0.0)
MECHS = ["KIA", "AON", "VOTE", "VOTE+B", "EVID", "DTVF"]


def sim(mech, P, rng):
    N, M = P["N"], P["M"]
    good = rng.random(N) < P["pi_good"]
    p = np.where(good, P["p_good"], P["p_bad"]) ** (P.get("Mref", M) / M)  # Mref holds overall success fixed
    f = np.exp(rng.normal(P["f_mu"], P["f_sigma"], N))
    dishonest = rng.random(N) < P["delta"]
    naive = dishonest & (rng.random(N) < P["naive_share"])
    strategic = dishonest & ~naive
    U = rng.random((N, M)); W = rng.random((N, M))
    b = 1.0 / (M + 1)
    if mech in ("KIA", "AON"):
        if mech == "KIA":
            started = np.ones(N, bool); scale = np.minimum(f, 1.0); p_eff = p * scale ** P["gamma"]; inv = scale
        else:
            started = f >= 1.0; p_eff = p; inv = started.astype(float)
        ok = np.all(U < p_eff[:, None], axis=1) & started
        released = inv.copy(); refunded = np.zeros(N); fraud = np.zeros(N); wrongful = np.zeros(N, bool)
        completed = ok
    else:
        started = f >= 1.0; inv = started.astype(float)
        evid = mech in ("EVID", "DTVF"); bonded = mech in ("VOTE+B", "DTVF")
        q, eps = (P["q_kpi"], P["eps_kpi"]) if evid else (P["q_vote"], P["eps_vote"])
        kap = P["kappa"] if bonded else 0.0
        strat_cheat = (1 - q) * P["lam"] * b - q * kap * b > 0
        alive = started.copy(); truly = started.copy(); released = np.where(started, b, 0.0)
        fraud = np.zeros(N); wrongful = np.zeros(N, bool)
        for m in range(M):
            succ = U[:, m] < p
            cheat = alive & ~succ & (naive | (strategic & strat_cheat))
            claim_true = alive & succ
            rej_true = claim_true & (W[:, m] < eps)
            caught = cheat & (W[:, m] < q)
            passed_false = cheat & ~caught
            stop = alive & ((~succ & ~cheat) | caught | rej_true)
            wrongful |= rej_true & truly & good
            pay = (claim_true & ~rej_true) | passed_false
            released += np.where(pay, b, 0.0)
            fraud += np.where(passed_false, b, 0.0)
            truly &= ~(alive & ~succ)
            alive &= ~stop
        completed = alive & truly
        refunded = np.where(started, 1.0 - released, 0.0)
    invested = inv.sum()
    lost = ((1 - P["salvage"]) * np.where(started & ~completed, released, 0.0)).sum()
    gs = (good & started)
    return dict(funded=started.mean(), completion=completed.sum() / max(started.sum(), 1),
                loss=lost / invested, fraud=fraud.sum() / invested,
                wrongful=wrongful.sum() / max(gs.sum(), 1),
                theta=(invested - refunded.sum()) / max(completed.sum() * P["V"], 1e-9))


def rep(mech, P, seeds, base_seed=0):
    rows = [sim(mech, P, np.random.default_rng(base_seed + s)) for s in range(seeds)]
    return {k: [float(np.mean([r[k] for r in rows])), float(1.96 * np.std([r[k] for r in rows], ddof=1) / np.sqrt(seeds))] for k in rows[0]}


def inspection_equilibrium(kappa, c_over_b, p_succ, lam=1.0):
    """Mixed equilibrium of the claim-inspection game for one failed stage.
    Team cheats w.p. x, a representative watcher checks each claim w.p. y at cost c and wins kappa*b on a false claim.
    Team indifference: (1-y)*lam - y*kappa = 0 -> y* = lam/(lam+kappa).
    Watcher indifference: phi*kappa*b = c, phi = P(claim false) = (1-p)x / (p + (1-p)x)."""
    phi_max = 1 - p_succ
    phi = c_over_b / kappa if kappa > 0 else np.inf
    if phi >= phi_max:  # checking never pays: no inspection, failed stages always misreported
        return dict(x=1.0, y=0.0, fraud_per_failed=lam)
    x = p_succ / (1 - p_succ) * phi / (1 - phi)
    y = lam / (lam + kappa)
    return dict(x=float(x), y=float(y), fraud_per_failed=float(x * (1 - y)))


if __name__ == "__main__":
    out = {"P": BASE}
    S = 30
    # A. main comparison, three populations
    pops = {"strategic": dict(naive_share=0.0), "mixed": dict(naive_share=0.5), "naive": dict(naive_share=1.0)}
    out["main"] = {pn: {m: rep(m, dict(BASE, **pv), S) for m in MECHS} for pn, pv in pops.items()}
    # B. equal-detection ablation: q common to vote and evidence variants, eps fixed per family
    qs = np.round(np.linspace(0.2, 0.98, 14), 3).tolist(); out["qs"] = qs
    abl = {m: [] for m in ["VOTE", "VOTE+B", "EVID", "DTVF"]}
    for q in qs:
        P = dict(BASE, N=8000, q_vote=q, q_kpi=q, naive_share=0.5)
        for m in abl: abl[m].append(rep(m, P, 8, 100)["loss"][0])
    out["ablation_equal_q"] = abl
    # C. heat map of fraud loss over (q, kappa) for DTVF, strategic and naive populations
    ks = np.round(np.linspace(0, 0.5, 11), 3).tolist(); qg = np.round(np.linspace(0.5, 0.98, 13), 3).tolist()
    out["ks"], out["qg"] = ks, qg
    for pn, ns in (("strategic", 0.0), ("naive", 1.0)):
        H = [[rep("DTVF", dict(BASE, N=6000, q_kpi=q, kappa=k, naive_share=ns), 4, 200)["fraud"][0] for q in qg] for k in ks]
        out[f"heat_{pn}"] = H
    # D. dishonesty sweep
    ds = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]; out["ds"] = ds
    out["delta_sweep"] = {pn: {m: [rep(m, dict(BASE, N=8000, delta=d, naive_share=ns), 6, 300)["loss"][0] for d in ds] for m in ["AON", "VOTE", "VOTE+B", "DTVF"]} for pn, ns in (("strategic", 0.0), ("naive", 1.0))}
    # E. number of milestones
    Ms = [1, 2, 3, 4, 6, 8]; out["Ms"] = Ms
    out["M_sweep"] = {m: [rep(m, dict(BASE, N=8000, M=k, Mref=4, naive_share=0.5), 6, 400)["loss"][0] for k in Ms] for m in ["AON", "VOTE", "DTVF"]}
    # F. salvage value
    sv = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]; out["sv"] = sv
    out["salvage"] = {m: [rep(m, dict(BASE, N=8000, salvage=s, naive_share=0.5), 6, 500)["loss"][0] for s in sv] for m in ["AON", "VOTE", "DTVF"]}
    # G. one-at-a-time sensitivity of the DTVF advantage over VOTE (loss difference), mixed population
    def adv(P):
        return rep("VOTE", P, 6, 600)["loss"][0] - rep("DTVF", P, 6, 600)["loss"][0]
    Pm = dict(BASE, N=8000, naive_share=0.5)
    base_adv = adv(Pm); sens = {}
    ranges = dict(q_vote=(0.1, 0.6), eps_vote=(0.0, 0.2), q_kpi=(0.75, 0.98), eps_kpi=(0.0, 0.08), kappa=(0.05, 0.3),
                  delta=(0.05, 0.4), pi_good=(0.4, 0.8), p_bad=(0.4, 0.7), M=(2, 6), lam=(0.5, 1.0))
    for k, (lo, hi) in ranges.items():
        sens[k] = [adv(dict(Pm, **{k: lo})), adv(dict(Pm, **{k: hi})), lo, hi]
    out["sens_base"], out["sens"] = base_adv, sens
    # H. inspection-game equilibrium (analytic) and its effect on DTVF fraud
    cs = np.round(np.linspace(0.0, 0.2, 41), 4).tolist(); out["cs"] = cs
    p_bar = BASE["pi_good"] * BASE["p_good"] + (1 - BASE["pi_good"]) * BASE["p_bad"]
    out["p_bar"] = p_bar
    out["inspection"] = {str(k): [inspection_equilibrium(k, c, p_bar) for c in cs] for k in [0.05, 0.1, 0.15, 0.25, 0.5]}
    # I. main comparison re-run with detection and false-rejection rates estimated in wp3 pilot/
    cal = dict(q_vote=0.08, eps_vote=0.00225, q_kpi=0.936125, eps_kpi=0.025)
    out["recalibration"] = {name: {m: rep(m, dict(BASE, **par), 10) for m in ("AON", "VOTE", "DTVF")}
                            for name, par in (("calibrated", cal), ("calibrated_tolerant_targets", dict(cal, eps_kpi=0.0)))}
    (RESULTS / "financing.json").write_text(json.dumps(out, indent=1) + "\n")
    for pn in pops:
        print(pn, {m: {k: round(v[0], 3) for k, v in out["main"][pn][m].items()} for m in MECHS})
    print("DTVF advantage over VOTE, base case", round(base_adv, 4))
    for n, r in out["recalibration"].items(): print(n, {m: round(v["loss"][0], 3) for m, v in r.items()})

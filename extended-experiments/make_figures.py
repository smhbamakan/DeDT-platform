"""Figures of the extended experiments. Usage: python make_figures.py [4 5 6 …]  (default: all but 6)"""
import json, sys, numpy as np
from style import *
import financing as mc

HERE = Path(__file__).resolve().parent
EXP = str(HERE / "results") + "/"
REPO = str(HERE.parent) + "/"
ci = lambda a: 1.96 * np.std(a, ddof=1) / np.sqrt(len(a))


def fig4():
    d = json.load(open(EXP + "data_layer.json"))
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.4))
    a = ax[0, 0]
    w = sorted(int(k) for k in d["reduction"]); m = [np.mean(d["reduction"][str(k)]) for k in w]
    a.errorbar(np.array(w) / 1000, m, yerr=[ci(d["reduction"][str(k)]) for k in w], marker="o", color=C[0], capsize=2)
    a.set_xscale("log"); a.set_yscale("log"); a.set_xlabel("window length $w$ (s)"); a.set_ylabel(r"reduction factor $\mathcal{R}(w)$")
    for k, v in zip(w, m):
        if k in (100, 1000, 10000): a.annotate(f"{v:,.0f}×", (k / 1000, v), textcoords="offset points", xytext=(6, 2), fontsize=7)
    panel(a, "a")
    a = ax[0, 1]
    G = json.load(open(REPO + "wp2-big-data-flows/results/anchor-gas.json"))["gasPerAnchor"]
    n = 2.0 ** np.arange(0, 17)
    a.loglog(n, G / n, color=C[0], marker="o", ms=3, label="gas per reading, $G_a/n$")
    a.axvline(379, color=GREY, ls="--", lw=0.8); a.text(410, 3e4, "1-s batch\n(n ≈ 379)", fontsize=6.5, color=GREY)
    a.set_xlabel("readings per batch $n$"); a.set_ylabel("gas per reading")
    a2 = a.twinx(); a2.plot(n, 32 * np.ceil(np.log2(np.maximum(n, 2))), color=C[1], marker="s", ms=3, label="proof size")
    a2.set_ylabel("proof size (bytes)", color=C[1]); a2.grid(False); a2.spines["right"].set_visible(True); a2.tick_params(axis="y", colors=C[1])
    h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels(); a.legend(h1 + h2, l1 + l2, loc="lower left")
    panel(a, "b")
    a = ax[1, 0]
    ks = sorted(float(k) for k in d["detection"]["1"])
    for o, col, lab in (("1", C[0], "first difference"), ("2", C[3], "second difference")):
        f1 = np.array([[r["f1"] for r in d["detection"][o][str(k)]] for k in ks])
        pr = np.array([[r["precision"] for r in d["detection"][o][str(k)]] for k in ks]); rc = np.array([[r["recall"] for r in d["detection"][o][str(k)]] for k in ks])
        mu, e = f1.mean(1), np.array([ci(x) for x in f1])
        a.plot(ks, mu, color=col, marker="o", label=f"F1, {lab}"); a.fill_between(ks, mu - e, mu + e, color=col, alpha=0.18, lw=0)
        if o == "1":
            a.plot(ks, pr.mean(1), color=col, ls="--", lw=1, label="precision (1st)"); a.plot(ks, rc.mean(1), color=col, ls=":", lw=1, label="recall (1st)")
    a.set_xlabel(r"threshold $k$ (EWMA z-score of $\Delta x$)"); a.set_ylabel("score (20 seeds, 95% CI)"); a.set_ylim(0, 1.02); a.legend(loc="lower right", ncol=1)
    panel(a, "c")
    a = ax[1, 1]
    if not (HERE / "results" / "throughput.json").exists():  # machine-dependent, see data_layer.py --throughput
        a.set_visible(False); fig.tight_layout(); save(fig, "data-layer"); return
    th = json.load(open(EXP + "throughput.json")); s = sorted(int(k) for k in th)
    tp = [np.mean([v[0] for v in th[str(k)]]) for k in s]; ip = [np.mean([v[1] for v in th[str(k)]]) for k in s]
    a.errorbar(s, tp, yerr=[np.std([v[0] for v in th[str(k)]], ddof=1) for k in s], color=C[0], marker="o", capsize=2, label="processing capacity")
    a.plot(s, ip, color=C[1], marker="s", label="input rate")
    for x, t, i in zip(s, tp, ip): a.annotate(f"{t / i:.1f}×", (x, t), textcoords="offset points", xytext=(-6, 7), fontsize=6.5)
    a.set_xscale("log", base=2); a.set_xticks(s, [str(x) for x in s]); a.set_xlabel("sensors (6 per robot arm)"); a.set_ylabel("readings per second")
    a.legend(loc="center left"); panel(a, "d")
    fig.tight_layout(); save(fig, "data-layer")


def fig5():
    g1 = json.load(open(REPO + "wp1-dao-collaboration/results/gas.json")); g4 = json.load(open(REPO + "wp4-trust-auditing/results/gas.json"))
    gd = json.load(open(EXP + "gas-dtvf.json"))
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.4))
    a = ax[0, 0]
    k = np.array([r["threshold"] for r in g1["deliver"]]); g = np.array([r["gas"] for r in g1["deliver"]]) / 1e3
    b1, b0 = np.polyfit(k, g, 1); r2 = np.corrcoef(k, g)[0, 1] ** 2
    a.plot(k, g, "o", color=C[0], label="measured"); a.plot(k, b0 + b1 * k, color=GREY, ls="--", label=f"fit {b0:.1f}k + {b1:.2f}k·k ($R^2$={r2:.5f})")
    a.set_xlabel(r"validator signatures $k=\lfloor 2n/3\rfloor+1$"); a.set_ylabel("gas per delivery (×10³)"); a.legend(); panel(a, "a")
    a = ax[0, 1]
    n = np.array([r["signers"] for r in g4["dataAuthenticator"]["submitBatch"]]); gb = np.array([r["gas"] for r in g4["dataAuthenticator"]["submitBatch"]]) / 1e3
    c1, c0 = np.polyfit(n, gb, 1); rr = np.corrcoef(n, gb)[0, 1] ** 2
    xx = np.linspace(1, 64, 100)
    a.plot(n, gb, "o", color=C[1], label="BLS batch, measured")
    a.plot(xx, c0 + c1 * xx, color=C[1], ls="--", label=f"BLS fit {c0:.1f}k + {c1:.2f}k·n ($R^2$={rr:.3f})")
    a.plot(xx, b0 + b1 * xx, color=C[0], ls=":", label=f"ECDSA k-of-n (gateway fit)")
    xc = (c0 - b0) / (b1 - c1); a.axvline(xc, color=GREY, lw=0.7); a.text(xc + 1, 150, f"break-even\nn ≈ {xc:.0f}", fontsize=6.5)
    a.axvspan(32, 64, color="#eeeeee", zorder=0); a.text(48, 470, "beyond 32-signer\nbitmap", ha="center", fontsize=6.3, color=GREY)
    a.set_xlabel("co-signers $n$"); a.set_ylabel("gas (×10³)"); a.legend(loc="upper left", fontsize=6.3); panel(a, "b")
    a = ax[1, 0]
    dd = np.array([r["disclosed"] for r in g4["birthCertificate"]["prove"]]); gp = np.array([r["gas"] for r in g4["birthCertificate"]["prove"]]) / 1e3
    p1, p0 = np.polyfit(dd, gp, 1)
    a.plot(dd, gp, "o-", color=C[2], label=f"proveCertificate ({p0:.1f}k + {p1:.2f}k·|D|)")
    a.axhline(g4["birthCertificate"]["register"] / 1e3, color=C[4], ls="--", label="register commitment")
    a.axhline(g4["birthCertificate"]["rotate"] / 1e3, color=C[5], ls=":", label="rotate after sale")
    a.set_ylim(0, 160); a.set_xlabel("disclosed attributes $|D|$ (of 6)"); a.set_ylabel("gas (×10³)"); a.legend(loc="lower right", fontsize=6.5); panel(a, "c")
    a = ax[1, 1]
    names = {"contributeFirst": "contribute (first)", "contributeRepeat": "contribute (repeat)", "closeFunding": "close funding", "recordVersion": "record KPI evidence",
             "claim": "claim milestone", "resolveUnchallenged": "resolve (no challenge)", "challenge": "challenge", "vote": "vote", "resolveDisputed": "resolve (disputed)",
             "refund": "refund", "depositRevenue": "deposit revenue", "claimRevenue": "claim revenue", "withdraw": "withdraw", "cancelOverdue": "cancel overdue"}
    items = sorted(((gd[k] / 1e3, v) for k, v in names.items()), reverse=False)
    a.barh([v for _, v in items], [g for g, _ in items], color=[C[3] if "claim m" in v or "challenge" == v or "resolve" in v else GREY for _, v in items], height=0.65)
    for i, (g, _) in enumerate(items): a.text(g + 2, i, f"{g:.0f}k", va="center", fontsize=6.3)
    a.set_xlabel("gas (×10³)"); a.tick_params(axis="y", labelsize=6.5); a.grid(axis="y", visible=False); a.set_xlim(0, 190); panel(a, "d")
    fig.tight_layout(); save(fig, "gas")
    return dict(l3=(b0, b1, r2), bls=(c0, c1, rr), cross=xc, sigma=(p0, p1))


def fig6():
    b = json.load(open(REPO + "wp4-trust-auditing/results/bench.json"))  # machine-dependent timings
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(width_ratios=[1.6, 1]))
    a = ax[0]
    rows = [("pairing", b["primitives_ms"]["pairing"]), ("G1 scalar mult", b["primitives_ms"]["G1 scalar mult"]), ("G2 scalar mult", b["primitives_ms"]["G2 scalar mult"]),
            ("IBE encapsulate", b["encryption_ms"]["IBE encrypt"]), ("IBE decapsulate", b["encryption_ms"]["IBE decrypt"]),
            ("ECIES encrypt", b["encryption_ms"]["ECIES encrypt"]), ("ECIES decrypt", b["encryption_ms"]["ECIES decrypt"]),
            ("partial key (1 server)", b["encryption_ms"]["partial key (1 server)"]), ("verify partial key", b["encryption_ms"]["verify partial key"]),
            ("obtain key, t=3", b["encryption_ms"]["obtain key (t = 3, verified)"]), ("BLS sign", b["bls_ms"]["sign"]),
            ("BLS aggregate 8", b["bls_ms"]["aggregate 8 signatures"]), ("BLS verify aggregate", b["bls_ms"]["verify aggregate (dual check)"]),
            ("Σ-proof prove (|D|=0)", b["zkp_ms"]["0"]["prove"]), ("Σ-proof verify (|D|=0)", b["zkp_ms"]["0"]["verify"])]
    cols = [C[0] if "IBE" in r or "pair" in r or "key" in r else C[1] if "ECIES" in r else C[2] if "BLS" in r else C[4] if "Σ" in r else GREY for r, _ in rows]
    a.barh([r for r, _ in rows][::-1], [v for _, v in rows][::-1], color=cols[::-1], height=0.65); a.set_xscale("log")
    for i, (_, v) in enumerate(rows[::-1]): a.text(v * 1.15, i, f"{v:,.1f}", va="center", fontsize=6)
    a.set_xlabel("time (ms, log scale; pure-Python BN254)"); a.tick_params(axis="y", labelsize=6.4); a.grid(axis="y", visible=False); a.set_xlim(0.05, 3e4); panel(a, "a")
    a = ax[1]
    nn = np.array(sorted(int(k) for k in b["dkg_ms"])); tt = np.array([b["dkg_ms"][str(k)]["ms"] / 1000 for k in nn])
    q = np.polyfit(nn, tt, 2); xx = np.linspace(3, 15, 60)
    a.plot(nn, tt, "o", color=C[0], label="measured"); a.plot(xx, np.polyval(q, xx), "--", color=GREY, label="quadratic fit (extrapolated)")
    a.set_xlabel("key servers $n$ ($t=\\lfloor 2n/3\\rfloor+1$)"); a.set_ylabel("DKG time (s, single process)"); a.legend(); panel(a, "b")
    fig.tight_layout(); save(fig, "crypto-timings")


MLAB = {"KIA": "Keep-it-all", "AON": "All-or-nothing", "VOTE": "Vote tranches", "VOTE+B": "Vote + bond", "EVID": "Evidence, no bond", "DTVF": "DTVF"}


def fig7(d):
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.0)); ms = mc.MECHS; x = np.arange(len(ms))
    for a, met, lab, L in zip(ax.flat, ["loss", "completion", "fraud", "wrongful"], ["backer loss (share of capital)", "completion rate", "fraud loss (share of capital)", "good projects wrongly cancelled"], "abcd"):
        for j, (pop, col) in enumerate((("strategic", C[0]), ("naive", C[1]))):
            v = [d["main"][pop][m][met][0] for m in ms]; e = [d["main"][pop][m][met][1] for m in ms]
            a.bar(x + (j - 0.5) * 0.38, v, 0.38, yerr=e, color=col, capsize=1.5, label=f"{pop} cheaters", error_kw=dict(lw=0.7))
        a.set_xticks(x, [MLAB[m] for m in ms], rotation=30, ha="right", fontsize=6.6); a.set_ylabel(lab, fontsize=7.4); a.grid(axis="x", visible=False); panel(a, L)
    ax[0, 0].legend(loc="upper right"); fig.tight_layout(); save(fig, "mechanisms")


def fig8(d):
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    ks, qg = np.array(d["ks"]), np.array(d["qg"])
    vmax = max(np.max(d["heat_strategic"]), np.max(d["heat_naive"]))
    for a, key, L, t in zip(ax, ["heat_strategic", "heat_naive"], "ab", ["strategic cheaters", "naive cheaters"]):
        H = np.array(d[key]) * 100
        im = a.imshow(H, origin="lower", aspect="auto", extent=[qg[0] - 0.02, qg[-1] + 0.02, ks[0] - 0.025, ks[-1] + 0.025], cmap="viridis", vmin=0, vmax=vmax * 100)
        qq = np.linspace(0.5, 0.98, 100); a.plot(qq, (1 - qq) / qq, color="white", lw=1.4, ls="--", label=r"$\kappa=(1-q)/q$")
        a.set_ylim(ks[0] - 0.025, ks[-1] + 0.025); a.set_xlabel("detection probability $q$"); a.grid(False); a.set_title(f"({L}) {t}", loc="left", fontweight="bold")
        a.legend(loc="upper right", labelcolor="white")
    ax[0].set_ylabel(r"bond ratio $\kappa$")
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02); cb.set_label("fraud loss (% of capital)")
    save(fig, "fraud-heatmaps")


def fig9(d):
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.0))
    a = ax[0, 0]
    for m, col, ls in (("VOTE", C[0], "-"), ("VOTE+B", C[0], "--"), ("EVID", C[3], "-"), ("DTVF", C[3], "--")):
        a.plot(d["qs"], d["ablation_equal_q"][m], color=col, ls=ls, marker="o", ms=2.5, label=MLAB[m])
    a.set_xlabel("common detection probability $q$"); a.set_ylabel("backer loss"); a.legend(); panel(a, "a")
    a = ax[0, 1]
    for m, col in (("AON", GREY), ("VOTE", C[0]), ("DTVF", C[3])):
        a.plot(d["ds"], d["delta_sweep"]["strategic"][m], color=col, marker="o", ms=3, label=f"{MLAB[m]}, strategic")
        if m != "AON": a.plot(d["ds"], d["delta_sweep"]["naive"][m], color=col, ls="--", marker="s", ms=3, label=f"{MLAB[m]}, naive")
    a.set_xlabel(r"share of dishonest teams $\delta$"); a.set_ylabel("backer loss"); a.legend(fontsize=6.2, ncol=1); panel(a, "b")
    a = ax[1, 0]
    for m, col in (("AON", GREY), ("VOTE", C[0]), ("DTVF", C[3])): a.plot(d["Ms"], d["M_sweep"][m], color=col, marker="o", label=MLAB[m])
    a.set_xlabel("number of milestones $M$ (overall success held fixed)"); a.set_ylabel("backer loss"); a.legend(); panel(a, "c")
    a = ax[1, 1]
    for m, col in (("AON", GREY), ("VOTE", C[0]), ("DTVF", C[3])): a.plot(d["sv"], d["salvage"][m], color=col, marker="o", label=MLAB[m])
    a.set_xlabel("salvage value of an unfinished twin $s$"); a.set_ylabel("backer loss"); a.legend(); panel(a, "d")
    fig.tight_layout(); save(fig, "robustness")


def fig10(d):
    base = d["sens_base"]; s = d["sens"]
    lab = {"q_vote": r"$q_{\mathrm{vote}}$", "eps_vote": r"$\varepsilon_{\mathrm{vote}}$", "q_kpi": r"$q_{\mathrm{kpi}}$", "eps_kpi": r"$\varepsilon_{\mathrm{kpi}}$",
           "kappa": r"$\kappa$", "delta": r"$\delta$", "pi_good": r"$\pi_g$", "p_bad": r"$p_{\mathrm{bad}}$", "M": "$M$", "lam": r"$\lambda$"}
    order = sorted(s, key=lambda k: abs(s[k][1] - s[k][0]))
    fig, a = plt.subplots(figsize=(4.6, 3.0))
    for i, k in enumerate(order):
        lo, hi, vlo, vhi = s[k]
        a.barh(i, lo - base, left=base, color=C[0], height=0.6); a.barh(i, hi - base, left=base, color=C[1], height=0.6)
        a.text(min(lo, hi) - 0.002, i, f"{vlo:g}", ha="right", va="center", fontsize=6); a.text(max(lo, hi) + 0.002, i, f"{vhi:g}", ha="left", va="center", fontsize=6)
    a.axvline(base, color="black", lw=0.8); a.set_yticks(range(len(order)), [lab[k] for k in order])
    a.set_xlabel("loss reduction of DTVF over vote-gated tranches"); a.grid(axis="y", visible=False)
    a.set_xlim(0, 0.115)
    from matplotlib.patches import Patch
    a.legend(handles=[Patch(color=C[0], label="low value"), Patch(color=C[1], label="high value")], loc="lower right")
    fig.tight_layout(); save(fig, "sensitivity")


def fig11():
    pbar = 0.6 * 0.88 + 0.4 * 0.55
    cs = np.logspace(-5, -0.7, 200)
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9))
    for k, col in zip([0.05, 0.10, 0.15, 0.25, 0.50], [C[0], C[1], C[2], C[3], C[4]]):
        eq = [mc.inspection_equilibrium(k, c, pbar) for c in cs]
        ax[0].loglog(cs, [max(e["x"], 1e-7) for e in eq], color=col, label=f"κ = {k}")
        ax[1].loglog(cs, [max(e["fraud_per_failed"], 1e-7) for e in eq], color=col, label=f"κ = {k}")
    for a in ax:
        a.axvspan(1e-4, 6e-4, color="#dddddd", zorder=0); a.set_xlabel("checking cost relative to tranche, $c/b$")
    ax[0].text(1.2e-4, 3e-1, "3–12 min of\nexpert time,\n€20–30k tranche", fontsize=6, color="#555555")
    ax[0].set_ylabel(r"equilibrium misreporting rate $x^\ast$"); ax[0].set_ylim(1e-4, 1.5); panel(ax[0], "a"); ax[0].legend(fontsize=6.2, loc="lower right")
    ax[1].set_ylabel("expected fraud per failed stage (× $b$)"); ax[1].set_ylim(1e-5, 1.5); panel(ax[1], "b")
    fig.tight_layout(); save(fig, "inspection-game")


def fig12():
    p = json.load(open(REPO + "wp3-ip-nft-fundraising/pilot/pilot-results.json"))
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.9), gridspec_kw=dict(width_ratios=[1.3, 1]))
    a = ax[0]
    short = ["S1 honest team", "S2 false claim at M2", "S3 frivolous challenge", "S4 missed M3 deadline"]
    for j, (s, col) in enumerate(zip(p["scenarios"], C)):
        t = [0] + [e["day"] for e in s["timeline"]]; r = [0] + [e["released"] / 1000 for e in s["timeline"]]
        a.step(t, r, where="post", color=col, label=short[j], ls=["-", "--", "-.", ":"][j], lw=[2.6, 2.0, 1.5, 1.2][j])
        a.plot(t[-1], r[-1], "o", color=col, ms=3)
    a.set_xlabel("day"); a.set_ylabel("cumulative release to team (×10³)"); a.set_xlim(0, 90); a.legend(fontsize=6, loc="upper left"); panel(a, "a")
    a = ax[1]
    names = [s["name"].split(" ")[0] for s in p["scenarios"]]
    team = np.array([s["releasedToTeam"] for s in p["scenarios"]]) / 1e3; ref = np.array([s["refundedToBackers"] for s in p["scenarios"]]) / 1e3
    inc = np.array([s["backerIncome"] for s in p["scenarios"]]) / 1e3; wat = np.array([s["watcher"] for s in p["scenarios"]]) / 1e3
    a.bar(names, team, color=C[0], label="released to team"); a.bar(names, ref, bottom=team, color=C[1], label="refunded to backers")
    a.bar(names, inc, bottom=team + ref, color=C[2], label="backers' income share")
    a.bar(names, wat, bottom=team + ref + inc, color=C[3], label="watcher bond award")
    a.set_ylabel("amount (×10³ units)"); a.legend(fontsize=6, loc="upper right"); a.set_ylim(0, 150); a.grid(axis="x", visible=False); panel(a, "b")
    fig.tight_layout(); save(fig, "pilot")


def fig13():
    cal = json.load(open(REPO + "wp3-ip-nft-fundraising/pilot/calibration.json"))["sensitivity"]
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.8))
    a = ax[0]; x = [r[0] for r in cal["dtvf_cost"]]; y = [r[1] for r in cal["dtvf_cost"]]
    a.plot(x, y, "o-", color=C[3], label="evidence-based review")
    for k, ls in ((0.10, ":"), (0.15, "--"), (0.25, "-.")):
        a.axhline(1 / (1 + k), color=GREY, ls=ls, lw=0.9, label=f"$q^\\ast$ at κ = {k}")
    a.axhline(0.08, color=C[0], lw=1, label="vote-only review (12 min)")
    a.set_xlabel("median minutes to check one claim"); a.set_ylabel("share of false claims rejected"); a.set_ylim(0, 1.03); a.legend(fontsize=6.2, loc="lower left"); panel(a, "a")
    a = ax[1]; t = [r[0] for r in cal["trust"]]
    a.plot(t, [r[1] for r in cal["trust"]], "o-", color=C[0], label="vote-only review"); a.plot(t, [r[2] for r in cal["trust"]], "s-", color=C[3], label="evidence-based review")
    a.set_xlabel("P(non-checker approves a claim)"); a.set_ylabel("share of false claims rejected"); a.set_ylim(0, 1.03); a.legend(fontsize=6.5); panel(a, "b")
    fig.tight_layout(); save(fig, "review-protocol")


if __name__ == "__main__":
    d = json.load(open(EXP + "financing.json"))
    which = sys.argv[1:] or ["4", "5", "7", "8", "9", "10", "11", "12", "13"]  # add 6 for the timing figure
    out = {}
    for w in which:
        r = {"4": fig4, "5": fig5, "6": fig6, "7": lambda: fig7(d), "8": lambda: fig8(d), "9": lambda: fig9(d), "10": lambda: fig10(d),
             "11": fig11, "12": fig12, "13": fig13}[w]()
        if r: out[w] = r
    print(out)

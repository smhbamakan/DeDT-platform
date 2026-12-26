# DTVF simulation (D3.2)

Monte Carlo agent-based comparison of four funding mechanisms for collaborative digital twins:
keep-it-all, all-or-nothing (both with lump-sum release), vote-gated tranches (DAICO-style) and
Digital-Twin-Verified Financing (DTVF). All parameters in `sim.py` are modelling assumptions;
results are simulated, not observed.

```bash
pip install numpy matplotlib
python sim.py    # writes sim.json
python figs.py   # writes fig_sim.png, fig_heat.png, fig_stage.png
```

> **Superseded for the mechanism comparison.** This folder keeps the simulation reported in deliverable D3.2
> (four mechanisms, 20 seeds, tranches of 1/M). The later study in
> [`extended-experiments/`](../../extended-experiments/) uses the accounting of `TwinVerifiedFinancing`
> (an advance plus M budgets of 1/(M + 1)), six mechanisms and 30 seeds. Its loss figures therefore differ:
> 0.262 instead of 0.326 for DTVF, and 0.326 instead of 0.395 for vote-gated tranches.

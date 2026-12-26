# Extended experiments

Multi-seed experiments across the work packages. They extend the single-run results of WP2 and the D3.2 simulation of WP3. All financing results are simulated and rest on the modelling assumptions in `BASE` (`financing.py`).

```bash
pip install -r requirements.txt
python financing.py      # results/financing.json, a few seconds
python data_layer.py     # results/data_layer.json, several minutes
python make_figures.py   # figures/*.png
```

## What each script produces

| Result | Script | Seeds | Output |
|---|---|---|---|
| Six-mechanism comparison (strategic, mixed, naive cheaters) | `financing.py` A | 0–29, 20,000 projects each | `main`, `mechanisms.png` |
| Equal-detection ablation | `financing.py` B | 100–107 | `ablation_equal_q`, `robustness.png` (a) |
| Fraud loss over (q, κ) | `financing.py` C | 200–203 | `heat_*`, `fraud-heatmaps.png` |
| Share of dishonest teams | `financing.py` D | 300–305 | `delta_sweep`, `robustness.png` (b) |
| Number of milestones, overall success held fixed | `financing.py` E | 400–405 | `M_sweep`, `robustness.png` (c) |
| Salvage value | `financing.py` F | 500–505 | `salvage`, `robustness.png` (d) |
| One-at-a-time sensitivity | `financing.py` G | 600–605 | `sens`, `sensitivity.png` |
| Inspection-game equilibrium | `financing.py` H | analytic | `inspection`, `inspection-game.png` |
| Re-run with rates estimated in `wp3-ip-nft-fundraising/pilot/` | `financing.py` I | 0–9 | `recalibration` |
| Anomaly detection, loss, disorder | `data_layer.py` | 1–20 | `detection`, `loss`, `ooo`, `data-layer.png` (c) |
| Data reduction | `data_layer.py` | 1–10 | `reduction`, `data-layer.png` (a) |
| Tamper trials, 200 for each of seven attacks | `data_layer.py` | 2026 | `tamper` |
| Gas of the DTVF operations | `npx hardhat run scripts/gas-dtvf.js` in WP3 | deterministic | `gas-dtvf.json`, `gas.png` (d) |

`gas.png` (a–c), `pilot.png` and `review-protocol.png` read the results stored in WP1, WP3 and WP4.

## Main comparison (strategic cheaters, 30 seeds)

| Mechanism | Completion | Backer loss | Fraud loss | Good projects cancelled |
|---|---:|---:|---:|---:|
| Keep-it-all | 0.307 | 0.673 | 0.0000 | 0.000 |
| All-or-nothing | 0.395 | 0.605 | 0.0000 | 0.000 |
| Vote-gated tranches | 0.259 | 0.326 | 0.0198 | 0.256 |
| Vote-gated tranches + bond | 0.259 | 0.326 | 0.0198 | 0.256 |
| Evidence-based tranches, no bond | 0.349 | 0.267 | 0.0025 | 0.085 |
| **DTVF** (evidence + bond) | 0.349 | 0.262 | 0.0000 | 0.085 |

## Not included: machine-dependent timings

Throughput and cryptographic timings depend on the machine. `python data_layer.py --throughput` and `python -m dedt_trust.bench` (in `wp4-trust-auditing/`) measure them locally; `python make_figures.py 6` plots the latter. The timings stored in WP2 and WP4 come from one machine and will differ elsewhere.

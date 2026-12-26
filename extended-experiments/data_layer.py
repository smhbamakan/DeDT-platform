"""Extended data-layer experiments: multi-seed detection, reduction and tamper trials.

Usage: python data_layer.py [--throughput]
Throughput depends on the machine, so it is measured only on request and written to a separate file."""
import sys, json, time, dataclasses, random, statistics as st
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "wp2-big-data-flows"))
from dedt_flows.pipeline import run, out_of_order_ratio
from dedt_flows.simulator import SimulationConfig, ROBOT_ARM, SensorSpec
from dedt_flows.edge import detection_scores
from dedt_flows.integrity import audit
out = {}
SEEDS = list(range(1, 21))
ks = [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 7.0]
det = {1: {k: [] for k in ks}, 2: {k: [] for k in ks}}
loss, ooo = [], []
t0 = time.time()
for s in SEEDS:
    for order in (1, 2):
        for k in ks:
            r = run(SimulationConfig(duration_s=60, seed=s), detector={"k": k, "order": order})
            d = detection_scores(r.edge.stats.flagged)
            det[order][k].append({x: d[x] for x in ("precision", "recall", "f1")})
            if order == 1 and k == 4.5:
                m = r.metrics(); loss.append(m.get("loss_ratio", None)); ooo.append(out_of_order_ratio(r)); m45 = m
print("detection done", time.time() - t0, flush=True)
out["detection"] = {str(o): {str(k): v for k, v in dd.items()} for o, dd in det.items()}
out["metrics_keys"] = list(m45.keys()); out["ooo"] = ooo; out["loss"] = loss
red = {}
for w in [100, 250, 500, 1000, 2000, 5000, 10000]:
    red[w] = [run(SimulationConfig(duration_s=60, seed=s), window_ms=w).metrics()["reduction_factor"] for s in SEEDS[:10]]
out["reduction"] = red
# tamper with 200 trials per class and batch sizes
res = run(SimulationConfig(duration_s=30, seed=9), batch_readings=512, batch_interval_ms=1000)
anchors = [b.to_anchor(res.cfg.twin) for b in res.builder.batches]
log = [list(b.readings) for b in res.builder.batches]
rng = random.Random(2026); kinds = {}
def check(name, mutate, expect_batch=True, trials=200):
    det_ = loc = 0
    for _ in range(trials):
        k = rng.randrange(len(log))
        tl, an, tgt = mutate([list(b) for b in log], list(anchors), k)
        a = audit(tl, an); det_ += not a.ok
        loc += (a.bad_batches == [tgt]) if expect_batch else (not a.chain_ok)
    kinds[name] = {"trials": trials, "detected": det_ / trials, "localised": loc / trials}
def modify(lg, an, k):
    i = rng.randrange(len(lg[k])); lg[k][i] = dataclasses.replace(lg[k][i], value=lg[k][i].value + 1e-6); return lg, an, k
def delete(lg, an, k):
    del lg[k][rng.randrange(len(lg[k]))]; return lg, an, k
def insert(lg, an, k):
    r = lg[k][rng.randrange(len(lg[k]))]; lg[k].append(dataclasses.replace(r, seq=r.seq + 10**6)); return lg, an, k
def tstamp(lg, an, k):
    i = rng.randrange(len(lg[k])); lg[k][i] = dataclasses.replace(lg[k][i], t_event_ms=lg[k][i].t_event_ms + 1); return lg, an, k
def swap_in(lg, an, k):
    if len(lg[k]) > 1:
        i, j = rng.sample(range(len(lg[k])), 2); lg[k][i], lg[k][j] = lg[k][j], lg[k][i]
    return lg, an, k
def reorder(lg, an, k):
    k = min(k, len(lg) - 2); lg[k], lg[k + 1] = lg[k + 1], lg[k]; an[k], an[k + 1] = an[k + 1], an[k]; return lg, an, k
def drop_batch(lg, an, k):
    k = min(k, len(lg) - 2); del lg[k]; del an[k]; return lg, an, k
check("modify", modify); check("delete", delete); check("insert", insert); check("timestamp", tstamp)
check("swap_within", swap_in); check("swap_batches", reorder, False); check("drop_batch", drop_batch, False)
out["tamper"] = kinds; out["n_batches_tamper"] = len(log)
(HERE / "results" / "data_layer.json").write_text(json.dumps(out, indent=1) + "\n")
print("done", time.time() - t0)
if "--throughput" in sys.argv:
    thr = {}
    for copies in [1, 2, 4, 8, 16]:
        sensors = tuple(SensorSpec(**{**dataclasses.asdict(x), "name": f"{x.name}#{c}"}) for c in range(copies) for x in ROBOT_ARM)
        vals = []
        for rep in range(5):
            r = run(SimulationConfig(duration_s=20, seed=3 + rep, sensors=sensors)); m = r.metrics()
            vals.append((m["throughput_readings_per_s"], m["readings_received"] / 20))
        thr[len(sensors)] = vals
    (HERE / "results" / "throughput.json").write_text(json.dumps(thr, indent=1) + "\n")

# Section VII-D/E (tabular model, weight sensitivity, OCR on the demo bills).
# Run from ai-service/:  .\venv\Scripts\python ..\paper\experiments\model_measurements.py
"""Measurements for the paper. Run with the ai-service venv, cwd = ai-service."""
import sys, os, json, time, itertools, pickle, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from scipy.stats import spearmanr

sys.path.insert(0, os.getcwd())
import explain_tabular as et

OUT = {}
COLS = et.EXPECTED_COLS

def synth(seed, n):
    rng = np.random.RandomState(seed)
    ca = rng.uniform(5000, 500000, n); mc = rng.uniform(10000, 200000, n)
    d = rng.randint(0, 1000, n); hp = rng.randint(0, 2, n); nc = rng.randint(0, 10, n)
    rr = rng.uniform(0, 1, n)
    df = pd.DataFrame(dict(claimed_amount=ca, market_ceiling=mc, days_since_last_claim=d, hospital_type_private=hp,
                           num_claims_12months=nc, hospital_rejection_rate=rr, amount_ceiling_ratio=ca / mc))[COLS]
    p = 1 / (1 + np.exp(-(0.5 * df.amount_ceiling_ratio + 0.3 * df.num_claims_12months + 2.0 * df.hospital_rejection_rate - 4.0)))
    y = rng.binomial(1, p)
    return df, p, y

et.load_model(); et.load_isolation_forest()
xgbm, iso = et._model, et._iso_model

# 1. Held-out behaviour of the supervised model on its own generating process
tr, ptr, ytr = synth(42, 2000)   # same seed/order as train_tabular.py
te, pte, yte = synth(2024, 20000)
OUT["train_fraud_rate"] = float(ytr.mean())
OUT["auc_train_labels"] = float(roc_auc_score(ytr, xgbm.predict_proba(tr)[:, 1]))
pp = xgbm.predict_proba(te)[:, 1]
OUT["auc_test_labels_model"] = float(roc_auc_score(yte, pp))
OUT["auc_test_labels_bayes"] = float(roc_auc_score(yte, pte))
OUT["spearman_model_vs_true_prob"] = float(spearmanr(pp, pte).correlation)
OUT["test_fraud_rate"] = float(yte.mean())

def hybrid(df):
    x = xgbm.predict_proba(df[COLS])[:, 1] * 100
    raw = iso.score_samples(df[COLS])
    a = np.clip((et._ANOMALY_LOW_ANCHOR - raw) / (et._ANOMALY_LOW_ANCHOR - et._ANOMALY_HIGH_ANCHOR) * 100, 0, 100)
    return 0.7 * x + 0.3 * a, x, a

# 2. Probe grid in the operating range of real claims
ratios = [0.5, 1.0, 1.5, 2.0, 3.0]; ceilings = [20000, 50000, 100000]
counts = [0, 1, 2, 4, 6, 8]; rej = [0.0, 0.1, 0.3, 0.5, 0.7]; days = [15, 90, 365, 999]
rows = [dict(claimed_amount=r * c, market_ceiling=c, days_since_last_claim=d, hospital_type_private=1,
             num_claims_12months=k, hospital_rejection_rate=q, amount_ceiling_ratio=r)
        for r, c, k, q, d in itertools.product(ratios, ceilings, counts, rej, days)]
g = pd.DataFrame(rows)
g["hybrid"], g["xgb"], g["anom"] = hybrid(g)
OUT["grid_n"] = len(g)
OUT["grid_hybrid_pct"] = {f"p{q}": round(float(np.percentile(g.hybrid, q)), 1) for q in (5, 25, 50, 75, 90, 95, 99, 100)}
OUT["grid_share_ge60"] = float((g.hybrid >= 60).mean()); OUT["grid_share_ge75"] = float((g.hybrid >= 75).mean())
OUT["grid_anom_pct"] = {f"p{q}": round(float(np.percentile(g.anom, q)), 1) for q in (0, 5, 50, 95, 100)}
for col, key in (("amount_ceiling_ratio", "by_ratio"), ("num_claims_12months", "by_count"),
                 ("hospital_rejection_rate", "by_rejection"), ("days_since_last_claim", "by_days")):
    OUT[key] = {str(k): round(float(v), 1) for k, v in g.groupby(col).hybrid.mean().items()}
    OUT[key + "_xgb"] = {str(k): round(float(v), 1) for k, v in g.groupby(col).xgb.mean().items()}

# 3. Weight sensitivity: tabular from the grid, CV and NLP drawn uniformly, every weighting on a 0.05 simplex grid
rng = np.random.RandomState(7)
tab = g.hybrid.values; cv = rng.uniform(0, 100, len(g)); nlp = rng.uniform(0, 100, len(g))
ref = (0.5 * tab + 0.3 * cv + 0.2 * nlp) >= 75
OUT["sens_ref_flag_rate"] = float(ref.mean())
dis = {}
for i in range(21):
    for j in range(21 - i):
        w = (i / 20, j / 20, (20 - i - j) / 20)
        dis[w] = float((((w[0] * tab + w[1] * cv + w[2] * nlp) >= 75) != ref).mean())
v = np.array(list(dis.values()))
OUT["sens_n_weightings"] = len(v)
OUT["sens_median"] = float(np.median(v)); OUT["sens_mean"] = float(v.mean()); OUT["sens_max"] = float(v.max())
OUT["sens_argmax"] = max(dis, key=dis.get)
OUT["sens_named"] = {n: dis[w] for n, w in {"equal~(0.35,0.35,0.30)": (0.35, 0.35, 0.30), "cv-led(0.30,0.50,0.20)": (0.30, 0.50, 0.20),
                    "tab-heavy(0.70,0.20,0.10)": (0.70, 0.20, 0.10), "nlp-up(0.40,0.30,0.30)": (0.40, 0.30, 0.30),
                    "nlp-drop(0.60,0.40,0.00)": (0.60, 0.40, 0.00)}.items()}
# interior weightings only (every component weight >= 0.10)
vi = np.array([d for w, d in dis.items() if min(w) >= 0.10 - 1e-9])
OUT["sens_interior_n"] = len(vi); OUT["sens_interior_max"] = float(vi.max()); OUT["sens_interior_mean"] = float(vi.mean())

# 4. Latency of the tabular path (hybrid score + SHAP explanation)
f = rows[37]
t0 = time.perf_counter()
for _ in range(200):
    et.get_hybrid_fraud_score(f); et.explain_prediction(f)
OUT["latency_tabular_ms"] = round((time.perf_counter() - t0) / 200 * 1000, 2)

# 5. OCR + bill parsing on the generated demo bills
try:
    from ocr_helper import extract_text_from_image
    from bill_reconciliation import parse_bill, classify_document
    sc = json.load(open("../config/demo_scenarios.json", encoding="utf-8"))
    by = {c["id"]: c for c in sc["claims"]}
    docs = "../notes/demo_documents"; res = []; times = []
    for cid in sorted(os.listdir(docs)):
        p = os.path.join(docs, cid, "1_hospital_bill.png")
        if not os.path.isfile(p) or cid not in by: continue
        c = by[cid]; expect = c.get("pastedAmount") or c.get("billed") or (by[c["reuse"]]["billed"] if c.get("reuse") else None)
        t0 = time.perf_counter(); txt = extract_text_from_image(p); times.append(time.perf_counter() - t0)
        pb = parse_bill(txt); med, _ = classify_document(txt)
        res.append(dict(id=cid, expected=expect, read=pb["total_amount"], ok=(pb["total_amount"] == expect), medical=med,
                        name=pb["patient_name"], adm=str(pb["admission_date"]), chars=len(txt)))
    OUT["ocr_bills"] = res; OUT["ocr_latency_s_mean"] = round(float(np.mean(times)), 2) if times else None
except Exception as e:
    OUT["ocr_error"] = repr(e)

print(json.dumps(OUT, indent=1, default=str))

"""Measure-level re-analysis for the revised manuscript.

Inputs (all already in this repository):
  comparison/solo2_fancam_reanalysis_comparison.xlsx  sheet '마디별'  -> per-measure limb displacement, 3 performances
  solo1/solo1_music_score_bar_map.xlsx, windsor_solo2/windsor_solo2_music_score_bar_map.xlsx, fancam_solo2/fancam_solo2_bar_map.csv -> measure onsets/durations
  */*movement_segments*.csv -> segment-level speed, joint angles, candidate labels (same JSON->segment procedure for all 3 videos)

Design choices (see manuscript, Statistical analysis):
  * the musical measure, not the movement segment, is the unit of analysis (segments are averaged within the measure that contains their midpoint)
  * dependence between neighbouring measures is handled with a moving-block bootstrap (block = 4 measures = one eight-count phrase)
    and, for correlations, with Pyper & Peterman's (1998) effective sample size
  * performance contrasts use linear mixed models with a random intercept for measure (measures are crossed with performances)
Run:  python analysis_revision/reanalysis.py   (writes analysis_revision/results/*.csv and results.json)
"""
import json, pathlib, warnings
import numpy as np, pandas as pd
from scipy import stats
import statsmodels.formula.api as smf
import statsmodels.api as sm

warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]
OUT = R / "analysis_revision" / "results"; OUT.mkdir(parents=True, exist_ok=True)
FPS = 30000 / 1001
RNG = np.random.default_rng(20261210)
B = 10000; BLOCK = 4; MIN_PAIRS = 10
P = {"P1": "Bourmeister / Zakharova", "P2": "Bourne / Winsor 2011", "P3": "Bourne / Westwell 2019 (audience)"}

def section(m): return "A" if m <= 34 else ("B" if m <= 42 else "C")

# ---------- measure table ----------
mb = pd.read_excel(R / "comparison/solo2_fancam_reanalysis_comparison.xlsx", sheet_name="마디별")
d1 = pd.read_excel(R / "solo1/solo1_music_score_bar_map.xlsx", sheet_name=0)["마디 길이(초)"].to_numpy()
d2 = pd.read_excel(R / "windsor_solo2/windsor_solo2_music_score_bar_map.xlsx", sheet_name=0)["마디 길이(초)"].to_numpy()
fb = pd.read_csv(R / "fancam_solo2/fancam_solo2_bar_map.csv")
d3 = fb["마디 길이(초)"].to_numpy()
on = {"P1": pd.read_excel(R / "solo1/solo1_music_score_bar_map.xlsx", sheet_name=0)["solo1 시작(초)"].to_numpy(),
      "P2": pd.read_excel(R / "windsor_solo2/windsor_solo2_music_score_bar_map.xlsx", sheet_name=0)["solo2 시작(초)"].to_numpy(),
      "P3": fb["시작(초)"].to_numpy()}
rows = []
for p, pre, dur in (("P1", "solo1", d1), ("P2", "윈저", d2), ("P3", "직캠", d3)):
    for i, m in enumerate(mb["마디"]):
        n = mb[f"{pre} 프레임쌍"][i]
        rows.append(dict(perf=p, measure=int(m), section=section(m), phrase=(int(m) - 1) // 4 + 1, dur=dur[i], pairs=n,
                         upper=mb[f"{pre} 상지"][i] * FPS, lower=mb[f"{pre} 하지"][i] * FPS))
M = pd.DataFrame(rows)
M["valid"] = M.pairs >= MIN_PAIRS
M["total"] = (M.upper + M.lower) / 2

# ---------- segments -> measures ----------
segf = {"P1": "solo1/solo1_movement_segments_json_based.csv", "P2": "windsor_solo2/windsor_solo2_movement_segments_json_based.csv",
        "P3": "fancam_solo2/fancam_solo2_movement_segments.csv"}
ANG = {"왼쪽 팔꿈치 평균 각도(°)": "l_elbow", "오른쪽 팔꿈치 평균 각도(°)": "r_elbow", "왼쪽 무릎 평균 각도(°)": "l_knee", "오른쪽 무릎 평균 각도(°)": "r_knee"}
S = []
for p, f in segf.items():
    s = pd.read_csv(R / f).rename(columns={"평균 속도(몸통/초)": "speed", "최고 속도(몸통/초)": "peak", "동작 후보": "label", "판정": "status", **ANG})
    s["perf"] = p; s["retained"] = s.status.eq("판정")
    s["label"] = s.label.astype(str).str.replace(r"\s*\(.*\)$", "", regex=True).replace({"미분류": "Unclassified", "Courus": "Couru (pas de bourrée couru)"})
    mid = (s["시작(초)"] + s["종료(초)"]) / 2
    o = on[p]; end = o[-1] + M[(M.perf == p) & (M.measure == 50)].dur.iloc[0]
    s["measure"] = np.where((mid >= o[0]) & (mid < end), np.searchsorted(o, mid, side="right"), 0)
    S.append(s)
S = pd.concat(S, ignore_index=True)
Sin = S[S.measure > 0]
seg_q = Sin.groupby("perf").agg(n=("retained", "size"), retained=("retained", "sum")).assign(pct_uncertain=lambda x: 100 * (1 - x.retained / x.n))
SR = Sin[Sin.retained]
agg = SR.groupby(["perf", "measure"]).agg(seg_speed=("speed", "mean"), seg_n=("speed", "size"), **{v: (v, "mean") for v in ANG.values()}).reset_index()
M = M.merge(agg, on=["perf", "measure"], how="left")
M.to_csv(OUT / "measure_table.csv", index=False)
res = {"segments_in_music": seg_q.reset_index().to_dict("records")}

# ---------- helpers ----------
def block_idx(n):
    k = int(np.ceil(n / BLOCK)); starts = RNG.integers(0, n - BLOCK + 1, size=k)
    return np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]

def boot_ci(stat, n, *arrs):
    v = np.array([stat(*[a[ix] for a in arrs]) for ix in (block_idx(n) for _ in range(B))])
    v = v[np.isfinite(v)]; return np.percentile(v, [2.5, 97.5]).tolist()

def acf1(x): x = x - x.mean(); return float(np.sum(x[1:] * x[:-1]) / np.sum(x * x))

def pyper(x, y, r, maxlag=5):
    n = len(x); x0, y0 = x - x.mean(), y - y.mean()
    s = sum((n - j) / n * (np.sum(x0[j:] * x0[:-j]) / np.sum(x0**2)) * (np.sum(y0[j:] * y0[:-j]) / np.sum(y0**2)) for j in range(1, maxlag + 1))
    neff = min(n, max(3.0, 1 / (1 / n + 2 / n * s)))
    t = r * np.sqrt((neff - 2) / (1 - r**2)); return float(neff), float(2 * stats.t.sf(abs(t), neff - 2))

def corr(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); ok = np.isfinite(x) & np.isfinite(y); x, y = x[ok], y[ok]
    r = stats.pearsonr(x, y)[0]; rho = stats.spearmanr(x, y)[0]; neff, p = pyper(x, y, r)
    ci = boot_ci(lambda a, b: np.corrcoef(a, b)[0, 1], len(x), x, y)
    return dict(n=int(len(x)), r=float(r), rho=float(rho), ci95=ci, n_eff=neff, p_adj=p, p_naive=float(stats.pearsonr(x, y)[1]))

# ---------- 1. reproducibility across performances: measure profiles ----------
W = M[M.valid].pivot(index="measure", columns="perf", values="total")
prof = {}
for a, b in (("P2", "P3"), ("P1", "P2"), ("P1", "P3")):
    w = W[[a, b]].dropna(); prof[f"{a}-{b}"] = corr(w[a], w[b])
for limb in ("upper", "lower"):
    w = M[M.valid].pivot(index="measure", columns="perf", values=limb)[["P2", "P3"]].dropna()
    prof[f"P2-P3_{limb}"] = corr(w.P2, w.P3)
res["profile_correlation"] = prof

# ---------- 2. performance contrasts: LMM, random intercept for measure ----------
L = M[M.valid].melt(id_vars=["perf", "measure", "section", "dur"], value_vars=["upper", "lower"], var_name="limb", value_name="disp")
L["log_disp"] = np.log(L.disp)
lmm = {}
for ref in ("P1", "P2"):
    f = smf.mixedlm(f"log_disp ~ C(perf, Treatment('{ref}')) * limb + C(section)", L, groups=L["measure"]).fit(reml=True)
    lmm[f"ref_{ref}"] = {k: dict(beta=float(f.params[k]), ratio=float(np.exp(f.params[k])), ci95_ratio=np.exp(f.conf_int().loc[k]).tolist(), p=float(f.pvalues[k]))
                         for k in f.params.index if k.startswith("C(perf") or k.startswith("limb") or k.startswith("C(section")}
    lmm[f"ref_{ref}"]["measure_var"] = float(f.cov_re.iloc[0, 0]); lmm[f"ref_{ref}"]["resid_var"] = float(f.scale)
    if ref == "P1": (OUT / "lmm_ref_P1.txt").write_text(str(f.summary()))
res["lmm_displacement"] = lmm

# block-bootstrap ratio of means for paired measures (robustness)
pair = {}
for a, b in (("P2", "P1"), ("P3", "P1"), ("P3", "P2")):
    for limb in ("upper", "lower"):
        w = M[M.valid].pivot(index="measure", columns="perf", values=limb)[[a, b]].dropna()
        x, y = w[a].to_numpy(), w[b].to_numpy()
        pair[f"{a}/{b}_{limb}"] = dict(n=len(x), ratio=float(x.mean() / y.mean()), ci95=boot_ci(lambda u, v: u.mean() / v.mean(), len(x), x, y),
                                      share_measures_higher=float((x > y).mean()))
res["paired_ratio_block_bootstrap"] = pair

# ---------- 3. tempo coupling ----------
tc = {}
for p in P:
    d = M[(M.perf == p)].copy()
    d["dur_within"] = d.dur - d.groupby("section").dur.transform("mean")
    v = d[d.valid]
    tc[p] = dict(frame_total_vs_dur=corr(v.dur, v.total),
                 frame_total_vs_dur_within_section=corr(v.dur_within, v.total - v.groupby("section").total.transform("mean")),
                 segment_speed_vs_dur=corr(d.dur, d.seg_speed),
                 acf1_total=acf1(v.total.to_numpy()), acf1_dur=acf1(v.dur.to_numpy()))
    # section effect with HAC (Newey-West, 4 lags) standard errors
    for col, nm in (("total", "frame"), ("seg_speed", "segment")):
        q = d[d[col].notna() & (d.valid if col == "total" else True)]
        f = smf.ols(f"{col} ~ C(section)", q).fit(cov_type="HAC", cov_kwds={"maxlags": BLOCK})
        tc[p][f"section_{nm}"] = dict(means=q.groupby("section")[col].mean().round(3).to_dict(), n=q.groupby("section")[col].size().to_dict(),
                                      wald_F=float(f.f_test("C(section)[T.B] = 0, C(section)[T.C] = 0").fvalue), wald_p=float(f.f_test("C(section)[T.B] = 0, C(section)[T.C] = 0").pvalue))
res["tempo_coupling"] = tc

# ---------- 4. segment speed & joint angles at measure level (LMM) ----------
ang = {}
for v in ["seg_speed"] + list(ANG.values()):
    q = M[M[v].notna()]
    f = smf.mixedlm(f"{v} ~ C(perf, Treatment('P1'))", q, groups=q["measure"]).fit(reml=True)
    ang[v] = dict(means=q.groupby("perf")[v].mean().round(2).to_dict(), sd=q.groupby("perf")[v].std().round(2).to_dict(), n=q.groupby("perf")[v].size().to_dict(),
                  contrasts={k.split("]")[0].split(".")[-1]: dict(diff=float(f.params[k]), ci95=f.conf_int().loc[k].tolist(), p=float(f.pvalues[k])) for k in f.params.index if k.startswith("C(perf")})
    q2 = q.pivot(index="measure", columns="perf", values=v)[["P2", "P3"]].dropna()
    ang[v]["P2_vs_P3_paired_diff_ci"] = boot_ci(lambda a, b: (a - b).mean(), len(q2), q2.P2.to_numpy(), q2.P3.to_numpy()) if len(q2) > 8 else None
res["measure_level_segment_metrics"] = ang

# ---------- 5. candidate-label distributions (descriptive) ----------
tab = pd.crosstab(SR.label, SR.perf); tab.to_csv(OUT / "label_counts_retained.csv")
def jsd(p, q):
    p, q = p / p.sum(), q / q.sum(); m = (p + q) / 2
    kl = lambda a, b: np.sum(np.where(a > 0, a * np.log2(np.where(a > 0, a, 1) / b), 0)); return float(np.sqrt((kl(p, m) + kl(q, m)) / 2))
labs = sorted(SR.label.unique()); js = {}
for a, b in (("P2", "P3"), ("P1", "P2"), ("P1", "P3")):
    sa, sb = SR[SR.perf == a], SR[SR.perf == b]
    cnt = lambda s: s.label.value_counts().reindex(labs, fill_value=0).to_numpy(float)
    obs = jsd(cnt(sa), cnt(sb)); bs = []
    for _ in range(2000):  # resample 4-measure phrases (clusters) within each performance
        def rs(s):
            ph = ((s.measure - 1) // 4).to_numpy(); u = np.unique(ph); pick = RNG.choice(u, size=len(u))
            return np.concatenate([np.where(ph == k)[0] for k in pick])
        bs.append(jsd(cnt(sa.iloc[rs(sa)]), cnt(sb.iloc[rs(sb)])))
    js[f"{a}-{b}"] = dict(jsd=obs, ci95=np.percentile(bs, [2.5, 97.5]).tolist())
res["label_js_distance"] = js
res["label_counts_retained"] = tab.to_dict()

# ---------- sensitivity: drop P3 measures 39-46 (second dancer crosses the swan, possible identity swaps) ----------
sens = {}
Mx = M[~((M.perf == "P3") & M.measure.between(39, 46))]
Lx = Mx[Mx.valid].melt(id_vars=["perf", "measure", "section"], value_vars=["upper", "lower"], var_name="limb", value_name="disp"); Lx["log_disp"] = np.log(Lx.disp)
f = smf.mixedlm("log_disp ~ C(perf, Treatment('P2')) * limb + C(section)", Lx, groups=Lx["measure"]).fit(reml=True)
for k in ("C(perf, Treatment('P2'))[T.P1]", "C(perf, Treatment('P2'))[T.P3]"):
    sens[k] = dict(ratio=float(np.exp(f.params[k])), ci95_ratio=np.exp(f.conf_int().loc[k]).tolist(), p=float(f.pvalues[k]))
v = Mx[(Mx.perf == "P3") & Mx.valid]; sens["P3_frame_total_vs_dur"] = corr(v.dur, v.total)
w = Mx[Mx.valid].pivot(index="measure", columns="perf", values="total")[["P2", "P3"]].dropna(); sens["P2-P3_profile"] = corr(w.P2, w.P3)
res["sensitivity_P3_without_m39_46"] = sens

# ---------- data quality ----------
res["valid_measures"] = M.groupby("perf").valid.sum().to_dict()
res["section_mean_duration"] = M.groupby(["perf", "section"]).dur.mean().round(2).unstack().to_dict("index")
res["perf_mean_disp"] = {f"{a}_{b}": v for (a, b), v in M[M.valid].groupby("perf")[["upper", "lower", "total"]].agg(["mean", "std"]).round(3).to_dict().items()}
(OUT / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
print(json.dumps(res, indent=1, ensure_ascii=False, default=float))

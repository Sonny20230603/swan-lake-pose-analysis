"""Figures for the revised manuscript (reads analysis_revision/results/measure_table.csv)."""
import pathlib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = pathlib.Path(__file__).resolve().parents[1]; O = R / "analysis_revision" / "results"
M = pd.read_csv(O / "measure_table.csv"); lab = pd.read_csv(O / "label_counts_retained.csv", index_col=0)
C = {"P1": "#2a6f97", "P2": "#c0504d", "P3": "#e9a23b"}
N = {"P1": "P1 Bourmeister (Zakharova)", "P2": "P2 Bourne (Winsor, 2011)", "P3": "P3 Bourne (Westwell, 2019; audience)"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(2, 1, figsize=(7.2, 5.4), sharex=True)
for a in ax:
    a.axvspan(34.5, 42.5, color="#f0f0f0", lw=0); a.axvspan(42.5, 50.5, color="#e2e2e2", lw=0)
for p in C:
    d = M[M.perf == p]; ax[0].plot(d.measure, d.dur, "-o", ms=2.5, lw=1.2, color=C[p], label=N[p])
    v = d.where(d.pairs >= 10); ax[1].plot(v.measure, v.total, "-o", ms=2.5, lw=1.2, color=C[p])
ax[0].set_ylabel("Measure duration (s)"); ax[1].set_ylabel("Limb displacement\n(torso lengths/s)"); ax[1].set_xlabel("Measure")
for x, t in ((17, "A  Moderato assai (p)"), (38.5, "B  (p)"), (46.5, "C  (ff)")): ax[0].text(x, ax[0].get_ylim()[1] * 0.97, t, ha="center", va="top", fontsize=8, color="#555")
ax[0].legend(frameon=False, fontsize=8, loc="lower left"); ax[1].set_xlim(0.5, 50.5)
fig.tight_layout(); fig.savefig(O / "fig2_measure_profiles.png", dpi=300)
fig, a = plt.subplots(figsize=(7.2, 3.2))
sh = lab.div(lab.sum(0), axis=1) * 100; order = sh.mean(1).sort_values(ascending=False).index; sh = sh.loc[order]
x = np.arange(len(order)); w = 0.27
for i, p in enumerate(C): a.bar(x + (i - 1) * w, sh[p], w, color=C[p], label=f"{N[p]} (n={lab[p].sum()})")
a.set_xticks(x); a.set_xticklabels([o.replace(" (pas de bourrée couru)", "") for o in order], rotation=35, ha="right"); a.set_ylabel("% of retained segments")
a.legend(frameon=False, fontsize=7.5); fig.tight_layout(); fig.savefig(O / "fig3_candidate_labels.png", dpi=300)
print("ok")

"""Tahap 4 - uji awal perbandingan metode. Anggaran sama: 20.100 evaluasi untuk AG, HC, dan SA
(Greedy bersifat konstruktif, memakai 1 atau 50 evaluasi penuh saja). 10 seed (0-9)."""
import sys
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from model_uas import MasalahUAS
from ga_uas import PRESET_UTS, PRESET_UAS, jalankan_ga
from baseline import ParameterBaseline, greedy, hill_climbing, simulated_annealing

N_RUN = int(sys.argv[1]) if len(sys.argv) > 1 else 10
m = MasalahUAS(); PB = ParameterBaseline()
METODE = {
    "Greedy (1x bangun)":        lambda s: greedy(m, s, PB),
    "Greedy (terbaik dari 50)":  lambda s: greedy(m, s, ParameterBaseline(greedy_ulang=50)),
    "Hill Climbing":             lambda s: hill_climbing(m, s, PB),
    "Simulated Annealing":       lambda s: simulated_annealing(m, s, PB),
    "AG versi UTS":              lambda s: jalankan_ga(m, PRESET_UTS, s),
    "AG UAS (repair+adaptif)":   lambda s: jalankan_ga(m, PRESET_UAS, s),
}
baris, kurva = [], {}
for nama, f in METODE.items():
    ks = []
    for seed in range(N_RUN):
        h = f(seed)
        baris.append({"metode": nama, "seed": seed, "biaya": h.biaya, "keras": h.keras, "lunak": h.lunak,
                      "n_evaluasi": h.n_evaluasi, "eval_layak_pertama": h.eval_layak_pertama, "waktu": h.waktu})
        ks.append(h.riwayat["biaya_terbaik"])
    if nama.startswith("Greedy"): kurva[nama] = float(np.mean([k[-1] for k in ks]))
    else: kurva[nama] = np.mean(ks, axis=0)
    print("selesai:", nama, flush=True)
df = pd.DataFrame(baris); df.to_csv("hasil/uji_baseline_per_run.csv", index=False)

def ringkas(g):
    ok = g.eval_layak_pertama >= 0
    return pd.Series({"biaya_rata": g.biaya.mean(), "biaya_sd": g.biaya.std(ddof=1), "biaya_min": g.biaya.min(),
                      "biaya_maks": g.biaya.max(), "layak_%": (g.keras == 0).mean() * 100,
                      "evaluasi_terpakai": g.n_evaluasi.mean(),
                      "eval_layak_pertama": g.eval_layak_pertama[ok].mean() if ok.any() else np.nan,
                      "waktu_s": g.waktu.mean()})
rs = df.groupby("metode", sort=False).apply(ringkas).round(2)
rs.to_csv("hasil/uji_baseline_ringkasan.csv"); print(); print(rs.to_string())

ag = df[df.metode == "AG UAS (repair+adaptif)"].sort_values("seed").biaya.values
uji = []
for nama in METODE:
    if nama == "AG UAS (repair+adaptif)": continue
    x = df[df.metode == nama].sort_values("seed").biaya.values
    uji.append({"AG UAS vs": nama, "rata_AG": ag.mean(), "rata_lawan": x.mean(),
                "p_wilcoxon_dua_sisi": stats.wilcoxon(ag, x).pvalue,
                "pemenang": "AG UAS" if ag.mean() < x.mean() else nama})
uji = pd.DataFrame(uji).round(4); uji.to_csv("hasil/uji_baseline_wilcoxon.csv", index=False)
print("\nWilcoxon berpasangan (dua sisi), AG UAS vs lainnya"); print(uji.to_string(index=False))

fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
for nama, k in kurva.items():
    if isinstance(k, float): ax[0].axhline(k, ls="--", lw=1, label=nama + " (hasil akhir)", color="gray" if "1x" in nama else "black")
    else: ax[0].plot((np.arange(len(k)) + 1) * 100, k, label=nama, lw=2 if "UAS" in nama else 1.2)
ax[0].set_yscale("log"); ax[0].set_xlabel("Evaluasi fungsi biaya"); ax[0].set_ylabel(f"Biaya terbaik (rata-rata {N_RUN} run, log)")
ax[0].set_title("Konvergensi per evaluasi"); ax[0].legend(fontsize=7); ax[0].grid(alpha=.3)
urut = list(METODE)
ax[1].boxplot([df[df.metode == n].biaya.clip(upper=200) for n in urut], tick_labels=[str(i + 1) for i in range(len(urut))])
ax[1].set_xlabel("Metode: " + ", ".join(f"{i+1}={n}" for i, n in enumerate(urut)), fontsize=6)
ax[1].set_ylabel("Biaya akhir (dipotong di 200)"); ax[1].set_title("Sebaran hasil akhir"); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig("hasil/uji_baseline_konvergensi.png", dpi=130)

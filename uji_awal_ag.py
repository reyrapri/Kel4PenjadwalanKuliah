"""Tahap 3.4 - uji awal & ablasi: AG UTS vs AG UAS (tiap perbaikan dinyalakan sendiri-sendiri).
Anggaran sama untuk semua varian: populasi 100 x 200 generasi (20.100 evaluasi), 10 seed."""
import sys
import numpy as np, pandas as pd
from model_uas import MasalahUAS
from ga_uas import ParameterUAS, PRESET_UTS, jalankan_ga

N_RUN = int(sys.argv[1]) if len(sys.argv) > 1 else 10
m = MasalahUAS()
VARIAN = {
    "AG UTS (encoding mentah)": PRESET_UTS,
    "opsi (encoding baru saja)": ParameterUAS(),
    "opsi + kelompok-crossover": ParameterUAS(crossover="kelompok"),
    "opsi + mutasi adaptif": ParameterUAS(mutasi_adaptif=True),
    "opsi + random immigrants": ParameterUAS(imigran=0.05),
    "opsi + repair": ParameterUAS(repair=True),
    "opsi + repair + adaptif": ParameterUAS(repair=True, mutasi_adaptif=True),
    "opsi + repair + immigrants": ParameterUAS(repair=True, imigran=0.05),
}
baris, kurva = [], {}
for nama, par in VARIAN.items():
    ks = []
    for seed in range(N_RUN):
        h = jalankan_ga(m, par, seed)
        baris.append({"varian": nama, "seed": seed, "biaya": h.biaya, "keras": h.keras, "lunak": h.lunak,
                      "gen_layak": h.gen_layak_pertama, "eval_layak": h.eval_layak_pertama, "waktu": h.waktu})
        ks.append(h.riwayat["biaya_terbaik"])
    kurva[nama] = np.mean(ks, axis=0)
    print(f"selesai: {nama}", flush=True)
df = pd.DataFrame(baris); df.to_csv("hasil/uji_awal_per_run.csv", index=False)
pd.DataFrame(kurva).to_csv("hasil/uji_awal_kurva.csv", index=False)

def ringkas(g):
    return pd.Series({
        "biaya_rata": g.biaya.mean(), "biaya_sd": g.biaya.std(ddof=1), "biaya_min": g.biaya.min(),
        "layak_%": (g.keras == 0).mean() * 100,
        "gen_layak_rata": g.gen_layak[g.gen_layak >= 0].mean() if (g.gen_layak >= 0).any() else np.nan,
        "waktu_s": g.waktu.mean()})
rs = df.groupby("varian", sort=False).apply(ringkas).round(2)
rs.to_csv("hasil/uji_awal_ringkasan.csv")
print(rs.to_string())

# ---- uji Wilcoxon berpasangan (seed sama), grafik, dan contoh jadwal -------------------------
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ga_uas import PRESET_UAS

def v(n): return df[df.varian == n].sort_values("seed").biaya.values
PASANGAN = [("opsi + repair + adaptif", "AG UTS (encoding mentah)"), ("opsi (encoding baru saja)", "AG UTS (encoding mentah)"),
            ("opsi + mutasi adaptif", "opsi (encoding baru saja)"), ("opsi + repair", "opsi (encoding baru saja)"),
            ("opsi + repair + adaptif", "opsi + repair"), ("opsi + repair + adaptif", "opsi + mutasi adaptif")]
uji = []
for a, b in PASANGAN:
    p = stats.wilcoxon(v(a), v(b), alternative="less").pvalue
    uji.append({"lebih_kecil": a, "dibanding": b, "rata_a": v(a).mean(), "rata_b": v(b).mean(), "p_wilcoxon": p})
uji = pd.DataFrame(uji).round(4); uji.to_csv("hasil/uji_awal_wilcoxon.csv", index=False)
print("\nWilcoxon berpasangan (H1: varian pertama punya biaya lebih kecil)"); print(uji.to_string(index=False))

fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
for c in kurva:
    ax[0].plot(kurva[c], label=c, lw=2.2 if c in ("AG UTS (encoding mentah)", "opsi + repair + adaptif") else 1)
ax[0].set_yscale("log"); ax[0].set_xlabel("Generasi"); ax[0].set_ylabel(f"Biaya terbaik (rata-rata {N_RUN} run, skala log)")
ax[0].set_title("Konvergensi"); ax[0].legend(fontsize=7); ax[0].grid(alpha=.3)
urut = list(df.varian.unique())
ax[1].boxplot([df[df.varian == n].biaya.clip(upper=150) for n in urut], tick_labels=[str(i + 1) for i in range(len(urut))])
ax[1].set_xlabel("Nomor varian (urutan sama dengan tabel ringkasan)"); ax[1].set_ylabel("Biaya akhir (dipotong di 150)")
ax[1].set_title("Sebaran hasil akhir"); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig("hasil/uji_awal_konvergensi.png", dpi=130)

h = jalankan_ga(m, PRESET_UAS, 0)
m.jadwal_df(h.terbaik).to_csv("hasil/contoh_jadwal_terbaik.csv", index=False)
print(f"\ncontoh_jadwal_terbaik.csv: AG UAS seed 0, biaya {h.biaya:.0f}, keras {h.keras}")

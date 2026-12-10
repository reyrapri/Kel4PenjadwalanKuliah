"""Analisis model (Tahap 2): kecepatan, tingkat kesulitan, dan dasar pemilihan bobot fitness."""
import time
import numpy as np
import pandas as pd
from model_uas import MasalahUAS, solusi_acak_layak, KOMPONEN_KERAS, KOMPONEN_LUNAK

m = MasalahUAS()
rng = np.random.default_rng(42)

# 1. kecepatan evaluasi (200 individu)
for enc in ["opsi", "mentah"]:
    pop = m.inisialisasi(rng, 200, enc)
    t = time.perf_counter()
    for _ in range(50): m.evaluasi(pop, enc)
    dt = (time.perf_counter() - t) / 50
    print(f"[kecepatan] encoding {enc:6s}: {dt*1000:6.2f} ms / 200 individu  ({dt/200*1e6:.0f} us/individu)")

# 2. kesulitan: populasi acak murni
print("\n[populasi acak, 2000 individu] rata-rata pelanggaran keras per komponen")
rows = {}
for enc in ["opsi", "mentah"]:
    pop = m.inisialisasi(rng, 2000, enc)
    e = m.evaluasi(pop, enc, rincian=True)
    c = e["komponen"]
    rows[enc] = {k: round(float(c[k].mean()), 2) for k in KOMPONEN_KERAS}
    rows[enc]["TOTAL keras"] = round(float(e["keras"].mean()), 2)
    rows[enc]["% layak"] = round(float((e["keras"] == 0).mean() * 100), 2)
print(pd.DataFrame(rows).to_string())

# 3. dasar bobot: sebaran penalti lunak pada solusi LAYAK (hasil penempatan acak berurutan)
print("\n[solusi layak acak] sebaran komponen lunak (belum dibobot)")
L = []
for _ in range(1000):
    g = solusi_acak_layak(m, rng)
    e = m.evaluasi(g, rincian=True)
    if e["keras"][0] == 0:
        L.append({k: int(e["komponen"][k][0]) for k in KOMPONEN_LUNAK} | {"lunak_berbobot": float(e["lunak"][0])})
dl = pd.DataFrame(L)
print(f"layak: {len(dl)}/1000")
print(dl.describe().loc[["mean", "std", "min", "max"]].round(1).to_string())
mx = dl["lunak_berbobot"].max()
print(f"\nPenalti lunak berbobot maks pada solusi layak = {mx:.0f};  W_KERAS = {m.w_keras:.0f}  (rasio {m.w_keras/mx:.1f}x)")

# 4. kenaikan lunak maksimum yang bisa 'dibeli' oleh melanggar satu kendala keras: batas atas kasar
print("\n[batas atas teoretis penalti lunak berbobot, sangat longgar]")
b = m.bobot
ub = (b["jeda_mhs"] * m.G * m.n_hari * (m.H - 2)
      + b["beban_harian_mhs"] * m.sks.sum()
      + b["jam_sore"] * m.sks.sum()
      + b["hari_dosen"] * m.D * m.n_hari
      + b["preferensi_dosen"] * len(m.pair_sesi))
print(f"batas atas longgar = {ub:.0f} -> jaminan leksikografis ketat butuh W_KERAS > {ub:.0f}; "
      f"praktisnya solusi layak jauh di bawah itu (maks teramati {mx:.0f})")
dl.to_csv("data/sebaran_lunak_acak.csv", index=False)

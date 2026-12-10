"""Tahap 5 - eksperimen terkontrol & perbandingan metode (reprodusibel, bisa dilanjutkan bila terhenti).

Perintah (jalankan satu per satu, atau 'semua'):
  python eksperimen.py screening      # 5.2 grid parameter AG (seed 1000-1004)
  python eksperimen.py final          # 5.3-5.4 konfigurasi terbaik + pembanding, 30 run (seed 0-29)
  python eksperimen.py sensitivitas   # 5.7 pengaruh bobot kendala keras W_KERAS
  python eksperimen.py analisis       # 5.5-5.6 tabel, uji statistik, grafik
  python eksperimen.py semua
Opsi: --proses N  (jumlah proses paralel, default 1)

Anggaran sama untuk semua: 20.100 evaluasi. Pada AG: generasi = 20100 // populasi - 1.
Hasil disimpan di hasil/eksperimen/. Hasil yang sudah ada dilewati (aman dijalankan ulang).
"""
import argparse, itertools, json, os, pickle, time
import numpy as np, pandas as pd

OUT = "hasil/eksperimen"
ANGGARAN = 20100
GRID = {"pop": [25, 50, 100, 200], "pc": [0.6, 0.8, 0.9], "pm": [0.01, 0.05, 0.1],
        "seleksi": ["tournament", "roulette"]}
POP_SPEC = {50, 100, 200}               # populasi 25 = tambahan (pemeriksaan batas), bukan bagian grid tugas
SEED_SCREENING = list(range(1000, 1005))
SEED_FINAL = list(range(30))
SEED_SENS = list(range(10))
W_SENS = [10.0, 100.0, 1000.0, 10000.0]
GRID_LUAS = {"pop": [10, 15, 25], "pc": [0.6], "pm": [0.002, 0.005, 0.01], "seleksi": ["tournament"]}
NAMA_AG_AWAL = "AG UAS awal (Tahap 3)"
NAMA_AG_GRID = "AG UAS terbaik (grid tugas)"
NAMA_AG_BAIK = "AG UAS terbaik (grid diperluas)"
METODE_DASAR = ["Greedy (1x bangun)", "Greedy (terbaik dari 50)", "Hill Climbing", "Simulated Annealing",
                "AG versi UTS", NAMA_AG_AWAL]
METODE_FINAL = METODE_DASAR + [NAMA_AG_GRID, NAMA_AG_BAIK]

_M = {}
def model(w=1000.0):
    from model_uas import MasalahUAS
    if w not in _M: _M[w] = MasalahUAS(w_keras=w)
    return _M[w]

def par_ag(pop, pc, pm, seleksi):
    from ga_uas import ParameterUAS
    return ParameterUAS(ukuran_pop=int(pop), generasi=ANGGARAN // int(pop) - 1, pc=float(pc), pm=float(pm),
                        seleksi=seleksi, repair=True, mutasi_adaptif=True)

def jalankan_metode(nama, seed, cfg=None, w=1000.0):
    from ga_uas import PRESET_UAS, PRESET_UTS, jalankan_ga
    from baseline import ParameterBaseline, greedy, hill_climbing, simulated_annealing
    m = model(w); pb = ParameterBaseline()
    if nama == "Greedy (1x bangun)": return greedy(m, seed, pb)
    if nama == "Greedy (terbaik dari 50)": return greedy(m, seed, ParameterBaseline(greedy_ulang=50))
    if nama == "Hill Climbing": return hill_climbing(m, seed, pb)
    if nama == "Simulated Annealing": return simulated_annealing(m, seed, pb)
    if nama == "AG versi UTS": return jalankan_ga(m, PRESET_UTS, seed)
    if nama == NAMA_AG_AWAL: return jalankan_ga(m, PRESET_UAS, seed)
    if nama in (NAMA_AG_GRID, NAMA_AG_BAIK): return jalankan_ga(m, par_ag(**cfg), seed)
    raise ValueError(nama)

# ----------------------------------------------------------------------------- pekerja
def _kerja(tugas):
    jenis = tugas["jenis"]
    if jenis == "screening":
        c = tugas["cfg"]
        h = jalankan_metode_ag(c, tugas["seed"])
        return {**c, "seed": tugas["seed"], **_baris(h)}, None
    if jenis == "final":
        h = jalankan_metode(tugas["metode"], tugas["seed"], tugas.get("cfg"))
        x = (np.arange(len(h.riwayat["biaya_terbaik"])) + 1) * (tugas["pop"] if tugas["pop"] else 100)
        return {"metode": tugas["metode"], "seed": tugas["seed"], **_baris(h)}, (x, h.riwayat["biaya_terbaik"])
    if jenis == "sens":
        h = jalankan_metode(NAMA_AG_BAIK, tugas["seed"], tugas["cfg"], w=tugas["w"])
        return {"W_KERAS": tugas["w"], "seed": tugas["seed"], **_baris(h),
                "biaya_acuan": 1000.0 * h.keras + h.lunak}, None

def jalankan_metode_ag(cfg, seed):
    from ga_uas import jalankan_ga
    return jalankan_ga(model(), par_ag(**cfg), seed)

def _baris(h):
    return {"biaya": h.biaya, "keras": h.keras, "lunak": h.lunak, "gen_layak": h.gen_layak_pertama,
            "eval_layak": h.eval_layak_pertama, "n_evaluasi": h.n_evaluasi, "waktu": h.waktu}

def _peta(tugas, proses):
    if proses > 1:
        import multiprocessing as mp
        with mp.Pool(proses) as p:
            yield from p.imap_unordered(_kerja, tugas)
    else:
        for t in tugas: yield _kerja(t)

def _tambah_csv(path, baris):
    df = pd.DataFrame([baris]); ada = os.path.exists(path)
    df.to_csv(path, mode="a", header=not ada, index=False)

# ----------------------------------------------------------------------------- 5.2 screening
def screening(proses=1):
    path = f"{OUT}/screening_per_run.csv"
    selesai = set()
    if os.path.exists(path):
        d = pd.read_csv(path); selesai = set(zip(d["pop"], d.pc, d.pm, d.seleksi, d.seed))
    tugas = []
    for pop, pc, pm, sel in itertools.product(*GRID.values()):
        for s in SEED_SCREENING:
            if (pop, pc, pm, sel, s) not in selesai:
                tugas.append({"jenis": "screening", "cfg": dict(pop=pop, pc=pc, pm=pm, seleksi=sel), "seed": s})
    print(f"screening: {len(tugas)} run tersisa", flush=True); t0 = time.time()
    for i, (baris, _) in enumerate(_peta(tugas, proses), 1):
        _tambah_csv(path, baris)
        if i % 20 == 0: print(f"  {i}/{len(tugas)}  ({time.time()-t0:.0f} dtk)", flush=True)
    ringkas_screening()

def perluasan(proses=1):
    """5.2b: perluasan kecil di sekitar optimum yang menempel di batas grid (konfigurasi baru saja)."""
    path = f"{OUT}/perluasan_per_run.csv"
    utama = pd.read_csv(f"{OUT}/screening_per_run.csv"); ada = set(zip(utama["pop"], utama.pc, utama.pm, utama.seleksi))
    selesai = set()
    if os.path.exists(path):
        d = pd.read_csv(path); selesai = set(zip(d["pop"], d.pc, d.pm, d.seleksi, d.seed))
    tugas = []
    for pop, pc, pm, sel in itertools.product(*GRID_LUAS.values()):
        if (pop, pc, pm, sel) in ada: continue                      # sudah ada di grid utama
        for sd in SEED_SCREENING:
            if (pop, pc, pm, sel, sd) not in selesai:
                tugas.append({"jenis": "screening", "cfg": dict(pop=pop, pc=pc, pm=pm, seleksi=sel), "seed": sd})
    print(f"perluasan: {len(tugas)} run tersisa", flush=True)
    for baris, _ in _peta(tugas, proses): _tambah_csv(path, baris)
    ringkas_screening()

def _baca_semua():
    d = pd.read_csv(f"{OUT}/screening_per_run.csv"); d["sumber"] = "grid"
    p = f"{OUT}/perluasan_per_run.csv"
    if os.path.exists(p):
        e = pd.read_csv(p); e["sumber"] = "perluasan"; d = pd.concat([d, e], ignore_index=True)
    return d

def _ringkas(d):
    g = d.groupby(["pop", "pc", "pm", "seleksi"]).agg(
        sumber=("sumber", "first"), n_run=("seed", "count"), biaya_rata=("biaya", "mean"), biaya_sd=("biaya", "std"),
        biaya_min=("biaya", "min"), layak_persen=("keras", lambda x: (x == 0).mean() * 100), waktu_s=("waktu", "mean")).reset_index()
    g = g.sort_values(["biaya_rata", "biaya_sd"]).reset_index(drop=True)
    g.insert(0, "peringkat", np.arange(1, len(g) + 1))
    return g

def ringkas_screening():
    d = _baca_semua()
    g_tugas = _ringkas(d[(d.sumber == "grid") & (d["pop"].isin(POP_SPEC))])        # grid sesuai tugas
    g_luas = _ringkas(d)                                                          # grid + tambahan
    g_tugas.round(3).to_csv(f"{OUT}/screening_ringkasan_grid_tugas.csv", index=False)
    g_luas.round(3).to_csv(f"{OUT}/screening_ringkasan.csv", index=False)
    return g_luas

def konfigurasi_terbaik(mode="diperluas"):
    f = "screening_ringkasan.csv" if mode == "diperluas" else "screening_ringkasan_grid_tugas.csv"
    b = pd.read_csv(f"{OUT}/{f}").iloc[0]
    return dict(pop=int(b["pop"]), pc=float(b["pc"]), pm=float(b["pm"]), seleksi=str(b["seleksi"]))

# ----------------------------------------------------------------------------- 5.3-5.4 final
def daftar_final():
    cg, cb = konfigurasi_terbaik("grid_tugas"), konfigurasi_terbaik("diperluas")
    cfgs = {NAMA_AG_GRID: cg, NAMA_AG_BAIK: cb}
    daftar = list(METODE_DASAR) + ([NAMA_AG_GRID] if cg != cb else []) + [NAMA_AG_BAIK]
    return cfgs, daftar

def final(proses=1):
    cfgs, daftar = daftar_final()
    json.dump({"grid_tugas": cfgs[NAMA_AG_GRID], "diperluas": cfgs[NAMA_AG_BAIK]}, open(f"{OUT}/konfigurasi_terbaik.json", "w"), indent=1)
    print("konfigurasi terbaik:", cfgs, flush=True)
    path_csv, path_pkl = f"{OUT}/final_per_run.csv", f"{OUT}/final_kurva.pkl"
    kurva = pickle.load(open(path_pkl, "rb")) if os.path.exists(path_pkl) else {}
    sudah = set(pd.read_csv(path_csv).metode) if os.path.exists(path_csv) else set()
    for nama in daftar:
        if nama in sudah and nama in kurva: print("lewati (sudah ada):", nama); continue
        cfg = cfgs.get(nama)
        pop = cfg["pop"] if cfg else (100 if nama in ("AG versi UTS", NAMA_AG_AWAL) else None)
        tugas = [{"jenis": "final", "metode": nama, "seed": s, "cfg": cfg, "pop": pop} for s in SEED_FINAL]
        hasil = list(_peta(tugas, proses)); hasil.sort(key=lambda r: r[0]["seed"])
        for baris, _ in hasil: _tambah_csv(path_csv, baris)
        kurva[nama] = {"x": hasil[0][1][0], "Y": np.array([k[1][1] for k in hasil], dtype=object)
                       if nama.startswith("Greedy") else np.array([k[1][1] for k in hasil])}
        pickle.dump(kurva, open(path_pkl, "wb"))
        print(f"selesai: {nama}  (rata-rata biaya {np.mean([r[0]['biaya'] for r in hasil]):.1f})", flush=True)

# ----------------------------------------------------------------------------- 5.7 sensitivitas bobot
def sensitivitas(proses=1):
    cfg = konfigurasi_terbaik("diperluas"); path = f"{OUT}/sensitivitas_W.csv"
    sudah = set(zip(*(pd.read_csv(path)[c] for c in ("W_KERAS", "seed")))) if os.path.exists(path) else set()
    tugas = [{"jenis": "sens", "cfg": cfg, "w": w, "seed": s} for w in W_SENS for s in SEED_SENS if (w, s) not in sudah]
    for baris, _ in _peta(tugas, proses): _tambah_csv(path, baris)
    d = pd.read_csv(path)
    r = d.groupby("W_KERAS").agg(layak_persen=("keras", lambda x: (x == 0).mean() * 100), keras_rata=("keras", "mean"),
                                 lunak_rata=("lunak", "mean"), lunak_sd=("lunak", "std"),
                                 biaya_acuan_rata=("biaya_acuan", "mean"), gen_layak_rata=("gen_layak", lambda x: x[x >= 0].mean())).round(2)
    r.to_csv(f"{OUT}/sensitivitas_W_ringkasan.csv"); print(r.to_string())

# ----------------------------------------------------------------------------- 5.5-5.6 analisis
def holm(p):
    p = np.asarray(p); o = np.argsort(p); n = len(p); adj = np.empty(n); run = 0.0
    for r, i in enumerate(o): run = max(run, (n - r) * p[i]); adj[i] = min(1.0, run)
    return adj

def analisis():
    from scipy import stats
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    g = ringkas_screening(); d = _baca_semua(); dg = d[(d.sumber == "grid") & (d["pop"].isin(POP_SPEC))]
    print("TOP 10 (grid tugas saja):"); print(pd.read_csv(f"{OUT}/screening_ringkasan_grid_tugas.csv").head(10).round(2).to_string(index=False))
    print("\nTOP 10 (grid + tambahan):"); print(g.head(10).round(2).to_string(index=False))
    d = d[d.sumber == "grid"]
    # --- efek marginal tiap faktor (rata-rata atas faktor lain), seluruh grid dan subset grid tugas
    marg = []
    for f in ["pop", "pc", "pm", "seleksi"]:
        for lv, x in d.groupby(f):
            marg.append({"faktor": f, "level": lv, "biaya_rata": x.biaya.mean(), "biaya_median": x.biaya.median(),
                         "layak_persen": (x.keras == 0).mean() * 100, "waktu_s": x.waktu.mean()})
    marg = pd.DataFrame(marg).round(2); marg.to_csv(f"{OUT}/efek_marginal.csv", index=False)
    # --- efek marginal khusus grid tugas (populasi 50/100/200 saja) dan interaksi seleksi x pm
    marg2 = []
    for f_ in ["pop", "pc", "pm", "seleksi"]:
        for lv, x in dg.groupby(f_):
            marg2.append({"faktor": f_, "level": lv, "biaya_rata": x.biaya.mean(), "biaya_median": x.biaya.median(), "waktu_s": x.waktu.mean()})
    marg2 = pd.DataFrame(marg2).round(2); marg2.to_csv(f"{OUT}/efek_marginal_grid_tugas.csv", index=False)
    inter = dg.pivot_table(index="seleksi", columns="pm", values="biaya", aggfunc="mean").round(1)
    inter.to_csv(f"{OUT}/interaksi_seleksi_pm.csv")
    print("\nEfek marginal GRID TUGAS (pop 50/100/200):"); print(marg2.to_string(index=False))
    print("\nInteraksi seleksi x pm (rata-rata biaya, grid tugas):"); print(inter.to_string())
    kw = []
    for f in ["pop", "pc", "pm", "seleksi"]:
        grp = [x.biaya.values for _, x in d.groupby(f)]
        kw.append({"faktor": f, "kruskal_p": stats.kruskal(*grp).pvalue})
    pd.DataFrame(kw).round(6).to_csv(f"{OUT}/uji_faktor_kruskal.csv", index=False)
    print("\nEfek marginal:"); print(marg.to_string(index=False)); print("\nKruskal-Wallis per faktor:"); print(pd.DataFrame(kw).round(5).to_string(index=False))

    # --- heatmap
    fig, ax = plt.subplots(1, 3, figsize=(15, 4))
    for a, (ya, xa, tit, sub) in zip(ax, [("pop", "pm", "Populasi x pm (turnamen)", d[d.seleksi == "tournament"]),
                                          ("pc", "pm", "pc x pm (turnamen)", d[d.seleksi == "tournament"]),
                                          ("pop", "pm", "Populasi x pm (roulette)", d[d.seleksi == "roulette"])]):
        t = sub.pivot_table(index=ya, columns=xa, values="biaya", aggfunc="mean")
        im = a.imshow(t.values, cmap="viridis_r", aspect="auto")
        a.set_xticks(range(len(t.columns))); a.set_xticklabels(t.columns); a.set_yticks(range(len(t.index))); a.set_yticklabels(t.index)
        for i in range(t.shape[0]):
            for j in range(t.shape[1]): a.text(j, i, f"{t.values[i, j]:.0f}", ha="center", va="center", color="w", fontsize=9)
        a.set_xlabel(xa); a.set_ylabel(ya); a.set_title(tit); plt.colorbar(im, ax=a)
    plt.tight_layout(); plt.savefig(f"{OUT}/screening_heatmap.png", dpi=130); plt.close()

    # --- hasil final
    pf = f"{OUT}/final_per_run.csv"
    if os.path.exists(pf):
        f = pd.read_csv(pf); urut = [n for n in METODE_FINAL if n in set(f.metode)]
        def ring(x):
            ok = x.eval_layak >= 0
            return pd.Series({"n_run": len(x), "biaya_rata": x.biaya.mean(), "biaya_sd": x.biaya.std(ddof=1), "biaya_median": x.biaya.median(),
                              "biaya_min": x.biaya.min(), "biaya_maks": x.biaya.max(), "layak_persen": (x.keras == 0).mean() * 100,
                              "evaluasi_terpakai": x.n_evaluasi.mean(), "eval_layak_pertama": x.eval_layak[ok].mean() if ok.any() else np.nan,
                              "waktu_s": x.waktu.mean(), "waktu_sd": x.waktu.std(ddof=1)})
        rs = f.groupby("metode").apply(ring).loc[urut].round(2); rs.to_csv(f"{OUT}/final_ringkasan.csv")
        print("\nHASIL FINAL (30 run):"); print(rs.to_string())
        if NAMA_AG_BAIK in urut:
            ag = f[f.metode == NAMA_AG_BAIK].sort_values("seed").biaya.values; baris = []
            for n in urut:
                if n == NAMA_AG_BAIK: continue
                x = f[f.metode == n].sort_values("seed").biaya.values
                try: p = stats.wilcoxon(ag, x).pvalue
                except ValueError: p = 1.0
                baris.append({"AG terbaik vs": n, "rata_AG": ag.mean(), "rata_lawan": x.mean(), "selisih_rata": ag.mean() - x.mean(),
                              "AG_menang_seed": int((ag < x).sum()), "seri": int((ag == x).sum()), "AG_kalah_seed": int((ag > x).sum()),
                              "p_wilcoxon": p})
            w = pd.DataFrame(baris); w["p_holm"] = holm(w.p_wilcoxon.values)
            w["kesimpulan"] = np.where(w.p_holm < 0.05, np.where(w.selisih_rata < 0, "AG lebih baik (signifikan)", "AG lebih buruk (signifikan)"),
                                       "tidak beda signifikan")
            w.round(5).to_csv(f"{OUT}/final_wilcoxon.csv", index=False)
            print("\nWilcoxon berpasangan (dua sisi), koreksi Holm:"); print(w.round(4).to_string(index=False))
        kv = pickle.load(open(f"{OUT}/final_kurva.pkl", "rb"))
        fig, ax = plt.subplots(1, 3, figsize=(18, 4.8))
        for n in urut:
            if n.startswith("Greedy"): ax[0].axhline(np.mean(kv[n]["Y"][:, -1].astype(float)), ls="--", lw=1, label=n + " (akhir)", color="gray" if "1x" in n else "k")
            else: ax[0].plot(kv[n]["x"], np.mean(kv[n]["Y"].astype(float), axis=0), label=n, lw=2.2 if n == NAMA_AG_BAIK else 1.2)
        ax[0].set_yscale("log"); ax[0].set_xlabel("Evaluasi fungsi biaya"); ax[0].set_ylabel("Biaya terbaik (rata-rata 30 run, log)")
        ax[0].set_title("Konvergensi"); ax[0].legend(fontsize=6.5); ax[0].grid(alpha=.3)
        ax[1].boxplot([f[f.metode == n].biaya.clip(upper=200) for n in urut], tick_labels=[str(i + 1) for i in range(len(urut))])
        ax[1].set_xlabel("Metode: " + ", ".join(f"{i+1}={n}" for i, n in enumerate(urut)), fontsize=5.5); ax[1].set_ylabel("Biaya akhir (dipotong di 200)")
        ax[1].set_title("Sebaran 30 run"); ax[1].grid(alpha=.3)
        for n in urut:
            x = f[f.metode == n]; ax[2].scatter(x.waktu.mean(), x.biaya.mean(), s=60); ax[2].annotate(str(urut.index(n) + 1), (x.waktu.mean(), x.biaya.mean()), xytext=(4, 4), textcoords="offset points")
        ax[2].set_xscale("log"); ax[2].set_yscale("log"); ax[2].set_xlabel("Waktu rata-rata (detik, log)"); ax[2].set_ylabel("Biaya rata-rata (log)")
        ax[2].set_title("Biaya vs waktu komputasi"); ax[2].grid(alpha=.3)
        plt.tight_layout(); plt.savefig(f"{OUT}/final_perbandingan.png", dpi=130); plt.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("perintah", choices=["screening", "perluasan", "final", "sensitivitas", "analisis", "semua"])
    ap.add_argument("--proses", type=int, default=1); a = ap.parse_args(); os.makedirs(OUT, exist_ok=True)
    if a.perintah in ("screening", "semua"): screening(a.proses)
    if a.perintah in ("perluasan", "semua"): perluasan(a.proses)
    if a.perintah in ("final", "semua"): final(a.proses)
    if a.perintah in ("sensitivitas", "semua"): sensitivitas(a.proses)
    if a.perintah in ("analisis", "semua"): analisis()

"""Tes skrip eksperimen & berkas hasil Tahap 5. Jalankan: python test_eksperimen.py"""
import json, os
import numpy as np, pandas as pd
import eksperimen as ek

OUT = ek.OUT


def test_anggaran_evaluasi_sama_untuk_semua_populasi():
    for pop in ek.GRID["pop"] + ek.GRID_LUAS["pop"]:
        p = ek.par_ag(pop, 0.8, 0.05, "tournament")
        terpakai = pop * (p.generasi + 1)
        assert ek.ANGGARAN - pop < terpakai <= ek.ANGGARAN, (pop, terpakai)


def test_holm_contoh_diketahui():
    adj = ek.holm([0.01, 0.04, 0.03])            # urut: 0.01*3=0.03, 0.03*2=0.06, 0.04*1 -> maks berjalan 0.06
    assert np.allclose(adj, [0.03, 0.06, 0.06])
    assert np.all(ek.holm([0.5, 0.9]) <= 1.0)


def test_hasil_screening_lengkap():
    d = pd.read_csv(f"{OUT}/screening_per_run.csv")
    assert len(d) == 4 * 3 * 3 * 2 * len(ek.SEED_SCREENING)                       # 72 konfigurasi x 5 seed
    assert d.groupby(["pop", "pc", "pm", "seleksi"]).seed.nunique().eq(len(ek.SEED_SCREENING)).all()
    assert not d.duplicated(["pop", "pc", "pm", "seleksi", "seed"]).any()
    assert (d.n_evaluasi <= ek.ANGGARAN).all()


def test_hasil_final_lengkap_dan_tidak_melampaui_anggaran():
    f = pd.read_csv(f"{OUT}/final_per_run.csv")
    for n in ek.daftar_final()[1]:
        x = f[f.metode == n]
        assert sorted(x.seed) == ek.SEED_FINAL, n                                   # tepat 30 run, seed 0-29
    ag = f[~f.metode.str.startswith("Greedy")]
    assert (ag.n_evaluasi <= ek.ANGGARAN).all()
    assert f[f.metode == "Hill Climbing"].n_evaluasi.eq(ek.ANGGARAN).all()


def test_hasil_tersimpan_dapat_direproduksi():
    """Jalankan ulang 1 seed dan cocokkan dengan angka yang tersimpan (bukti reprodusibilitas)."""
    f = pd.read_csv(f"{OUT}/final_per_run.csv"); cfgs, _ = ek.daftar_final()
    for nama in [ek.NAMA_AG_BAIK, "Simulated Annealing", "Greedy (terbaik dari 50)"]:
        h = ek.jalankan_metode(nama, 3, cfgs.get(nama))
        tersimpan = f[(f.metode == nama) & (f.seed == 3)].biaya.iloc[0]
        assert abs(h.biaya - tersimpan) < 1e-9, (nama, h.biaya, tersimpan)


def test_konfigurasi_terbaik_konsisten_dengan_ringkasan():
    cfg = json.load(open(f"{OUT}/konfigurasi_terbaik.json"))
    g = pd.read_csv(f"{OUT}/screening_ringkasan.csv"); gt = pd.read_csv(f"{OUT}/screening_ringkasan_grid_tugas.csv")
    assert cfg["diperluas"]["pop"] == g.iloc[0]["pop"] and cfg["grid_tugas"]["pop"] == gt.iloc[0]["pop"]
    assert gt["pop"].isin(ek.POP_SPEC).all()                                        # grid tugas tanpa populasi tambahan
    assert g.biaya_rata.is_monotonic_increasing


if __name__ == "__main__":
    for nama, fn in list(globals().items()):
        if nama.startswith("test_"):
            fn(); print("OK ", nama)

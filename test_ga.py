"""Unit test operator & loop AG. Jalankan: python test_ga.py"""
import numpy as np
from model_uas import MasalahUAS, solusi_acak_layak
from ga_uas import (ParameterUAS, PRESET_UAS, PRESET_UTS, PerbaikKonflik, crossover,
                    mutasi, seleksi_turnamen, seleksi_roulette, jalankan_ga)
M = MasalahUAS()
GS = np.zeros((M.N, M.G), dtype=bool); GS[M.pg_sesi, M.pg_kel] = True


def test_crossover_gen_berasal_dari_orang_tua():
    rng = np.random.default_rng(0)
    A = M.inisialisasi(rng, 40, "opsi"); B = M.inisialisasi(rng, 40, "opsi")
    for jenis in ["onepoint", "uniform", "kelompok"]:
        c1, c2 = crossover(rng, A, B, jenis, 1.0, GS)
        assert np.all((c1 == A) | (c1 == B)) and np.all((c2 == A) | (c2 == B))
        assert np.all((c1 == A) == (c2 == B))          # c2 adalah komplemen c1
    c1, c2 = crossover(rng, A, B, "uniform", 0.0, GS)   # pc = 0 -> anak = orang tua
    assert np.array_equal(c1, A) and np.array_equal(c2, B)


def test_mutasi_tetap_dalam_domain():
    rng = np.random.default_rng(1)
    for enc in ["opsi", "mentah"]:
        pop = M.inisialisasi(rng, 100, enc)
        out = mutasi(rng, pop, 0.5, M.batas_gen(enc))
        assert out.min() >= 0 and np.all(out < M.batas_gen(enc))
    assert np.array_equal(mutasi(rng, pop, 0.0, M.batas_gen("mentah")), pop)


def test_seleksi():
    rng = np.random.default_rng(2)
    biaya = np.arange(100, dtype=float)
    idx = seleksi_turnamen(rng, biaya, 5000, 3)
    assert biaya[idx].mean() < 40                         # condong ke biaya kecil
    f = 1 / (1 + biaya)
    assert len(seleksi_roulette(rng, f, 50)) == 50


def test_repair_menurunkan_pelanggaran_keras_dan_menjaga_domain():
    rng = np.random.default_rng(3)
    perb = PerbaikKonflik(M)
    pop = M.inisialisasi(rng, 30, "opsi")
    sebelum = M.evaluasi(pop)["keras"]
    baru = np.array([perb.perbaiki(g, rng, M.N)[0] for g in pop])
    sesudah = M.evaluasi(baru)["keras"]
    assert sesudah.mean() < 0.5 * sebelum.mean()
    assert np.all(baru >= 0) and np.all(baru < M.batas_gen("opsi"))
    g = solusi_acak_layak(M, rng)                        # jadwal layak tidak diubah
    if M.evaluasi(g)["keras"][0] == 0:
        g2, n = perb.perbaiki(g, rng, M.N)
        assert n == 0 and np.array_equal(g, g2)


def test_ga_elitisme_monoton_dan_reprodusibel():
    par = ParameterUAS(ukuran_pop=30, generasi=25, repair=True, mutasi_adaptif=True)
    a = jalankan_ga(M, par, 7); b = jalankan_ga(M, par, 7)
    assert np.array_equal(a.terbaik, b.terbaik) and a.biaya == b.biaya   # seed sama -> hasil sama
    bt = a.riwayat["biaya_terbaik"]
    assert np.all(np.diff(bt) <= 1e-9)                                   # elitisme: tidak pernah memburuk
    assert a.n_evaluasi == 30 * 26
    # biaya yang dilaporkan konsisten dengan evaluasi ulang kromosom terbaik
    assert abs(M.evaluasi(a.terbaik, a.enc)["biaya"][0] - a.biaya) < 1e-9


def test_ga_menemukan_solusi_layak_dan_semua_seleksi_jalan():
    for sel in ["tournament", "roulette"]:
        for cx in ["onepoint", "uniform", "kelompok"]:
            h = jalankan_ga(M, ParameterUAS(ukuran_pop=40, generasi=60, seleksi=sel, crossover=cx,
                                            repair=True), 1)
            assert h.keras == 0, (sel, cx)


def test_preset_uts_memakai_encoding_mentah():
    assert PRESET_UTS.enc == "mentah" and not PRESET_UTS.repair and not PRESET_UTS.mutasi_adaptif
    h = jalankan_ga(M, ParameterUAS(ukuran_pop=20, generasi=5, enc="mentah"), 0)
    assert h.enc == "mentah"


if __name__ == "__main__":
    for nama, fn in list(globals().items()):
        if nama.startswith("test_"):
            fn(); print("OK ", nama)

"""Unit test metode pembanding. Jalankan: python test_baseline.py"""
import numpy as np
from model_uas import MasalahUAS
from baseline import ParameterBaseline, greedy, hill_climbing, simulated_annealing

M = MasalahUAS()
PAR = ParameterBaseline(anggaran=1500)          # kecil supaya tes cepat
METODE = {"greedy": greedy, "hc": hill_climbing, "sa": simulated_annealing}


def test_reprodusibel_dengan_seed_sama():
    for nama, f in METODE.items():
        a, b, c = f(M, 5, PAR), f(M, 5, PAR), f(M, 6, PAR)
        assert np.array_equal(a.terbaik, b.terbaik) and a.biaya == b.biaya, nama
        assert not np.array_equal(a.terbaik, c.terbaik), nama     # seed lain -> hasil lain


def test_anggaran_tidak_dilampaui_dan_tercatat():
    for nama in ["hc", "sa"]:
        h = METODE[nama](M, 1, PAR)
        assert h.n_evaluasi == PAR.anggaran, (nama, h.n_evaluasi)    # terpakai tepat sebesar anggaran
    p2 = ParameterBaseline(anggaran=301)
    for nama in ["hc", "sa"]:
        assert METODE[nama](M, 2, p2).n_evaluasi == 301
    g = greedy(M, 1, ParameterBaseline(greedy_ulang=7))
    assert g.n_evaluasi == 7                                        # 1 evaluasi penuh per jadwal greedy
    assert g.riwayat["n_kandidat"][0] > 0


def test_gen_dalam_domain_dan_biaya_konsisten():
    for nama, f in METODE.items():
        h = f(M, 3, PAR)
        assert h.terbaik.shape == (M.N,) and h.enc == "opsi"
        assert np.all(h.terbaik >= 0) and np.all(h.terbaik < M.n_opsi)
        e = M.evaluasi(h.terbaik)                                   # evaluasi ulang = angka yang dilaporkan
        assert abs(e["biaya"][0] - h.biaya) < 1e-9 and e["keras"][0] == h.keras, nama


def test_riwayat_tidak_pernah_memburuk_dan_berujung_di_biaya_akhir():
    for nama in ["hc", "sa"]:
        r = METODE[nama](M, 4, PAR).riwayat["biaya_terbaik"]
        assert np.all(np.diff(r) <= 1e-9) and r[-1] == METODE[nama](M, 4, PAR).biaya


def test_greedy_menghasilkan_solusi_lengkap_dan_layak():
    for seed in range(5):
        h = greedy(M, seed)
        assert len(h.terbaik) == M.N                                # semua sesi terisi
        assert h.keras == 0, seed                                   # dan tanpa pelanggaran keras
        df = M.jadwal_df(h.terbaik)
        assert len(df) == M.N and df["ID"].is_unique
        assert h.eval_layak_pertama == 1


def test_eval_layak_pertama_konsisten():
    h = hill_climbing(M, 0, ParameterBaseline(anggaran=6000))
    if h.keras == 0:
        assert 1 <= h.eval_layak_pertama <= h.n_evaluasi
    else:
        assert h.eval_layak_pertama == -1


if __name__ == "__main__":
    for nama, fn in list(globals().items()):
        if nama.startswith("test_"):
            fn(); print("OK ", nama)

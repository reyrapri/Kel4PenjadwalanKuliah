"""Unit test model UAS. Jalankan:  python -m pytest -q test_uas.py   (atau python test_uas.py)"""
import numpy as np
from model_uas import (MasalahUAS, verifikasi, solusi_acak_layak,
                       KOMPONEN_KERAS, KOMPONEN_LUNAK)

M = MasalahUAS()


def _cocok(enc, n, seed):
    rng = np.random.default_rng(seed)
    pop = M.inisialisasi(rng, n, enc)
    start, ruang = M.dekode(pop, enc)
    vek = M.evaluasi_slot(start, ruang)
    for p in range(n):
        ref = verifikasi(M, start[p], ruang[p])
        for k in KOMPONEN_KERAS + KOMPONEN_LUNAK:
            assert vek[k][p] == ref[k], (enc, k, p, vek[k][p], ref[k])


def test_ukuran_data():
    assert (M.N, M.D, M.R, M.G) == (61, 22, 11, 13)
    assert M.S == 60 and M.sks.sum() == 176


def test_vektor_sama_dengan_oracle_opsi():
    _cocok("opsi", 150, 1)


def test_vektor_sama_dengan_oracle_mentah():
    _cocok("mentah", 150, 2)       # termasuk pelanggaran batas hari/kapasitas/tipe/slot terlarang


def test_encoding_opsi_memenuhi_kendala_struktural():
    pop = M.inisialisasi(np.random.default_rng(3), 300, "opsi")
    c = M.evaluasi(pop, "opsi", rincian=True)["komponen"]
    for k in ["batas_hari", "slot_terlarang", "kapasitas", "tipe_ruang"]:
        assert c[k].sum() == 0, k


def test_deteksi_bentrok_dosen_ruang_kelompok():
    rng = np.random.default_rng(4)
    g = solusi_acak_layak(M, rng)
    s, r = M.dekode(g)
    s, r = s[0].copy(), r[0].copy()
    assert M.evaluasi_slot(s[None], r[None])["dosen"][0] == 0
    # paksa sesi 0 dan sesi lain dengan dosen/ruang/kelompok sama pada slot sama
    j = next(i for i in range(1, M.N) if set(M.sesi[i]["dosen"]) & set(M.sesi[0]["dosen"]))
    s2, r2 = s.copy(), r.copy(); s2[j] = s2[0]
    assert M.evaluasi_slot(s2[None], r2[None])["dosen"][0] >= 1
    r3 = r.copy(); s3 = s.copy(); s3[1] = s3[0]; r3[1] = r3[0]
    assert M.evaluasi_slot(s3[None], r3[None])["ruang"][0] >= 1


def test_batas_hari_dan_jumat_terlarang():
    s = np.zeros(M.N, dtype=int); r = np.zeros(M.N, dtype=int)
    i3 = int(np.where(M.sks == 3)[0][0])
    s[i3] = 10                                   # slot 10 + 3 SKS > 12 -> lewat batas hari
    assert M.evaluasi_slot(s[None], r[None])["batas_hari"][0] >= 1
    s[i3] = 4 * 12 + 5                           # Jumat 11.10 + 3 SKS -> menimpa Jumat 12.00
    assert M.evaluasi_slot(s[None], r[None])["slot_terlarang"][0] >= 1


def test_ada_solusi_layak_dan_bobot_keras_mendominasi():
    rng = np.random.default_rng(5)
    layak = []
    for _ in range(200):
        g = solusi_acak_layak(M, rng)
        e = M.evaluasi(g)
        if e["keras"][0] == 0: layak.append(e["lunak"][0])
    assert len(layak) > 0, "tidak ada solusi layak ditemukan"
    # satu pelanggaran keras harus lebih mahal daripada penalti lunak terburuk solusi layak
    assert M.w_keras > max(layak)
    # fitness: layak tanpa lunak = 1, lebih banyak pelanggaran -> fitness lebih kecil
    f = M.fitness(np.stack([solusi_acak_layak(M, rng) for _ in range(5)]))
    assert np.all((f > 0) & (f <= 1))


def test_preferensi_dosen_berfungsi():
    from data_uas import muat_data
    d = muat_data(); d["preferensi"] = {"Widiatry": {0, 1, 2, 3, 4}}   # menghindari semua hari
    m2 = MasalahUAS(d)
    g = solusi_acak_layak(m2, np.random.default_rng(6))
    n_sesi_widiatry = sum("Widiatry" in s["dosen"] for s in m2.sesi)
    assert m2.evaluasi(g, rincian=True)["komponen"]["preferensi_dosen"][0] == n_sesi_widiatry


if __name__ == "__main__":
    for nama, fn in list(globals().items()):
        if nama.startswith("test_"):
            fn(); print("OK ", nama)

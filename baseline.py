"""Metode pembanding (Tahap 4): Greedy, Hill Climbing, Simulated Annealing.

Semua memakai MasalahUAS yang sama, encoding 'opsi', fungsi biaya/fitness yang sama dengan AG.
Tetangga = ubah SATU gen ke opsi valid lain. Hill Climbing dan SA memakai anggaran evaluasi sama dengan
AG (populasi 100 x 201 evaluasi = 20.100). Greedy bersifat konstruktif: ia memakai sangat sedikit
evaluasi penuh (1 per jadwal yang dibangun); jumlah kandidat yang diperiksa dilaporkan terpisah.
Antarmuka dan keluaran sama dengan jalankan_ga (HasilRun), sehingga mudah dibandingkan.
"""
import time
from dataclasses import dataclass
import numpy as np
from model_uas import MasalahUAS
from ga_uas import HasilRun, PerbaikKonflik

ANGGARAN_STANDAR = 100 * 201        # = ukuran_pop x (generasi + 1) pada AG standar


@dataclass
class ParameterBaseline:
    anggaran: int = ANGGARAN_STANDAR
    catat_tiap: int = 100           # riwayat dicatat tiap 100 evaluasi (sejajar 1 generasi AG)
    hc_kesabaran: int = None        # HC: restart acak bila tak membaik sebanyak ini (None = tanpa restart; hasil pilot terbaik)
    sa_T0: float = 100.0            # suhu awal
    sa_Tend: float = 0.2            # suhu akhir (pendinginan geometrik sepanjang anggaran); T0,Tend dipilih dari pilot
    greedy_ulang: int = 1           # banyak jadwal greedy yang dibangun (ambil terbaik)
    greedy_noise_urutan: float = 0.5  # keacakan urutan sesi pada pembangunan ke-2 dst.


def _hasil(m, seed, g, biaya, keras, lunak, gen_layak, eval_layak, n_eval, t0, riw, extra=None):
    r = {"biaya_terbaik": np.array(riw, dtype=float)}
    if extra: r.update(extra)
    return HasilRun(seed, g, "opsi", float(biaya), int(keras), float(lunak), 1.0 / (1.0 + biaya),
                    gen_layak, eval_layak, n_eval, time.perf_counter() - t0, r)


class _Penilai:
    """Evaluasi satu jadwal (start, ruang) -> (biaya, keras, lunak), dengan penghitung evaluasi."""
    def __init__(self, m):
        self.m, self.n = m, 0

    def __call__(self, start, ruang):
        self.n += 1
        r = self.m.ringkas(self.m.evaluasi_slot(start[None, :], ruang[None, :]))
        return float(r["biaya"][0]), int(r["keras"][0]), float(r["lunak"][0])


def _tetangga(m, rng, g):
    """Pilih gen acak dan opsi baru yang berbeda dari opsi sekarang."""
    i = int(rng.integers(m.N))
    r = int(rng.integers(m.n_opsi[i] - 1))
    if r >= g[i]: r += 1
    return i, r


# --------------------------------------------------------------------------- Hill Climbing
def hill_climbing(m: MasalahUAS, seed: int, par: ParameterBaseline = None) -> HasilRun:
    par = par or ParameterBaseline()
    rng = np.random.default_rng(seed); t0 = time.perf_counter()
    nilai = _Penilai(m); idx = np.arange(m.N)

    def awal():
        g = m.inisialisasi(rng, 1)[0]
        return g, m.OPS_START[idx, g].copy(), m.OPS_RUANG[idx, g].copy()

    g, st, rm = awal(); cur = nilai(st, rm)
    best, g_best = cur, g.copy()
    riw, gen_layak, eval_layak = [], -1, -1
    tanpa_baik = 0
    while True:
        if gen_layak < 0 and best[1] == 0: gen_layak, eval_layak = len(riw), nilai.n
        if nilai.n % par.catat_tiap == 0 or nilai.n >= par.anggaran: riw.append(best[0])
        if nilai.n >= par.anggaran: break
        if par.hc_kesabaran and tanpa_baik >= par.hc_kesabaran:        # restart acak
            g, st, rm = awal(); cur = nilai(st, rm); tanpa_baik = 0
            if cur[0] < best[0]: best, g_best = cur, g.copy()
            continue
        i, c = _tetangga(m, rng, g)
        lama = (st[i], rm[i]); st[i], rm[i] = m.OPS_START[i, c], m.OPS_RUANG[i, c]
        cand = nilai(st, rm)
        if cand[0] <= cur[0]:                                          # terima yang sama/lebih baik
            tanpa_baik = 0 if cand[0] < cur[0] else tanpa_baik + 1
            g[i], cur = c, cand
            if cur[0] < best[0]: best, g_best = cur, g.copy()
        else:
            st[i], rm[i] = lama; tanpa_baik += 1
    return _hasil(m, seed, g_best, *best, gen_layak, eval_layak, nilai.n, t0, riw)


# --------------------------------------------------------------------------- Simulated Annealing
def simulated_annealing(m: MasalahUAS, seed: int, par: ParameterBaseline = None) -> HasilRun:
    par = par or ParameterBaseline()
    rng = np.random.default_rng(seed); t0 = time.perf_counter()
    nilai = _Penilai(m); idx = np.arange(m.N)
    g = m.inisialisasi(rng, 1)[0]
    st, rm = m.OPS_START[idx, g].copy(), m.OPS_RUANG[idx, g].copy()
    cur = nilai(st, rm); best, g_best = cur, g.copy()
    riw, gen_layak, eval_layak = [], -1, -1
    rasio = par.sa_Tend / par.sa_T0
    while True:
        if gen_layak < 0 and best[1] == 0: gen_layak, eval_layak = len(riw), nilai.n
        if nilai.n % par.catat_tiap == 0 or nilai.n >= par.anggaran: riw.append(best[0])
        if nilai.n >= par.anggaran: break
        T = par.sa_T0 * rasio ** (nilai.n / (par.anggaran - 1))
        i, c = _tetangga(m, rng, g)
        lama = (st[i], rm[i]); st[i], rm[i] = m.OPS_START[i, c], m.OPS_RUANG[i, c]
        cand = nilai(st, rm); delta = cand[0] - cur[0]
        if delta <= 0 or rng.random() < np.exp(-delta / T):
            g[i], cur = c, cand
            if cur[0] < best[0]: best, g_best = cur, g.copy()
        else:
            st[i], rm[i] = lama
    return _hasil(m, seed, g_best, *best, gen_layak, eval_layak, nilai.n, t0, riw)


# --------------------------------------------------------------------------- Greedy
class _Greedy:
    """Penempatan berurutan: sesi tersulit (opsi paling sedikit) dulu. Untuk tiap sesi dipilih opsi
    dengan (1) konflik keras paling sedikit, lalu (2) taksiran penalti lunak terkecil
    (jeda mahasiswa, jam sore, hari mengajar dosen, beban harian), seri dipilih acak."""
    def __init__(self, m):
        self.m = m
        self.pk = PerbaikKonflik(m)            # dipakai ulang: tabel slot, daftar dosen & kelompok per sesi

    def bangun(self, rng, noise):
        m, pk = self.m, self.pk
        H = m.H
        ro = np.zeros((m.R, m.S_ext), dtype=np.int16)
        do = np.zeros((m.D, m.S_ext), dtype=np.int16)
        ke = np.zeros((m.G, m.S_ext), dtype=np.int16)
        hari_dosen = np.zeros((m.D, m.n_hari), dtype=bool)
        urut = np.argsort(m.n_opsi * (1 + noise * rng.random(m.N)) - 1e-3 * m.sks, kind="stable")
        g = np.zeros(m.N, dtype=int); n_kand = 0
        b = m.bobot
        for i in urut:
            st, sl, rm = m.opsi_start[i], pk.slots[i], m.opsi_ruang[i]
            hari = st // H
            keras = ro[rm[:, None], sl].sum(1)
            for d in pk.dosen[i]: keras = keras + do[d][sl].sum(1)
            for q in pk.kel[i]: keras = keras + ke[q][sl].sum(1)
            lunak = b["jam_sore"] * (sl % H >= m.jam_sore_mulai).sum(1)
            for q in pk.kel[i]:
                kq = ke[q, :m.S].reshape(m.n_hari, H)
                ada_hari = kq.sum(1)[hari] > 0
                kiri = (st % H > 0) & (ke[q][np.maximum(st - 1, 0)] > 0)
                kanan = ((st % H) + m.sks[i] < H) & (ke[q][st + m.sks[i]] > 0)
                lunak = lunak + b["jeda_mhs"] * (ada_hari & ~(kiri | kanan))
                lunak = lunak + b["beban_harian_mhs"] * np.maximum(kq.sum(1)[hari] + m.sks[i] - m.batas_harian, 0)
            for d in pk.dosen[i]:
                baru = ~hari_dosen[d][hari] & (hari_dosen[d].sum() >= m.min_hari_dosen[d])
                lunak = lunak + b["hari_dosen"] * baru
                if m.pref_buruk[d].any(): lunak = lunak + b["preferensi_dosen"] * m.pref_buruk[d][hari]
            skor = keras * 1e6 + lunak + 1e-3 * rng.random(len(st))
            c = int(np.argmin(skor)); n_kand += len(st)
            g[i] = c
            s, r, k = int(st[c]), int(rm[c]), int(m.sks[i])
            ro[r, s:s + k] += 1
            for d in pk.dosen[i]: do[d, s:s + k] += 1; hari_dosen[d, s // H] = True
            for q in pk.kel[i]: ke[q, s:s + k] += 1
        return g, n_kand


def greedy(m: MasalahUAS, seed: int, par: ParameterBaseline = None) -> HasilRun:
    par = par or ParameterBaseline()
    rng = np.random.default_rng(seed); t0 = time.perf_counter()
    nilai = _Penilai(m); idx = np.arange(m.N); gb = _Greedy(m)
    best, g_best, riw, kand = None, None, [], 0
    gen_layak = eval_layak = -1
    for k in range(par.greedy_ulang):
        g, nk = gb.bangun(rng, 0.0 if k == 0 else par.greedy_noise_urutan); kand += nk
        c = nilai(m.OPS_START[idx, g], m.OPS_RUANG[idx, g])
        if best is None or c[0] < best[0]: best, g_best = c, g
        if gen_layak < 0 and best[1] == 0: gen_layak, eval_layak = k, nilai.n
        riw.append(best[0])
    return _hasil(m, seed, g_best, *best, gen_layak, eval_layak, nilai.n, t0, riw,
                  {"n_kandidat": np.array([kand])})

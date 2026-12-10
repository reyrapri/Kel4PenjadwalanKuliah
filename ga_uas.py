"""AG untuk penjadwalan UAS (operator ditulis sendiri, tanpa DEAP/PyGAD).

Operator dasar : inisialisasi acak, seleksi roulette & turnamen, crossover satu titik / uniform /
                 berbasis kelompok mahasiswa (khusus domain), mutasi acak, elitisme.
Perbaikan UAS  : (1) repair operator "min-conflict"  (2) mutasi adaptif berbasis stagnasi
                 (3) random immigrants.  Tiap perbaikan dapat dinyalakan/dimatikan (ablasi).
AG versi UTS   : PRESET_UTS = encoding 'mentah', tanpa perbaikan, pm=0.03 (setelan UTS).
"""
import time
from dataclasses import dataclass, field, replace
import numpy as np
from model_uas import MasalahUAS


@dataclass
class ParameterUAS:
    ukuran_pop: int = 100
    generasi: int = 200
    pc: float = 0.8
    pm: float = 0.03                 # probabilitas mutasi per gen
    elitisme: int = 2
    seleksi: str = "tournament"      # "tournament" | "roulette"
    ukuran_turnamen: int = 3
    crossover: str = "uniform"       # "onepoint" | "uniform" | "kelompok"
    enc: str = "opsi"                # "opsi" | "mentah"
    # --- perbaikan 1: repair
    repair: bool = False
    repair_prob: float = 0.2         # peluang sebuah anak diperbaiki
    repair_maks: int = 8             # maks sesi yang dipindah per pemanggilan
    repair_init: bool = False        # perbaiki juga populasi awal
    # --- perbaikan 2: mutasi adaptif
    mutasi_adaptif: bool = False
    pm_maks: float = 0.15            # batas atas pm per individu
    stagnasi_batas: int = 10         # generasi tanpa perbaikan sebelum pm dasar dinaikkan
    faktor_naik: float = 1.25
    kenaikan_maks: float = 3.0       # pm dasar maksimal = kenaikan_maks x pm
    # --- perbaikan 3: random immigrants (fraksi populasi yang diganti individu acak per generasi)
    imigran: float = 0.0


PRESET_UTS = ParameterUAS(enc="mentah")          # setelan AG UTS (tanpa perbaikan apa pun)
PRESET_UAS = ParameterUAS(repair=True, mutasi_adaptif=True)   # random immigrants tidak membantu pada uji awal -> mati


@dataclass
class HasilRun:
    seed: int
    terbaik: np.ndarray
    enc: str
    biaya: float
    keras: int
    lunak: float
    fitness: float
    gen_layak_pertama: int           # -1 bila tidak pernah layak
    eval_layak_pertama: int
    n_evaluasi: int
    waktu: float
    riwayat: dict = field(default_factory=dict)


# ----------------------------------------------------------------------------- seleksi
def seleksi_turnamen(rng, biaya, n, k):
    kand = rng.integers(0, len(biaya), size=(n, k))
    return kand[np.arange(n), np.argmin(biaya[kand], axis=1)]


def seleksi_roulette(rng, fitness, n):
    return rng.choice(len(fitness), size=n, p=fitness / fitness.sum())


# ----------------------------------------------------------------------------- crossover
def crossover(rng, A, B, jenis, pc, GS=None):
    """A, B: (n, N) pasangan orang tua. Mengembalikan dua array anak (n, N)."""
    n, N = A.shape
    if jenis == "onepoint":
        t = rng.integers(1, N, size=n)
        mask = np.arange(N)[None, :] < t[:, None]
    elif jenis == "uniform":
        mask = rng.random((n, N)) < 0.5
    elif jenis == "kelompok":
        # crossover khusus domain: anak mewarisi seluruh sesi milik sekumpulan kelompok mahasiswa
        # dari satu orang tua, sehingga jadwal tiap kelompok tetap utuh (tidak tercerai-berai).
        pilih = (rng.random((n, GS.shape[1])) < 0.5).astype(np.int32)
        mask = (pilih @ GS.T.astype(np.int32)) > 0
    else:
        raise ValueError(jenis)
    mask = np.where((rng.random(n) < pc)[:, None], mask, True)   # tidak kawin -> anak = orang tua
    return np.where(mask, A, B), np.where(mask, B, A)


def mutasi(rng, pop, pm, batas):
    m = rng.random(pop.shape) < pm
    baru = (rng.random(pop.shape) * batas).astype(int)
    return np.where(m, baru, pop)


# ----------------------------------------------------------------------------- repair
class PerbaikKonflik:
    """Repair operator 'min-conflict' untuk encoding 'opsi'.
    Sesi yang terlibat bentrok (dosen/ruang/kelompok) dipindahkan satu per satu ke opsi
    (slot, ruang) yang konfliknya paling sedikit terhadap sesi lain (seri dipilih acak)."""

    def __init__(self, m: MasalahUAS):
        self.m = m
        self.slots = [st[:, None] + np.arange(m.sks[i])[None, :] for i, st in enumerate(m.opsi_start)]
        self.dosen = [[] for _ in range(m.N)]
        self.kel = [[] for _ in range(m.N)]
        for i, d in zip(m.pair_sesi, m.pair_dosen): self.dosen[i].append(int(d))
        for i, g in zip(m.pg_sesi, m.pg_kel): self.kel[i].append(int(g))

    def _okupansi(self, start, ruang):
        m = self.m
        ro = np.zeros((m.R, m.S_ext), dtype=np.int16)
        do = np.zeros((m.D, m.S_ext), dtype=np.int16)
        ke = np.zeros((m.G, m.S_ext), dtype=np.int16)
        su = start[m.unit_sesi] + m.unit_off
        np.add.at(ro, (ruang[m.unit_sesi], su), 1)
        sd = start[m.ud_sesi] + m.ud_off
        np.add.at(do, (m.ud_dosen, sd), 1)
        sg = start[m.ug_sesi] + m.ug_off
        np.add.at(ke, (m.ug_kel, sg), 1)
        return ro, do, ke, su, sd, sg

    def perbaiki(self, g, rng, maks):
        m = self.m
        idx = np.arange(m.N)
        start, ruang = m.OPS_START[idx, g], m.OPS_RUANG[idx, g]
        ro, do, ke, su, sd, sg = self._okupansi(start, ruang)
        k = np.concatenate([
            m.unit_sesi[ro[ruang[m.unit_sesi], su] > 1],
            m.ud_sesi[do[m.ud_dosen, sd] > 1],
            m.ug_sesi[ke[m.ug_kel, sg] > 1]])
        if k.size == 0: return g, 0
        k = rng.permutation(np.unique(k))[:maks]
        g = g.copy()
        for i in k:
            st, r, sk = int(start[i]), int(ruang[i]), int(m.sks[i])
            ro[r, st:st + sk] -= 1
            for d in self.dosen[i]: do[d, st:st + sk] -= 1
            for q in self.kel[i]: ke[q, st:st + sk] -= 1
            sl = self.slots[i]
            conf = ro[m.opsi_ruang[i][:, None], sl].sum(1)
            for d in self.dosen[i]: conf = conf + do[d][sl].sum(1)
            for q in self.kel[i]: conf = conf + ke[q][sl].sum(1)
            if conf[g[i]] == 0:
                c = g[i]
            else:
                terbaik = np.flatnonzero(conf == conf.min())
                c = terbaik[rng.integers(len(terbaik))]
            g[i] = c
            st, r = int(m.opsi_start[i][c]), int(m.opsi_ruang[i][c])
            start[i], ruang[i] = st, r
            ro[r, st:st + sk] += 1
            for d in self.dosen[i]: do[d, st:st + sk] += 1
            for q in self.kel[i]: ke[q, st:st + sk] += 1
        return g, len(k)


# ----------------------------------------------------------------------------- loop evolusi
def jalankan_ga(m: MasalahUAS, par: ParameterUAS, seed: int, callback=None) -> HasilRun:
    """callback(gen, total_gen, biaya_terbaik, keras_terbaik) dipanggil tiap generasi (opsional; tidak memengaruhi hasil)."""
    if par.repair and par.enc != "opsi":
        raise ValueError("repair hanya untuk encoding 'opsi'")
    rng = np.random.default_rng(seed)
    t0 = time.perf_counter()
    P, E, enc = par.ukuran_pop, par.elitisme, par.enc
    batas = m.batas_gen(enc)
    GS = np.zeros((m.N, m.G), dtype=bool)
    GS[m.pg_sesi, m.pg_kel] = True
    perb = PerbaikKonflik(m) if (par.repair or par.repair_init) else None

    pop = m.inisialisasi(rng, P, enc)
    if par.repair_init:
        pop = np.array([perb.perbaiki(g, rng, m.N)[0] for g in pop])

    H = {k: [] for k in ["biaya_terbaik", "biaya_rata", "keras_terbaik", "lunak_terbaik",
                         "keragaman", "pm"]}
    pm_ef = par.pm
    terbaik, biaya_terbaik, stag = None, np.inf, 0
    gen_layak, eval_layak, n_eval = -1, -1, 0

    for gen in range(par.generasi + 1):
        e = m.evaluasi(pop, enc)
        biaya = e["biaya"]; n_eval += P
        ib = int(np.argmin(biaya))
        membaik = biaya[ib] < biaya_terbaik - 1e-9
        if membaik:
            biaya_terbaik, terbaik, stag = float(biaya[ib]), pop[ib].copy(), 0
            tb_keras, tb_lunak = int(e["keras"][ib]), float(e["lunak"][ib])
        else:
            stag += 1
        if gen_layak < 0 and tb_keras == 0:
            gen_layak, eval_layak = gen, n_eval
        H["biaya_terbaik"].append(biaya_terbaik); H["biaya_rata"].append(float(biaya.mean()))
        H["keras_terbaik"].append(tb_keras); H["lunak_terbaik"].append(tb_lunak)
        H["keragaman"].append(float((pop != pop[ib]).mean())); H["pm"].append(pm_ef)
        if callback is not None: callback(gen, par.generasi, biaya_terbaik, tb_keras)
        if gen == par.generasi: break

        # mutasi adaptif (2 lapis): (a) pm dasar naik bertahap saat stagnasi, reset saat membaik;
        # (b) pm tiap anak bergantung mutu induknya: induk buruk -> mutasi kuat, induk baik -> lembut.
        if par.mutasi_adaptif:
            if membaik: pm_ef = par.pm
            elif stag % par.stagnasi_batas == 0:
                pm_ef = min(par.kenaikan_maks * par.pm, pm_ef * par.faktor_naik)

        urut = np.argsort(biaya)
        elit = pop[urut[:E]]
        n_imi = int(round(par.imigran * P))
        n_anak = P - E - n_imi
        n_ortu = n_anak + (n_anak % 2)
        if par.seleksi == "tournament":
            idx = seleksi_turnamen(rng, biaya, n_ortu, par.ukuran_turnamen)
        else:
            idx = seleksi_roulette(rng, e["fitness"], n_ortu)
        ortu = pop[idx]
        c1, c2 = crossover(rng, ortu[0::2], ortu[1::2], par.crossover, par.pc, GS)
        anak = np.vstack([c1, c2])[:n_anak]
        if par.mutasi_adaptif:
            r = (biaya - biaya.min()) / (np.ptp(biaya) + 1e-9)          # 0 = terbaik, 1 = terburuk
            r_ortu = r[idx]
            r_anak = np.concatenate([(r_ortu[0::2] + r_ortu[1::2]) / 2] * 2)[:n_anak]
            pm_anak = np.clip(pm_ef * (0.5 + 1.5 * r_anak), 0, par.pm_maks)[:, None]
        else:
            pm_anak = pm_ef
        anak = mutasi(rng, anak, pm_anak, batas)
        if par.repair:
            for j in np.flatnonzero(rng.random(len(anak)) < par.repair_prob):
                anak[j], _ = perb.perbaiki(anak[j], rng, par.repair_maks)
        bagian = [elit, anak]
        if n_imi > 0:
            bagian.append(m.inisialisasi(rng, n_imi, enc))
        pop = np.vstack(bagian)

    return HasilRun(seed, terbaik, enc, biaya_terbaik, tb_keras, tb_lunak,
                    1.0 / (1.0 + biaya_terbaik), gen_layak, eval_layak, n_eval,
                    time.perf_counter() - t0, {k: np.array(v) for k, v in H.items()})

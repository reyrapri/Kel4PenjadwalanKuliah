"""Model masalah penjadwalan UAS: representasi, kendala keras/lunak, fungsi fitness berbobot.

REPRESENTASI (kromosom)
-----------------------
Kromosom = array integer panjang N (N = jumlah sesi/kelas). Gen i memilih satu "opsi"
untuk sesi i, yaitu pasangan (slot mulai, ruang).

Dua encoding didukung:
  * "opsi"   (domain-aware, dipakai AG UAS): gen i = indeks ke daftar opsi VALID sesi i,
             yaitu (slot mulai yang muat dalam satu hari & tidak melewati slot terlarang)
             x (ruang yang tipenya sesuai & kapasitasnya cukup).
             => kendala kapasitas, tipe ruang, batas hari, slot terlarang terpenuhi OTOMATIS.
  * "mentah" (gaya UTS): gen i = slot_mulai * R + ruang, domain S*R untuk semua sesi.
             => semua kendala harus dijaga lewat penalti (dipakai sebagai pembanding "AG UTS").

Satu sesi dengan s SKS menempati s slot 50 menit BERURUTAN mulai dari slot mulai.

FITNESS
-------
    biaya   = W_KERAS * (jumlah pelanggaran keras) + sum_k bobot_k * penalti_lunak_k
    fitness = 1 / (1 + biaya)          (maksimasi; 1.0 hanya jika tanpa pelanggaran sama sekali)
Perhitungan divektorisasi untuk seluruh populasi sekaligus.
"""
import math
import numpy as np
import pandas as pd
from data_uas import muat_data, JAM_MULAI, JAM_SELESAI

W_KERAS_DEFAULT = 1000.0
BOBOT_LUNAK_DEFAULT = {
    "jeda_mhs": 2.0,           # tiap slot kosong di antara kuliah satu kelompok pada hari yang sama
    "beban_harian_mhs": 3.0,   # tiap slot kuliah melebihi batas harian untuk satu kelompok
    "jam_sore": 1.0,           # tiap slot kuliah yang jatuh di jam sore (>= 15.20)
    "hari_dosen": 2.0,         # tiap hari mengajar dosen di atas jumlah hari minimum
    "preferensi_dosen": 5.0,   # tiap sesi pada hari yang dihindari dosen
}
KOMPONEN_KERAS = ["dosen", "ruang", "kelompok", "batas_hari", "slot_terlarang", "kapasitas", "tipe_ruang"]
KOMPONEN_LUNAK = list(BOBOT_LUNAK_DEFAULT)


class MasalahUAS:
    def __init__(self, data=None, w_keras=W_KERAS_DEFAULT, bobot_lunak=None,
                 batas_harian=8, jam_sore_mulai=10):
        data = data or muat_data()
        self.w_keras = float(w_keras)
        self.bobot = dict(BOBOT_LUNAK_DEFAULT)
        if bobot_lunak: self.bobot.update(bobot_lunak)
        self.batas_harian = batas_harian
        self.jam_sore_mulai = jam_sore_mulai

        self.hari = data["hari"]; self.nama_slot = data["slot"]
        self.n_hari = len(self.hari); self.H = len(self.nama_slot)   # H = slot per hari
        self.S = self.n_hari * self.H
        self.sesi = data["sesi"]; self.N = len(self.sesi)
        self.ruang_def = data["ruang"]; self.R = len(self.ruang_def)
        self.nama_ruang = [r[0] for r in self.ruang_def]
        self.kap = np.array([r[1] for r in self.ruang_def])
        tipe_list = sorted({r[2] for r in self.ruang_def} | {s["tipe_ruang"] for s in self.sesi})
        self.tipe_id = {t: i for i, t in enumerate(tipe_list)}
        self.tipe_ruang = np.array([self.tipe_id[r[2]] for r in self.ruang_def])
        self.sks = np.array([s["sks"] for s in self.sesi])
        self.mhs = np.array([s["mhs"] for s in self.sesi])
        self.tipe_sesi = np.array([self.tipe_id[s["tipe_ruang"]] for s in self.sesi])
        self.maks_sks = int(self.sks.max())
        self.S_ext = self.S + self.maks_sks            # ruang kunci agar slot melewati batas tetap aman
        self.terlarang = np.zeros(self.S_ext, dtype=bool)
        for h, s in data["slot_terlarang"]:
            self.terlarang[h * self.H + s] = True

        self.daftar_kelompok = sorted({g for s in self.sesi for g in s["kelompok"]})
        self.daftar_dosen = sorted({d for s in self.sesi for d in s["dosen"]})
        self.G = len(self.daftar_kelompok); self.D = len(self.daftar_dosen)
        gi = {g: i for i, g in enumerate(self.daftar_kelompok)}
        di = {d: i for i, d in enumerate(self.daftar_dosen)}

        # --- ekspansi "unit": satu unit = satu sesi pada satu slot (offset 0..sks-1)
        self.unit_sesi = np.array([i for i in range(self.N) for _ in range(self.sks[i])])
        self.unit_off = np.array([k for i in range(self.N) for k in range(self.sks[i])])
        # pasangan (sesi, dosen) dan (sesi, kelompok)
        self.pair_sesi = np.array([i for i, s in enumerate(self.sesi) for _ in s["dosen"]])
        self.pair_dosen = np.array([di[d] for s in self.sesi for d in s["dosen"]])
        self.pg_sesi = np.array([i for i, s in enumerate(self.sesi) for _ in s["kelompok"]])
        self.pg_kel = np.array([gi[g] for s in self.sesi for g in s["kelompok"]])
        # unit untuk dosen / kelompok
        self.ud_idx = np.repeat(np.arange(len(self.pair_sesi)), self.sks[self.pair_sesi])
        self.ud_sesi = self.pair_sesi[self.ud_idx]
        self.ud_dosen = self.pair_dosen[self.ud_idx]
        self.ud_off = np.array([k for i in self.pair_sesi for k in range(self.sks[i])])
        self.ug_idx = np.repeat(np.arange(len(self.pg_sesi)), self.sks[self.pg_sesi])
        self.ug_sesi = self.pg_sesi[self.ug_idx]
        self.ug_kel = self.pg_kel[self.ug_idx]
        self.ug_off = np.array([k for i in self.pg_sesi for k in range(self.sks[i])])

        # hari minimum mengajar tiap dosen & preferensi
        beban = np.zeros(self.D, dtype=int)
        for i, d in zip(self.pair_sesi, self.pair_dosen): beban[d] += self.sks[i]
        self.beban_dosen = beban
        self.min_hari_dosen = np.ceil(beban / batas_harian).astype(int)
        self.pref_buruk = np.zeros((self.D, self.n_hari), dtype=bool)
        for nama, hs in data.get("preferensi", {}).items():
            if nama in di:
                for h in hs: self.pref_buruk[di[nama], h] = True

        self._bangun_tabel_opsi()

    # ------------------------------------------------------------------ opsi
    def _bangun_tabel_opsi(self):
        self.opsi_start, self.opsi_ruang = [], []
        for i in range(self.N):
            starts = [s for s in range(self.S)
                      if (s % self.H) + self.sks[i] <= self.H
                      and not self.terlarang[s:s + self.sks[i]].any()]
            rooms = [r for r in range(self.R)
                     if self.tipe_ruang[r] == self.tipe_sesi[i] and self.kap[r] >= self.mhs[i]]
            if not starts or not rooms:
                raise ValueError(f"Sesi {self.sesi[i]['id']} tidak punya opsi valid")
            st = np.repeat(starts, len(rooms)); rm = np.tile(rooms, len(starts))
            self.opsi_start.append(st); self.opsi_ruang.append(rm)
        self.n_opsi = np.array([len(x) for x in self.opsi_start])
        m = int(self.n_opsi.max())
        self.OPS_START = np.zeros((self.N, m), dtype=int)
        self.OPS_RUANG = np.zeros((self.N, m), dtype=int)
        for i in range(self.N):
            self.OPS_START[i, :self.n_opsi[i]] = self.opsi_start[i]
            self.OPS_RUANG[i, :self.n_opsi[i]] = self.opsi_ruang[i]

    def batas_gen(self, enc="opsi"):
        """Jumlah nilai yang mungkin untuk tiap gen (array panjang N)."""
        return self.n_opsi.copy() if enc == "opsi" else np.full(self.N, self.S * self.R)

    def inisialisasi(self, rng, ukuran_pop, enc="opsi"):
        return (rng.random((ukuran_pop, self.N)) * self.batas_gen(enc)).astype(int)

    def dekode(self, pop, enc="opsi"):
        pop = np.atleast_2d(pop)
        if enc == "opsi":
            idx = np.arange(self.N)
            return self.OPS_START[idx, pop], self.OPS_RUANG[idx, pop]
        return pop // self.R, pop % self.R

    def encode_opsi(self, start, ruang):
        """Kebalikan dekode (encoding 'opsi'); None bila pasangan tidak ada di daftar opsi."""
        g = np.empty(self.N, dtype=int)
        for i in range(self.N):
            hit = np.where((self.opsi_start[i] == start[i]) & (self.opsi_ruang[i] == ruang[i]))[0]
            if len(hit) == 0: return None
            g[i] = hit[0]
        return g

    # ------------------------------------------------------------- evaluasi
    @staticmethod
    def _bentrok(kunci, ukuran):
        P = kunci.shape[0]
        flat = (kunci + np.arange(P)[:, None] * ukuran).ravel()
        c = np.bincount(flat, minlength=P * ukuran).reshape(P, ukuran)
        return np.maximum(c - 1, 0).sum(axis=1)

    def evaluasi_slot(self, start, ruang):
        """start, ruang: array (P, N). Mengembalikan dict komponen (tiap array panjang P)."""
        start = np.atleast_2d(start); ruang = np.atleast_2d(ruang)
        P = start.shape[0]; S, H, Se = self.S, self.H, self.S_ext
        out = {}
        # ---- kendala keras
        su = start[:, self.unit_sesi] + self.unit_off                   # (P, U)
        out["ruang"] = self._bentrok(ruang[:, self.unit_sesi] * Se + su, self.R * Se)
        sd = start[:, self.ud_sesi] + self.ud_off
        out["dosen"] = self._bentrok(self.ud_dosen * Se + sd, self.D * Se)
        sg = start[:, self.ug_sesi] + self.ug_off
        out["kelompok"] = self._bentrok(self.ug_kel * Se + sg, self.G * Se)
        out["batas_hari"] = ((start % H) + self.sks > H).sum(axis=1)
        out["slot_terlarang"] = self.terlarang[su].sum(axis=1)
        out["kapasitas"] = (self.mhs > self.kap[ruang]).sum(axis=1)
        out["tipe_ruang"] = (self.tipe_ruang[ruang] != self.tipe_sesi).sum(axis=1)
        # ---- kendala lunak
        rows = np.arange(P)[:, None]
        occ_g = np.zeros((P, self.G, Se), dtype=bool)
        occ_g[rows, self.ug_kel[None, :], sg] = True
        og = occ_g[:, :, :S].reshape(P, self.G, self.n_hari, H)
        cnt = og.sum(axis=-1)
        first = og.argmax(axis=-1); last = H - 1 - og[..., ::-1].argmax(axis=-1)
        out["jeda_mhs"] = np.where(cnt > 0, last - first + 1 - cnt, 0).sum(axis=(1, 2))
        out["beban_harian_mhs"] = np.maximum(cnt - self.batas_harian, 0).sum(axis=(1, 2))
        out["jam_sore"] = ((su % H) >= self.jam_sore_mulai).sum(axis=1)
        occ_d = np.zeros((P, self.D, Se), dtype=bool)
        occ_d[rows, self.ud_dosen[None, :], sd] = True
        hari_pakai = occ_d[:, :, :S].reshape(P, self.D, self.n_hari, H).any(axis=-1).sum(axis=-1)
        out["hari_dosen"] = np.maximum(hari_pakai - self.min_hari_dosen, 0).sum(axis=1)
        hari_pair = start[:, self.pair_sesi] // H
        out["preferensi_dosen"] = self.pref_buruk[self.pair_dosen, hari_pair].sum(axis=1)
        return out

    def ringkas(self, out):
        keras = sum(out[k] for k in KOMPONEN_KERAS)
        lunak = sum(self.bobot[k] * out[k] for k in KOMPONEN_LUNAK)
        biaya = self.w_keras * keras + lunak
        return {"keras": keras, "lunak": lunak, "biaya": biaya, "fitness": 1.0 / (1.0 + biaya)}

    def evaluasi(self, pop, enc="opsi", rincian=False):
        """Evaluasi populasi (P,N) atau satu kromosom (N,). Mengembalikan dict ringkasan (array P)."""
        start, ruang = self.dekode(pop, enc)
        out = self.evaluasi_slot(start, ruang)
        res = self.ringkas(out)
        if rincian: res["komponen"] = out
        return res

    def fitness(self, pop, enc="opsi"):
        return self.evaluasi(pop, enc)["fitness"]

    # ------------------------------------------------------------- keluaran
    def jadwal_df(self, kromosom, enc="opsi"):
        start, ruang = self.dekode(np.asarray(kromosom), enc)
        start, ruang = start[0], ruang[0]
        baris = []
        for i, s in enumerate(self.sesi):
            h, j = int(start[i] // self.H), int(start[i] % self.H)
            akhir = min(j + s["sks"] - 1, self.H - 1)
            baris.append({"ID": s["id"], "Mata Kuliah": s["nama"], "Kelas": s["kelas_label"],
                          "Semester": s["semester"], "Dosen": "; ".join(s["dosen"]),
                          "Kelompok": "+".join(s["kelompok"]), "Mhs": s["mhs"],
                          "Hari": self.hari[h], "Jam": f"{JAM_MULAI[j]}-{JAM_SELESAI[akhir]}",
                          "Ruang": self.nama_ruang[ruang[i]], "_h": h, "_j": j})
        df = pd.DataFrame(baris).sort_values(["_h", "_j", "Ruang"]).drop(columns=["_h", "_j"])
        return df.reset_index(drop=True)


# ----------------------------------------------------------------------
# Pemeriksa independen (tanpa vektorisasi) -- dipakai sebagai "oracle" pada unit test
# ----------------------------------------------------------------------
def verifikasi(m, start, ruang):
    """Hitung semua komponen dengan cara paling lugas (loop + dict) untuk SATU jadwal."""
    H, S = m.H, m.S
    def excess(d): return sum(max(v - 1, 0) for v in d.values())
    dosen_d, ruang_d, kel_d = {}, {}, {}
    sesi_dosen = {}; kel_slots = {}; dosen_slots = {}
    for i, s in enumerate(m.sesi):
        for k in range(s["sks"]):
            sl = int(start[i]) + k
            ruang_d[(int(ruang[i]), sl)] = ruang_d.get((int(ruang[i]), sl), 0) + 1
            for d in s["dosen"]:
                dosen_d[(d, sl)] = dosen_d.get((d, sl), 0) + 1
                dosen_slots.setdefault(d, set()).add(sl)
            for g in s["kelompok"]:
                kel_d[(g, sl)] = kel_d.get((g, sl), 0) + 1
                kel_slots.setdefault(g, set()).add(sl)
    o = {"dosen": excess(dosen_d), "ruang": excess(ruang_d), "kelompok": excess(kel_d)}
    o["batas_hari"] = sum(1 for i, s in enumerate(m.sesi) if int(start[i]) % H + s["sks"] > H)
    o["slot_terlarang"] = sum(1 for i, s in enumerate(m.sesi) for k in range(s["sks"])
                              if m.terlarang[int(start[i]) + k])
    o["kapasitas"] = sum(1 for i, s in enumerate(m.sesi) if s["mhs"] > m.kap[int(ruang[i])])
    o["tipe_ruang"] = sum(1 for i, s in enumerate(m.sesi)
                          if m.tipe_ruang[int(ruang[i])] != m.tipe_sesi[i])
    # lunak
    jeda = beban = 0
    for g, slots in kel_slots.items():
        for h in range(m.n_hari):
            js = sorted(sl % H for sl in slots if sl < S and sl // H == h)
            if js:
                jeda += (js[-1] - js[0] + 1) - len(js)
                beban += max(len(js) - m.batas_harian, 0)
    o["jeda_mhs"], o["beban_harian_mhs"] = jeda, beban
    o["jam_sore"] = sum(1 for i, s in enumerate(m.sesi) for k in range(s["sks"])
                        if (int(start[i]) + k) % H >= m.jam_sore_mulai)
    di = {d: i for i, d in enumerate(m.daftar_dosen)}
    hd = 0
    for d, slots in dosen_slots.items():
        hari = {sl // H for sl in slots if sl < S}
        hd += max(len(hari) - int(m.min_hari_dosen[di[d]]), 0)
    o["hari_dosen"] = hd
    o["preferensi_dosen"] = sum(1 for i, s in enumerate(m.sesi) for d in s["dosen"]
                                if m.pref_buruk[di[d], int(start[i]) // H])
    return o


def solusi_acak_layak(m, rng):
    """Penempatan sekuensial acak: tiap sesi (urutan acak) mengambil opsi acak yang tidak
    bentrok dengan sesi yang sudah ditempatkan. Bila tidak ada opsi bebas bentrok, ambil opsi acak.
    Mengembalikan kromosom encoding 'opsi'."""
    g = np.zeros(m.N, dtype=int)
    pakai_r, pakai_d, pakai_k = set(), set(), set()
    for i in rng.permutation(m.N):
        s = m.sesi[i]
        for c in rng.permutation(m.n_opsi[i]):
            st, rm = int(m.opsi_start[i][c]), int(m.opsi_ruang[i][c])
            sl = range(st, st + s["sks"])
            if any((rm, x) in pakai_r for x in sl): continue
            if any((d, x) in pakai_d for d in s["dosen"] for x in sl): continue
            if any((k, x) in pakai_k for k in s["kelompok"] for x in sl): continue
            break
        else:
            c = int(rng.integers(m.n_opsi[i])); st, rm = int(m.opsi_start[i][c]), int(m.opsi_ruang[i][c])
            sl = range(st, st + s["sks"])
        g[i] = c
        for x in sl:
            pakai_r.add((rm, x))
            for d in s["dosen"]: pakai_d.add((d, x))
            for k in s["kelompok"]: pakai_k.add((k, x))
    return g

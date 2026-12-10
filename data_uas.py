"""Loader data UAS. Sumber kebenaran = CSV (data/mata_kuliah.csv, data/ruang.csv),
sehingga aplikasi (Tahap 6) bisa memuat CSV unggahan dengan fungsi yang sama.

Model waktu (UAS): 12 slot x 50 menit per hari (07.00-17.00), Senin-Jumat = 60 slot/minggu.
Satu mata kuliah-kelas = 1 sesi/minggu yang menempati `sks` slot BERURUTAN
(1 SKS = 1 slot 50 menit, sesuai jadwal asli).
"""
import pandas as pd

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"]
JAM_MULAI = ["07:00", "07:50", "08:40", "09:30", "10:20", "11:10",
             "12:00", "12:50", "13:40", "14:30", "15:20", "16:10"]
JAM_SELESAI = ["07:50", "08:40", "09:30", "10:20", "11:10", "12:00",
               "12:50", "13:40", "14:30", "15:20", "16:10", "17:00"]
SLOT = [f"{a}-{b}" for a, b in zip(JAM_MULAI, JAM_SELESAI)]

# slot yang tidak boleh dipakai: (indeks hari, indeks slot).  Jumat 12.00-12.50 kosong di jadwal asli.
SLOT_TERLARANG = {(4, 6)}

# Kendala lunak: hari yang dihindari dosen (nama -> set indeks hari). Kosong = tidak ada datanya.
PREFERENSI_DOSEN_HINDARI_HARI = {}


def muat_data(path_mk="data/mata_kuliah.csv", path_ruang="data/ruang.csv"):
    # path_mk / path_ruang boleh berupa path, file-like, atau DataFrame (dipakai aplikasi)
    mk = path_mk.copy() if isinstance(path_mk, pd.DataFrame) else pd.read_csv(path_mk, keep_default_na=False)
    rg = path_ruang.copy() if isinstance(path_ruang, pd.DataFrame) else pd.read_csv(path_ruang, keep_default_na=False)
    ruang = [(r.ruang, int(r.kapasitas), r.tipe) for r in rg.itertuples()]
    sesi = []
    for r in mk.itertuples():
        sesi.append({
            "id": r.id, "kode": r.kode, "nama": r.nama, "kelas_label": r.kelas,
            "sks": int(r.sks), "mhs": int(r.mhs), "semester": r.semester,
            "kelompok": str(r.kelompok).split("|"),
            "dosen": str(r.dosen).split("|"),
            "tipe_ruang": r.tipe_ruang,
        })
    return {"hari": HARI, "slot": SLOT, "slot_terlarang": SLOT_TERLARANG,
            "ruang": ruang, "sesi": sesi,
            "preferensi": PREFERENSI_DOSEN_HINDARI_HARI}

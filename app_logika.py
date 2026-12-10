"""Logika aplikasi penjadwalan (TANPA Streamlit, sehingga dapat diuji sendiri):
validasi data unggahan, pembuatan parameter AG, eksekusi, tabel keluaran, ekspor CSV/Excel."""
import hashlib
import io
import numpy as np
import pandas as pd
from data_uas import muat_data, HARI, SLOT, SLOT_TERLARANG
from model_uas import MasalahUAS, KOMPONEN_KERAS, KOMPONEN_LUNAK
from ga_uas import ParameterUAS, jalankan_ga

KOLOM_MK = ["id", "kode", "nama", "kelas", "sks", "mhs", "semester", "kelompok", "dosen", "tipe_ruang"]
KOLOM_RUANG = ["ruang", "kapasitas", "tipe"]

# Setelan hasil eksperimen Tahap 5 (semuanya memakai repair + mutasi adaptif, encoding opsi)
PRESET = {
    "Terbaik hasil eksperimen (populasi 25)": dict(pop=25, pc=0.6, pm=0.01, seleksi="tournament"),
    "Terbaik grid tugas (populasi 50)": dict(pop=50, pc=0.9, pm=0.01, seleksi="tournament"),
    "AG UAS awal (Tahap 3, populasi 100)": dict(pop=100, pc=0.8, pm=0.03, seleksi="tournament"),
}
ANGGARAN_STANDAR = 20100

DESKRIPSI = {
    "dosen": "Dosen mengajar di dua tempat pada slot yang sama",
    "ruang": "Ruang dipakai dua kelas pada slot yang sama",
    "kelompok": "Kelompok mahasiswa punya dua kuliah pada slot yang sama",
    "batas_hari": "Sesi melewati batas akhir hari kuliah",
    "slot_terlarang": "Sesi menimpa slot terlarang (mis. Jumat 12.00-12.50)",
    "kapasitas": "Kapasitas ruang kurang dari jumlah mahasiswa",
    "tipe_ruang": "Tipe ruang tidak sesuai (kelas/lab)",
    "jeda_mhs": "Slot kosong di antara kuliah satu kelompok pada hari yang sama",
    "beban_harian_mhs": "Slot kuliah satu kelompok melebihi batas harian",
    "jam_sore": "Slot kuliah di jam sore (>= 15.20)",
    "hari_dosen": "Hari mengajar dosen melebihi jumlah minimum",
    "preferensi_dosen": "Sesi pada hari yang dihindari dosen",
}


# ----------------------------------------------------------------------------- membaca & memvalidasi data
def baca_csv_bytes(b: bytes) -> pd.DataFrame:
    """Baca CSV (koma atau titik-koma ala Excel Indonesia; BOM UTF-8 ditangani)."""
    df = pd.read_csv(io.BytesIO(b), keep_default_na=False, encoding="utf-8-sig")
    if df.shape[1] == 1 and ";" in str(df.columns[0]):
        df = pd.read_csv(io.BytesIO(b), keep_default_na=False, encoding="utf-8-sig", sep=";")
    df.columns = [str(c).strip() for c in df.columns]
    return df


def tanda_tangan(*data: bytes) -> str:
    h = hashlib.sha1()
    for d in data: h.update(d)
    return h.hexdigest()


def _norm_daftar(x) -> str:
    return "|".join(p.strip() for p in str(x).split("|") if p.strip())


def periksa_data(mk: pd.DataFrame, rg: pd.DataFrame) -> dict:
    """Mengembalikan {"errors": [...], "warnings": [...], "mk": DataFrame bersih / None, "rg": ...}."""
    err, warn = [], []
    mk = mk.copy(); rg = rg.copy()
    mk.columns = [str(c).strip() for c in mk.columns]; rg.columns = [str(c).strip() for c in rg.columns]
    kurang_mk = [c for c in KOLOM_MK if c not in mk.columns]
    kurang_rg = [c for c in KOLOM_RUANG if c not in rg.columns]
    if kurang_mk: err.append(f"File mata kuliah kekurangan kolom: {', '.join(kurang_mk)}")
    if kurang_rg: err.append(f"File ruang kekurangan kolom: {', '.join(kurang_rg)}")
    if err: return {"errors": err, "warnings": warn, "mk": None, "rg": None}
    if len(mk) == 0: err.append("File mata kuliah kosong.")
    if len(rg) == 0: err.append("File ruang kosong.")
    if err: return {"errors": err, "warnings": warn, "mk": None, "rg": None}

    for c in ["id", "kode", "nama", "kelas", "semester", "tipe_ruang"]: mk[c] = mk[c].astype(str).str.strip()
    for c in ["kelompok", "dosen"]: mk[c] = mk[c].map(_norm_daftar)
    rg["ruang"] = rg["ruang"].astype(str).str.strip(); rg["tipe"] = rg["tipe"].astype(str).str.strip()
    for df, kols, nama in [(mk, ["sks", "mhs"], "mata kuliah"), (rg, ["kapasitas"], "ruang")]:
        for c in kols:
            v = pd.to_numeric(df[c], errors="coerce")
            bad = df.index[v.isna() | (v < 1) | (v != v.round())].tolist()
            if bad: err.append(f"Kolom '{c}' (file {nama}) harus bilangan bulat >= 1; baris bermasalah: {[b + 2 for b in bad[:8]]}")
            else: df[c] = v.astype(int)
    if (mk["id"] == "").any() or mk["id"].duplicated().any():
        err.append("Kolom 'id' harus terisi dan unik: " + ", ".join(sorted(set(mk.loc[mk["id"].duplicated(keep=False), "id"]))[:8]))
    if rg["ruang"].duplicated().any(): err.append("Nama ruang harus unik.")
    for c in ["kelompok", "dosen"]:
        kosong = mk.index[mk[c] == ""].tolist()
        if kosong: err.append(f"Kolom '{c}' kosong pada baris: {[b + 2 for b in kosong[:8]]}")
    if err: return {"errors": err, "warnings": warn, "mk": None, "rg": None}

    if (mk["sks"] > len(SLOT)).any(): err.append(f"Ada sesi dengan SKS lebih dari {len(SLOT)} slot per hari.")
    tipe_ada = set(rg["tipe"])
    tipe_tak_ada = sorted(set(mk["tipe_ruang"]) - tipe_ada)
    if tipe_tak_ada: err.append(f"tipe_ruang tidak ada di file ruang: {tipe_tak_ada} (tipe yang tersedia: {sorted(tipe_ada)})")
    else:
        tanpa = [r.id for r in mk.itertuples()
                 if not ((rg["tipe"] == r.tipe_ruang) & (rg["kapasitas"] >= r.mhs)).any()]
        if tanpa: err.append(f"Tidak ada ruang yang cukup (tipe & kapasitas) untuk: {tanpa[:8]}")
    efektif = len(HARI) * len(SLOT) - len(SLOT_TERLARANG)
    for kol, label in [("dosen", "Dosen"), ("kelompok", "Kelompok")]:
        beban = {}
        for r in mk.itertuples():
            for x in getattr(r, kol).split("|"): beban[x] = beban.get(x, 0) + r.sks
        for x, b in sorted(beban.items(), key=lambda kv: -kv[1]):
            if b > efektif: err.append(f"{label} '{x}' butuh {b} slot/minggu, melebihi slot efektif ({efektif}).")
            elif b > 0.7 * efektif: warn.append(f"{label} '{x}' sangat padat ({b} dari {efektif} slot).")
    if len(mk) < 60: warn.append(f"Jumlah kelas {len(mk)} (< 60 yang diminta tugas); aplikasi tetap dapat dijalankan.")
    if err: return {"errors": err, "warnings": warn, "mk": None, "rg": None}
    return {"errors": [], "warnings": warn, "mk": mk, "rg": rg}


def bangun_masalah(mk: pd.DataFrame, rg: pd.DataFrame, w_keras: float = 1000.0) -> MasalahUAS:
    return MasalahUAS(muat_data(mk, rg), w_keras=w_keras)


def ringkasan_data(m: MasalahUAS) -> dict:
    return {"Kelas/sesi": m.N, "Mata kuliah unik": len({s["kode"] for s in m.sesi}), "Dosen": m.D,
            "Ruang": m.R, "Kelompok mhs": m.G, "Total slot kuliah": int(m.sks.sum())}


# ----------------------------------------------------------------------------- parameter & eksekusi
def buat_parameter(pop, anggaran, pc, pm, seleksi, crossover="uniform", elitisme=2,
                   repair=True, adaptif=True, imigran=0.0, ukuran_turnamen=3) -> ParameterUAS:
    pop, anggaran, elitisme = int(pop), int(anggaran), int(elitisme)
    if pop < 4: raise ValueError("Ukuran populasi minimal 4.")
    if not (0 <= elitisme <= pop - 2): raise ValueError("Elitisme harus antara 0 dan (populasi - 2).")
    if anggaran < 2 * pop: raise ValueError(f"Anggaran evaluasi minimal 2 x populasi ({2 * pop}).")
    if not (0 <= pc <= 1) or not (0 <= pm <= 1): raise ValueError("pc dan pm harus di antara 0 dan 1.")
    if seleksi not in ("tournament", "roulette"): raise ValueError("Seleksi tidak dikenal.")
    if crossover not in ("onepoint", "uniform", "kelompok"): raise ValueError("Crossover tidak dikenal.")
    if not (0 <= imigran < 0.5): raise ValueError("Fraksi random immigrants harus 0 sampai < 0,5.")
    return ParameterUAS(ukuran_pop=pop, generasi=anggaran // pop - 1, pc=float(pc), pm=float(pm), elitisme=elitisme,
                        seleksi=seleksi, ukuran_turnamen=int(ukuran_turnamen), crossover=crossover, enc="opsi",
                        repair=bool(repair), mutasi_adaptif=bool(adaptif), imigran=float(imigran))


def jalankan(m: MasalahUAS, par: ParameterUAS, seed: int, callback=None):
    return jalankan_ga(m, par, int(seed), callback)


# ----------------------------------------------------------------------------- tabel keluaran
def tabel_pelanggaran(m: MasalahUAS, kromosom) -> pd.DataFrame:
    c = m.evaluasi(np.asarray(kromosom), rincian=True)["komponen"]
    baris = []
    for k in KOMPONEN_KERAS:
        n = int(c[k][0]); baris.append({"Jenis": "Keras", "Kendala": DESKRIPSI[k], "Jumlah": n, "Bobot": m.w_keras, "Kontribusi biaya": n * m.w_keras})
    for k in KOMPONEN_LUNAK:
        n = int(c[k][0]); baris.append({"Jenis": "Lunak", "Kendala": DESKRIPSI[k], "Jumlah": n, "Bobot": m.bobot[k], "Kontribusi biaya": n * m.bobot[k]})
    return pd.DataFrame(baris)


def daftar_bentrok(m: MasalahUAS, kromosom) -> pd.DataFrame:
    """Rincian bentrok dosen/ruang/kelompok: tiap baris = satu sumber daya pada satu slot yang dipakai >1 sesi."""
    start, ruang = m.dekode(np.asarray(kromosom)); start, ruang = start[0], ruang[0]
    pakai = {"Dosen": {}, "Ruang": {}, "Kelompok": {}}
    for i, s in enumerate(m.sesi):
        for k in range(s["sks"]):
            sl = int(start[i]) + k
            pakai["Ruang"].setdefault((m.nama_ruang[ruang[i]], sl), []).append(s["id"])
            for d in s["dosen"]: pakai["Dosen"].setdefault((d, sl), []).append(s["id"])
            for g in s["kelompok"]: pakai["Kelompok"].setdefault((g, sl), []).append(s["id"])
    baris = []
    for jenis, d in pakai.items():
        for (nama, sl), ids in sorted(d.items(), key=lambda kv: (kv[0][1], kv[0][0])):
            if len(ids) > 1:
                h, j = divmod(sl, m.H)
                baris.append({"Jenis": jenis, "Sumber daya": nama, "Hari": m.hari[min(h, m.n_hari - 1)],
                              "Jam": m.nama_slot[min(j, m.H - 1)], "Sesi bentrok": ", ".join(ids)})
    return pd.DataFrame(baris, columns=["Jenis", "Sumber daya", "Hari", "Jam", "Sesi bentrok"])


def daftar_nilai(m: MasalahUAS, jenis: str):
    return {"Kelompok mahasiswa": m.daftar_kelompok, "Dosen": m.daftar_dosen, "Ruang": m.nama_ruang}[jenis]


def grid_jadwal(m: MasalahUAS, kromosom, jenis: str, nilai: str) -> pd.DataFrame:
    """Tampilan hari x jam untuk satu kelompok / dosen / ruang."""
    start, ruang = m.dekode(np.asarray(kromosom)); start, ruang = start[0], ruang[0]
    sel = [[[] for _ in range(m.n_hari)] for _ in range(m.H)]
    for i, s in enumerate(m.sesi):
        if jenis == "Kelompok mahasiswa" and nilai not in s["kelompok"]: continue
        if jenis == "Dosen" and nilai not in s["dosen"]: continue
        if jenis == "Ruang" and m.nama_ruang[ruang[i]] != nilai: continue
        nm = f"{s['nama']} ({s['kelas_label']})"
        if jenis == "Kelompok mahasiswa": teks = f"{nm} @ {m.nama_ruang[ruang[i]]}"
        elif jenis == "Dosen": teks = f"{nm} @ {m.nama_ruang[ruang[i]]} [{'+'.join(s['kelompok'])}]"
        else: teks = f"{nm} - {'; '.join(s['dosen'])}"
        h, j = divmod(int(start[i]), m.H)
        for k in range(s["sks"]):
            if j + k < m.H and h < m.n_hari: sel[j + k][h].append(teks)
    df = pd.DataFrame([[" || ".join(c) for c in baris] for baris in sel], index=m.nama_slot, columns=m.hari)
    df.index.name = "Jam"
    return df


# ----------------------------------------------------------------------------- ekspor
def ekspor_csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")          # BOM agar Excel Windows membaca UTF-8 dengan benar


def tabel_parameter(m, par, h, seed) -> pd.DataFrame:
    kv = [("Ukuran populasi", par.ukuran_pop), ("Generasi", par.generasi), ("pc", par.pc), ("pm", par.pm),
          ("Seleksi", par.seleksi), ("Crossover", par.crossover), ("Elitisme", par.elitisme),
          ("Repair", par.repair), ("Mutasi adaptif", par.mutasi_adaptif), ("Random immigrants", par.imigran),
          ("Seed", seed), ("W_KERAS", m.w_keras), ("Biaya terbaik", h.biaya), ("Pelanggaran keras", h.keras),
          ("Penalti lunak", h.lunak), ("Evaluasi terpakai", h.n_evaluasi), ("Generasi layak pertama", h.gen_layak_pertama),
          ("Waktu (detik)", round(h.waktu, 2)), ("Jumlah sesi", m.N)]
    return pd.DataFrame(kv, columns=["Parameter", "Nilai"]).astype({"Nilai": str})


def ekspor_excel(m: MasalahUAS, h, par, seed, jadwal: pd.DataFrame = None) -> bytes:
    jadwal = m.jadwal_df(h.terbaik) if jadwal is None else jadwal
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        jadwal.to_excel(w, sheet_name="Jadwal", index=False)
        for jenis, nama_sheet in [("Kelompok mahasiswa", "Per Kelompok"), ("Dosen", "Per Dosen"), ("Ruang", "Per Ruang")]:
            baris = 0
            for nilai in daftar_nilai(m, jenis):
                pd.DataFrame([[f"{jenis}: {nilai}"]]).to_excel(w, sheet_name=nama_sheet, startrow=baris, index=False, header=False)
                grid_jadwal(m, h.terbaik, jenis, nilai).to_excel(w, sheet_name=nama_sheet, startrow=baris + 1)
                baris += m.H + 4
        tabel_pelanggaran(m, h.terbaik).to_excel(w, sheet_name="Pelanggaran", index=False)
        tabel_parameter(m, par, h, seed).to_excel(w, sheet_name="Parameter", index=False)
        pd.DataFrame({"generasi": np.arange(len(h.riwayat["biaya_terbaik"])), "biaya_terbaik": h.riwayat["biaya_terbaik"],
                      "biaya_rata": h.riwayat["biaya_rata"], "keragaman": h.riwayat["keragaman"]}).to_excel(w, sheet_name="Konvergensi", index=False)
        for ws in w.book.worksheets:                              # lebar kolom agar terbaca
            for kol in ws.columns:
                lebar = max((len(str(c.value)) for c in kol if c.value is not None), default=8)
                ws.column_dimensions[kol[0].column_letter].width = min(max(10, lebar + 2), 60)
    return buf.getvalue()

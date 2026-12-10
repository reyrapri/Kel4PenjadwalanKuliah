"""Tes aplikasi: logika (app_logika.py) diuji penuh; app.py diuji dengan Streamlit TIRUAN
(memastikan alur kode kita berjalan; bukan pengganti uji nyata di Streamlit). Jalankan: python test_app.py"""
import io, os, runpy, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import app_logika as al
from data_uas import muat_data
from model_uas import MasalahUAS, solusi_acak_layak
from ga_uas import jalankan_ga

BASE = Path(__file__).resolve().parent
MK_B = (BASE / "data" / "mata_kuliah.csv").read_bytes(); RG_B = (BASE / "data" / "ruang.csv").read_bytes()
MK, RG = al.baca_csv_bytes(MK_B), al.baca_csv_bytes(RG_B)
ST = al.PRESET["Terbaik hasil eksperimen (populasi 25)"]


def _cek(mk=None, rg=None):
    return al.periksa_data(MK if mk is None else mk, RG if rg is None else rg)


# ------------------------------------------------------------------ validasi data
def test_data_bawaan_lolos_validasi():
    r = _cek(); assert r["errors"] == [] and r["mk"] is not None and len(r["mk"]) == 61


def test_validasi_menangkap_kesalahan():
    assert any("kekurangan kolom" in e for e in _cek(mk=MK.drop(columns=["sks"]))["errors"])
    assert any("kekurangan kolom" in e for e in _cek(rg=RG.drop(columns=["tipe"]))["errors"])
    d = MK.copy(); d.loc[1, "id"] = d.loc[0, "id"]; assert any("unik" in e for e in _cek(mk=d)["errors"])
    d = MK.copy(); d.loc[0, "sks"] = 0; assert any("'sks'" in e for e in _cek(mk=d)["errors"])
    d = MK.copy(); d["mhs"] = d["mhs"].astype(object); d.loc[0, "mhs"] = "abc"; assert any("'mhs'" in e for e in _cek(mk=d)["errors"])
    d = MK.copy(); d.loc[0, "mhs"] = 5000; assert any("Tidak ada ruang" in e for e in _cek(mk=d)["errors"])
    d = MK.copy(); d.loc[0, "tipe_ruang"] = "studio"; assert any("tipe_ruang" in e for e in _cek(mk=d)["errors"])
    d = MK.copy(); d.loc[0, "dosen"] = ""; assert any("'dosen' kosong" in e for e in _cek(mk=d)["errors"])
    d = MK.copy(); d.loc[0, "sks"] = 13; assert any("lebih dari" in e for e in _cek(mk=d)["errors"])
    r = _cek(rg=RG.iloc[0:0]); assert any("ruang kosong" in e for e in r["errors"])
    d = pd.concat([MK] * 3, ignore_index=True); d["id"] = [f"X{i}" for i in range(len(d))]     # beban dosen 3x (72 slot) -> mustahil
    assert any("melebihi slot efektif" in e for e in _cek(mk=d)["errors"])


def test_data_contoh_unggah_valid():
    mk = al.baca_csv_bytes((BASE / "data" / "contoh_unggah" / "mata_kuliah.csv").read_bytes())
    rg = al.baca_csv_bytes((BASE / "data" / "contoh_unggah" / "ruang.csv").read_bytes())
    r = al.periksa_data(mk, rg); assert r["errors"] == [] and len(mk) == 40 and any("< 60" in w for w in r["warnings"])
    m = al.bangun_masalah(r["mk"], r["rg"]); assert m.N == 40


def test_peringatan_data_kecil():
    r = _cek(mk=MK.iloc[:20]); assert r["errors"] == [] and any("< 60" in w for w in r["warnings"])


def test_baca_csv_titik_koma_dan_bom():
    pk = MK[al.KOLOM_MK].copy().astype(str)
    b = ("\ufeff" + pk.to_csv(index=False, sep=";")).encode("utf-8")           # gaya Excel Indonesia
    d = al.baca_csv_bytes(b); assert list(d.columns) == al.KOLOM_MK and len(d) == 61
    assert al.periksa_data(d, RG)["errors"] == []


def test_muat_data_dataframe_sama_dengan_path():
    a = muat_data("data/mata_kuliah.csv", "data/ruang.csv"); b = muat_data(MK, RG)
    assert a["sesi"] == b["sesi"] and a["ruang"] == b["ruang"]


# ------------------------------------------------------------------ parameter & eksekusi
def test_buat_parameter_dan_validasi():
    p = al.buat_parameter(25, 20100, 0.6, 0.01, "tournament"); assert p.generasi == 803 and p.repair and p.mutasi_adaptif
    assert al.buat_parameter(100, 20100, 0.8, 0.03, "roulette").generasi == 200
    for kw in [dict(pop=2), dict(elitisme=24), dict(anggaran=30), dict(pc=1.5), dict(pm=-1), dict(seleksi="x"), dict(crossover="x"), dict(imigran=0.9)]:
        a = dict(pop=25, anggaran=20100, pc=0.6, pm=0.01, seleksi="tournament"); a.update(kw)
        try: al.buat_parameter(**a); assert False, kw
        except ValueError: pass


def test_callback_tidak_mengubah_hasil_dan_cocok_dengan_hasil_eksperimen():
    m = al.bangun_masalah(MK, RG); par = al.buat_parameter(anggaran=20100, **ST)
    calls = []; h = al.jalankan(m, par, 3, lambda g, t, b, k: calls.append((g, t)))
    assert len(calls) == par.generasi + 1 and calls[-1] == (par.generasi, par.generasi)
    h2 = jalankan_ga(m, par, 3); assert h.biaya == h2.biaya and np.array_equal(h.terbaik, h2.terbaik)   # tanpa callback sama persis
    f = pd.read_csv("hasil/eksperimen/final_per_run.csv")
    tersimpan = f[(f.metode == "AG UAS terbaik (grid diperluas)") & (f.seed == 3)].biaya.iloc[0]
    assert abs(h.biaya - tersimpan) < 1e-9            # aplikasi mereproduksi hasil eksperimen Tahap 5


# ------------------------------------------------------------------ tabel keluaran
def _hasil_kecil():
    m = al.bangun_masalah(MK, RG); par = al.buat_parameter(25, 3000, 0.6, 0.01, "tournament")
    return m, par, al.jalankan(m, par, 1)


def test_tabel_pelanggaran_konsisten_dengan_evaluasi():
    m = al.bangun_masalah(MK, RG); rng = np.random.default_rng(0)
    for g in [m.inisialisasi(rng, 1)[0], solusi_acak_layak(m, rng)]:
        e = m.evaluasi(g); t = al.tabel_pelanggaran(m, g)
        assert t[t.Jenis == "Keras"].Jumlah.sum() == e["keras"][0]
        assert abs(t["Kontribusi biaya"].sum() - e["biaya"][0]) < 1e-9


def test_daftar_bentrok_cocok_dengan_evaluasi():
    m = al.bangun_masalah(MK, RG); g = m.inisialisasi(np.random.default_rng(1), 1)[0]
    c = m.evaluasi(g, rincian=True)["komponen"]; b = al.daftar_bentrok(m, g)
    assert len(b) > 0
    for jenis, kunci in [("Dosen", "dosen"), ("Ruang", "ruang"), ("Kelompok", "kelompok")]:
        x = b[b.Jenis == jenis]; excess = sum(len(s.split(", ")) - 1 for s in x["Sesi bentrok"])
        assert excess == c[kunci][0], jenis
    m2, par, h = _hasil_kecil()
    if h.keras == 0: assert len(al.daftar_bentrok(m2, h.terbaik)) == 0


def test_grid_jadwal_memuat_semua_sesi():
    m = al.bangun_masalah(MK, RG); g = solusi_acak_layak(m, np.random.default_rng(2))
    assert m.evaluasi(g)["keras"][0] == 0
    for jenis, kunci in [("Kelompok mahasiswa", "kelompok"), ("Dosen", "dosen")]:
        for nilai in al.daftar_nilai(m, jenis):
            grid = al.grid_jadwal(m, g, jenis, nilai)
            assert grid.shape == (m.H, m.n_hari)
            terisi = int((grid != "").sum().sum())
            harapan = sum(s["sks"] for s in m.sesi if nilai in s[kunci])
            assert terisi == harapan, (jenis, nilai)
            assert not grid.apply(lambda col: col.str.contains(r"\|\|")).any().any()      # layak -> tak ada sel ganda
    r = al.grid_jadwal(m, g, "Ruang", m.nama_ruang[0]); assert r.shape == (m.H, m.n_hari)


# ------------------------------------------------------------------ ekspor
def test_tabel_jadwal_html_memuat_semua_sesi_dan_bentrok():
    import app_tema as tema
    m, par, h = _hasil_kecil(); g = h.terbaik
    for jenis in ["Kelompok mahasiswa", "Dosen", "Ruang"]:
        total = 0
        for nilai in al.daftar_nilai(m, jenis):
            html = tema.tabel_jadwal_html(m, g, jenis, nilai)
            assert html.startswith("<div") and html.count("<table") == 1 and "Senin" in html and "Jumat" in html
            total += html.count('class="blok"') + html.count('class="mini"')
        assert total >= m.N                       # tiap sesi tampil minimal sekali (sebagai blok atau kartu bentrok)
    kel = al.daftar_nilai(m, "Kelompok mahasiswa")
    if h.keras == 0: assert "mini" not in tema.tabel_jadwal_html(m, g, "Kelompok mahasiswa", kel[0])
    nol = np.zeros(m.N, dtype=int)                # semua sesi memakai opsi pertama -> pasti ada bentrok
    assert any("mini" in tema.tabel_jadwal_html(m, nol, "Kelompok mahasiswa", k) for k in kel)
    assert any("libur" in tema.tabel_jadwal_html(m, g, "Kelompok mahasiswa", k) for k in kel)   # Jumat 12.00 dikosongkan


def test_panduan_interaktif_muncul_sekali_dan_isinya_lengkap():
    import app_panduan as pg
    assert len(pg.LANGKAH) == 6
    for i, d in enumerate(pg.LANGKAH):
        html = pg._isi_langkah(i)
        assert f"Langkah {i + 1} dari 6" in html and d["judul"] in html and "tur-tips" in html and html.count("<i") == 6
    assert pg._isi_langkah(0).count('class="on"') == 1
    st = _jalankan_app()                                  # pertama dibuka: panduan ditandai sudah tampil
    assert st.session_state.get("panduan_ditampilkan") is True and st.session_state.get("tur_langkah") == 0


def test_judul_huruf_kapital_di_awal_kata():
    import app_tema as tema
    assert tema.judul("aturan yang dipakai saat menyusun jadwal") == "Aturan yang Dipakai saat Menyusun Jadwal"
    assert tema.judul("ringkasan data") == "Ringkasan Data" and tema.judul("unduh data CSV dan Excel") == "Unduh Data CSV dan Excel"
    assert tema.judul("yang pertama") == "Yang Pertama"


def test_ekspor_csv_dan_excel():
    m, par, h = _hasil_kecil(); jadwal = m.jadwal_df(h.terbaik)
    csv = al.ekspor_csv(jadwal); assert csv.startswith(b"\xef\xbb\xbf")
    assert len(pd.read_csv(io.BytesIO(csv), encoding="utf-8-sig")) == m.N
    x = al.ekspor_excel(m, h, par, 1, jadwal)
    sheets = pd.ExcelFile(io.BytesIO(x)).sheet_names
    assert sheets == ["Jadwal", "Per Kelompok", "Per Dosen", "Per Ruang", "Pelanggaran", "Parameter", "Konvergensi"]
    assert len(pd.read_excel(io.BytesIO(x), sheet_name="Jadwal")) == m.N
    assert len(pd.read_excel(io.BytesIO(x), sheet_name="Konvergensi")) == par.generasi + 1
    pr = pd.read_excel(io.BytesIO(x), sheet_name="Parameter"); assert "Seed" in set(pr.Parameter)


# ------------------------------------------------------------------ app.py dengan Streamlit tiruan
class _Ctx:
    def __init__(self, st): self._st = st
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def __getattr__(self, n): return getattr(self._st, n)


class _Bar:
    def __init__(self, st): self.st = st
    def progress(self, v, text=None): self.st.progress_calls.append(v)
    def empty(self): self.st.progress_calls.append("kosong")


class StubSt:
    def __init__(self, sumber="bawaan", jalankan=True, upload=None, pilihan=None, override=None):
        self.cfg = dict(sumber=sumber, jalankan=jalankan, upload=upload or {}, pilihan=pilihan, override=override or {})
        self.session_state = {}; self.sidebar = self
        self.errors, self.warnings, self.infos, self.successes = [], [], [], []
        self.dfs, self.figs, self.downloads, self.progress_calls, self.metrics = [], [], [], [], []
    def __getattr__(self, n):                           # fungsi tampilan lain: abaikan
        return lambda *a, **k: None
    def set_page_config(self, **k): pass
    def dialog(self, *a, **k):                           # st.dialog tiruan: dekorator yang mengembalikan fungsi aslinya
        return lambda fn: fn
    def radio(self, label, options, **k): return options[1] if (label == "Sumber data" and self.cfg["sumber"] == "unggah") else options[0]
    def selectbox(self, label, options, index=0, **k):
        return self.cfg["pilihan"] if (label == "Mode penyusunan" and self.cfg["pilihan"]) else options[index]
    def number_input(self, label, min_value=None, max_value=None, value=0, step=None, **k):
        for kunci, v in self.cfg["override"].items():
            if kunci in label: return v
        return value
    def slider(self, label, min_value=None, max_value=None, value=0, step=None, **k): return value
    def checkbox(self, label, value=False, **k): return value
    def button(self, label, **k): return self.cfg["jalankan"] if "Susun" in label else False
    def file_uploader(self, label, **k): return self.cfg["upload"].get(label)
    def columns(self, n, **k): return [_Ctx(self) for _ in range(len(n) if hasattr(n, "__len__") else n)]
    def tabs(self, labels): return [_Ctx(self) for _ in labels]
    def expander(self, *a, **k): return _Ctx(self)
    def spinner(self, *a, **k): return _Ctx(self)
    def progress(self, v=0, text=None): self.progress_calls.append(v); return _Bar(self)
    def download_button(self, label, data=None, **k): self.downloads.append((label, data)); return False
    def pyplot(self, fig, **k): self.figs.append(fig)
    def dataframe(self, df, **k): self.dfs.append(df)
    def metric(self, label, value, **k): self.metrics.append((label, value))
    def error(self, m, **k): self.errors.append(str(m))
    def warning(self, m, **k): self.warnings.append(str(m))
    def info(self, m, **k): self.infos.append(str(m))
    def success(self, m, **k): self.successes.append(str(m))


class _Upload:
    def __init__(self, b): self.b = b
    def getvalue(self): return self.b


def _jalankan_app(**kw):
    st = StubSt(**kw); sys.modules["streamlit"] = st
    try: runpy.run_path(str(BASE / "app.py"), run_name="__main__")
    finally: sys.modules.pop("streamlit", None)
    return st


def test_app_bawaan_dijalankan_dan_menyimpan_hasil():
    st = _jalankan_app()
    assert st.errors == [] and "hasil" in st.session_state
    h = st.session_state["hasil"]["h"]; assert h.keras == 0 and st.successes
    assert ("Kelas/sesi", 61) in st.metrics
    assert len(st.figs) == 1 and len(st.progress_calls) > 50
    nama = [n for n, _ in st.downloads]; assert any("CSV" in n for n in nama) and any("Excel" in n for n in nama)
    xlsx = [d for n, d in st.downloads if "Excel" in n][0]; assert pd.ExcelFile(io.BytesIO(xlsx)).sheet_names[0] == "Jadwal"
    assert [tuple(d.shape) for d in st.dfs] == [(61, 14), (11, 4), (12, 5), (61, 10), (12, 5)]   # data kelas, ruang, tabel teks hari x jam, daftar jadwal, pelanggaran


def test_app_tanpa_klik_tidak_menjalankan_ga():
    st = _jalankan_app(jalankan=False)
    assert "hasil" not in st.session_state and st.errors == [] and st.infos and ("Dosen", 22) in st.metrics


def test_app_unggah_csv_sendiri_dan_csv_rusak():
    ok = _jalankan_app(sumber="unggah", upload={"File mata_kuliah.csv": _Upload(MK_B), "File ruang.csv": _Upload(RG_B)})
    assert ok.errors == [] and "hasil" in ok.session_state
    rusak = _jalankan_app(sumber="unggah", upload={"File mata_kuliah.csv": _Upload(MK[al.KOLOM_MK].drop(columns=["sks"]).to_csv(index=False).encode()),
                                                   "File ruang.csv": _Upload(RG_B)})
    assert any("kekurangan kolom" in e for e in rusak.errors) and "hasil" not in rusak.session_state
    kosong = _jalankan_app(sumber="unggah")
    assert kosong.infos and "hasil" not in kosong.session_state and kosong.errors == []


def test_app_parameter_manual_tidak_valid_menampilkan_error():
    st = _jalankan_app(pilihan="Manual", override={"Anggaran": 30})
    assert any("Anggaran evaluasi minimal" in e for e in st.errors) and "hasil" not in st.session_state


def test_app_preset_lain_dan_data_baru_membuang_hasil_lama():
    st = _jalankan_app(pilihan="Terbaik grid tugas (populasi 50)", override={"Anggaran": 2000})
    assert "hasil" in st.session_state and st.session_state["hasil"]["par"].ukuran_pop == 50
    ref = _jalankan_app(jalankan=False)
    ref.session_state.update({"tt": "lain", "hasil": {"x": 1}})              # simulasi data berganti
    sys.modules["streamlit"] = ref
    try: runpy.run_path(str(BASE / "app.py"), run_name="__main__")
    finally: sys.modules.pop("streamlit", None)
    assert "hasil" not in ref.session_state


if __name__ == "__main__":
    for nama, fn in list(globals().items()):
        if nama.startswith("test_"):
            fn(); print("OK ", nama)

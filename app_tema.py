"""Tema tampilan aplikasi (warna hijau-emas Universitas Palangka Raya). Hanya tampilan, tanpa logika."""
import base64
import html as _h
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
LOGO = BASE / "assets" / "logo_upr.png"

HIJAU, HIJAU_TUA, EMAS, TEKS, ABU = "#1B6B45", "#0F4C32", "#D9A21B", "#1C2B24", "#5B6B63"
# pasangan (latar, aksen) untuk kartu mata kuliah
PALET = [("#E3F1E8", "#1B6B45"), ("#FCF1D2", "#B88A0B"), ("#E0ECF7", "#2B5C8A"), ("#F6E2DD", "#9C4A35"),
         ("#EBE4F3", "#5E4A8B"), ("#DDF0EF", "#1F6E6A"), ("#F3E8D8", "#8A5A24"), ("#E6EDD7", "#51701F")]

CSS = f"""
<style>
.block-container {{ padding-top: 1.4rem; max-width: 1280px; }}
#MainMenu, footer {{ visibility: hidden; }}
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"] {{ display: none; }}
h1, h2, h3, h4 {{ color: {HIJAU_TUA}; letter-spacing: -0.2px; }}

.hero {{ display:flex; align-items:center; gap:22px; padding:22px 28px; border-radius:12px; margin-bottom:18px;
  background: linear-gradient(120deg, {HIJAU_TUA} 0%, {HIJAU} 70%, #2A8559 100%); border-bottom: 4px solid {EMAS}; }}
.hero img {{ width:80px; height:80px; object-fit:contain; background:#fff; border-radius:50%; padding:5px; }}
.hero .kampus {{ color:{EMAS}; font-size:.8rem; font-weight:700; letter-spacing:.8px; }}
.hero .judul {{ color:#fff; font-size:1.9rem; font-weight:800; line-height:1.2; margin:2px 0 4px 0; }}
.hero .sub {{ color:#DCEBE2; font-size:.95rem; }}
.hero .chips {{ margin-top:10px; display:flex; flex-wrap:wrap; gap:8px; }}
.hero .tag {{ display:inline-block; padding:3px 12px; border-radius:999px; font-size:.76rem;
  background:rgba(255,255,255,.14); color:#fff; border:1px solid rgba(255,255,255,.28); }}

.alur {{ display:flex; flex-wrap:wrap; background:#fff; border:1px solid #DCE6DF; border-radius:8px; margin-bottom:4px; }}
.alur .it {{ flex:1 1 210px; padding:12px 16px; border-left:1px solid #E3EBE5; }}
.alur .it:first-child {{ border-left:none; }}
.alur .no {{ color:{HIJAU}; font-weight:700; margin-right:6px; }}
.alur b {{ color:{TEKS}; font-size:.92rem; }}
.alur small {{ display:block; color:{ABU}; font-size:.8rem; margin-top:2px; line-height:1.35; }}

.judul-bagian {{ font-size:.95rem; letter-spacing:.2px; color:{HIJAU_TUA}; font-weight:700;
  margin:22px 0 10px 0; display:flex; align-items:center; gap:10px; }}
.judul-bagian::after {{ content:""; flex:1; height:1px; background:#D5E2D9; }}

[data-testid="stMetric"] {{ background:#fff; border:1px solid #DCE6DF; border-radius:8px; padding:12px 14px; }}
[data-testid="stMetricLabel"] p {{ color:{ABU}; font-size:.8rem; }}
[data-testid="stMetricValue"] {{ color:{HIJAU_TUA}; font-weight:700; }}

section[data-testid="stSidebar"][aria-expanded="true"] {{ min-width: 340px; width: 340px; }}
[data-testid="stSidebar"] {{ border-right: 1px solid #D5E2D9; }}
[data-testid="stSidebar"] .stButton > button {{ width: 100%; padding: .7rem 1rem; font-size: 1rem; }}
[data-testid="stSidebar"] label p {{ font-weight: 600; color: {TEKS}; font-size: .88rem; }}
.sb-brand {{ display:flex; align-items:center; gap:10px; padding:4px 0 12px 0; margin-bottom:4px; border-bottom:1px solid #D5E2D9; }}
.sb-brand img {{ width:42px; height:42px; object-fit:contain; }}
.sb-brand b {{ color:{HIJAU_TUA}; font-size:.95rem; line-height:1.15; display:block; }}
.sb-brand span {{ color:{ABU}; font-size:.75rem; }}
.lng {{ margin:20px 0 6px 0; padding-top:14px; border-top:1px solid #D5E2D9; }}
.lng.pertama {{ border-top:none; padding-top:0; margin-top:6px; }}
.lng b {{ display:block; color:{HIJAU_TUA}; font-size:.78rem; letter-spacing:.2px; font-size:.95rem; }}
.lng small {{ display:block; color:{ABU}; font-size:.8rem; line-height:1.35; margin-top:2px; }}
.chip-ok {{ display:flex; align-items:center; gap:8px; padding:7px 12px; border-radius:6px; background:#E6F1EA; color:{HIJAU_TUA};
  font-size:.82rem; font-weight:600; margin:8px 0 2px 0; }}
.chip-ok::before {{ content:""; width:8px; height:8px; border-radius:50%; background:{HIJAU}; display:inline-block; }}

.stButton > button[kind="primary"], .stDownloadButton > button {{ background:{HIJAU}; color:#fff; border:none;
  border-radius:6px; font-weight:600; padding:.55rem 1.1rem; }}
.stButton > button[kind="primary"]:hover, .stDownloadButton > button:hover {{ background:{HIJAU_TUA}; color:#fff; border:none; }}

.stTabs [data-baseweb="tab-list"] {{ gap:6px; border-bottom:1px solid #D5E2D9; }}
.stTabs [data-baseweb="tab"] {{ background:transparent; padding:8px 14px; color:{ABU}; border-radius:0; }}
.stTabs [aria-selected="true"] {{ color:{HIJAU_TUA} !important; font-weight:700; }}
.stTabs [data-baseweb="tab-highlight"] {{ background:{HIJAU}; height:3px; }}

[data-testid="stExpander"] {{ border:1px solid #D5E2D9; border-radius:8px; background:#fff; }}
[data-testid="stDataFrame"] {{ border:1px solid #DCE6DF; border-radius:6px; }}

.aturan {{ display:flex; flex-wrap:wrap; gap:14px; }}
.aturan > div {{ flex:1 1 330px; background:#fff; border:1px solid #DCE6DF; border-radius:10px; padding:16px 20px; }}
.aturan .wajib {{ border-top:3px solid {HIJAU}; }}
.aturan .upaya {{ border-top:3px solid {EMAS}; }}
.aturan h4 {{ margin:0 0 8px 0; font-size:1rem; color:{HIJAU_TUA}; }}
.aturan p {{ margin:0; color:{TEKS}; font-size:.9rem; line-height:1.7; }}
.aturan p b {{ color:{HIJAU_TUA}; }}

.jadwal-wrap {{ overflow-x:auto; border:1px solid #D5E2D9; border-radius:8px; background:#fff; }}
table.jadwal {{ border-collapse:collapse; width:100%; min-width:900px; table-layout:fixed; font-size:.78rem; }}
table.jadwal th {{ background:{HIJAU_TUA}; color:#fff; padding:10px 6px; font-size:.82rem; letter-spacing:.6px; border:1px solid #0B3A26; }}
table.jadwal th.pojok {{ width:92px; background:#0B3A26; color:{EMAS}; }}
table.jadwal th.jam {{ background:#EEF4F0; color:{HIJAU_TUA}; font-size:.74rem; letter-spacing:0; border:1px solid #DCE6DF; text-align:center; }}
table.jadwal td {{ border:1px solid #E4ECE6; height:46px; padding:0; vertical-align:top; }}
table.jadwal td.kosong {{ background:#FCFDFC; }}
table.jadwal td.libur {{ background:repeating-linear-gradient(135deg,#F1F3F1,#F1F3F1 6px,#E8EBE8 6px,#E8EBE8 12px);
  color:#8A968F; text-align:center; vertical-align:middle; font-size:.7rem; font-style:italic; }}
table.jadwal td.blok {{ padding:6px 8px; border-left:5px solid {HIJAU}; line-height:1.3; }}
table.jadwal td.blok b {{ display:block; font-size:.8rem; color:{TEKS}; }}
table.jadwal td.blok .meta {{ display:block; color:#44564D; font-size:.72rem; }}
table.jadwal td.blok .jamb {{ display:inline-block; margin-top:3px; padding:0 6px; border-radius:4px; background:rgba(255,255,255,.65); font-size:.7rem; font-weight:600; color:{HIJAU_TUA}; }}
table.jadwal .mini {{ padding:4px 6px; border-bottom:1px solid #F0DAD5; background:#FBE9E5; border-left:4px solid #B5472D; font-size:.72rem; }}
table.jadwal .mini b {{ color:#8C2F1B; }}
.ket-jadwal {{ color:{ABU}; font-size:.8rem; margin:8px 2px 0 2px; }}

.footer-upr {{ text-align:center; color:{ABU}; font-size:.8rem; padding:26px 0 6px 0; margin-top:30px; border-top:1px solid #D5E2D9; }}
.footer-upr b {{ color:{HIJAU_TUA}; }}

.tur-meta {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; }}
.tur-meta .no {{ color:{ABU}; font-size:.82rem; font-weight:600; }}
.tur-meta .titik {{ display:flex; gap:6px; }}
.tur-meta .titik i {{ width:8px; height:8px; border-radius:50%; background:#D5E2D9; display:block; }}
.tur-meta .titik i.on {{ background:{HIJAU}; width:22px; border-radius:6px; }}
.tur-meta .titik i.lalu {{ background:#9CC3AC; }}
.tur-judul {{ font-size:1.45rem; font-weight:800; color:{HIJAU_TUA}; line-height:1.25; margin:2px 0 4px 0; }}
.tur-lokasi {{ display:inline-block; padding:3px 12px; border-radius:999px; background:#E9F1EB; color:{HIJAU_TUA};
  font-size:.78rem; font-weight:600; margin-bottom:12px; }}
.tur-isi {{ font-size:.97rem; line-height:1.7; color:{TEKS}; margin:4px 0 12px 0; }}
.tur-tips {{ border-left:4px solid {EMAS}; background:#FFFBEF; padding:10px 14px; border-radius:0 8px 8px 0;
  font-size:.88rem; line-height:1.55; color:#5A4A12; }}
.tur-tips b {{ color:#7A5F00; }}
</style>
"""


KATA_KECIL = {"yang", "dan", "di", "ke", "dari", "untuk", "pada", "saat", "atau", "dengan", "dalam", "oleh", "per", "sebagai"}


def judul(teks):
    """Huruf Kapital di Awal Kata; kata sambung (yang, dan, di, ...) tetap kecil kecuali di awal. Singkatan dibiarkan."""
    kata = str(teks).split(" ")
    return " ".join(k if (i and k.lower() in KATA_KECIL) else k[:1].upper() + k[1:] for i, k in enumerate(kata))


def _logo_uri():
    if not LOGO.exists():
        return ""
    return "data:image/png;base64," + base64.b64encode(LOGO.read_bytes()).decode()


def terapkan(st):
    st.markdown(CSS, unsafe_allow_html=True)


def banner(st):
    uri = _logo_uri()
    img = f'<img src="{uri}" alt="Logo UPR">' if uri else ""
    st.markdown(
        '<div class="hero">' + img + '<div>'
        '<div class="kampus">Universitas Palangka Raya &middot; Fakultas Teknik</div>'
        '<div class="judul">Jadwal Kuliah Digital</div>'
        '<div class="sub">Program Studi Teknik Informatika &middot; Penyusunan jadwal otomatis tanpa bentrok</div>'
        '<div class="chips"><span class="tag">Semester Genap 2025/2026</span>'
        '<span class="tag">Senin &ndash; Jumat &middot; 07.00 &ndash; 17.00</span>'
        '<span class="tag">Dioptimalkan dengan Algoritma Genetika</span></div>'
        '</div></div>', unsafe_allow_html=True)


def bagian(st, teks):
    st.markdown(f'<div class="judul-bagian">{_h.escape(judul(teks))}</div>', unsafe_allow_html=True)


def langkah_awal(st):
    langkah = [("Pilih data", "Gunakan data jadwal Prodi Teknik Informatika yang sudah tersedia, atau unggah berkas CSV milik Anda sendiri."),
               ("Tentukan mode", "Mode Rekomendasi memakai setelan terbaik hasil pengujian. Pengguna lanjutan dapat mengatur sendiri."),
               ("Susun jadwal", "Tekan Susun Jadwal di panel kiri. Sistem menyusun jadwal secara otomatis dan menampilkan kemajuannya."),
               ("Tinjau dan simpan", "Periksa jadwal mingguan per kelompok, dosen, atau ruang, lalu simpan dalam format Excel atau CSV.")]
    isi = "".join(f'<div class="it"><span class="no">{i}</span><b>{_h.escape(judul(j))}</b><small>{_h.escape(k)}</small></div>'
                  for i, (j, k) in enumerate(langkah, 1))
    st.markdown('<div class="alur">' + isi + '</div>', unsafe_allow_html=True)


def aturan(st):
    wajib = ("Jadwal dinyatakan layak bila seluruh syarat berikut terpenuhi. <b>Tidak ada bentrok</b>: seorang dosen tidak mengajar "
             "di dua kelas sekaligus, satu ruang tidak dipakai dua kelas pada jam yang sama, dan satu kelompok mahasiswa tidak "
             "memiliki dua kuliah bersamaan. Ruang yang dipilih harus <b>sesuai jenis dan kapasitasnya</b>, tidak ada sesi yang "
             "melewati batas hari kuliah, dan <b>Jumat pukul 12.00&ndash;12.50</b> dikosongkan.")
    upaya = ("Setelah syarat terpenuhi, sistem berusaha membuat jadwal yang nyaman dijalani. <b>Jam kosong</b> di antara kuliah "
             "mahasiswa dikurangi, <b>beban kuliah</b> dijaga tidak lebih dari 8 jam per hari, kuliah di <b>sore hari</b> "
             "(mulai pukul 15.20) dihindari, dan <b>hari mengajar</b> setiap dosen diratakan. Bagian ini tidak mengurangi "
             "kelayakan jadwal, tetapi menentukan seberapa baik mutunya.")
    st.markdown('<div class="aturan"><div class="wajib"><h4>Syarat yang Harus Terpenuhi</h4><p>' + wajib + '</p></div>'
                '<div class="upaya"><h4>Hal yang Diupayakan</h4><p>' + upaya + '</p></div></div>', unsafe_allow_html=True)


def langkah_sb(sb, no, nama, ket):
    sb.markdown(f'<div class="lng{" pertama" if no == 1 else ""}"><b>{_h.escape(globals()["judul"](nama))}</b>'
                f'<small>{_h.escape(ket)}</small></div>', unsafe_allow_html=True)


def _fmt(x):
    return f"{x:g}".replace(".", ",")


NAMA_MODE = {"Terbaik hasil eksperimen (populasi 25)": "Rekomendasi",
             "Terbaik grid tugas (populasi 50)": "Standar",
             "AG UAS awal (Tahap 3, populasi 100)": "Dasar",
             "Manual": "Atur sendiri"}
DESKRIPSI_MODE = {
    "Rekomendasi": "Setelan paling akurat menurut pengujian. Cocok untuk penggunaan sehari-hari.",
    "Standar": "Setelan seimbang dengan kandidat jadwal lebih banyak. Hasil sedikit di bawah Rekomendasi.",
    "Dasar": "Setelan awal sebelum disetel. Hasilnya kurang optimal; dipakai sebagai pembanding.",
    "Atur sendiri": "Semua pengaturan diubah manual di Pengaturan lanjutan, untuk pengguna yang memahami algoritma genetika."}


def nama_mode(kunci):
    return NAMA_MODE.get(kunci, kunci)


def deskripsi_mode(kunci):
    return DESKRIPSI_MODE.get(nama_mode(kunci), "")


def ringkas_parameter(pop, pc, pm, seleksi, repair=True, adaptif=True):
    nama = {"tournament": "turnamen", "roulette": "roulette wheel"}.get(seleksi, str(seleksi))
    fitur = [x for x, aktif in (("perbaikan bentrok otomatis", repair), ("mutasi adaptif", adaptif)) if aktif]
    return (f"Populasi {int(pop)}, crossover {_fmt(pc)}, mutasi {_fmt(pm)}, seleksi {nama}"
            + (", " + " dan ".join(fitur) + " aktif." if fitur else "."))


def nama_kelompok(kode):
    """S2A -> 'Semester 2 Kelas A'; S6-PP-A -> 'Semester 6 Program Profesional A'; S8 -> 'Semester 8'."""
    k = str(kode).strip()
    mt = re.fullmatch(r"S(\d+)-PP-([A-Za-z0-9]+)", k)
    if mt: return f"Semester {mt.group(1)} Program Profesional {mt.group(2)}"
    mt = re.fullmatch(r"S(\d+)([A-Za-z]?)", k)
    if mt: return f"Semester {mt.group(1)}" + (f" Kelas {mt.group(2)}" if mt.group(2) else "")
    return k


def chip_data_valid(sb):
    sb.markdown('<div class="chip-ok">Data valid dan siap diproses</div>', unsafe_allow_html=True)


def label_kelas(s):
    k = str(s.get("kelas_label", "")).strip()
    return "" if k in ("", "-") else f"Kelas {_h.escape(k)} &middot; "


def tabel_jadwal_html(m, kromosom, jenis, nilai):
    """Jadwal mingguan berbentuk kartu berwarna (hari x jam); sesi 2-4 SKS digabung jadi satu blok."""
    import numpy as np
    start, ruang = m.dekode(np.asarray(kromosom)); start, ruang = start[0], ruang[0]
    H, ND = m.H, m.n_hari
    tampil = []
    for i, s in enumerate(m.sesi):
        r = m.nama_ruang[ruang[i]]
        if jenis == "Kelompok mahasiswa" and nilai not in s["kelompok"]: continue
        if jenis == "Dosen" and nilai not in s["dosen"]: continue
        if jenis == "Ruang" and r != nilai: continue
        h, j = divmod(int(start[i]), H)
        if h < ND: tampil.append(dict(h=h, j=j, n=max(1, min(s["sks"], H - j)), s=s, r=r))
    tampil.sort(key=lambda d: (d["h"], d["j"]))
    warna = {}
    for d in tampil:
        warna.setdefault(d["s"]["kode"], PALET[len(warna) % len(PALET)])
    isi_slot = [[[] for _ in range(H)] for _ in range(ND)]
    for d in tampil:
        for k in range(d["n"]): isi_slot[d["h"]][d["j"] + k].append(d)
    bentrok_hari = [any(len(c) > 1 for c in isi_slot[h]) for h in range(ND)]
    mulai = {(d["h"], d["j"]): d for d in tampil}

    def detail(d):
        s, e = d["s"], _h.escape
        if jenis == "Kelompok mahasiswa": a, b = d["r"], ", ".join(s["dosen"])
        elif jenis == "Dosen": a, b = d["r"], ", ".join(nama_kelompok(x) for x in s["kelompok"])
        else: a, b = ", ".join(nama_kelompok(x) for x in s["kelompok"]), ", ".join(s["dosen"])
        return f'<span class="meta">{e(a)}</span><span class="meta">{e(b)}</span>'

    def rentang(d):
        return (m.nama_slot[d["j"]].split("-")[0] + " - " + m.nama_slot[d["j"] + d["n"] - 1].split("-")[1]).replace(":", ".")

    baris = ['<tr><th class="pojok">Jam</th>' + "".join(f"<th>{_h.escape(x)}</th>" for x in m.hari) + "</tr>"]
    for j in range(H):
        sel = [f'<th class="jam">{_h.escape(m.nama_slot[j]).replace(":", ".")}</th>']
        for h in range(ND):
            if bentrok_hari[h]:
                if isi_slot[h][j]:
                    minis = "".join(f'<div class="mini"><b>{_h.escape(d["s"]["nama"])}</b> {label_kelas(d["s"]).replace(" &middot; ", "")} '
                                    f'&middot; {_h.escape(d["r"])}</div>' for d in isi_slot[h][j])
                    sel.append(f'<td>{minis}</td>')
                else:
                    sel.append('<td class="kosong"></td>')
            elif (h, j) in mulai:
                d = mulai[(h, j)]; bg, fg = warna[d["s"]["kode"]]
                sel.append(f'<td class="blok" rowspan="{d["n"]}" style="background:{bg};border-left-color:{fg}">'
                           f'<b>{_h.escape(d["s"]["nama"])}</b>'
                           f'<span class="meta">{label_kelas(d["s"])}{d["s"]["sks"]} SKS</span>'
                           f'{detail(d)}<span class="jamb">{rentang(d)}</span></td>')
            elif isi_slot[h][j]:
                continue                                    # lanjutan blok di atasnya (rowspan)
            elif m.terlarang[h * H + j]:
                sel.append('<td class="libur">Dikosongkan</td>')
            else:
                sel.append('<td class="kosong"></td>')
        baris.append("<tr>" + "".join(sel) + "</tr>")
    cat = ('<div class="ket-jadwal">Kolom hari berlatar merah muda menandakan ada sesi yang bentrok pada jadwal ini.</div>'
           if any(bentrok_hari) else "")
    return '<div class="jadwal-wrap"><table class="jadwal">' + "".join(baris) + "</table></div>" + cat


def merek_sidebar(sb):
    uri = _logo_uri()
    img = f'<img src="{uri}" alt="UPR">' if uri else ""
    sb.markdown('<div class="sb-brand">' + img + '<div><b>Universitas Palangka Raya</b>'
                '<span>Prodi Teknik Informatika</span></div></div>', unsafe_allow_html=True)


def kaki(st):
    st.markdown('<div class="footer-upr"><b>Universitas Palangka Raya</b> &middot; Fakultas Teknik &middot; '
                'Prodi Teknik Informatika<br>Proyek UAS Algoritma Genetika &middot; Penjadwalan Kuliah</div>',
                unsafe_allow_html=True)

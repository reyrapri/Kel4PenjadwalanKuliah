"""Aplikasi penjadwalan kuliah dengan Algoritma Genetika (Streamlit).
Jalankan:  streamlit run app.py
Semua logika ada di app_logika.py; berkas ini hanya tampilan."""
from pathlib import Path
import streamlit as st
from matplotlib.figure import Figure
import app_logika as al
import app_tema as tema
import app_panduan

BASE = Path(__file__).resolve().parent
st.set_page_config(page_title="Penjadwalan Kuliah TI - Universitas Palangka Raya", layout="wide")


def tampilkan_format():
    st.markdown("**Format File CSV**")
    st.markdown("`mata_kuliah.csv` wajib punya kolom: " + ", ".join(f"`{c}`" for c in al.KOLOM_MK) +
                ". Kolom `kelompok` dan `dosen` boleh berisi beberapa nilai dipisah `|` "
                "(contoh `S6A|S6B`). `tipe_ruang` = `kelas` atau `lab`.")
    st.markdown("`ruang.csv` wajib punya kolom: " + ", ".join(f"`{c}`" for c in al.KOLOM_RUANG) + ".")
    contoh = al.baca_csv_bytes((BASE / "data" / "mata_kuliah.csv").read_bytes())
    st.dataframe(contoh[al.KOLOM_MK].head(6))


def pilih_data(sb):
    sumber = sb.radio("Sumber data", ["Data bawaan Prodi TI UPR", "Unggah CSV sendiri"],
                      help="Data bawaan berisi kelas, dosen, dan ruang Prodi Teknik Informatika UPR semester genap 2025/2026. "
                           "Pilih Unggah CSV sendiri untuk menjadwalkan data lain.")
    if sumber.startswith("Data bawaan"):
        sb.caption("Memakai data kelas, dosen, dan ruang Prodi TI UPR semester genap 2025/2026.")
        return (BASE / "data" / "mata_kuliah.csv").read_bytes(), (BASE / "data" / "ruang.csv").read_bytes()
    sb.caption("Unggah dua file: daftar kelas (mata_kuliah.csv) dan daftar ruang (ruang.csv). Belum punya format-nya? Unduh contoh di bawah.")
    f1 = sb.file_uploader("File mata_kuliah.csv", type=["csv"], key="up_mk")
    f2 = sb.file_uploader("File ruang.csv", type=["csv"], key="up_rg")
    sb.download_button("Unduh contoh mata_kuliah.csv", data=(BASE / "data" / "mata_kuliah.csv").read_bytes(),
                       file_name="contoh_mata_kuliah.csv", mime="text/csv", key="dl_mk")
    sb.download_button("Unduh contoh ruang.csv", data=(BASE / "data" / "ruang.csv").read_bytes(),
                       file_name="contoh_ruang.csv", mime="text/csv", key="dl_rg")
    if f1 is None or f2 is None:
        return None
    return f1.getvalue(), f2.getvalue()


def pilih_parameter(sb):
    tema.langkah_sb(sb, 2, "Penyusunan jadwal", "Pilih mode, lalu tekan Susun Jadwal")
    pilihan = sb.selectbox("Mode penyusunan", list(al.PRESET) + ["Manual"], format_func=tema.nama_mode,
                           help="Mode menentukan seberapa teliti program mencari jadwal. Rekomendasi cocok untuk sebagian besar kasus.")
    sb.caption(tema.deskripsi_mode(pilihan))
    adv = sb.expander(tema.judul("Pengaturan lanjutan"))
    if pilihan == "Manual":
        pop = adv.number_input("Ukuran populasi (jumlah kandidat jadwal)", min_value=4, max_value=500, value=25, step=1,
                               help="Banyaknya kandidat jadwal yang dikembangkan bersamaan pada tiap putaran.")
        pc = adv.slider("Peluang crossover (pc)", 0.0, 1.0, 0.6, 0.05,
                        help="Peluang dua jadwal induk digabung menjadi jadwal baru.")
        pm = adv.slider("Peluang mutasi (pm)", 0.0, 0.3, 0.01, 0.005,
                        help="Peluang tiap sesi kuliah dipindah secara acak. Nilai kecil sudah cukup; terlalu besar merusak jadwal yang bagus.")
        seleksi = adv.selectbox("Seleksi", ["tournament", "roulette"],
                                help="Cara memilih jadwal induk. Tournament: beberapa jadwal diadu, yang terbaik menang. Roulette: peluang terpilih sebanding dengan mutunya.")
        crossover = adv.selectbox("Crossover", ["uniform", "onepoint", "kelompok"],
                                  help="Cara menggabungkan dua induk: uniform (acak per sesi), onepoint (satu titik potong), kelompok (per kelompok mahasiswa).")
        elitisme = adv.number_input("Elitisme (jadwal terbaik yang dipertahankan)", min_value=0, max_value=20, value=2, step=1,
                                    help="Jumlah jadwal terbaik yang langsung dibawa ke putaran berikutnya agar hasil tidak memburuk.")
        repair = adv.checkbox("Perbaiki bentrok otomatis (repair)", value=True,
                              help="Sesi yang bentrok dipindahkan ke slot atau ruang yang lebih aman setelah penggabungan dan mutasi.")
        adaptif = adv.checkbox("Mutasi adaptif", value=True,
                               help="Peluang mutasi naik pelan-pelan saat pencarian macet, lalu turun lagi saat membaik.")
        imigran = adv.slider("Random immigrants (porsi populasi)", 0.0, 0.3, 0.0, 0.05,
                             help="Sebagian populasi diganti jadwal acak baru untuk menjaga keragaman. Pada pengujian tidak membantu, jadi biasanya 0.")
    else:
        p = al.PRESET[pilihan]
        pop, pc, pm, seleksi = p["pop"], p["pc"], p["pm"], p["seleksi"]
        crossover, elitisme, repair, adaptif, imigran = "uniform", 2, True, True, 0.0
        adv.caption(tema.ringkas_parameter(pop, pc, pm, seleksi, repair, adaptif))
    anggaran = adv.number_input("Anggaran pencarian (jumlah jadwal yang dinilai)", min_value=200, max_value=300000,
                                value=al.ANGGARAN_STANDAR, step=1000,
                                help="Batas total jadwal kandidat yang dinilai selama pencarian. Makin besar makin teliti, tetapi makin lama. Standar pengujian: 20.100.")
    adv.caption(f"Setara kira-kira {max(1, int(anggaran) // max(1, int(pop)) - 1)} putaran pencarian.")
    seed = adv.number_input("Seed acak", min_value=0, max_value=1000000, value=0, step=1,
                            help="Angka awal pengacakan. Seed yang sama menghasilkan jadwal yang sama, jadi hasil bisa diulang.")
    return pilihan, dict(pop=pop, anggaran=anggaran, pc=pc, pm=pm, seleksi=seleksi, crossover=crossover,
                         elitisme=elitisme, repair=repair, adaptif=adaptif, imigran=imigran), seed


def grafik_konvergensi(h):
    fig = Figure(figsize=(11, 3.8))
    a1, a2 = fig.subplots(1, 2)
    gen = range(len(h.riwayat["biaya_terbaik"]))
    a1.plot(gen, h.riwayat["biaya_terbaik"], label="terbaik", color="#1B6B45", lw=2)
    a1.plot(gen, h.riwayat["biaya_rata"], label="rata-rata populasi", color="#D9A21B", alpha=0.85)
    if min(h.riwayat["biaya_terbaik"]) > 0: a1.set_yscale("log")
    a1.set_xlabel("Generasi"); a1.set_ylabel("Biaya (makin kecil makin baik)"); a1.set_title("Konvergensi biaya")
    a1.legend(); a1.grid(alpha=0.3)
    a2.plot(gen, h.riwayat["keragaman"], color="#1B6B45", label="keragaman populasi")
    a2.set_xlabel("Generasi"); a2.set_ylabel("Keragaman"); a2.set_title("Keragaman & mutasi adaptif")
    a2b = a2.twinx(); a2b.plot(gen, h.riwayat["pm"], color="#B5472D", alpha=0.75, label="pm efektif"); a2b.set_ylabel("pm dasar")
    a2.grid(alpha=0.3); fig.tight_layout()
    return fig


def tampilkan_hasil(m, hasil):
    h, par, seed = hasil["h"], hasil["par"], hasil["seed"]
    tema.bagian(st, "Hasil penyusunan jadwal")
    if h.keras == 0:
        st.success("Jadwal layak: seluruh aturan wajib terpenuhi (tidak ada bentrok dosen, ruang, maupun kelompok mahasiswa).")
    else:
        st.error(f"Jadwal belum layak: masih ada {h.keras} pelanggaran aturan wajib. Coba tambah anggaran evaluasi atau aktifkan perbaikan bentrok otomatis.")
    k = st.columns(6)
    k[0].metric("Skor biaya", f"{h.biaya:.0f}", help="Gabungan semua pelanggaran, sudah dibobot. Makin kecil makin baik; 0 berarti tanpa pelanggaran.")
    k[1].metric("Pelanggaran wajib", int(h.keras), help="Jumlah bentrok atau pelanggaran aturan wajib. Harus 0 agar jadwal bisa dipakai.")
    k[2].metric("Penalti preferensi", f"{h.lunak:.0f}", help="Nilai pelanggaran preferensi (jam kosong, beban harian, jam sore, sebaran hari dosen). Makin kecil makin nyaman.")
    k[3].metric("Waktu proses (detik)", f"{h.waktu:.1f}", help="Lama program menyusun jadwal.")
    k[4].metric("Jadwal dinilai", int(h.n_evaluasi), help="Banyaknya kandidat jadwal yang diperiksa selama pencarian.")
    k[5].metric("Layak sejak putaran", "-" if h.gen_layak_pertama < 0 else int(h.gen_layak_pertama),
                help="Putaran pencarian saat jadwal tanpa pelanggaran wajib pertama kali ditemukan.")

    jadwal = m.jadwal_df(h.terbaik)
    t1, t2, t3, t4, t5 = st.tabs([tema.judul(x) for x in ["Jadwal mingguan", "Daftar jadwal", "Proses pencarian", "Pemeriksaan aturan", "Unduh"]])
    with t1:
        st.caption("Jadwal dalam bentuk kalender mingguan. Pilih untuk melihatnya per kelompok mahasiswa, per dosen, atau per ruang.")
        jenis = st.radio("Tampilkan per", ["Kelompok mahasiswa", "Dosen", "Ruang"], horizontal=True, key="jenis_grid")
        label = {"Kelompok mahasiswa": "Pilih kelompok mahasiswa", "Dosen": "Pilih dosen", "Ruang": "Pilih ruang"}[jenis]
        nilai = st.selectbox(label, al.daftar_nilai(m, jenis), key="nilai_" + jenis,
                             format_func=tema.nama_kelompok if jenis == "Kelompok mahasiswa" else str)
        st.markdown(tema.tabel_jadwal_html(m, h.terbaik, jenis, nilai), unsafe_allow_html=True)
        with st.expander(tema.judul("Lihat sebagai tabel teks")):
            st.dataframe(al.grid_jadwal(m, h.terbaik, jenis, nilai))
    with t2:
        st.caption("Seluruh kelas dalam satu tabel (hari, jam, ruang, dosen). Klik judul kolom untuk mengurutkan.")
        st.dataframe(jadwal)
    with t3:
        st.caption("Perkembangan pencarian jadwal. Skor biaya yang turun berarti jadwal makin baik; garis mendatar berarti pencarian sudah stabil.")
        st.pyplot(grafik_konvergensi(h))
    with t4:
        st.caption("Daftar aturan beserta jumlah pelanggarannya. Aturan wajib harus 0; preferensi boleh lebih dari 0 tetapi sebaiknya sekecil mungkin.")
        tabel = al.tabel_pelanggaran(m, h.terbaik).rename(columns={"Jenis": "Kategori", "Kendala": "Aturan", "Bobot": "Bobot penalti",
                                                                  "Kontribusi biaya": "Kontribusi skor"})
        tabel["Kategori"] = tabel["Kategori"].map({"Keras": "Wajib", "Lunak": "Preferensi"})
        st.dataframe(tabel)
        if h.keras > 0:
            st.markdown("**Rincian Bentrok**")
            st.dataframe(al.daftar_bentrok(m, h.terbaik))
    with t5:
        st.caption("Simpan jadwal ke komputer. CSV berisi daftar jadwal; Excel berisi jadwal lengkap beserta tampilan per kelompok, dosen, dan ruang.")
        st.download_button("Unduh jadwal (CSV)", data=al.ekspor_csv(jadwal), file_name="jadwal_kuliah.csv",
                           mime="text/csv", key="dl_csv")
        st.download_button("Unduh lengkap (Excel)",
                           data=al.ekspor_excel(m, h, par, seed, jadwal), file_name="jadwal_kuliah.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key="dl_xlsx")


def _isi():
    tema.terapkan(st)
    tema.banner(st)
    buka_panduan = app_panduan.pasang(st)
    if not st.session_state.get("panduan_ditampilkan"):      # muncul otomatis saat aplikasi pertama dibuka
        st.session_state["panduan_ditampilkan"] = True
        buka_panduan()
    tema.langkah_awal(st)
    with st.expander(tema.judul("Aturan yang dipakai saat menyusun jadwal")):
        tema.aturan(st)
    sb = st.sidebar
    tema.merek_sidebar(sb)
    tema.langkah_sb(sb, 1, "Data", "Daftar kelas, dosen, dan ruang yang dijadwalkan")
    data = pilih_data(sb)
    if data is None:
        st.info("Unggah kedua file CSV di panel kiri untuk memulai.")
        tampilkan_format()
        return
    mk_b, rg_b = data
    try:
        mk, rg = al.baca_csv_bytes(mk_b), al.baca_csv_bytes(rg_b)
    except Exception as e:
        st.error(f"File CSV tidak dapat dibaca: {e}")
        return
    cek = al.periksa_data(mk, rg)
    for e in cek["errors"]:
        st.error(e)
    if cek["errors"]:
        tampilkan_format()
        return
    if cek["warnings"]:
        with st.expander(tema.judul(f"{len(cek['warnings'])} peringatan data")):
            for w in cek["warnings"]:
                st.warning(w)
    tt = al.tanda_tangan(mk_b, rg_b)
    if st.session_state.get("tt") != tt:               # data baru -> bangun ulang & buang hasil lama
        try:
            m_baru = al.bangun_masalah(cek["mk"], cek["rg"])
        except Exception as e:
            st.error(f"Data tidak dapat dipakai: {e}")
            return
        st.session_state["tt"], st.session_state["masalah"] = tt, m_baru
        if "hasil" in st.session_state:
            del st.session_state["hasil"]
    m = st.session_state["masalah"]

    tema.chip_data_valid(sb)
    tema.bagian(st, "Ringkasan data")
    kol = st.columns(len(al.ringkasan_data(m)))
    for c, (k, v) in zip(kol, al.ringkasan_data(m).items()):
        c.metric(k, v)
    with st.expander(tema.judul("Lihat data")):
        st.dataframe(cek["mk"])
        st.dataframe(cek["rg"])

    pilihan, prm, seed = pilih_parameter(sb)
    klik_susun = sb.button("Susun Jadwal", type="primary")
    sb.divider()
    if sb.button("Panduan Penggunaan", key="buka_panduan"):
        buka_panduan()
    if klik_susun:
        try:
            par = al.buat_parameter(**prm)
        except ValueError as e:
            st.error(str(e))
            return
        bar = st.progress(0.0, text="Menyusun jadwal...")
        langkah = max(1, par.generasi // 100)

        def cb(gen, total, biaya, keras):
            if gen % langkah == 0 or gen == total:
                bar.progress(min(1.0, gen / max(1, total)),
                             text=f"Menyusun jadwal... putaran {gen}/{total} | skor biaya {biaya:.0f} | pelanggaran wajib {keras}")
        h = al.jalankan(m, par, seed, cb)
        bar.empty()
        st.session_state["hasil"] = {"h": h, "par": par, "seed": int(seed), "preset": pilihan}
    if "hasil" in st.session_state:
        tampilkan_hasil(m, st.session_state["hasil"])
    else:
        st.info("Belum ada jadwal. Pilih mode di panel kiri, lalu tekan **Susun Jadwal**.")



def main():
    _isi()
    tema.kaki(st)


main()

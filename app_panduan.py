"""Panduan interaktif (App Walkthrough) yang tampil saat aplikasi pertama dibuka.
Berupa jendela dialog bertahap: Sebelumnya / Berikutnya / Lewati. Hanya tampilan, tanpa logika penjadwalan."""
import html as _h

LANGKAH = [
    dict(judul="Selamat Datang di Jadwal Kuliah Digital", lokasi="Gambaran Umum",
         isi="Aplikasi ini menyusun jadwal kuliah Program Studi Teknik Informatika secara otomatis, tanpa bentrok dosen, "
             "ruang, maupun kelompok mahasiswa. Panduan singkat ini menjelaskan cara memakainya dalam enam langkah.",
         tips="Panduan bisa dibuka lagi kapan saja lewat tombol <b>Panduan Penggunaan</b> di bagian bawah panel kiri."),
    dict(judul="Pilih Data", lokasi="Panel Kiri · Data",
         isi="Mulailah dari panel di sisi kiri. Anda dapat memakai data bawaan Prodi TI UPR atau mengunggah dua berkas CSV milik "
             "sendiri, yaitu daftar kelas dan daftar ruang. Sistem memeriksa data dan menampilkan tanda <b>Data valid</b> bila siap diproses.",
         tips="Belum punya format CSV-nya? Pilih <b>Unggah CSV sendiri</b>, lalu unduh berkas contoh yang disediakan."),
    dict(judul="Tentukan Mode Penyusunan", lokasi="Panel Kiri · Penyusunan Jadwal",
         isi="Mode menentukan seberapa teliti sistem mencari jadwal. <b>Rekomendasi</b> memakai setelan terbaik hasil pengujian dan "
             "cocok untuk hampir semua kasus. Pengguna yang memahami algoritma genetika dapat memilih <b>Atur Sendiri</b> dan mengubah "
             "parameter di bagian Pengaturan Lanjutan.",
         tips="Arahkan kursor ke ikon tanda tanya di samping tiap pengaturan untuk melihat penjelasannya."),
    dict(judul="Susun Jadwal", lokasi="Panel Kiri · Tombol Susun Jadwal",
         isi="Tekan <b>Susun Jadwal</b> dan sistem mulai bekerja. Bilah kemajuan menampilkan perkembangan pencarian secara langsung, "
             "dan prosesnya biasanya selesai dalam beberapa detik.",
         tips="Memakai angka Seed yang sama akan menghasilkan jadwal yang sama, sehingga hasil dapat diulang dan dibandingkan."),
    dict(judul="Baca Hasilnya", lokasi="Halaman Utama · Hasil Penyusunan Jadwal",
         isi="Di bagian atas hasil, pastikan <b>Pelanggaran Wajib</b> bernilai 0, artinya jadwal bebas bentrok. Tab <b>Jadwal Mingguan</b> "
             "menampilkan kalender per kelompok mahasiswa, dosen, atau ruang. Tab lain berisi daftar jadwal, grafik proses pencarian, "
             "dan pemeriksaan tiap aturan.",
         tips="Blok berwarna menandai satu kelas lengkap dengan ruang, dosen, dan jamnya. Kolom berlatar merah muda berarti ada sesi yang bentrok."),
    dict(judul="Unduh dan Coba Lagi", lokasi="Halaman Utama · Tab Unduh",
         isi="Simpan jadwal dalam format <b>CSV</b> untuk daftar sederhana, atau <b>Excel</b> untuk jadwal lengkap beserta tampilan per "
             "kelompok, dosen, dan ruang. Ingin hasil lain? Ganti mode atau Seed, lalu tekan Susun Jadwal sekali lagi.",
         tips="Hasil terakhir tetap tersimpan selama halaman tidak dimuat ulang atau datanya tidak diganti."),
]


def _isi_langkah(i):
    d = LANGKAH[i]
    titik = "".join(f'<i class="{"on" if k == i else "lalu" if k < i else ""}"></i>' for k in range(len(LANGKAH)))
    return ('<div class="tur-meta"><span class="no">Langkah {} dari {}</span><span class="titik">{}</span></div>'
            '<div class="tur-judul">{}</div><div class="tur-lokasi">{}</div>'
            '<div class="tur-isi">{}</div><div class="tur-tips"><b>Tips.</b> {}</div>'
            ).format(i + 1, len(LANGKAH), titik, _h.escape(d["judul"]), _h.escape(d["lokasi"]), d["isi"], d["tips"])


def pasang(st):
    """Mengembalikan fungsi yang membuka panduan. Dipanggil sekali per muat-ulang halaman."""
    n = len(LANGKAH)

    def _maju():
        st.session_state["tur_langkah"] = min(n - 1, st.session_state.get("tur_langkah", 0) + 1)

    def _mundur():
        st.session_state["tur_langkah"] = max(0, st.session_state.get("tur_langkah", 0) - 1)

    @st.dialog("Panduan Penggunaan", width="large")
    def _dialog():
        i = min(max(st.session_state.get("tur_langkah", 0), 0), n - 1)
        st.markdown(_isi_langkah(i), unsafe_allow_html=True)
        k_lewati, _, k_balik, k_lanjut = st.columns([1.4, 1.2, 1, 1.4])
        if i < n - 1:
            if k_lewati.button("Lewati Panduan", key="tur_lewati"):
                st.session_state["tur_langkah"] = 0
                st.rerun()
        k_balik.button("Sebelumnya", key="tur_mundur", on_click=_mundur, disabled=(i == 0))
        if i < n - 1:
            k_lanjut.button("Berikutnya", key="tur_maju", on_click=_maju, type="primary")
        elif k_lanjut.button("Mulai Menggunakan", key="tur_selesai", type="primary"):
            st.session_state["tur_langkah"] = 0
            st.rerun()

    def buka():
        st.session_state["tur_langkah"] = 0
        _dialog()

    return buka

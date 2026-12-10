# Catatan Aplikasi (Tahap 6) - bahan Bab 5 Implementasi

## Fitur (sesuai tugas)
| Kebutuhan tugas | Implementasi |
|---|---|
| Unggah data | Radio "Sumber data": bawaan atau unggah `mata_kuliah.csv` + `ruang.csv`; tombol unduh contoh format; validasi lengkap dengan pesan error berbahasa Indonesia |
| Atur parameter | Setelan siap pakai (hasil eksperimen Tahap 5) atau Manual: populasi, pc, pm, seleksi, crossover, elitisme, repair, mutasi adaptif, random immigrants, anggaran evaluasi, seed |
| Jalankan AG | Tombol "Jalankan Penyusunan Jadwal" dengan progress bar per generasi (callback pada `jalankan_ga`) |
| Grafik konvergensi | Biaya terbaik dan rata-rata (skala log), keragaman populasi, dan pm efektif |
| Unduh jadwal | CSV (UTF-8 dengan BOM agar terbaca benar di Excel) dan Excel 7 sheet: Jadwal, Per Kelompok, Per Dosen, Per Ruang, Pelanggaran, Parameter, Konvergensi |
| Tambahan | Jadwal mingguan berbentuk kartu berwarna (hari x jam) per kelompok/dosen/ruang, sesi multi-SKS digabung dalam satu blok, slot terlarang diberi arsir, sesi bentrok ditandai merah; tabel pelanggaran berbobot; rincian bentrok bila jadwal belum layak |

## Tampilan (antarmuka)
- Tema hijau-emas dengan identitas Universitas Palangka Raya (`app_tema.py`, `.streamlit/config.toml`, `assets/logo_upr.png`).
- Halaman depan: banner kampus, alur penggunaan 4 langkah, ringkasan data, dan panel "Aturan penjadwalan yang diterapkan" (aturan wajib vs preferensi).
- Panel kiri: tiga langkah bernomor (Data, Parameter, Jalankan); tiap pengaturan punya keterangan singkat (ikon tanda tanya), ringkasan setelan, dan perkiraan jumlah generasi dari anggaran evaluasi.
- Hasil: tab Jadwal mingguan, Daftar jadwal, Proses optimasi, Pemeriksaan aturan, Unduh.

## Panduan Interaktif (App Walkthrough)
- Saat aplikasi pertama dibuka, jendela dialog "Panduan Penggunaan" muncul otomatis: 6 langkah (gambaran umum, pilih data, tentukan mode, susun jadwal, baca hasil, unduh), masing-masing dengan lokasi di layar dan satu tips.
- Navigasi: Sebelumnya, Berikutnya, Lewati Panduan, dan Mulai Menggunakan pada langkah terakhir. Penanda titik menunjukkan posisi langkah.
- Panduan tampil sekali per sesi (tiap halaman dimuat baru); dapat dibuka lagi lewat tombol "Panduan Penggunaan" di bawah tombol Susun Jadwal pada panel kiri.
- Kode ada di `app_panduan.py`; memerlukan Streamlit >= 1.37 (memakai `st.dialog`).
- Seluruh judul dan sub judul memakai Huruf Kapital di Awal Kata (fungsi `judul` di `app_tema.py`).

## Arsitektur
- `app_logika.py`: seluruh logika tanpa Streamlit (validasi, parameter, eksekusi, tabel, ekspor), diuji langsung.
- `app.py`: hanya tampilan; hasil disimpan di `st.session_state` sehingga mengganti pilihan tab/dropdown tidak menjalankan ulang AG;
  mengganti data otomatis membuang hasil lama.
- Perubahan kecil pada kode lama (kompatibel ke belakang): `muat_data` menerima DataFrame; `jalankan_ga` punya `callback` opsional.
  Tes membuktikan hasil AG tidak berubah (aplikasi mereproduksi angka eksperimen Tahap 5 untuk seed yang sama).

## Validasi data (yang dicek)
Kolom wajib; id unik; sks/mhs/kapasitas bilangan bulat >= 1; kelompok dan dosen tidak kosong; tipe_ruang ada di file ruang;
tiap kelas punya minimal satu ruang yang cukup (tipe + kapasitas); SKS <= 12; beban tiap dosen/kelompok <= slot efektif.
Peringatan (tidak memblokir): beban > 70% slot efektif, jumlah kelas < 60. CSV titik-koma (Excel Indonesia) dan BOM ditangani.

## Batasan yang jujur (cantumkan di laporan)
1. Aplikasi hanya memakai AG (setelan hasil eksperimen); metode pembanding tidak tersedia di antarmuka.
2. Model waktu tetap: 5 hari x 12 slot 50 menit, Jumat 12.00-12.50 terlarang, 1 sesi per kelas per minggu (diatur di `data_uas.py`).
3. Preferensi dosen tidak bisa diunggah lewat CSV (hanya lewat `data_uas.py`).
4. Pengujian: logika diuji penuh; alur `app.py` diuji dengan Streamlit tiruan. Pengujian di Streamlit asli dilakukan di komputermu.

## Tangkapan layar yang perlu kamu ambil untuk laporan dan video demo
1. Halaman awal dengan data bawaan dan ringkasan data. 2. Panel parameter. 3. Progress bar saat berjalan.
4. Tab Jadwal. 5. Tab Tampilan hari x jam (satu kelompok). 6. Tab Grafik konvergensi. 7. Tab Pelanggaran.
8. Contoh pesan error saat CSV salah (mis. hapus satu kolom). 9. File Excel hasil unduhan.

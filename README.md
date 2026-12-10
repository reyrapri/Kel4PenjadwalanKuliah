# Proyek UAS: Algoritma Genetika untuk Penjadwalan Kuliah (Prodi Teknik Informatika UPR)

Status: **Tahap 1-6 selesai** (data, model + fitness, AG UAS, pembanding, eksperimen, aplikasi Streamlit).
Tahap 7 (laporan, slide, naskah video, peer assessment) belum dikerjakan.

## Cara menjalankan di Windows (untuk pemula)
1. Pasang Python 3.10+ dari python.org. Saat memasang, **centang "Add Python to PATH"**.
2. Ekstrak ZIP ini sehingga ada folder `proyek_uas_ag`.
3. Buka folder `proyek_uas_ag` di File Explorer, klik **kotak alamat** di bagian atas, ketik `cmd`, tekan Enter.
   Command Prompt terbuka langsung di folder itu.
4. Pasang pustaka (sekali saja): `pip install -r requirements.txt`
5. Jalankan perintah di bawah satu per satu (tekan Enter setelah tiap baris).

| Perintah | Fungsi | Lama |
|---|---|---|
| `python cek_data.py` | cek data & kelayakan, tampilkan statistik | detik |
| `python test_uas.py` | tes model & fitness (8 tes) | detik |
| `python test_ga.py` | tes operator & loop AG (7 tes) | ~1 menit |
| `python test_baseline.py` | tes Greedy, Hill Climbing, SA (6 tes) | detik |
| `python uji_awal_ag.py` | ablasi AG UAS vs AG UTS (10 seed) | ~3 menit |
| `python uji_awal_baseline.py` | AG vs Greedy/HC/SA (10 seed) | ~3 menit |
| `python pilot_baseline.py` | pilot pemilihan setelan SA & HC | ~1,5 menit |
| `python test_app.py` | tes logika aplikasi + alur `app.py` (20 tes) | ~30 detik |
| `python test_eksperimen.py` | tes skrip eksperimen + cek hasil tersimpan bisa direproduksi (6 tes) | ~15 detik |
| `python eksperimen.py screening` | grid parameter AG, 360 run | ~16 menit |
| `python eksperimen.py perluasan` | perluasan di sekitar optimum, 40 run | ~2 menit |
| `python eksperimen.py final` | 30 run konfigurasi terbaik + pembanding | ~8 menit |
| `python eksperimen.py sensitivitas` | pengaruh bobot W_KERAS | ~2 menit |
| `python eksperimen.py analisis` | tabel, uji Wilcoxon, grafik (dari hasil yang sudah ada) | detik |
| `python analisis_model.py` | kecepatan, kesulitan, dasar bobot fitness | detik |
| `python bangun_data.py` | membuat ulang CSV data dari tabel sumber | detik |

Perintah `eksperimen.py` aman dijalankan ulang kalau terhenti (hasil yang sudah ada dilewati). Tambahkan `--proses 4`
untuk memakai 4 inti CPU. Hasil eksperimen yang sudah ada ikut di ZIP, jadi kamu tidak wajib menjalankan ulang.

## Menjalankan aplikasi (Streamlit)
1. Pastikan sudah `pip install -r requirements.txt` (sekali saja; memasang Streamlit dan openpyxl).
2. Di Command Prompt pada folder `proyek_uas_ag`, ketik: `streamlit run app.py`
   (bila tidak dikenali: `python -m streamlit run app.py`).
3. Browser terbuka otomatis di alamat `http://localhost:8501`. Untuk berhenti, tekan `Ctrl+C` di Command Prompt.
4. Pilih data di panel kiri (bawaan, atau **Unggah CSV sendiri**; contoh kecil ada di `data/contoh_unggah/`),
   pilih setelan parameter, tekan **Jalankan Penyusunan Jadwal**, lihat hasil di tab-tab, lalu unduh jadwal (CSV / Excel).

Bila ada pesan error dari Streamlit, perbarui dulu: `pip install --upgrade streamlit`, lalu coba lagi.
Catatan: `app.py` diuji di sandbox memakai Streamlit tiruan (alur kodenya), bukan Streamlit asli; jika ada
tampilan yang janggal di komputermu, tangkap layar dan laporkan.

Bila `python` tidak dikenali, coba `py` sebagai gantinya. Hasil uji tersimpan di folder `hasil/`.

## Isi folder
| File | Isi |
|---|---|
| `bangun_data.py`, `data/*.csv`, `data_uas.py`, `cek_data.py`, `README_data.md` | Tahap 1: data dan daftar asumsi |
| `model_uas.py`, `test_uas.py`, `analisis_model.py`, `catatan_model.md` | Tahap 2: model, fitness berbobot, tes |
| `ga_uas.py`, `test_ga.py`, `uji_awal_ag.py` | Tahap 3: AG (repair, mutasi adaptif, random immigrants) |
| `baseline.py`, `test_baseline.py`, `uji_awal_baseline.py`, `pilot_baseline.py`, `catatan_baseline.md` | Tahap 4: pembanding |
| `app.py`, `app_logika.py`, `app_tema.py`, `app_panduan.py`, `.streamlit/config.toml`, `assets/logo_upr.png`, `test_app.py`, `catatan_aplikasi.md`, `data/contoh_unggah/` | Tahap 6: aplikasi Streamlit (`app.py` tampilan, `app_tema.py` tema dan jadwal mingguan, `app_logika.py` logika) |
| `eksperimen.py`, `test_eksperimen.py`, `catatan_eksperimen.md` | Tahap 5: eksperimen, uji statistik, bahan Bab 6 |
| `hasil/`, `hasil/eksperimen/` | CSV ringkasan, uji Wilcoxon, grafik, contoh jadwal terbaik, hasil screening/final/sensitivitas |

Operator AG ditulis sendiri (tanpa DEAP/PyGAD).

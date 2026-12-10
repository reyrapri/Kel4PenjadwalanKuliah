# Data UAS - Penjadwalan Kuliah Prodi Teknik Informatika

## Sumber
1. PDF Jadwal Kuliah Fakultas Teknik UPR, Semester Genap 2025/2026 (hanya baris S-1 TI; semester II, IV, VI, VIII).
2. Data UTS (Semester 5, kelas B) untuk melengkapi semester ganjil.

## Ringkasan (setelah penambahan skala)
| Item | Tahap 1 (awal) | Sekarang |
|---|---|---|
| Mata kuliah unik (menurut kode) | 30 | **31** |
| Kelas / sesi (jumlah gen) | 50 | **61** |
| Dosen | 22 | 22 |
| Ruang | 11 (10 kelas + 1 lab) | 11 |
| Kelompok mahasiswa | 12 | **13** |
| Total slot-kuliah per minggu | 144 | **176** |
| Slot per minggu | 60 (efektif 59) | 60 (efektif 59) |

Beban dosen terbesar 24 dan beban kelompok terbesar 27 slot/minggu (batas 59); `cek_data.py` memberi True untuk semua pemeriksaan.

## Model waktu
- 12 slot x 50 menit per hari, 07.00-17.00. 1 SKS = 1 slot. Tiap kelas = 1 sesi/minggu yang menempati `sks` slot berurutan.
- Jumat 12.00-12.50 tidak boleh dipakai (kosong di jadwal asli).

## Kelompok mahasiswa
Kode `S{semester}{kelas}`, mis. `S2A`. Kelas gabungan memakai beberapa kelompok sekaligus (mis. `S2A|S2B`).
Program Profesional (4-5 mhs) memakai kelompok kecil sendiri `S6-PP-A..D`.

## Cara skala data dinaikkan dari 50 ke 61 kelas (urut prioritas)
| Langkah | Tambahan | Kolom `sumber` | Alasan |
|---|---|---|---|
| a. Kelas S5A mencerminkan S5B (data UTS) | +4 (MP, PCD, JST, DM) | `UTS-sem5 (cermin kelas B)` | UTS hanya memakai kelas B; kelas A ada di PDF aslinya tetapi tidak dimuat |
| b. MK UTS yang belum masuk | +2 (ADPL5-B dan cerminnya ADPL5-A) | `UTS-sem5` | satu-satunya MK UTS yang belum masuk (lihat asumsi 9) |
| c. Pecah kelas besar (> 60 mhs) | +5 | `genap-PDF (dipecah)` | lihat asumsi 10 |
Total: 50 + 4 + 2 + 5 = 61. Dosen dan ruang tidak bertambah.

## Daftar asumsi (WAJIB dicantumkan di laporan)
1. **Kapasitas ruang** tidak ada di PDF. Diturunkan dari jumlah mahasiswa terbesar yang pernah menempati ruang itu
   di jadwal asli (kolom `mhs_pdf`, sebelum pemecahan), dibulatkan ke atas ke kelipatan 10. Kapasitas LAB = 40 (tanpa patokan).
2. **Perancangan UX dan Cloud Computing** tanpa semester di PDF: dianggap semester VI (jumlah mhs sebanding dengan kohort sem VI).
3. **Deep Learning** tanpa semester: dianggap semester VIII.
4. **Kewarganegaraan** tanpa semester: dianggap semester II.
5. **Bahasa Indonesia** tertulis semester VI dengan 34 mhs: diduga salah ketik, dianggap semester II kelas gabungan.
6. **Algoritma dan Pemrograman II (B)**: PDF mencatat 48 dan 49; dipakai 48.
7. **Semester 5**: 4 MK dari data UTS (MP, PCD, JST, DM), 3 SKS, 40 mhs per kelas (asumsi; UTS memakai placeholder 30).
   Kelas A dianggap sama dengan kelas B (dosen dan jumlah mhs dicerminkan) karena datanya tidak ada.
8. **Tim dosen**: semua dosen yang tertulis (koordinator + dosen) harus bebas pada slot tersebut (konsisten dengan UTS).
9. **ADPL5 (UTS sem 5)**: data UTS menaruh ADPL di Semester 5, sedangkan PDF genap menaruhnya di semester VI.
   Dianggap penawaran terpisah (kode `ADPL5`, tim Deddy Ronaldo + Licantik). Ada risiko ini duplikat satu mata kuliah yang sama;
   bila dosen menganggapnya duplikat, hapus dua baris `ADPL5` di `bangun_data.py` (N menjadi 59, di bawah 60).
10. **Pemecahan kelas besar**: kelas dengan > 60 mhs (di atas kelas reguler 41-51) dipecah menjadi dua kelas paralel dengan mhs dibagi dua,
    memakai tim dosen yang sama: UX 77 -> 39+38 (S6A/S6B), Cloud Computing 84 -> 42+42 (S6A/S6B),
    Kewarganegaraan 88 -> 44+44 (S2A/S2B), TBO-A 95 -> 48+47 (A1/A2, S2A), TBO-B 97 -> 49+48 (B1/B2, S2B).
    Konsekuensi: kebutuhan ruang besar berkurang, sehingga masalah sedikit lebih longgar daripada jadwal asli.
11. Hanya dosen TI yang dimodelkan; bentrok dengan prodi lain tidak dapat dicek.
12. Semester I, III, VII tidak ada datanya, sehingga tidak dimodelkan.
13. Program Profesional wajib di ruang bertipe `lab`; kelas lain tidak boleh memakai `lab`.
14. Preferensi dosen (hari dihindari) tidak ada datanya: kosong, dapat diisi di `data_uas.py`.

## File
- `bangun_data.py` : sumber tabel + pembuat CSV (jalankan ulang bila ada koreksi asumsi)
- `data/mata_kuliah.csv`, `data/ruang.csv` : data (format ini yang diunggah di aplikasi)
- `data_uas.py` : loader dan konstanta waktu
- `cek_data.py` : validasi kelayakan + statistik

# Catatan Model & Fitness (bahan Bab 3-4 laporan)

## Representasi
Kromosom = array integer panjang N=61 (satu gen per sesi/kelas). Dua encoding:
- **opsi** (AG UAS): gen = indeks ke daftar opsi valid (slot mulai, ruang) milik sesi itu.
  Opsi valid = slot mulai yang muat dalam satu hari dan tidak menimpa slot terlarang, dikali ruang
  yang bertipe sesuai dan berkapasitas cukup. Kendala kapasitas, tipe ruang, batas hari, dan slot
  terlarang terpenuhi secara struktural.
- **mentah** (AG UTS): gen = slot_mulai * R + ruang. Semua kendala dijaga lewat penalti.
  Dipakai sebagai pembanding "AG versi UTS" (setelan UTS dijalankan pada model baru).

## Kendala keras (bobot W_KERAS = 1000 per pelanggaran)
Bentrok dosen, ruang, kelompok mahasiswa; sesi melewati batas hari; sesi menimpa slot terlarang
(Jumat 12.00-12.50); kapasitas ruang kurang; tipe ruang tidak sesuai. Bentrok dihitung per slot
sebagai kelebihan penghuni (count-1) pada tiap (sumber daya, slot).

## Kendala lunak (bobot per unit pelanggaran)
| Kendala | Bobot | Definisi |
|---|---|---|
| jeda_mhs | 2 | slot kosong di antara kuliah satu kelompok pada hari yang sama |
| beban_harian_mhs | 3 | slot kuliah satu kelompok melebihi 8 slot/hari |
| jam_sore | 1 | slot kuliah pada jam >= 15.20 |
| hari_dosen | 2 | hari mengajar dosen di atas ceil(beban/8) |
| preferensi_dosen | 5 | sesi pada hari yang dihindari dosen (data kosong -> 0) |

## Fitness
biaya = 1000 * pelanggaran_keras + sum(bobot_k * penalti_lunak_k);  fitness = 1 / (1 + biaya)

## Alasan pemilihan bobot (data 61 kelas)
- Urutan bobot lunak mencerminkan dampak: preferensi dosen dan beban berlebih lebih berat daripada jam sore.
- Pada 989 dari 1000 penempatan acak berurutan yang layak, penalti lunak berbobot rata-rata 167 (sd 17,8),
  minimum 118, maksimum 224. W_KERAS = 1000 adalah 4,5x penalti lunak terburuk yang teramati, sehingga satu
  pelanggaran keras selalu lebih mahal daripada seluruh penalti lunak solusi layak mana pun yang teramati.
  Karena syarat itu masih terpenuhi pada data 61 kelas, W_KERAS tidak dinaikkan.
- Batas atas teoretis penalti lunak (sangat longgar) = 2789; jaminan ketat secara teori butuh W_KERAS > 2789,
  yang tidak pernah mendekati terjadi pada praktik (maks teramati 224). Sensitivitas bobot diuji di Tahap 5 (AG terbaik, 10 seed, W_KERAS = 10/100/1000/10000): semua 100% layak, penalti lunak rata-rata
  27,1 / 27,9 / 25,5 / 25,9 (sd 3,1-3,8), jadi tidak terlihat pengaruh bermakna. Catatan: ini hanya berlaku untuk AG dengan encoding opsi + repair;
  untuk encoding mentah (AG UTS) tidak diuji, dan 10 seed tidak cukup untuk uji statistik yang kuat.
- Catatan: solusi layak terbaik yang ditemukan Hill Climbing berbiaya 9-19, jauh di bawah 118 (minimum solusi acak),
  jadi rentang penalti lunak yang dapat dicapai jauh lebih lebar daripada yang terlihat dari sampel acak.

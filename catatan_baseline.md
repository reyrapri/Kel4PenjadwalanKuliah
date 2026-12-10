# Catatan Metode Pembanding (Tahap 4)

Semua metode memakai MasalahUAS yang sama, encoding "opsi", dan biaya yang sama dengan AG.
Tetangga = ubah satu gen ke opsi valid lain. Anggaran HC, SA, dan AG = 20.100 evaluasi (100 x 201).

- **Greedy**: urutkan sesi dari yang paling sedikit opsinya; tiap sesi memilih opsi dengan konflik keras
  paling sedikit, lalu taksiran penalti lunak terkecil (jeda, jam sore, hari dosen, beban harian). Konstruktif:
  1 evaluasi penuh per jadwal yang dibangun (jumlah kandidat yang diperiksa dicatat di `riwayat["n_kandidat"]`).
  Ada dua varian: 1x bangun, dan terbaik dari 50 bangun (urutan sesi diacak sedikit).
- **Hill Climbing**: mulai acak; terima tetangga yang sama atau lebih baik; tanpa restart (hasil pilot).
- **Simulated Annealing**: pendinginan geometrik T0=100 ke Tend=0,2 sepanjang anggaran; terima tetangga lebih buruk
  dengan peluang exp(-delta/T).
- **Pilot setelan** memakai seed 100-102 (terpisah dari seed uji 0-9); hasilnya di `hasil/pilot_baseline.csv`.
  Setelan AG belum disetel (itu pekerjaan Tahap 5), sedangkan HC dan SA sudah mendapat pilot kecil: perbandingan
  ini sebaiknya dibaca dengan catatan itu.
- **AG versi UTS** = setelan UTS (encoding mentah, pm=0,03, populasi 100, elitisme 2, turnamen, uniform)
  dijalankan pada model data baru, bukan kode UTS asli (model UTS memakai 4 blok 150 menit).

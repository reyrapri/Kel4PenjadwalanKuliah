# Catatan Eksperimen (Tahap 5) - bahan Bab 6 laporan

## Rancangan
- Anggaran sama untuk semua metode: 20.100 evaluasi. Pada AG, generasi = 20100 // populasi - 1 (populasi 200 memakai 20.000 evaluasi).
- AG yang disetel = encoding opsi + repair + mutasi adaptif (preset UAS); yang divariasikan: populasi, pc, pm, seleksi.
- **Screening**: populasi {25*, 50, 100, 200} x pc {0,6; 0,8; 0,9} x pm {0,01; 0,05; 0,1} x seleksi {turnamen, roulette}
  = 72 konfigurasi x 5 seed (1000-1004). *Populasi 25 adalah tambahan, bukan bagian grid tugas.
- **Perluasan**: populasi {10, 15, 25} x pm {0,002; 0,005; 0,01}, pc 0,6, turnamen (karena optimum menempel di batas grid).
- **Final**: konfigurasi terbaik dijalankan 30 run dengan seed baru 0-29, bersama semua pembanding (seed yang sama).
- Uji statistik: Wilcoxon berpasangan per seed (dua sisi), koreksi Holm untuk 7 perbandingan.

## Hasil screening
- pm paling berpengaruh: rata-rata biaya 41,0 (0,01), 60,3 (0,05), 89,3 (0,1); Kruskal-Wallis p < 0,00001.
- Populasi kecil lebih baik (anggaran evaluasi tetap, jadi lebih banyak generasi): 50,7 (25), 54,9 (50), 65,7 (100), 82,7 (200).
- pc tidak berpengaruh signifikan (p = 0,54).
- Seleksi: secara marginal roulette tampak lebih baik (54,7 vs 72,3), tetapi itu karena interaksi dengan pm
  (grid tugas, rata-rata biaya): pm 0,01: turnamen 34,7 vs roulette 56,2; pm 0,05: 79,5 vs 50,4; pm 0,1: 118,9 vs 66,9.
  Turnamen unggul pada pm rendah dan sangat peka terhadap pm tinggi. Penjelasan mekanismenya BELUM diuji.
- Perluasan: pm 0,005 dan 0,002 lebih buruk dari 0,01; populasi 15 dan 10 lebih buruk dari 25. Jadi pm = 0,01 adalah optimum interior.
- Konfigurasi terbaik: grid tugas = populasi 50, pc 0,9, pm 0,01, turnamen; grid diperluas = populasi 25, pc 0,6, pm 0,01, turnamen.

## Hasil final (30 run, seed 0-29)
| Metode | Biaya rata-rata | sd | % layak | Waktu (dtk) |
|---|---|---|---|---|
| Hill Climbing | 13,23 | 3,44 | 100 | 2,81 |
| Greedy (terbaik dari 50) | 24,10 | 2,88 | 100 | 0,44 |
| AG UAS terbaik (grid diperluas) | 25,53 | 3,77 | 100 | 1,71 |
| Simulated Annealing | 28,00 | 4,43 | 100 | 2,75 |
| AG UAS terbaik (grid tugas) | 29,67 | 4,45 | 100 | 1,49 |
| Greedy (1x bangun) | 38,00 | 8,59 | 100 | 0,01 |
| AG UAS awal (Tahap 3) | 42,83 | 7,87 | 100 | 2,43 |
| AG versi UTS | 2484,63 | 1128,39 | 6,7 | 0,73 |

AG terbaik (diperluas) vs lainnya (Wilcoxon, p setelah Holm): lebih baik dari Greedy 1x (p < 0,0001), SA (p = 0,034),
AG grid tugas (p = 0,002), AG awal dan AG UTS (p < 0,0001); TIDAK beda signifikan dengan Greedy terbaik-dari-50 (p = 0,19);
LEBIH BURUK dari Hill Climbing pada seluruh 30 seed (p < 0,0001).

## Catatan kejujuran untuk bagian pembahasan
1. Penyetelan menurunkan biaya AG dari 42,8 ke 25,5 (sekitar 40%), tetapi AG tetap kalah dari Hill Climbing (selisih 12,3 poin).
2. AG mendapat usaha penyetelan jauh lebih besar (72 konfigurasi x 5 seed) daripada HC dan SA (pilot 3 seed); kekalahan dari HC
   bukan karena AG kurang disetel. Dugaan penyebab (BELUM diuji): tetangga satu-gen cocok dengan struktur masalah ini,
   sedangkan crossover/mutasi AG lebih merusak.
3. Konfigurasi terbaik dipilih dari 5 seed screening (22,8), lalu 30 seed baru memberi 25,5: selisih itu wajar akibat seleksi
   konfigurasi terbaik dari banyak kandidat (winner's curse).
4. Waktu komputasi diukur pada satu CPU di sandbox; angka mutlaknya akan berbeda di laptopmu, tetapi urutannya seharusnya sama.
5. Populasi 25 bukan bagian grid tugas; hasil grid murni tugas ada di `screening_ringkasan_grid_tugas.csv` dan
   `efek_marginal_grid_tugas.csv`.
6. Sensitivitas W_KERAS (10-10000): semua 100% layak dan penalti lunak rata-rata 25,5-27,9; tidak terlihat pengaruh.

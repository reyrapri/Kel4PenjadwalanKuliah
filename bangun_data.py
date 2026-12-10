"""Membangun dataset UAS (prodi Teknik Informatika) -> data/mata_kuliah.csv & data/ruang.csv

Sumber:
  (1) PDF 'Jadwal Perkuliahan Fakultas Teknik UPR - Semester Genap 2025/2026' (hanya baris S-1 TI)
  (2) Data UTS (Semester 5, kelas B) untuk melengkapi semester ganjil.
Jalankan:  python bangun_data.py
"""
import math
import pandas as pd

# ---------------------------------------------------------------------------
# Kelompok mahasiswa = (semester, kelas).  S2A = semester 2 kelas A, dst.
# S6-PP-x = kelompok kecil (4-5 mhs) mata kuliah Program Profesional.
# kolom: kode, nama, kelas, sks, mhs, semester, kelompok(|), dosen(|), tipe_ruang, ruang_asli, sumber, catatan
# ---------------------------------------------------------------------------
G = "genap-PDF"
U = "UTS-sem5"
ROWS = [
 # ---------------- SENIN ----------------
 ("RPL",  "Rekayasa Perangkat Lunak", "A", 3, 50, "II", "S2A", "Widiatry|Nova Noor Kamala Sari", "kelas", "GKT(A)-LT4", G, ""),
 ("RPL",  "Rekayasa Perangkat Lunak", "B", 3, 49, "II", "S2B", "Devi Karolita|Purmasari", "kelas", "GKT(A)-LT5", G, ""),
 ("MN",   "Metode Numerik", "A", 3, 50, "II", "S2A", "Felicia Sylviana|Abertun Sagit Sahay", "kelas", "GKT(A)-LT4", G, ""),
 ("MN",   "Metode Numerik", "B", 3, 49, "II", "S2B", "Liyando Hermawan Hasibuan|Rony Teguh", "kelas", "GKT(A)-LT5", G, ""),
 ("UX",   "Perancangan User Experience", "A", 3, 39, "VI", "S6A", "Ressa Priskila|Deddy Ronaldo", "kelas", "FT5", "genap-PDF (dipecah)", "ASUMSI: di PDF 1 kelas 77 mhs & tanpa semester (dianggap sem VI); dipecah 2 kelas paralel mengikuti kelas A/B"),
 ("UX",   "Perancangan User Experience", "B", 3, 38, "VI", "S6B", "Ressa Priskila|Deddy Ronaldo", "kelas", "FT5", "genap-PDF (dipecah)", "ASUMSI: pecahan kedua dari kelas 77 mhs"),
 ("TBO",  "Teori Bahasa dan Otomata", "A1", 3, 48, "II", "S2A", "Novera Kristianti", "kelas", "GKT(A)-LT4", "genap-PDF (dipecah)", "ASUMSI: di PDF kelas A 95 mhs; dipecah 2 kelas paralel (A1/A2) untuk skala data"),
 ("TBO",  "Teori Bahasa dan Otomata", "A2", 3, 47, "II", "S2A", "Novera Kristianti", "kelas", "GKT(A)-LT4", "genap-PDF (dipecah)", "ASUMSI: pecahan kedua dari kelas A 95 mhs"),
 ("TBO",  "Teori Bahasa dan Otomata", "B1", 3, 49, "II", "S2B", "Ressa Priskila", "kelas", "GKT(A)-LT5", "genap-PDF (dipecah)", "ASUMSI: di PDF kelas B 97 mhs; dipecah 2 kelas paralel (B1/B2) untuk skala data"),
 ("TBO",  "Teori Bahasa dan Otomata", "B2", 3, 48, "II", "S2B", "Ressa Priskila", "kelas", "GKT(A)-LT5", "genap-PDF (dipecah)", "ASUMSI: pecahan kedua dari kelas B 97 mhs"),
 ("BD2",  "Basis Data II", "A", 3, 46, "IV", "S4A", "Devi Karolita|Ariesta Lestari", "kelas", "FT7", G, ""),
 ("BD2",  "Basis Data II", "B", 3, 41, "IV", "S4B", "Novera Kristianti|Nahumi Nugrahaningsih", "kelas", "FT8", G, ""),
 # ---------------- SELASA ----------------
 ("AP2",  "Algoritma dan Pemrograman II", "A", 3, 49, "II", "S2A", "Efrans Christian|Tomas Leonardo", "kelas", "GKT(A)-LT4", G, ""),
 ("AP2",  "Algoritma dan Pemrograman II", "B", 3, 48, "II", "S2B", "Agus Sehatman Saragih", "kelas", "GKT(A)-LT5", G, "PDF mencatat 48 dan 49; dipakai 48"),
 ("STAT", "Statistika I", "A", 3, 44, "IV", "S4A", "Widiatry|Jadiaman Parhusip", "kelas", "GKT(A)-LT4", G, ""),
 ("STAT", "Statistika I", "B", 3, 42, "IV", "S4B", "Felicia Sylviana|Rony Teguh", "kelas", "GKT(A)-LT5", G, ""),
 ("SD",   "Struktur Data", "A", 3, 48, "II", "S2A", "Widiatry|Devi Karolita", "kelas", "GKT(A)-LT4", G, ""),
 ("SD",   "Struktur Data", "B", 3, 49, "II", "S2B", "Tomas Leonardo|Christian Novan", "kelas", "GKT(A)-LT5", G, ""),
 ("CC",   "Cloud Computing", "A", 3, 42, "VI", "S6A", "Agus Sehatman Saragih|Septian Geges", "kelas", "AULA FT", "genap-PDF (dipecah)", "ASUMSI: di PDF 1 kelas 84 mhs & tanpa semester (dianggap sem VI); dipecah 2 kelas paralel mengikuti kelas A/B"),
 ("CC",   "Cloud Computing", "B", 3, 42, "VI", "S6B", "Agus Sehatman Saragih|Septian Geges", "kelas", "AULA FT", "genap-PDF (dipecah)", "ASUMSI: pecahan kedua dari kelas 84 mhs"),
 ("MPR",  "Manajemen Proyek", "A", 3, 46, "IV", "S4A", "Deddy Ronaldo|Purmasari", "kelas", "FT5", G, ""),
 ("MPR",  "Manajemen Proyek", "B", 3, 41, "IV", "S4B", "Felicia Sylviana|Licantik", "kelas", "FT6", G, ""),
 ("PP",   "Program Profesional", "A", 3, 4, "VI", "S6-PP-A", "Ressa Priskila|Licantik", "lab", "LAB", G, "Kelompok kecil, tidak dikaitkan ke kelas reguler"),
 ("PP",   "Program Profesional", "B", 3, 4, "VI", "S6-PP-B", "Licantik|Ressa Priskila", "lab", "LAB", G, "Kelompok kecil, tidak dikaitkan ke kelas reguler"),
 ("PP",   "Program Profesional", "C", 3, 4, "VI", "S6-PP-C", "Abertun Sagit Sahay|Efrans Christian", "lab", "LAB", G, "Kelompok kecil, tidak dikaitkan ke kelas reguler"),
 ("PP",   "Program Profesional", "D", 3, 5, "VI", "S6-PP-D", "Efrans Christian|Abertun Sagit Sahay", "lab", "LAB", G, "Kelompok kecil, tidak dikaitkan ke kelas reguler"),
 # ---------------- RABU ----------------
 ("ML",   "Machine Learning", "A", 3, 43, "VI", "S6A", "Novera Kristianti|Ariesta Lestari", "kelas", "GKT(A)-LT4", G, ""),
 ("ML",   "Machine Learning", "B", 3, 44, "VI", "S6B", "Nova Noor Kamala Sari|Ressa Priskila", "kelas", "GKT(A)-LT5", G, ""),
 ("PK",   "Penalaran Komputer", "-", 3, 38, "VIII", "S8", "Novera Kristianti|Ariesta Lestari", "kelas", "AULA FT", G, ""),
 ("KPT",  "Komputasi Paralel dan Terdistribusi", "A", 3, 44, "IV", "S4A", "Rony Teguh|Liyando Hermawan Hasibuan", "kelas", "GKT(A)-LT4", G, ""),
 ("KPT",  "Komputasi Paralel dan Terdistribusi", "B", 3, 43, "IV", "S4B", "Septian Geges|Christian Novan", "kelas", "GKT(A)-LT5", G, ""),
 ("ADPL", "Analisis dan Desain Perangkat Lunak", "A", 3, 45, "VI", "S6A", "Nova Noor Kamala Sari|Ressa Priskila", "kelas", "FT7", G, ""),
 ("ADPL", "Analisis dan Desain Perangkat Lunak", "B", 3, 45, "VI", "S6B", "Deddy Ronaldo|Jadiaman Parhusip", "kelas", "FT8", G, ""),
 ("SSE",  "Secure Software Engineering", "-", 3, 46, "VI", "S6A|S6B", "Septian Geges|Liyando Hermawan Hasibuan", "kelas", "FT9", G, ""),
 # ---------------- KAMIS ----------------
 ("KAL2", "Kalkulus II", "A", 2, 50, "II", "S2A", "Abertun Sagit Sahay|Rony Teguh", "kelas", "FT5", G, ""),
 ("KAL2", "Kalkulus II", "B", 2, 50, "II", "S2B", "Liyando Hermawan Hasibuan", "kelas", "FT6", G, ""),
 ("BIN",  "Bahasa Indonesia", "-", 2, 34, "II", "S2A|S2B", "Misnawati", "kelas", "FT5", G, "ASUMSI: PDF menulis semester VI (diduga salah ketik); dianggap semester II, kelas gabungan"),
 ("GKOM", "Grafika Komputer", "A", 3, 46, "IV", "S4A", "Deddy Ronaldo|Nahumi Nugrahaningsih", "kelas", "FT4", G, ""),
 ("GKOM", "Grafika Komputer", "B", 3, 41, "IV", "S4B", "Agus Sehatman Saragih|Tomas Leonardo", "kelas", "FT5", G, ""),
 ("SO",   "Sistem Operasi", "A", 3, 49, "II", "S2A", "Jadiaman Parhusip|Septian Geges", "kelas", "GKT(A)-LT4", G, ""),
 ("SO",   "Sistem Operasi", "B", 3, 48, "II", "S2B", "Licantik|Purmasari", "kelas", "GKT(A)-LT5", G, ""),
 ("DL",   "Deep Learning", "-", 3, 30, "VIII", "S8", "Novera Kristianti|Nahumi Nugrahaningsih", "kelas", "FT9", G, "ASUMSI: semester tidak tertulis di PDF, dianggap semester VIII"),
 # ---------------- JUMAT ----------------
 ("IOT",  "Internet of Things", "A", 3, 47, "VI", "S6A", "Septian Geges|Purmasari", "kelas", "GKT(A)-LT4", G, ""),
 ("IOT",  "Internet of Things", "B", 3, 47, "VI", "S6B", "Efrans Christian|Tomas Leonardo", "kelas", "GKT(A)-LT5", G, ""),
 ("KWN",  "Kewarganegaraan", "A", 2, 44, "II", "S2A", "Dody Ariyantho Kusma Wijaya", "kelas", "AUDIT", "genap-PDF (dipecah)", "ASUMSI: di PDF 1 kelas 88 mhs & tanpa semester (dianggap sem II); dipecah 2 kelas paralel mengikuti kelas A/B"),
 ("KWN",  "Kewarganegaraan", "B", 2, 44, "II", "S2B", "Dody Ariyantho Kusma Wijaya", "kelas", "AUDIT", "genap-PDF (dipecah)", "ASUMSI: pecahan kedua dari kelas 88 mhs"),
 ("ETK",  "Etika Profesi", "A", 2, 36, "IV", "S4A", "Felicia Sylviana|Purmasari", "kelas", "FT7", G, ""),
 ("ETK",  "Etika Profesi", "B", 2, 37, "IV", "S4B", "Jadiaman Parhusip|Licantik", "kelas", "FT8", G, ""),
 ("PWM",  "Pemrograman Web dan Mobile", "A", 3, 46, "IV", "S4A", "Efrans Christian|Tomas Leonardo", "kelas", "FT9", G, ""),
 ("PWM",  "Pemrograman Web dan Mobile", "B", 3, 41, "IV", "S4B", "Agus Sehatman Saragih|Liyando Hermawan Hasibuan", "kelas", "AUDIT", G, ""),
 ("CV",   "Computer Vision", "-", 3, 51, "VI", "S6A|S6B", "Agus Sehatman Saragih|Liyando Hermawan Hasibuan", "kelas", "FT6", G, ""),
 # ---------------- SEMESTER 5 (dari data UTS, kelas B saja) ----------------
 ("MP",   "Metodologi Penelitian", "B", 3, 40, "V", "S5B", "Devi Karolita|Jadiaman Parhusip", "kelas", "-", U, "ASUMSI: jml mhs 40 (UTS memakai placeholder 30); kelas A sem 5 tidak ada datanya"),
 ("PCD",  "Pengolahan Citra Digital", "B", 3, 40, "V", "S5B", "Nahumi Nugrahaningsih|Tomas Leonardo", "kelas", "-", U, "ASUMSI: jml mhs 40"),
 ("JST",  "Jaringan Syaraf Tiruan", "B", 3, 40, "V", "S5B", "Nahumi Nugrahaningsih|Rony Teguh", "kelas", "-", U, "ASUMSI: jml mhs 40"),
 ("DM",   "Data Mining", "B", 3, 40, "V", "S5B", "Efrans Christian|Nova Noor Kamala Sari", "kelas", "-", U, "ASUMSI: jml mhs 40"),
 ("ADPL5","Analisis dan Desain Perangkat Lunak (UTS sem 5)", "B", 3, 40, "V", "S5B", "Deddy Ronaldo|Licantik", "kelas", "-", "UTS-sem5", "ASUMSI: ada di data UTS sem 5 padahal PDF genap menaruh ADPL di sem VI (kode ADPL); dianggap penawaran terpisah. Hapus baris ADPL5-A/B bila dosen menganggap duplikat"),
 ("MP",   "Metodologi Penelitian", "A", 3, 40, "V", "S5A", "Devi Karolita|Jadiaman Parhusip", "kelas", "-", "UTS-sem5 (cermin kelas B)", "ASUMSI: kelas A tidak ada datanya; dosen & jml mhs dicerminkan dari kelas B"),
 ("PCD",  "Pengolahan Citra Digital", "A", 3, 40, "V", "S5A", "Nahumi Nugrahaningsih|Tomas Leonardo", "kelas", "-", "UTS-sem5 (cermin kelas B)", "ASUMSI: dicerminkan dari kelas B"),
 ("JST",  "Jaringan Syaraf Tiruan", "A", 3, 40, "V", "S5A", "Nahumi Nugrahaningsih|Rony Teguh", "kelas", "-", "UTS-sem5 (cermin kelas B)", "ASUMSI: dicerminkan dari kelas B"),
 ("DM",   "Data Mining", "A", 3, 40, "V", "S5A", "Efrans Christian|Nova Noor Kamala Sari", "kelas", "-", "UTS-sem5 (cermin kelas B)", "ASUMSI: dicerminkan dari kelas B"),
 ("ADPL5","Analisis dan Desain Perangkat Lunak (UTS sem 5)", "A", 3, 40, "V", "S5A", "Deddy Ronaldo|Licantik", "kelas", "-", "UTS-sem5 (cermin kelas B)", "ASUMSI: dicerminkan dari ADPL5-B"),
]
KOLOM = ["kode", "nama", "kelas", "sks", "mhs", "semester", "kelompok", "dosen",
         "tipe_ruang", "ruang_asli", "sumber", "catatan"]

df = pd.DataFrame(ROWS, columns=KOLOM)
MHS_PDF = {"UX-A": 77, "UX-B": 77, "CC-A": 84, "CC-B": 84, "KWN-A": 88, "KWN-B": 88,
           "TBO-A1": 95, "TBO-A2": 95, "TBO-B1": 97, "TBO-B2": 97}
df.insert(0, "id", [f"{r.kode}-{r.kelas}" if r.kelas != "-" else r.kode for r in df.itertuples()])
assert df["id"].is_unique, df[df["id"].duplicated()]
df["mhs_pdf"] = [MHS_PDF.get(i, m) for i, m in zip(df["id"], df["mhs"])]

# ---------------------------------------------------------------------------
# Ruang: kapasitas diturunkan dari jml mahasiswa terbesar yang pernah ditempatkan
# di ruang itu pada jadwal asli (kelas TI), dibulatkan ke atas ke kelipatan 10.
# Ruang lab (LAB) tidak ada patokan -> diasumsikan 40.
# ---------------------------------------------------------------------------
RUANG_TI = ["GKT(A)-LT4", "GKT(A)-LT5", "FT4", "FT5", "FT6", "FT7", "FT8", "FT9", "AULA FT", "AUDIT", "LAB"]
obs = df[df.ruang_asli != "-"].groupby("ruang_asli")["mhs_pdf"].max()   # pakai jml mhs asli PDF
ruang = []
for r in RUANG_TI:
    if r == "LAB":
        ruang.append((r, 40, "lab", "ASUMSI: tidak ada patokan"))
    else:
        cap = int(math.ceil(obs[r] / 10.0) * 10)
        ruang.append((r, cap, "kelas", f"max mhs terobservasi {int(obs[r])}"))
dr = pd.DataFrame(ruang, columns=["ruang", "kapasitas", "tipe", "dasar_kapasitas"])

df.to_csv("data/mata_kuliah.csv", index=False)
dr.to_csv("data/ruang.csv", index=False)
print("OK ->", len(df), "kelas,", len(dr), "ruang")

# data contoh kecil (40 kelas pertama) untuk mencoba fitur UNGGAH CSV di aplikasi
import os
os.makedirs("data/contoh_unggah", exist_ok=True)
df.head(40).drop(columns=["mhs_pdf"]).to_csv("data/contoh_unggah/mata_kuliah.csv", index=False)
dr.to_csv("data/contoh_unggah/ruang.csv", index=False)

"""Validasi kelayakan data + statistik untuk laporan (Tahap 1)."""
import pandas as pd
from collections import defaultdict
from data_uas import muat_data, HARI, SLOT, SLOT_TERLARANG

d = muat_data()
sesi, ruang = d["sesi"], d["ruang"]
n_slot_hari = len(SLOT); n_hari = len(HARI)
slot_efektif_hari = [n_slot_hari - sum(1 for (h, s) in SLOT_TERLARANG if h == hh) for hh in range(n_hari)]
total_slot = sum(slot_efektif_hari)

print("=== STATISTIK DATA ===")
mk_unik = {s["kode"] for s in sesi}
dosen = sorted({x for s in sesi for x in s["dosen"]})
kelompok = sorted({g for s in sesi for g in s["kelompok"]})
print(f"Mata kuliah unik : {len(mk_unik)}")
print(f"Kelas/sesi (gen) : {len(sesi)}")
print(f"Dosen            : {len(dosen)}")
print(f"Ruang            : {len(ruang)}  (kelas={sum(1 for r in ruang if r[2]=='kelas')}, lab={sum(1 for r in ruang if r[2]=='lab')})")
print(f"Kelompok mhs     : {len(kelompok)} -> {kelompok}")
print(f"Slot/minggu      : {n_hari}x{n_slot_hari}={n_hari*n_slot_hari} (efektif {total_slot})")
tot_slot_butuh = sum(s["sks"] for s in sesi)
print(f"Total slot-kuliah dibutuhkan : {tot_slot_butuh}")
print(f"Utilisasi ruang (kelas)      : {sum(s['sks'] for s in sesi if s['tipe_ruang']=='kelas')}/{sum(1 for r in ruang if r[2]=='kelas')*total_slot} = "
      f"{sum(s['sks'] for s in sesi if s['tipe_ruang']=='kelas')/(sum(1 for r in ruang if r[2]=='kelas')*total_slot):.1%}")

print("\n=== BEBAN DOSEN (slot/minggu) ===")
beban = defaultdict(int)
for s in sesi:
    for x in s["dosen"]: beban[x] += s["sks"]
for k, v in sorted(beban.items(), key=lambda kv: -kv[1]): print(f"  {v:3d}  {k}")
print("  maks:", max(beban.values()), "dari", total_slot, "slot")

print("\n=== BEBAN KELOMPOK MHS (slot/minggu) ===")
bk = defaultdict(int)
for s in sesi:
    for g in s["kelompok"]: bk[g] += s["sks"]
for k, v in sorted(bk.items()): print(f"  {v:3d}  {k}")

print("\n=== CEK KELAYAKAN ===")
ok = True
for s in sesi:
    cocok = [r for r in ruang if r[2] == s["tipe_ruang"] and r[1] >= s["mhs"]]
    if not cocok:
        ok = False; print("TIDAK ADA RUANG UNTUK", s["id"], s["mhs"])
    if s["sks"] > min(slot_efektif_hari):
        pass
print("Tiap kelas punya >=1 ruang yang sesuai (tipe & kapasitas):", ok)
print("Beban dosen terbesar <= slot efektif:", max(beban.values()) <= total_slot)
print("Beban kelompok terbesar <= slot efektif:", max(bk.values()) <= total_slot)
sempit = sorted(((len([r for r in ruang if r[2]==s['tipe_ruang'] and r[1]>=s['mhs']]), s['id'], s['mhs']) for s in sesi))[:8]
print("Kelas dengan pilihan ruang paling sedikit (jml ruang, id, mhs):", sempit)

# tabel ringkas per semester untuk laporan
df = pd.read_csv("data/mata_kuliah.csv", keep_default_na=False)
print("\n=== RINGKASAN PER SEMESTER ===")
print(df.groupby("semester").agg(kelas=("id","count"), mk_unik=("kode","nunique"), total_sks=("sks","sum"), mhs_maks=("mhs","max")).to_string())

"""Pilot kecil untuk memilih setelan SA & HC, memakai seed pilot 100-102 (TERPISAH dari seed uji 0-9)."""
import itertools
import numpy as np, pandas as pd
from model_uas import MasalahUAS
from baseline import ParameterBaseline, hill_climbing, simulated_annealing

m = MasalahUAS(); seeds = [100, 101, 102]; baris = []
for T0, Te in itertools.product([20, 100, 500], [0.2, 1.0]):
    b = [simulated_annealing(m, s, ParameterBaseline(sa_T0=T0, sa_Tend=Te)).biaya for s in seeds]
    baris.append({"metode": "SA", "setelan": f"T0={T0}, Tend={Te}", "biaya_rata": np.mean(b), "biaya_per_seed": b})
for k in [1000, 3000, None]:
    b = [hill_climbing(m, s, ParameterBaseline(hc_kesabaran=k)).biaya for s in seeds]
    baris.append({"metode": "HC", "setelan": f"kesabaran_restart={k}", "biaya_rata": np.mean(b), "biaya_per_seed": b})
df = pd.DataFrame(baris).round(1); df.to_csv("hasil/pilot_baseline.csv", index=False); print(df.to_string(index=False))

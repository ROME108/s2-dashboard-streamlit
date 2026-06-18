import pandas as pd
import numpy as np
from pathlib import Path

np.random.seed(42)
OUTPUT = Path(__file__).parent / "africa_energy_raw.csv"

PAYS = [
    ("DZ","Algérie","Afrique du Nord"),
    ("EG","Égypte","Afrique du Nord"),
    ("MA","Maroc","Afrique du Nord"),
    ("TN","Tunisie","Afrique du Nord"),
    ("LY","Libye","Afrique du Nord"),
    ("NG","Nigeria","Afrique de l'Ouest"),
    ("GH","Ghana","Afrique de l'Ouest"),
    ("SN","Sénégal","Afrique de l'Ouest"),
    ("CI","Côte d'Ivoire","Afrique de l'Ouest"),
    ("ML","Mali","Afrique de l'Ouest"),
    ("BF","Burkina Faso","Afrique de l'Ouest"),
    ("NE","Niger","Afrique de l'Ouest"),
    ("GN","Guinée","Afrique de l'Ouest"),
    ("BJ","Bénin","Afrique de l'Ouest"),
    ("TG","Togo","Afrique de l'Ouest"),
    ("CM","Cameroun","Afrique Centrale"),
    ("CD","RD Congo","Afrique Centrale"),
    ("CG","Congo","Afrique Centrale"),
    ("GA","Gabon","Afrique Centrale"),
    ("CF","Centrafrique","Afrique Centrale"),
    ("TD","Tchad","Afrique Centrale"),
    ("ET","Éthiopie","Afrique de l'Est"),
    ("KE","Kenya","Afrique de l'Est"),
    ("TZ","Tanzanie","Afrique de l'Est"),
    ("UG","Ouganda","Afrique de l'Est"),
    ("RW","Rwanda","Afrique de l'Est"),
    ("MG","Madagascar","Afrique de l'Est"),
    ("ZA","Afrique du Sud","Afrique Australe"),
    ("ZW","Zimbabwe","Afrique Australe"),
    ("ZM","Zambie","Afrique Australe"),
    ("MZ","Mozambique","Afrique Australe"),
    ("BW","Botswana","Afrique Australe"),
    ("NA","Namibie","Afrique Australe"),
    ("AO","Angola","Afrique Australe"),
]

BASE = {
    "DZ": {"acces":98.0,"renouv":0.3, "conso":1100,"co2":3.2,"fossile":99.5},
    "EG": {"acces":97.0,"renouv":3.0, "conso":900, "co2":2.1,"fossile":96.0},
    "MA": {"acces":71.0,"renouv":8.0, "conso":520, "co2":1.4,"fossile":91.0},
    "TN": {"acces":96.0,"renouv":1.5, "conso":820, "co2":2.5,"fossile":98.0},
    "LY": {"acces":99.0,"renouv":0.1, "conso":1500,"co2":9.5,"fossile":99.9},
    "NG": {"acces":45.0,"renouv":18.0,"conso":145, "co2":0.6,"fossile":78.0},
    "GH": {"acces":43.0,"renouv":55.0,"conso":290, "co2":0.4,"fossile":40.0},
    "SN": {"acces":38.0,"renouv":40.0,"conso":210, "co2":0.5,"fossile":56.0},
    "CI": {"acces":30.0,"renouv":48.0,"conso":180, "co2":0.4,"fossile":50.0},
    "ML": {"acces":12.0,"renouv":60.0,"conso":55,  "co2":0.07,"fossile":35.0},
    "BF": {"acces":7.0, "renouv":62.0,"conso":45,  "co2":0.06,"fossile":35.0},
    "NE": {"acces":5.0, "renouv":65.0,"conso":40,  "co2":0.05,"fossile":30.0},
    "GN": {"acces":9.0, "renouv":70.0,"conso":60,  "co2":0.13,"fossile":28.0},
    "BJ": {"acces":13.0,"renouv":50.0,"conso":90,  "co2":0.4,"fossile":48.0},
    "TG": {"acces":15.0,"renouv":52.0,"conso":85,  "co2":0.3,"fossile":46.0},
    "CM": {"acces":39.0,"renouv":72.0,"conso":175, "co2":0.3,"fossile":26.0},
    "CD": {"acces":6.0, "renouv":98.0,"conso":70,  "co2":0.04,"fossile":1.5},
    "CG": {"acces":30.0,"renouv":68.0,"conso":140, "co2":0.6,"fossile":30.0},
    "GA": {"acces":55.0,"renouv":40.0,"conso":1100,"co2":2.8,"fossile":58.0},
    "CF": {"acces":1.0, "renouv":88.0,"conso":30,  "co2":0.07,"fossile":11.0},
    "TD": {"acces":2.0, "renouv":82.0,"conso":25,  "co2":0.05,"fossile":17.0},
    "ET": {"acces":13.0,"renouv":95.0,"conso":50,  "co2":0.07,"fossile":4.0},
    "KE": {"acces":8.0, "renouv":75.0,"conso":155, "co2":0.3,"fossile":23.0},
    "TZ": {"acces":6.0, "renouv":80.0,"conso":90,  "co2":0.13,"fossile":18.0},
    "UG": {"acces":4.0, "renouv":88.0,"conso":65,  "co2":0.08,"fossile":11.0},
    "RW": {"acces":5.0, "renouv":85.0,"conso":45,  "co2":0.07,"fossile":14.0},
    "MG": {"acces":9.0, "renouv":70.0,"conso":55,  "co2":0.09,"fossile":29.0},
    "ZA": {"acces":70.0,"renouv":1.5, "conso":4200,"co2":8.0,"fossile":98.0},
    "ZW": {"acces":32.0,"renouv":35.0,"conso":680, "co2":0.9,"fossile":62.0},
    "ZM": {"acces":14.0,"renouv":85.0,"conso":490, "co2":0.3,"fossile":14.0},
    "MZ": {"acces":6.0, "renouv":80.0,"conso":380, "co2":0.09,"fossile":18.0},
    "BW": {"acces":15.0,"renouv":1.0, "conso":1050,"co2":2.5,"fossile":98.0},
    "NA": {"acces":34.0,"renouv":30.0,"conso":1450,"co2":1.5,"fossile":68.0},
    "AO": {"acces":20.0,"renouv":52.0,"conso":280, "co2":1.1,"fossile":46.0},
}

PROGRESSION = {
    "Afrique du Nord":     {"acces":0.3, "renouv":0.8,"conso":15,  "co2":0.05, "fossile":-0.4},
    "Afrique de l'Ouest":  {"acces":1.8, "renouv":0.5,"conso":5,   "co2":0.02, "fossile":-0.5},
    "Afrique Centrale":    {"acces":1.5, "renouv":0.3,"conso":4,   "co2":0.01, "fossile":-0.2},
    "Afrique de l'Est":    {"acces":2.2, "renouv":0.4,"conso":6,   "co2":0.015,"fossile":-0.3},
    "Afrique Australe":    {"acces":1.9, "renouv":0.9,"conso":8,   "co2":0.02, "fossile":-0.6},
}

rows = []
for code, nom, region in PAYS:
    base = BASE[code]
    prog = PROGRESSION[region]
    for annee in range(1990, 2023):
        t = annee - 2000
        def b(s): return np.random.normal(0, s)
        rows.append({
            "pays_code":                    code,
            "pays_nom":                     nom,
            "region":                       region,
            "annee":                        annee,
            "acces_electricite_pct":        round(min(100, base["acces"]   + t*prog["acces"]   + b(0.5)), 2),
            "electricite_renouvelable_pct": round(min(100, base["renouv"]  + t*prog["renouv"]  + b(0.8)), 2),
            "conso_energie_par_hab":        round(max(10,  base["conso"]   + t*prog["conso"]   + b(10)),  1),
            "emissions_co2_par_hab":        round(max(0,   base["co2"]     + t*prog["co2"]     + b(0.05)),3),
            "electricite_fossile_pct":      round(max(0, min(100, base["fossile"]+t*prog["fossile"]+b(0.5))), 2),
        })

df = pd.DataFrame(rows)
df.to_csv(OUTPUT, index=False, encoding="utf-8")
print(f"✅ Dataset généré : {len(df)} lignes x {len(df.columns)} colonnes")
print(f"✅ Pays : {df['pays_nom'].nunique()} | Années : {df['annee'].min()}-{df['annee'].max()}")
print(f"✅ Sauvegardé : {OUTPUT}")
print(df.head())

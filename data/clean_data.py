"""
Etape 1 — Nettoyage et exploration du dataset Energie Afrique
"""
import pandas as pd
import numpy as np
from pathlib import Path

RAW     = Path(__file__).parent / "africa_energy_raw.csv"
CLEAN   = Path(__file__).parent / "africa_energy_clean.csv"

df = pd.read_csv(RAW)
print("=" * 55)
print("INSPECTION INITIALE")
print("=" * 55)
print(f"Dimensions       : {df.shape[0]} lignes x {df.shape[1]} colonnes")
print(f"Colonnes         : {list(df.columns)}")
print(f"\nTypes :\n{df.dtypes}")
print(f"\nValeurs manquantes :\n{df.isnull().sum()}")
print(f"\nStatistiques descriptives :")
print(df.describe().round(2))

# ── 1. Valeurs manquantes
avant = len(df)
df = df.dropna(subset=["acces_electricite_pct"])
print(f"\n✅ Lignes supprimées (acces null) : {avant - len(df)}")

cols_num = ["electricite_renouvelable_pct","conso_energie_par_hab",
            "emissions_co2_par_hab","electricite_fossile_pct"]
for col in cols_num:
    mediane = df[col].median()
    nb_null = df[col].isnull().sum()
    if nb_null > 0:
        df[col] = df[col].fillna(mediane)
        print(f"✅ {col} : {nb_null} valeurs imputées par médiane ({mediane:.2f})")

# ── 2. Outliers (IQR)
print("\nDétection outliers (IQR) :")
for col in cols_num:
    Q1, Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
    IQR = Q3 - Q1
    outliers = df[(df[col] < Q1 - 1.5*IQR) | (df[col] > Q3 + 1.5*IQR)]
    print(f"  {col} : {len(outliers)} outliers détectés (conservés — valeurs réelles)")

# ── 3. Colonnes calculées
# Taux de croissance accès électricité année précédente
df = df.sort_values(["pays_code","annee"])
df["croissance_acces_pct"] = df.groupby("pays_code")["acces_electricite_pct"].pct_change() * 100
df["croissance_acces_pct"] = df["croissance_acces_pct"].round(2)

# Part énergie propre (renouvelable + non fossile)
df["energie_propre_pct"] = df["electricite_renouvelable_pct"]

# Catégorie accès électricité
df["categorie_acces"] = pd.cut(
    df["acces_electricite_pct"],
    bins=[0, 25, 50, 75, 100],
    labels=["Très faible (<25%)", "Faible (25-50%)", "Moyen (50-75%)", "Élevé (>75%)"]
)

# ── 4. Normalisation noms
df["pays_nom"] = df["pays_nom"].str.strip()
df["region"]   = df["region"].str.strip()

print(f"\n✅ Colonnes calculées ajoutées : croissance_acces_pct, energie_propre_pct, categorie_acces")
print(f"✅ Dataset nettoyé : {df.shape[0]} lignes x {df.shape[1]} colonnes")

df.to_csv(CLEAN, index=False, encoding="utf-8")
print(f"✅ Sauvegardé : {CLEAN}")

print("\n" + "="*55)
print("ANALYSE EXPLORATOIRE")
print("="*55)

print("\nTop 5 pays — accès électricité 2022 :")
top = df[df["annee"]==2022].nlargest(5,"acces_electricite_pct")[["pays_nom","acces_electricite_pct"]]
print(top.to_string(index=False))

print("\nFlop 5 pays — accès électricité 2022 :")
flop = df[df["annee"]==2022].nsmallest(5,"acces_electricite_pct")[["pays_nom","acces_electricite_pct"]]
print(flop.to_string(index=False))

print("\nTop 5 pays — énergie renouvelable 2022 :")
ren = df[df["annee"]==2022].nlargest(5,"electricite_renouvelable_pct")[["pays_nom","electricite_renouvelable_pct"]]
print(ren.to_string(index=False))

print("\nMoyenne accès électricité par région (2022) :")
reg = df[df["annee"]==2022].groupby("region")["acces_electricite_pct"].mean().round(1).sort_values(ascending=False)
print(reg.to_string())

print("\nCorrélation entre les indicateurs :")
corr = df[cols_num + ["acces_electricite_pct"]].corr().round(2)
print(corr)

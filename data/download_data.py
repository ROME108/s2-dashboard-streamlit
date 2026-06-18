"""
Téléchargement des données énergie Afrique depuis l'API Banque Mondiale
Indicateurs :
  EG.ELC.ACCS.ZS  = Accès à l'électricité (% population)
  EG.ELC.RNEW.ZS  = Electricité renouvelable (% total)
  EG.USE.PCAP.KG.OE = Consommation énergie par habitant
  EN.ATM.CO2E.PC   = Emissions CO2 par habitant
"""

import requests
import pandas as pd
import json
from pathlib import Path

OUTPUT = Path(__file__).parent / "africa_energy_raw.csv"

# Pays africains (codes ISO2 Banque Mondiale)
PAYS_AFRIQUE = [
    "DZ","AO","BJ","BW","BF","BI","CM","CV","CF","TD","KM","CG","CD",
    "CI","DJ","EG","GQ","ER","ET","GA","GM","GH","GN","GW","KE","LS",
    "LR","LY","MG","MW","ML","MR","MU","MA","MZ","NA","NE","NG","RW",
    "ST","SN","SL","SO","ZA","SS","SD","SZ","TZ","TG","TN","UG","ZM","ZW"
]

INDICATEURS = {
    "EG.ELC.ACCS.ZS":    "acces_electricite_pct",
    "EG.ELC.RNEW.ZS":    "electricite_renouvelable_pct",
    "EG.USE.PCAP.KG.OE": "conso_energie_par_hab",
    "EN.ATM.CO2E.PC":    "emissions_co2_par_hab",
    "EG.ELC.FOSL.ZS":    "electricite_fossile_pct",
}

REGIONS = {
    "DZ":"Afrique du Nord","LY":"Afrique du Nord","MA":"Afrique du Nord",
    "TN":"Afrique du Nord","EG":"Afrique du Nord","SD":"Afrique du Nord",
    "MR":"Afrique du Nord","NG":"Afrique de l'Ouest","GH":"Afrique de l'Ouest",
    "SN":"Afrique de l'Ouest","CI":"Afrique de l'Ouest","ML":"Afrique de l'Ouest",
    "BF":"Afrique de l'Ouest","GN":"Afrique de l'Ouest","NE":"Afrique de l'Ouest",
    "BJ":"Afrique de l'Ouest","TG":"Afrique de l'Ouest","GM":"Afrique de l'Ouest",
    "GW":"Afrique de l'Ouest","SL":"Afrique de l'Ouest","LR":"Afrique de l'Ouest",
    "CV":"Afrique de l'Ouest","CM":"Afrique Centrale","CF":"Afrique Centrale",
    "TD":"Afrique Centrale","CG":"Afrique Centrale","CD":"Afrique Centrale",
    "GA":"Afrique Centrale","GQ":"Afrique Centrale","ST":"Afrique Centrale",
    "BI":"Afrique Centrale","RW":"Afrique Centrale","ET":"Afrique de l'Est",
    "KE":"Afrique de l'Est","TZ":"Afrique de l'Est","UG":"Afrique de l'Est",
    "SO":"Afrique de l'Est","DJ":"Afrique de l'Est","ER":"Afrique de l'Est",
    "KM":"Afrique de l'Est","MG":"Afrique de l'Est","MU":"Afrique de l'Est",
    "ZA":"Afrique Australe","ZW":"Afrique Australe","ZM":"Afrique Australe",
    "BW":"Afrique Australe","NA":"Afrique Australe","MZ":"Afrique Australe",
    "LS":"Afrique Australe","SZ":"Afrique Australe","AO":"Afrique Australe",
    "MW":"Afrique Australe","SS":"Afrique de l'Est",
}

NOMS_PAYS = {
    "DZ":"Algérie","AO":"Angola","BJ":"Bénin","BW":"Botswana","BF":"Burkina Faso",
    "BI":"Burundi","CM":"Cameroun","CV":"Cap-Vert","CF":"Centrafrique","TD":"Tchad",
    "KM":"Comores","CG":"Congo","CD":"RD Congo","CI":"Côte d'Ivoire","DJ":"Djibouti",
    "EG":"Égypte","GQ":"Guinée Équatoriale","ER":"Érythrée","ET":"Éthiopie",
    "GA":"Gabon","GM":"Gambie","GH":"Ghana","GN":"Guinée","GW":"Guinée-Bissau",
    "KE":"Kenya","LS":"Lesotho","LR":"Liberia","LY":"Libye","MG":"Madagascar",
    "MW":"Malawi","ML":"Mali","MR":"Mauritanie","MU":"Maurice","MA":"Maroc",
    "MZ":"Mozambique","NA":"Namibie","NE":"Niger","NG":"Nigeria","RW":"Rwanda",
    "ST":"São Tomé","SN":"Sénégal","SL":"Sierra Leone","SO":"Somalie",
    "ZA":"Afrique du Sud","SS":"Soudan du Sud","SD":"Soudan","SZ":"Eswatini",
    "TZ":"Tanzanie","TG":"Togo","TN":"Tunisie","UG":"Ouganda","ZM":"Zambie","ZW":"Zimbabwe",
}

def fetch_indicator(indicator_code, pays_list):
    """Récupère un indicateur pour tous les pays africains via l'API Banque Mondiale."""
    pays_str = ";".join(pays_list)
    url = (
        f"https://api.worldbank.org/v2/country/{pays_str}/indicator/{indicator_code}"
        f"?format=json&per_page=1500&mrv=25&date=2000:2022"
    )
    print(f"  → Téléchargement {indicator_code}...")
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if len(data) < 2 or not data[1]:
            print(f"    ⚠️  Aucune donnée pour {indicator_code}")
            return []
        return data[1]
    except Exception as e:
        print(f"    ❌ Erreur : {e}")
        return []

print("🔄 Téléchargement des données énergie Afrique (Banque Mondiale)...")
all_rows = []

for code, col_name in INDICATEURS.items():
    records = fetch_indicator(code, PAYS_AFRIQUE)
    for r in records:
        if r.get("value") is None:
            continue
        pays_code = r["countryiso3code"] or r["country"]["id"]
        # Convertir ISO3 → ISO2 si nécessaire (API retourne ISO3)
        iso2 = r["country"]["id"]
        all_rows.append({
            "pays_code":  iso2,
            "pays_nom":   NOMS_PAYS.get(iso2, r["country"]["value"]),
            "region":     REGIONS.get(iso2, "Afrique"),
            "annee":      int(r["date"]),
            "indicateur": col_name,
            "valeur":     float(r["value"]),
        })

print(f"✅ {len(all_rows)} observations téléchargées")

# Pivoter en format large (1 ligne = 1 pays × 1 année)
df_long = pd.DataFrame(all_rows)
df_wide = df_long.pivot_table(
    index=["pays_code","pays_nom","region","annee"],
    columns="indicateur",
    values="valeur",
    aggfunc="first"
).reset_index()
df_wide.columns.name = None

print(f"✅ Dataset final : {len(df_wide)} lignes × {len(df_wide.columns)} colonnes")
print(df_wide.head())

df_wide.to_csv(OUTPUT, index=False, encoding="utf-8")
print(f"✅ Sauvegardé : {OUTPUT}")

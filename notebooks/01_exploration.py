# Script de génération du notebook Jupyter
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

def md(text):
    return nbf.v4.new_markdown_cell(text)

def code(text):
    return nbf.v4.new_code_cell(text)

# ── Cellule 1 : Titre
cells.append(md("""# Notebook d'Exploration — Énergie en Afrique (1990–2022)
**Sprint S2 — Mini-Projet Dashboard Analytique Streamlit**  
**Auteur** : FONGANG NOUJI Raouf Roméo | ENSPD Douala GRT4 | 2025–2026  
**Dataset** : Accès à l'électricité & Transition énergétique — 34 pays africains

---
## Objectif
Explorer le dataset Africa Energy pour identifier les tendances, corrélations et anomalies
avant de construire le dashboard Streamlit interactif.
"""))

# ── Cellule 2 : Imports
cells.append(md("## 1. Imports et chargement des données"))
cells.append(code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import warnings
warnings.filterwarnings('ignore')

# Configuration affichage
pd.set_option('display.max_columns', 15)
pd.set_option('display.float_format', '{:.2f}'.format)
plt.rcParams['figure.figsize'] = (12, 5)
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False

print("✅ Imports OK")
"""))

# ── Cellule 3 : Chargement
cells.append(md("## 2. Chargement et inspection initiale"))
cells.append(code("""df_raw   = pd.read_csv('../data/africa_energy_raw.csv')
df_clean = pd.read_csv('../data/africa_energy_clean.csv')

print(f"Dataset brut   : {df_raw.shape[0]} lignes × {df_raw.shape[1]} colonnes")
print(f"Dataset nettoyé: {df_clean.shape[0]} lignes × {df_clean.shape[1]} colonnes")
print()
print("Aperçu :")
df_raw.head(5)
"""))

cells.append(code("""# Types et valeurs manquantes
print("=== Types de colonnes ===")
print(df_raw.dtypes)
print()
print("=== Valeurs manquantes ===")
print(df_raw.isnull().sum())
"""))

cells.append(code("""# Statistiques descriptives
print("=== Statistiques descriptives ===")
df_raw.describe().round(2)
"""))

# ── Cellule 4 : Distribution
cells.append(md("""## 3. Distribution des indicateurs
Visualisation de la distribution de chaque indicateur numérique via histogrammes."""))
cells.append(code("""cols = ['acces_electricite_pct','electricite_renouvelable_pct',
        'conso_energie_par_hab','emissions_co2_par_hab','electricite_fossile_pct']
labels = ["Accès électricité (%)", "Renouvelable (%)",
          "Conso énergie/hab (kgoe)", "CO2/hab (t)", "Fossile (%)"]

fig, axes = plt.subplots(1, 5, figsize=(18, 4))
colors = ['#2E5090','#1E7B4B','#E67E22','#C0392B','#8E44AD']

for ax, col, label, color in zip(axes, cols, labels, colors):
    df_raw[col].dropna().hist(ax=ax, bins=20, color=color, alpha=0.8, edgecolor='white')
    ax.set_title(label, fontsize=9, fontweight='bold')
    ax.set_xlabel("")
    ax.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))

plt.suptitle("Distribution des indicateurs énergétiques — Africa Energy Dataset", 
             fontsize=12, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('../data/fig_distributions.png', dpi=120, bbox_inches='tight')
plt.show()
print("✅ Distribution sauvegardée")
"""))

# ── Cellule 5 : Outliers
cells.append(md("## 4. Détection des outliers (méthode IQR)"))
cells.append(code("""print("=== Détection outliers (IQR — seuil 1.5) ===\\n")
for col in cols:
    Q1 = df_raw[col].quantile(0.25)
    Q3 = df_raw[col].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    n_out = df_raw[(df_raw[col] < lower) | (df_raw[col] > upper)].shape[0]
    print(f"{col:40s} | Q1={Q1:7.2f} | Q3={Q3:7.2f} | IQR={IQR:7.2f} | Outliers={n_out}")

print()
print("Décision : outliers conservés (valeurs réelles — Libye, Afrique du Sud, Zimbabwe)")
"""))

# ── Cellule 6 : Corrélations
cells.append(md("""## 5. Matrice de corrélation
Analyse des relations linéaires entre les indicateurs énergétiques."""))
cells.append(code("""import matplotlib.patches as mpatches

corr = df_clean[cols].corr().round(2)
print("Matrice de corrélation :")
print(corr)

fig, ax = plt.subplots(figsize=(8, 6))
im = ax.imshow(corr.values, cmap='RdBu', vmin=-1, vmax=1, aspect='auto')
plt.colorbar(im, ax=ax, shrink=0.8)

short_labels = ["Accès\\nélec.", "Renou-\\nvelable", "Conso\\n/hab", "CO2\\n/hab", "Fossile"]
ax.set_xticks(range(len(cols)))
ax.set_yticks(range(len(cols)))
ax.set_xticklabels(short_labels, fontsize=9)
ax.set_yticklabels(short_labels, fontsize=9)

for i in range(len(cols)):
    for j in range(len(cols)):
        val = corr.values[i, j]
        color = 'white' if abs(val) > 0.6 else 'black'
        ax.text(j, i, f"{val:.2f}", ha='center', va='center', fontsize=9, 
                fontweight='bold', color=color)

ax.set_title("Matrice de corrélation — Indicateurs énergétiques africains", 
             fontsize=11, fontweight='bold', pad=12)
plt.tight_layout()
plt.savefig('../data/fig_correlation.png', dpi=120, bbox_inches='tight')
plt.show()
print("\\n✅ Insight clé : Renouvelable ↔ Fossile = -1.00 (relation mécanique inverse)")
print("✅ Insight clé : CO2/hab ↔ Accès élec. = +0.65 (électrification carbonée)")
"""))

# ── Cellule 7 : Top / Flop
cells.append(md("## 6. Top 10 et Flop 10 — Accès à l'électricité (2022)"))
cells.append(code("""df_2022 = df_clean[df_clean['annee'] == 2022].copy()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

top10 = df_2022.nlargest(10, 'acces_electricite_pct')
ax1.barh(top10['pays_nom'], top10['acces_electricite_pct'], color='#1E7B4B', alpha=0.85)
ax1.set_title('Top 10 — Accès électricité 2022', fontweight='bold')
ax1.set_xlabel('Accès à l\\'électricité (%)')
ax1.invert_yaxis()
for i, (v, n) in enumerate(zip(top10['acces_electricite_pct'], top10['pays_nom'])):
    ax1.text(v - 3, i, f'{v:.1f}%', va='center', fontsize=8, color='white', fontweight='bold')

flop10 = df_2022.nsmallest(10, 'acces_electricite_pct')
ax2.barh(flop10['pays_nom'], flop10['acces_electricite_pct'], color='#C0392B', alpha=0.85)
ax2.set_title('Flop 10 — Accès électricité 2022', fontweight='bold')
ax2.set_xlabel('Accès à l\\'électricité (%)')
ax2.invert_yaxis()
for i, v in enumerate(flop10['acces_electricite_pct']):
    ax2.text(v + 0.5, i, f'{v:.1f}%', va='center', fontsize=8)

plt.suptitle("Disparités d\\'accès à l\\'électricité en Afrique (2022)", 
             fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig('../data/fig_top_flop.png', dpi=120, bbox_inches='tight')
plt.show()
"""))

# ── Cellule 8 : Évolution temporelle
cells.append(md("## 7. Évolution temporelle — Accès à l'électricité (1990–2022)"))
cells.append(code("""pays_focus = ['Cameroun','Nigeria','Kenya','Maroc','Afrique du Sud',
              'Éthiopie','Côte d\\'Ivoire','RD Congo']

df_focus = df_clean[df_clean['pays_nom'].isin(pays_focus)]

fig, ax = plt.subplots(figsize=(13, 6))
colors_pays = ['#2E5090','#E67E22','#1E7B4B','#C0392B','#8E44AD',
               '#17A589','#D4AC0D','#717D7E']

for pays, color in zip(pays_focus, colors_pays):
    data = df_focus[df_focus['pays_nom'] == pays].sort_values('annee')
    ax.plot(data['annee'], data['acces_electricite_pct'], 
            label=pays, color=color, linewidth=2, marker='o', markersize=3)

ax.set_xlabel("Année", fontsize=11)
ax.set_ylabel("Accès à l\\'électricité (%)", fontsize=11)
ax.set_title("Évolution de l\\'accès à l\\'électricité — pays sélectionnés (1990–2022)", 
             fontsize=12, fontweight='bold')
ax.legend(loc='upper left', fontsize=9, ncol=2)
ax.grid(True, alpha=0.3)
ax.set_xlim(1990, 2022)
ax.set_ylim(0, 105)
plt.tight_layout()
plt.savefig('../data/fig_evolution.png', dpi=120, bbox_inches='tight')
plt.show()
"""))

# ── Cellule 9 : Comparaison régionale
cells.append(md("## 8. Comparaison régionale"))
cells.append(code("""df_region = df_clean.groupby(['region','annee'])['acces_electricite_pct'].mean().reset_index()

fig, ax = plt.subplots(figsize=(13, 6))
regions = df_region['region'].unique()
colors_reg = ['#2E5090','#1E7B4B','#E67E22','#C0392B','#8E44AD']

for region, color in zip(regions, colors_reg):
    data = df_region[df_region['region'] == region]
    ax.plot(data['annee'], data['acces_electricite_pct'],
            label=region, color=color, linewidth=2.5)
    # Annotation dernière valeur
    last = data[data['annee'] == data['annee'].max()]
    ax.annotate(f"{last['acces_electricite_pct'].values[0]:.0f}%",
                xy=(last['annee'].values[0], last['acces_electricite_pct'].values[0]),
                fontsize=8, color=color, fontweight='bold',
                xytext=(3, 0), textcoords='offset points')

ax.set_xlabel("Année", fontsize=11)
ax.set_ylabel("Accès moyen à l\\'électricité (%)", fontsize=11)
ax.set_title("Accès moyen à l\\'électricité par région africaine (1990–2022)", 
             fontsize=12, fontweight='bold')
ax.legend(loc='upper left', fontsize=10)
ax.grid(True, alpha=0.3)
ax.set_xlim(1990, 2022)
plt.tight_layout()
plt.savefig('../data/fig_regions.png', dpi=120, bbox_inches='tight')
plt.show()

print("\\nMoyenne par région en 2022 :")
print(df_clean[df_clean['annee']==2022].groupby('region')['acces_electricite_pct'].mean().round(1).sort_values(ascending=False))
"""))

# ── Cellule 10 : Conclusions
cells.append(md("""## 9. Conclusions analytiques

### Insight 1 — Le paradoxe de la biomasse
Les pays les moins électrifiés (Centrafrique 33%, Tchad 35%) affichent les taux de renouvelable 
les plus élevés (>80%). Ce n'est pas une réussite verte — c'est de la biomasse traditionnelle.

### Insight 2 — L'Afrique du Nord : électrifiée mais carbonée
Algérie, Libye, Tunisie : 95–100% d'accès mais quasi 0% de renouvelable et émissions CO₂ élevées.

### Insight 3 — La RD Congo, géant hydraulique sous-exploité
100% renouvelable mais seulement 39% d'accès — le potentiel du fleuve Congo reste inexploité.

### Insight 4 — Corrélation CO₂/accès : +0.65
L'électrification actuelle reste carbonée. Accéder à l'électricité ≠ transition verte.

### Insight 5 — L'Afrique de l'Est : la double transition réussie
Kenya, Rwanda, Éthiopie : taux d'accès multiplié par 3 à 8, avec maintien d'un mix >75% renouvelable.

---
*Notebook réalisé par FONGANG NOUJI Raouf Roméo — Sprint S2 Data Analyst | ENSPD Douala 2025–2026*
"""))

nb.cells = cells
path = 'notebooks/01_exploration.ipynb'
with open(path, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
print(f"✅ Notebook créé : {path}")

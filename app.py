import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from pathlib import Path

# ── Configuration page
st.set_page_config(
    page_title="Énergie en Afrique",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Chargement données
@st.cache_data
def load_data():
    df = pd.read_csv("data/africa_energy_clean.csv")
    df["categorie_acces"] = df["categorie_acces"].astype(str)
    return df

df = load_data()

# ── Codes ISO3 pour la carte choroplèthe
ISO3 = {
    "DZ":"DZA","EG":"EGY","MA":"MAR","TN":"TUN","LY":"LBY",
    "NG":"NGA","GH":"GHA","SN":"SEN","CI":"CIV","ML":"MLI",
    "BF":"BFA","NE":"NER","GN":"GIN","BJ":"BEN","TG":"TGO",
    "CM":"CMR","CD":"COD","CG":"COG","GA":"GAB","CF":"CAF",
    "TD":"TCD","ET":"ETH","KE":"KEN","TZ":"TZA","UG":"UGA",
    "RW":"RWA","MG":"MDG","ZA":"ZAF","ZW":"ZWE","ZM":"ZMB",
    "MZ":"MOZ","BW":"BWA","NA":"NAM","AO":"AGO",
}
df["iso3"] = df["pays_code"].map(ISO3)

# ════════════════════════════════════
# SIDEBAR — Filtres
# ════════════════════════════════════
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/thumb/8/8f/Africa_Map.svg/200px-Africa_Map.svg.png", width=120)
st.sidebar.title("⚡ Filtres")

annees      = sorted(df["annee"].unique())
regions     = ["Toutes"] + sorted(df["region"].unique())
pays_list   = ["Tous"] + sorted(df["pays_nom"].unique())
indicateurs = {
    "Accès à l'électricité (%)":       "acces_electricite_pct",
    "Énergie renouvelable (%)":         "electricite_renouvelable_pct",
    "Consommation par habitant (kgoe)": "conso_energie_par_hab",
    "Émissions CO₂ par habitant":       "emissions_co2_par_hab",
    "Électricité fossile (%)":          "electricite_fossile_pct",
}

annee_sel   = st.sidebar.slider("Année", min_value=2000, max_value=2022, value=2022)
region_sel  = st.sidebar.selectbox("Région", regions)
pays_sel    = st.sidebar.multiselect("Pays (comparaison)", pays_list[1:],
                                      default=["Cameroun","Nigeria","Kenya","Maroc","Afrique du Sud"])
indic_label = st.sidebar.selectbox("Indicateur principal", list(indicateurs.keys()))
indic_col   = indicateurs[indic_label]

# Filtrage
df_annee = df[df["annee"] == annee_sel].copy()
if region_sel != "Toutes":
    df_annee = df_annee[df_annee["region"] == region_sel]

df_pays = df[df["pays_nom"].isin(pays_sel)].copy() if pays_sel else df.copy()

# ════════════════════════════════════
# TITRE
# ════════════════════════════════════
st.title("⚡ Énergie en Afrique — Accès & Transition Énergétique")
st.markdown(f"**Source** : Banque Mondiale — World Development Indicators | "
            f"**Année sélectionnée** : {annee_sel} | "
            f"**{len(df_annee)} pays affichés**")
st.divider()

# ════════════════════════════════════
# SECTION 1 — KPIs
# ════════════════════════════════════
st.subheader("📊 Vue d'ensemble")
k1, k2, k3, k4, k5 = st.columns(5)

moy_acces  = df_annee["acces_electricite_pct"].mean()
moy_renouv = df_annee["electricite_renouvelable_pct"].mean()
moy_co2    = df_annee["emissions_co2_par_hab"].mean()
max_acces  = df_annee.loc[df_annee["acces_electricite_pct"].idxmax(), "pays_nom"]
min_acces  = df_annee.loc[df_annee["acces_electricite_pct"].idxmin(), "pays_nom"]

# Delta vs 2000
df_2000    = df[df["annee"] == 2000]
moy_acces_2000 = df_2000["acces_electricite_pct"].mean()

k1.metric("⚡ Accès moyen électricité",  f"{moy_acces:.1f}%",
           delta=f"+{moy_acces - moy_acces_2000:.1f}% vs 2000")
k2.metric("🌿 Renouvelable moyen",        f"{moy_renouv:.1f}%")
k3.metric("💨 CO₂ moyen/hab",             f"{moy_co2:.2f} t")
k4.metric("🏆 Meilleur accès",            max_acces)
k5.metric("⚠️ Accès le plus faible",      min_acces)
st.divider()

# ════════════════════════════════════
# SECTION 2 — Carte choroplèthe
# ════════════════════════════════════
st.subheader(f"🗺️ Carte — {indic_label} en {annee_sel}")

fig_map = px.choropleth(
    df_annee,
    locations="iso3",
    color=indic_col,
    hover_name="pays_nom",
    hover_data={"iso3": False,
                "acces_electricite_pct": ":.1f",
                "electricite_renouvelable_pct": ":.1f",
                "emissions_co2_par_hab": ":.2f"},
    color_continuous_scale="RdYlGn",
    scope="africa",
    labels={indic_col: indic_label},
    title=f"{indic_label} par pays africain ({annee_sel})"
)
fig_map.update_layout(
    height=500,
    margin=dict(l=0, r=0, t=40, b=0),
    coloraxis_colorbar=dict(title=indic_label, len=0.7)
)
st.plotly_chart(fig_map, use_container_width=True)
st.divider()

# ════════════════════════════════════
# SECTION 3 — Évolution temporelle
# ════════════════════════════════════
st.subheader("📈 Évolution temporelle par pays")

if pays_sel:
    fig_line = px.line(
        df_pays,
        x="annee", y=indic_col,
        color="pays_nom",
        markers=True,
        labels={"annee": "Année", indic_col: indic_label, "pays_nom": "Pays"},
        title=f"Évolution de '{indic_label}' (2000-2022)"
    )
    fig_line.update_layout(height=420, hovermode="x unified",
                            legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig_line, use_container_width=True)
else:
    st.info("Sélectionne au moins un pays dans le filtre pour voir l'évolution.")
st.divider()

# ════════════════════════════════════
# SECTION 4 — Comparaison régionale
# ════════════════════════════════════
st.subheader(f"🌍 Comparaison régionale — {annee_sel}")
col1, col2 = st.columns(2)

with col1:
    df_reg = df[df["annee"] == annee_sel].groupby("region")[
        ["acces_electricite_pct","electricite_renouvelable_pct","emissions_co2_par_hab"]
    ].mean().reset_index().round(1)

    fig_bar = px.bar(
        df_reg.sort_values("acces_electricite_pct"),
        x="acces_electricite_pct", y="region",
        orientation="h",
        color="acces_electricite_pct",
        color_continuous_scale="RdYlGn",
        labels={"acces_electricite_pct": "Accès électricité (%)", "region": "Région"},
        title=f"Accès moyen à l'électricité par région ({annee_sel})"
    )
    fig_bar.update_layout(height=360, showlegend=False)
    st.plotly_chart(fig_bar, use_container_width=True)

with col2:
    fig_bar2 = px.bar(
        df_reg.sort_values("electricite_renouvelable_pct"),
        x="electricite_renouvelable_pct", y="region",
        orientation="h",
        color="electricite_renouvelable_pct",
        color_continuous_scale="Greens",
        labels={"electricite_renouvelable_pct": "Renouvelable (%)", "region": "Région"},
        title=f"Part d'énergie renouvelable par région ({annee_sel})"
    )
    fig_bar2.update_layout(height=360, showlegend=False)
    st.plotly_chart(fig_bar2, use_container_width=True)

st.divider()

# ════════════════════════════════════
# SECTION 5 — Heatmap corrélations
# ════════════════════════════════════
st.subheader("🔥 Heatmap — Corrélations entre indicateurs")
col3, col4 = st.columns([1.2, 0.8])

with col3:
    cols_corr = ["acces_electricite_pct","electricite_renouvelable_pct",
                 "conso_energie_par_hab","emissions_co2_par_hab","electricite_fossile_pct"]
    labels_corr = ["Accès élec.","Renouvelable","Conso/hab","CO₂/hab","Fossile"]
    corr_matrix = df[cols_corr].corr().round(2)

    fig_heat = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=labels_corr, y=labels_corr,
        colorscale="RdBu", zmid=0,
        text=corr_matrix.values,
        texttemplate="%{text}",
        textfont={"size": 12},
        hoverongaps=False
    ))
    fig_heat.update_layout(
        title="Matrice de corrélation des indicateurs énergétiques",
        height=420
    )
    st.plotly_chart(fig_heat, use_container_width=True)

with col4:
    st.markdown("**📖 Lecture de la heatmap**")
    st.markdown("""
- 🔴 **Rouge foncé** : forte corrélation négative
- 🔵 **Bleu foncé** : forte corrélation positive
- ⚪ **Blanc** : pas de corrélation

**Observations clés :**
- Renouvelable ↔ Fossile : **-1.00** (logique : si l'un monte, l'autre descend)
- CO₂/hab ↔ Accès élec : **+0.69** (les pays avec plus d'électricité émettent plus)
- Renouvelable ↔ Accès élec : **-0.71** (les pays les moins électrifiés utilisent plus de renouvelable — paradoxe de la biomasse)
""")
st.divider()

# ════════════════════════════════════
# SECTION 6 — Scatter plot
# ════════════════════════════════════
st.subheader("🔵 Scatter — Accès électricité vs Émissions CO₂")

df_scatter = df[df["annee"] == annee_sel].copy()
fig_scatter = px.scatter(
    df_scatter,
    x="acces_electricite_pct",
    y="emissions_co2_par_hab",
    color="region",
    size="conso_energie_par_hab",
    hover_name="pays_nom",
    hover_data={"acces_electricite_pct":":.1f",
                "emissions_co2_par_hab":":.2f",
                "electricite_renouvelable_pct":":.1f"},
    labels={
        "acces_electricite_pct": "Accès à l'électricité (%)",
        "emissions_co2_par_hab": "Émissions CO₂ par habitant (tonnes)",
        "conso_energie_par_hab": "Consommation énergie/hab",
        "region": "Région"
    },
    title=f"Accès électricité vs Émissions CO₂ ({annee_sel}) — taille = consommation énergie",
    color_discrete_sequence=px.colors.qualitative.Set2
)
fig_scatter.update_layout(height=450)
st.plotly_chart(fig_scatter, use_container_width=True)
st.divider()

# ════════════════════════════════════
# SECTION 7 — Top / Flop + Distribution
# ════════════════════════════════════
st.subheader(f"🏆 Top 10 & Flop 10 — {indic_label} ({annee_sel})")
col5, col6 = st.columns(2)

df_sorted = df_annee.sort_values(indic_col, ascending=False)
top10  = df_sorted.head(10)
flop10 = df_sorted.tail(10)

with col5:
    fig_top = px.bar(top10, x=indic_col, y="pays_nom",
                     orientation="h", color=indic_col,
                     color_continuous_scale="Greens",
                     title=f"Top 10 — {indic_label}")
    fig_top.update_layout(height=380, showlegend=False, yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig_top, use_container_width=True)

with col6:
    fig_flop = px.bar(flop10, x=indic_col, y="pays_nom",
                      orientation="h", color=indic_col,
                      color_continuous_scale="Reds_r",
                      title=f"Flop 10 — {indic_label}")
    fig_flop.update_layout(height=380, showlegend=False, yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig_flop, use_container_width=True)

st.divider()

# ════════════════════════════════════
# FOOTER
# ════════════════════════════════════
st.caption("📊 Dashboard réalisé par FONGANG NOUJI Raouf Roméo — Sprint S2 Data Analyst | ENSPD Douala GRT4 | 2025-2026")
st.caption("📁 Source : Banque Mondiale — World Development Indicators | Dataset : Africa Energy Access 2000-2022")

import streamlit as st
import pandas as pd
import altair as alt

@st.cache_data
def charger_donnees():
    return pd.read_parquet('data/processed/ventes_apparts.parquet') 
    

df = charger_donnees()
st.title("Dashboard Immobilier de la MEL")

col1, col2 = st.columns(2)
col1.metric("Nombres de ventes", len(df))
col2.metric("Prix median au m2", df["prix_m2"].median() )


par_commune = df.groupby("nom_commune")["prix_m2"].agg(["count","median"])
par_commune = par_commune[par_commune["count"]>= 30]
par_commune = par_commune.sort_values("median", ascending=False)
par_commune = par_commune.reset_index()


graphique = alt.Chart(par_commune).mark_bar().encode(
    x=alt.X("median:Q", title="Prix médian (€/m²)"),
    y=alt.Y("nom_commune:N", sort="-x", title=None),
    tooltip=["nom_commune", "count", "median"],
)
st.altair_chart(graphique, use_container_width=True)

st.subheader("Évolution du prix médian au m²")

options = ["Toute la MEL"] + list(par_commune["nom_commune"])
choix = st.selectbox("Choisir une commune", options)

if choix == "Toute la MEL":
    df_choix = df
else :
    df_choix = df[df["nom_commune"] == choix]

par_annee = df_choix.groupby(df_choix["date_mutation"].dt.year)["prix_m2"].agg(["count","median"])

st.line_chart(par_annee["median"])
st.dataframe(par_annee)
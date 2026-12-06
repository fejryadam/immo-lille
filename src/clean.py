import pandas as pd
from pathlib import Path
import duckdb

file = Path("data/processed")
annee = [2022, 2023, 2024, 2025]


def main():
    file.mkdir(parents = True, exist_ok = True)
    df = duckdb.sql("""
                    SELECT * FROM read_parquet('data/interim/*.parquet')
                    """).df()
    df["valeur_fonciere"] = pd.to_numeric(df["valeur_fonciere"], errors = 'coerce')
    df["surface_reelle_bati"] = pd.to_numeric(df["surface_reelle_bati"], errors = 'coerce')
    df = df[df["nature_mutation"] == "Vente"]


    contenu = pd.crosstab(df["id_mutation"], df["type_local"])
    contenu = contenu[(contenu["Appartement"] == 1) & (contenu["Maison"] == 0) & (contenu["Local industriel. commercial ou assimilé"] == 0)]
    a = contenu.index 
    df = df[(df["id_mutation"].isin(a)) & (df["type_local"] == "Appartement")]

    df["prix_m2"] = df["valeur_fonciere"] / df["surface_reelle_bati"]
    df = df[(df["valeur_fonciere"] >= 10000) & (df["surface_reelle_bati"] >= 9)]
    df = df[df["prix_m2"].between(500,10000)]

    df["date_mutation"] = pd.to_datetime(df["date_mutation"])
    df["latitude"] = pd.to_numeric(df["latitude"], errors = 'coerce')
    df["longitude"] = pd.to_numeric(df["longitude"], errors = 'coerce')


    df.to_parquet(file/"ventes_apparts.parquet")
    
    print(len(df))


if __name__ == "__main__" :
    main()
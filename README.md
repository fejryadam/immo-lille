# Prix des appartements dans la Métropole Européenne de Lille (2022-2025)

**Où et à quel prix au m² peut-on acheter un appartement dans la MEL, et comment les prix ont-ils évolué de 2022 à 2025 ?**

Projet d'analyse de données de bout en bout : téléchargement des données publiques de ventes immobilières (DVF), filtrage, nettoyage, analyse en SQL et dashboard interactif.

![Carte des ventes colorées par prix au m²](docs/carte.png)

*Carte du dashboard : chaque point est une vente, du vert (abordable) au rouge (cher). Le centre de Lille ressort nettement plus cher que Roubaix, Tourcoing ou Armentières.*

---

## Résultats clés

- **22 560 ventes** d'appartements anciens analysées sur 4 ans, dans les 95 communes de la MEL.
- **Prix médian : environ 3 100 €/m²** sur la métropole, de **1 750 €/m²** (Mons-en-Barœul, Tourcoing) à **3 780 €/m²** à Lille et plus de **4 000 €/m²** à Bondues.
- **Marché stable, mais moins actif** : le nombre de ventes recule d'un tiers entre 2022 et 2024 (−23 % puis −13 %) avant de repartir en 2025 (+22 %). Les prix tiennent en 2023, baissent de 5 % en 2024 puis remontent légèrement : **−2,1 % au total** entre 2022 et 2025 (en euros courants).
- **Lille : −3,5 %** entre 2022 et 2025 (3 846 → 3 710 €/m²), le résultat le plus fiable (plus de 2 000 ventes par an). Les données suggèrent que les communes les plus chères ont davantage baissé que les communes abordables, qui se maintiennent.

| Année | Ventes | Prix médian |
|---|---|---|
| 2022 | 6 949 | 3 167 €/m² |
| 2023 | 5 325 | 3 175 €/m² |
| 2024 | 4 641 | 3 016 €/m² |
| 2025 | 5 645 | 3 100 €/m² |

![Classement des communes par prix médian au m²](docs/classement.png)

*Classement du dashboard : prix médian au m² des communes ayant au moins 30 ventes entre 2022 et 2025.*

---

## Les données

- **Source** : [Demandes de valeurs foncières géolocalisées](https://www.data.gouv.fr/fr/datasets/demandes-de-valeurs-foncieres-geolocalisees/) (DGFiP, data.gouv.fr) : toutes les ventes immobilières déclarées en France, avec prix, surface, type de bien et coordonnées GPS.
- **Période** : 2022 à 2025, soit 4 années complètes.
- **Périmètre** : les **95 communes de la MEL**, identifiées par leur code commune INSEE (liste officielle INSEE, stockée dans `data/reference/communes_mel.csv`).
- **Marché étudié** : l'**appartement ancien acheté à l'unité**, c'est-à-dire le marché auquel accède un ménage.

---

## Architecture

```mermaid
flowchart LR
    A[data.gouv.fr] -->|download.py| B[data/raw<br/>France entière<br/>4 CSV, ~18 M lignes]
    B -->|filter_mel.py<br/>DuckDB| C[data/interim<br/>MEL<br/>4 Parquet, 182 874 lignes]
    R[data/reference<br/>communes MEL] --> C
    C -->|clean.py<br/>pandas| D[data/processed<br/>22 560 ventes]
    D --> E[Analyse SQL<br/>notebooks]
    D --> F[Dashboard<br/>Streamlit]
```

| Étape | Fichier | Rôle |
|---|---|---|
| Téléchargement | `src/download.py` | Récupère les fichiers DVF nationaux. Idempotent : un fichier déjà présent n'est pas retéléchargé. |
| Filtrage | `src/filter_mel.py` | Ne garde que les communes de la MEL avec **DuckDB**, qui lit les fichiers compressés en flux sans tout charger en mémoire. Sortie en **Parquet**. |
| Nettoyage | `src/clean.py` | Applique les règles de nettoyage et produit une ligne par vente d'appartement, avec les bons types et le prix au m². |
| Premiers pas | `notebooks/01_exploration.ipynb` | Premier contact avec les données, construction de la table des communes de la MEL, premiers tests DuckDB. |
| Exploration | `notebooks/02_exploration.ipynb` | Exploration des ventes de la MEL et définition des règles de nettoyage, des seuils et du test de sensibilité. |
| Analyse | `notebooks/03_analyse.ipynb` | Requêtes **SQL** : prix par commune, évolution par année et par commune. |
| Dashboard | `app/dashboard.py` | Application **Streamlit** : classement des communes, évolution par commune, carte des ventes. |

**Outils** : Python, pandas, DuckDB (SQL), Parquet, Streamlit, Altair, Plotly.

Principes suivis : une étape = une responsabilité ; les données brutes ne sont jamais modifiées ; les données ne sont pas versionnées (elles sont regénérables par les scripts) ; les règles sont trouvées dans un notebook puis rendues reproductibles dans un script.

---

## Choix méthodologiques

Les données DVF ne sont pas exploitables telles quelles. Les principales décisions :

1. **Une ligne n'est pas une vente.** Une vente peut occuper plusieurs lignes (appartement, cave, parking…), et **le prix total est répété sur chaque ligne**. Les données sont donc ramenées à **une ligne par vente**, et les décisions sont prises au niveau de la vente, pas de la ligne.
2. **Exclusion des ventes en bloc** (plusieurs appartements vendus ensemble). Leur prix est global et ne peut pas être attribué à un logement. Environ **30 % des lignes « Appartement »** appartiennent à ces ventes : sans cette règle, le prix au m² aurait été fortement surestimé, médiane comprise.
3. **Exclusion des ventes mixtes** (appartement + maison ou local commercial), du **neuf** (VEFA, plus cher au m² et dont le volume varie selon les livraisons) et des opérations hors marché (échanges, adjudications, expropriations).
4. **Valeurs aberrantes** : surface ≥ 9 m² (minimum légal d'un logement décent), prix ≥ 10 000 €, et prix au m² entre 500 et 10 000 €. Moins de 1 % des ventes sont retirées. Un **test de sensibilité** montre que ces seuils ne changent pas les résultats : avec des seuils plus larges, la médiane ne bouge pas pour au moins trois quarts des communes, et de 3,4 % au maximum.
5. **Médiane plutôt que moyenne**, car elle résiste aux valeurs extrêmes.
6. **Au moins 30 ventes** pour afficher la médiane d'une commune (et par année pour l'évolution). Sans ce seuil, des communes à 1 ou 2 ventes apparaissaient en tête et en queue du classement.

L'entonnoir complet : 25 399 ventes à un appartement → 25 114 sans ventes mixtes → 22 894 ventes classiques dans l'ancien → 22 707 avec prix et surface → 22 654 après règles métier → **22 560** après seuils de prix au m².

---

## Limites

- **Euros courants** : les prix ne sont pas corrigés de l'inflation. En pouvoir d'achat, la baisse est plus forte que −2,1 %.
- **Le prix peut inclure une cave ou un parking** vendus avec l'appartement.
- **Petites communes** : une médiane annuelle calculée sur une trentaine de ventes reste sensible à quelques biens particuliers. Les évolutions des communes ayant peu de ventes sont des ordres de grandeur, pas des tendances.
- **Une médiane par commune masque les écarts entre quartiers**, en particulier à Lille ; la carte du dashboard permet de les visualiser.
- Les explications avancées (hausse des taux de crédit, report vers les communes moins chères) sont des **hypothèses cohérentes avec les données**, pas des conclusions démontrées par ce projet.

---

## Lancer le projet

```bash
# 1. Cloner le dépôt et créer l'environnement
git clone https://github.com/fejryadam/immo-lille.git
cd immo-lille
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt

# 2. Construire les données (à lancer dans cet ordre)
python src/download.py           # ~480 Mo, quelques minutes
python src/filter_mel.py
python src/clean.py

# 3. Ouvrir le dashboard
streamlit run app/dashboard.py
```

---

## Structure du dépôt

```
immo-lille/
├── app/
│   └── dashboard.py
├── data/
│   ├── raw/            (non versionné)
│   ├── interim/        (non versionné)
│   ├── processed/      (non versionné)
│   └── reference/
│       ├── communes_mel_brut.txt   (liste copiée depuis l'INSEE)
│       └── communes_mel.csv
├── docs/
│   ├── carte.png
│   └── classement.png
├── notebooks/
│   ├── 01_exploration.ipynb
│   ├── 02_exploration.ipynb
│   └── 03_analyse.ipynb
├── src/
│   ├── download.py
│   ├── filter_mel.py
│   └── clean.py
├── requirements.txt
└── README.md
```

---

**Auteur** : Adam, élève ingénieur à l'École Centrale de Lille

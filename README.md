# NYC TLC — Intégration et analyse de données de mobilité

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-ELT-FFF000?logo=duckdb&logoColor=black)
![Apache Parquet](https://img.shields.io/badge/Apache%20Parquet-Storage-50ABF1?logo=apacheparquet&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-Analytics-336791)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Isolation%20Forest-F7931E?logo=scikitlearn&logoColor=white)

**Projet académique — Master Intelligence Artificielle et Sciences de Données (IASD)**  
Faculté des Sciences et Techniques de Tanger (FSTT) — Université Abdelmalek Essaâdi  
Module : *Data Spaces, Data Integration & Semantic Interoperability*  
Année universitaire 2026–2027

[Rapport technique A–G](Rapport/Rapport_Final_NYC_TLC_A_G.pdf)

---

## Présentation

Ce projet implémente un pipeline d'intégration de données de mobilité à partir des données de la **New York City Taxi & Limousine Commission (NYC TLC)**.

Il rapproche deux sources hétérogènes — **Yellow Taxi** et **High Volume For-Hire Vehicles (HVFHV)** — pour les mois de **mai 2024 et mai 2025**. L'objectif est de produire un jeu de données harmonisé, contrôlé et reproductible, exploitable pour l'analyse de mobilité, la détection d'anomalies et l'évaluation des risques de ré-identification.

Le pipeline repose sur une architecture **ELT batch**, DuckDB, SQL et des fichiers Parquet partitionnés.

## Résultats clés

| Indicateur | Résultat archivé |
|---|---:|
| Courses brutes analysées | **50 111 409** |
| Courses retenues après intégration | **49 949 411** |
| Courses rejetées | **161 998 (0,32 %)** |
| Zones du référentiel TLC / périmètre MTA | **265 / 38** |
| Questions analytiques traitées | **6** |
| Reproductibilité E/G | **Signatures logiques identiques** |
| Agrégats de diffusion respectant k ≥ 5 | **556 groupes** |

Ces chiffres proviennent des résultats archivés. La validation sur une machine neuve reste à effectuer.

### Évolution des volumes intégrés

| Catégorie | Mai 2024 | Mai 2025 |
|---|---:|---:|
| Yellow Taxi | 3 674 766 | 4 479 176 |
| HVFHV | 20 704 437 | 21 091 032 |

![Évolution des volumes de courses](https://raw.githubusercontent.com/lareibiyaamarbakar-maker/Integration_Donnees_NYC_TLC/main/resultats/Partie_5_E/figures/Q1_volumes.png)

*Sources : [bilan des règles](resultats/Partie_5_E/E3_bilan.csv), [volumes Q1](resultats/Partie_5_E/Q1_volumes.csv), [comparaison des exécutions](resultats/Partie_5_E/reproductibilite/comparaison.json) et [agrégation G3](resultats/Partie_7_G/G3_publication.csv).*

## Architecture

Le pipeline télécharge les données sources et contrôle leur format et leurs empreintes SHA-256. Il harmonise les schémas, applique les règles de qualité, construit une table de faits partitionnée et une dimension géographique, puis calcule les résultats analytiques, les mesures IA et les agrégats de confidentialité.

![Architecture du pipeline NYC TLC](https://raw.githubusercontent.com/lareibiyaamarbakar-maker/Integration_Donnees_NYC_TLC/main/docs/schemas/D3_architecture.png)

### Modèle de données cible

![Modèle de données cible en étoile](https://raw.githubusercontent.com/lareibiyaamarbakar-maker/Integration_Donnees_NYC_TLC/main/docs/schemas/C1_modele_cible.png)

- **fait_course** : une ligne par course retenue ; identifiant métier, opérateur, horaires, zones, distance, montants et indicateurs de qualité.
- **dim_zone** : référentiel des zones, boroughs et appartenance au périmètre de péage ; utilisé pour les départs et les arrivées.
- **dim_date** et **dim_operateur** : dimensions conceptuelles ; le prototype conserve leurs attributs dans la table de faits plutôt que de matérialiser ces dimensions séparément.

Voir le [schéma conceptuel A3](docs/schemas/A3_schema_conceptuel.png).

## Sections A à G

| Partie | Objectif | Résultats |
|---|---|---|
| **A** | Cadrage, sources TLC/MTA, questions d'analyse. | [Résultats A](resultats/Partie_1_A/) |
| **B** | Audit des schémas, valeurs manquantes, doublons, anomalies et sensibilité. | [Résultats B](resultats/Partie_2_B/) |
| **C** | Mapping, harmonisation, règles de nettoyage et modèle cible. | [Résultats C](resultats/Partie_3_C/) |
| **D** | Architecture ELT, matérialisation, lignage et comparaison des approches. | [Résultats D](resultats/Partie_4_D/) |
| **E** | Exécution, qualité avant/après, analyses Q1–Q6 et comparaison TLC. | [Résultats E](resultats/Partie_5_E/) |
| **F** | Détection d'anomalies par Isolation Forest et protocole d'évaluation. | [Résultats F](resultats/Partie_6_F/) |
| **G** | Éthique, confidentialité, k-anonymat et passage à l'échelle. | [Résultats G](resultats/Partie_7_G/) |

### Questions analytiques

| ID | Question | Résultat CSV |
|---|---|---|
| Q1 | Comment évolue le volume des courses ? | [Volumes](resultats/Partie_5_E/Q1_volumes.csv) |
| Q2 | À quelles heures la demande est-elle la plus forte ? | [Demande horaire](resultats/Partie_5_E/Q2_heures.csv) |
| Q3 | Quelles zones concentrent les départs ? | [Top des zones](resultats/Partie_5_E/Q3_top_zones.csv) |
| Q4 | Comment varient les durées par borough ? | [Durées](resultats/Partie_5_E/Q4_duree.csv) |
| Q5 | Quel est le prix médian par mile, hors pourboire ? | [Prix par mile](resultats/Partie_5_E/Q5_prix_mile.csv) |
| Q6 | Comment évoluent les courses vers/hors du périmètre de péage ? | [Péage](resultats/Partie_5_E/Q6_peage.csv) |

Les requêtes sont documentées dans [questions_A4_E5.sql](sql/questions_A4_E5.sql).

## Technologies

| Technologie | Rôle |
|---|---|
| Python | Orchestration, téléchargement, contrôles et analyses |
| DuckDB + SQL | Audit, transformation ELT et requêtes analytiques |
| Apache Parquet + PyArrow | Stockage colonne et partitions |
| Pandas / NumPy / Polars | Traitement et comparaison de performances |
| scikit-learn | Isolation Forest et métriques |
| Matplotlib | Visualisation |
| YAML | Configuration centralisée |

## Installation et exécution

### Prérequis

- Python 3.11 (environnement Windows des journaux de référence).
- Environ 8 à 10 Go de RAM et 15 Go d'espace disque libre recommandés.
- Accès Internet aux sources TLC et MTA.
- Se placer dans le dossier contenant run_all.py.

### 1. Créer l'environnement virtuel

**Windows — PowerShell**

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
~~~

**Linux / macOS**

~~~bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
~~~

Les versions exactes du projet sont consignées dans [requirements.txt](requirements.txt). Leur résolution sur un poste neuf doit être vérifiée avant le rendu.

### 2. Vérifier et lancer le pipeline

~~~bash
# Afficher l'ordre des étapes, sans les exécuter
python run_all.py --plan

# Reconstruire et analyser les données sans modifier les preuves F historiques
python run_all.py --sans-ia --reutiliser-mta

# Exécuter la chaîne incluant la préparation et l'évaluation IA
python run_all.py --reutiliser-mta
~~~

L'option **--reutiliser-mta** vérifie le contrôle sauvegardé des 38 zones. Pour refaire le contrôle en ligne, retirer cette option.

### 3. Modes d'exécution complémentaires

| Commande | Utilité |
|---|---|
| `python run_all.py --ab` | Audit et compléments A/B |
| `python run_all.py --paires-seules` | Transformation et contrôle des paires |
| `python run_all.py --audit-complet --reutiliser-mta` | Tous les diagnostics B et mesures C/D, puis E–G |
| `python run_all.py --reproductibilite --reutiliser-mta --sans-ia` | Deux passages indépendants E/G et comparaison |
| `python -m unittest discover -s tests -v` | Tests automatisés |
| `python src/visualiser.py` | Régénération des figures |

Les dates, graines, seuils de qualité, mémoire DuckDB et paramètres IA sont définis dans [config/config.yaml](config/config.yaml).

## Validation, intelligence artificielle et confidentialité

### E — Qualité et reproductibilité

Les métriques de complétude, unicité, validité, cohérence tarifaire et intégrité référentielle sont mesurées avant et après transformation.

Les deux passages E/G archivés ont duré **375,290 s** et **442,952 s**. Le fichier de comparaison confirme l'identité de leurs signatures logiques et des résultats agrégés contrôlés. Les durées dépendent du matériel et du cache.

Voir [E4 — Qualité avant/après](resultats/Partie_5_E/qualite_avant_apres.csv), [E6 — Comparaison TLC](resultats/Partie_5_E/E6_comparaison_TLC.csv) et [journaux de reproductibilité](resultats/Partie_5_E/reproductibilite/).

### F — Détection d'anomalies

Isolation Forest est entraîné sur un échantillon de **100 000 courses**, avec une graine fixée (42). Le protocole prévoit **300 cas**, dont **50 communs** à deux annotateurs humains indépendants.

> **Attention.** Cette annotation humaine n'a pas encore été faite. Les étiquettes actuelles du dossier `annotations/` ont été simulées par une IA générative. Les scores ci-dessous sont donc exploratoires.

| Méthode | Précision | Rappel | F1-score |
|---|---:|---:|---:|
| Règles métier | 0,9032 | 0,8000 | 0,8485 |
| Isolation Forest | 0,3830 | 0,5143 | 0,4390 |

Sources : [F_evaluation.json](resultats/Partie_6_F/F_evaluation.json), [F_modele.json](resultats/Partie_6_F/F_modele.json).

### G — Confidentialité et passage à l'échelle

À la granularité zone de départ × zone d'arrivée × heure datée, **40,41 % des courses** appartiennent à des groupes de moins de cinq courses. La couche de diffusion agrège les données par catégorie, année, boroughs et tranche horaire, puis applique k ≥ 5.

La sortie [G3_publication.csv](resultats/Partie_7_G/G3_publication.csv) contient uniquement des agrégats. Ce seuil réduit le risque de ré-identification sans garantir l'anonymat absolu.

## Arborescence

~~~text
NYC_TLC/
├── annotations/                 # F — Cas et étiquettes (simulées)
├── config/                      # Paramètres centralisés
├── data/                        # Données locales (hors Git)
├── docs/
│   ├── schemas/                 # Schémas conceptuel, cible et flux
│   └── sources.csv
├── Rapport/                     # Rapport complet
├── reference/                   # Résultats historiques de référence
├── resultats/
│   ├── Partie_1_A/
│   ├── Partie_2_B/
│   ├── Partie_3_C/
│   ├── Partie_4_D/
│   ├── Partie_5_E/
│   ├── Partie_6_F/
│   └── Partie_7_G/
├── sql/                         # Requêtes analytiques
├── src/                         # Scripts Python
├── tests/                       # Tests automatisés
├── README.md
├── requirements.txt
└── run_all.py                   # Point d'entrée unique
~~~

## Documentation et livrables

- [Rapport technique complet A–G (PDF)](Rapport/Rapport_Final_NYC_TLC_A_G.pdf) — 20 pages techniques et 4 pages d'annexes, avec le journal de bord.
- [Requêtes SQL des six questions](sql/questions_A4_E5.sql).
- [Sources des données et empreintes](docs/sources.csv).

## Sources officielles et réutilisation

- [NYC TLC — Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
- [NYC TLC — Rapports agrégés](https://www.nyc.gov/site/tlc/about/aggregated-reports.page).
- [Dictionnaire des indicateurs mensuels TLC](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_monthly_indicators.pdf).
- [MTA — Central Business District Taxi Zones](https://data.ny.gov/d/yfdc-w5jh).
- [NYC Open Data — FAQ](https://www.nyc.gov/opendata/get-started/FAQs).

## Équipe et état de validation

| Membre | Sections | Tâches réalisées |
|---|---|---|
| **Bakar Lareibiya Amar** | A et B | Cadrage, sources, questions, audit, analyse de sensibilité ; relecture et correction du rapport final |
| **Attouf Sara** | C et D | Modèle cible, mapping, règles, architecture et comparaisons de temps |
| **Ghizlane Afailal Trebak** | E | Pipeline, reproductibilité, qualité, réponses Q1 à Q6 et comparaison TLC |
| **Achraf El Boumashouli** | F et G | Détection d'anomalies, vie privée, minimisation et évolutions ; assemblage du dépôt |



---

*Projet pédagogique d'intégration de données — NYC TLC, Master IASD, FST Tanger.*

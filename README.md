# NYC TLC — Sections A et B

Master Intelligence Artificielle et Sciences de Données · UAE / FSTT

## 1. Objectif

La section A décrit les utilisateurs, les sources, les entités, les six questions analytiques et les axes d'intégration. La section B mesure l'hétérogénéité et la qualité des données avant nettoyage.

Le périmètre couvre mai 2024 et mai 2025. Le choix du même mois limite l'effet de saisonnalité. La colonne cbd_congestion_fee apparaît en 2025. L'audit porte sur la totalité des 50 111 409 lignes des quatre fichiers Parquet.

## 2. Sources officielles

Page officielle TLC : https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

| Fichier | Lignes de référence |
|---|---:|
| yellow_tripdata_2024-05.parquet | 3 723 833 |
| yellow_tripdata_2025-05.parquet | 4 591 845 |
| fhvhv_tripdata_2024-05.parquet | 20 704 538 |
| fhvhv_tripdata_2025-05.parquet | 21 091 193 |
| taxi_zone_lookup.csv | 265 |

Les données sont disponibles sur la page TLC et téléchargées automatiquement par etape1_telecharger.py. Les fichiers doivent conserver leur nom original. Ne pas les déposer dans Git.

Dictionnaires :
- Yellow : https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf
- HVFHV : https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_hvfhs.pdf

Référentiel complémentaire MTA (Q6) : https://data.ny.gov/d/yfdc-w5jh

## 3. Installation sous Windows

Python 3.13, connexion Internet, 8 Go de RAM recommandés et environ 15 Go d’espace libre pour le téléchargement et les traitements temporaires.

Ouvrir le projet dans VS Code, puis ouvrir un terminal PowerShell à la racine, dans le dossier qui contient requirements.txt et src.

Si l'environnement virtuel n'existe pas :

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install truststore==0.10.5
```

Si l'environnement existe déjà, l'activer seulement. Si le terminal affiche (.venv), utiliser directement les commandes suivantes. Si l'activation est bloquée par PowerShell, utiliser .\.venv\Scripts\python.exe à la place de python.

## 4. Exécution de A et B

Lancer successivement les commandes suivantes en attendant la fin de chacune. Si les données ont déjà été téléchargées, la première étape les réutilise et vérifie leur format. Elle ne télécharge que les fichiers manquants.

```powershell
python src/etape1_telecharger.py
python src/etape2_auditer.py
python src/etape2b_impact.py
python src/etape2c_complements_B.py
python src/complement_AB.py
python src/matrice_B8.py
```

Le lanceur `run_all.py` de cette contribution exécute ces six étapes, puis le contrôle MTA et la vérification des paires (transformation suivie de verif_paires.py). Il n'appelle pas les scripts des sections suivantes.

```powershell
python run_all.py --plan
python run_all.py
```

Le lanceur s'arrête dès qu'une étape échoue. Si le contrôle MTA a déjà été effectué et que le réseau est indisponible, utiliser `python run_all.py --reutiliser-mta` : le fichier JSON existant est vérifié par rapport aux 38 zones locales avant de lancer les calculs.

Si les résultats existent déjà et ont été vérifiés, il n'est pas nécessaire de relancer l'audit.

### Vérification du référentiel MTA

```powershell
python src/verifier_mta.py
```

En cas d'erreur SSL sous Windows, utiliser le magasin de certificats du système :

```powershell
python -m pip install truststore==0.10.5
python -c "import truststore, runpy, sys; truststore.inject_into_ssl(); sys.path.insert(0,'src'); runpy.run_path('src/verifier_mta.py')"
```

Si truststore est installé, run_all.py l’utilise automatiquement pour les étapes réseau, sans désactiver la vérification TLS. Le résultat attendu est un fichier resultats/controle_MTA.json contenant 38 identifiants et une liste ecart vide. Ce contrôle réseau est distinct de l'audit des fichiers TLC.

### Vérification des paires opposées (complément B3)

Utiliser etape3_transformer.py dans sa version corrigée, contenant l'indicateur paire_opposee, ainsi que verif_paires.py. La transformation reconstruit data/processed/fait_course. Les données brutes restent intactes. Sauvegarder au préalable les anciennes sorties à conserver.

```powershell
python src/etape3_transformer.py
python src/verif_paires.py
```

Ou, avec le lanceur facultatif :

```powershell
python run_all.py --paires-seules
```

Le filtrage retire les départs hors du mois, les totaux négatifs, les durées négatives et les doublons selon la clé de hachage de la transformation (montant hors pourboire). Le contrôle conserve la positive admissible et écarte le total négatif. Le marquage permet un test de sensibilité et ne prouve pas une annulation. Le traitement complet peut nécessiter plusieurs minutes sans affichage.

| Indicateur Yellow | Mai 2024 | Mai 2025 |
|---|---:|---:|
| Paires de montants opposés avant nettoyage | 42 606 | 69 281 |
| Lignes conservées après nettoyage | 3 674 766 | 4 479 176 |
| Lignes positives signalées | 42 606 | 69 281 |
| Lignes conservées sans positives signalées | 3 632 160 | 4 409 895 |

Croissance après nettoyage : +21,89 %. Sans les positives signalées : +21,41 %. Les chiffres de ce contrôle portent sur les données intégrées, tandis que ceux de B3 portent sur les données brutes.

## 5. Résultats produits

| Fichier | Utilité |
|---|---|
| docs/sources.csv | A2, URL, tailles, effectifs, empreintes et dates |
| resultats/audit.json | B1 à B6, schémas, valeurs manquantes, doublons et anomalies |
| resultats/impact_b8.json | B8, indicateurs globaux complémentaires |
| resultats/complements_B.json | B3, B4, B6, paires, seuils de vitesse et trip_time |
| resultats/sensibilite.csv | B8, mesures détaillées par question et groupe |
| resultats/matrice_B8.csv | B8, synthèse des écarts |
| resultats/controle_MTA.json | A2 et Q6, contrôle des 38 zones |
| resultats/bilan_regles.json | Bilan de transformation, utile au contrôle de B3 |
| resultats/verification_paires.json | B3, contrôle des positives signalées |
| resultats/paires_volumes.csv | B3/Q1, comparaison des volumes |
| resultats/paires_paiements.csv | B3, répartition par mode de paiement |

Le dossier reference contient les résultats fournis initialement. Le dossier reference_paires contient les mesures de comparaison de la correction. Le dossier resultats contient les mesures produites sur la machine qui exécute les scripts.

Dans sensibilite.csv, delta = sans − brut. Pour Q2, false désigne la semaine. Pour Q6, true désigne le périmètre MTA. Une sortie du top 10 ne signifie pas zéro course. EXCLU dans matrice_B8.csv indique un motif déjà écarté par la définition de l'indicateur. Pour HVFHV, total_negatif dans audit.json représente le tarif de base négatif. Les motifs de B peuvent se chevaucher.
# Sections C et D : stratégie d'intégration et architecture

Réalisé par Attouf Sara. Mesures du 27 décembre 2026, sur les fichiers complets de mai 2024 et mai 2025.

## Ce que contient cette partie

**Section C, stratégie d'intégration**

- C1 : modèle cible en étoile, une ligne par course, comparé à une table consolidée.
- C2 : correspondance des champs Yellow et HVFHV pour les deux années.
- C3 : sens des montants. La comparaison se fait sur le montant hors pourboire.
- C4 : une règle pour chaque problème mesuré en section B, avec son effet et son contrôle.
- C5 : variables dérivées (durée, vitesse, tranche horaire, borough, zone de péage).
- C6 : trois niveaux de confiance géographique.

**Section D, architecture**

- D1 : ELT avec Parquet et DuckDB, comparé à la virtualisation et à Polars.
- D2 : traitement batch mensuel.
- D3 : schéma du flux complet.
- D4 : grille de compromis.
- D5 : gouvernance et lignage d'une course réelle.

## Fichiers

| Fichier | Rôle |
|---|---|
| `rapport/Rapport_CD_NYC_TLC.pdf` et `.docx` | Rapport des sections C et D |
| `src/mesures_C.py` | Calcule les mesures C1, C3, C4, C5 et C6 |
| `src/mesures_D.py` | Calcule les mesures D1, D2, D4 et D5 |
| `resultats/MESURES_C.md`, `resultats/mesures_C.json` | Résultats de la section C |
| `resultats/MESURES_D.md`, `resultats/mesures_D.json` | Résultats de la section D |
| `docs/schemas/C1_modele_cible.png` | Schéma du modèle cible |
| `docs/schemas/D3_architecture.png` | Schéma de l'architecture |

La transformation elle-même (`src/etape3_transformer.py`) était déjà dans le dépôt. Cette partie la mesure et la justifie.

## Exécution

Après l'installation décrite dans `README.md`, lancer dans cet ordre :

```powershell
.\.venv\Scripts\python.exe src\etape1_telecharger.py
.\.venv\Scripts\python.exe src\etape3_transformer.py
.\.venv\Scripts\python.exe src\mesures_C.py
.\.venv\Scripts\python.exe src\mesures_D.py --avec-transformation
```

Les durées de D dépendent de l'ordinateur. Les effectifs, eux, doivent être identiques.

## Résultats principaux

| Mesure | Résultat |
|---|---|
| Lignes conservées | 49 949 411 sur 50 111 409 |
| Lignes écartées | 161 998 (0,32 %) |
| Contrôles après nettoyage | 5 contrôles, tous à 0 |
| Étoile contre table consolidée | 2 290,0 Mo contre 2 433,5 Mo |
| Durée de la transformation | 139,8 s |
| Table transformée contre virtualisation | 1,9 à 53,3 fois plus rapide selon la question |
| DuckDB contre Polars | 1,023 s contre 0,522 s sur la requête testée |

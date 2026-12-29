
# NYC TLC — Sections A et B

Master Intelligence Artificielle et Sciences de Données · UAE / FSTT
Réalisé par Bakar Lareibiya Amar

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

Si truststore est installé, run_all.py l’utilise automatiquement pour les étapes réseau, sans désactiver la vérification TLS. Le résultat attendu est un fichier resultats/Partie_1_A/controle_MTA.json contenant 38 identifiants et une liste ecart vide. Ce contrôle réseau est distinct de l'audit des fichiers TLC.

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
| resultats/Partie_2_B/audit.json | B1 à B6, schémas, valeurs manquantes, doublons et anomalies |
| resultats/Partie_2_B/impact_b8.json | B8, indicateurs globaux complémentaires |
| resultats/Partie_2_B/complements_B.json | B3, B4, B6, paires, seuils de vitesse et trip_time |
| resultats/Partie_2_B/sensibilite.csv | B8, mesures détaillées par question et groupe |
| resultats/Partie_2_B/matrice_B8.csv | B8, synthèse des écarts |
| resultats/Partie_1_A/controle_MTA.json | A2 et Q6, contrôle des 38 zones |
| resultats/Partie_3_C/bilan_regles.json | Bilan de transformation, utile au contrôle de B3 |
| resultats/Partie_2_B/verification_paires.json | B3, contrôle des positives signalées |
| resultats/Partie_2_B/paires_volumes.csv | B3/Q1, comparaison des volumes |
| resultats/Partie_2_B/paires_paiements.csv | B3, répartition par mode de paiement |

Le dossier reference contient les résultats fournis initialement. Le dossier reference_paires contient les mesures de comparaison de la correction. Le dossier resultats contient les mesures produites sur la machine qui exécute les scripts.

Dans sensibilite.csv, delta = sans − brut. Pour Q2, false désigne la semaine. Pour Q6, true désigne le périmètre MTA. Une sortie du top 10 ne signifie pas zéro course. EXCLU dans matrice_B8.csv indique un motif déjà écarté par la définition de l'indicateur. Pour HVFHV, total_negatif dans audit.json représente le tarif de base négatif. Les motifs de B peuvent se chevaucher.

## 6. Fichiers à conserver dans la version A/B

- src/commun.py
- src/etape1_telecharger.py
- src/etape2_auditer.py
- src/etape2b_impact.py
- src/etape2c_complements_B.py
- src/complement_AB.py
- src/matrice_B8.py
- src/verifier_mta.py
- src/etape3_transformer.py (version corrigée, indispensable aux imports de B8 et au contrôle des paires)
- src/verif_paires.py
- config/config.yaml
- docs/sources.csv, docs/zones_peage.csv et docs/schemas/A3_schema_conceptuel.png (mis à jour avec PK et FK)
- sql/questions_A4_E5.sql (requêtes A4)
- requirements.txt
- data/raw/ et data/processed/ si les sorties de la transformation sont nécessaires
- resultats/ et les résultats de référence A/B
- rapport/Rapport_AB_NYC_TLC_GitHub.docx et rapport/Rapport_AB_NYC_TLC_GitHub.pdf (version personnelle)
- README.md et run_all.py (lanceur limité à A/B)

Remplacer l’ancien run_all.py (qui appelait des scripts absents) par cette nouvelle version limitée à A/B. Conserver etape3_transformer.py dans sa version corrigée et verif_paires.py. Les autres membres pourront compléter le lanceur collectif lorsque leurs scripts seront disponibles. Si l’ancien run_ab.py existe, il n’est plus nécessaire pour exécuter les commandes de ce README.

## 7. Transmission et reproductibilité

Transmettre aux personnes responsables de C et E les mesures de B, les six questions A4 et la correction paire_opposee. Conserver les résultats d'exécution, les versions utilisées, les URL et les empreintes des sources. Déclarer l’aide de ChatGPT (GPT-6.2 pour cette révision, version initiale non consignée) et de Claude Opus 5.6 (version indiquée par le groupe) pour le code, la rédaction et la relecture. Préciser les vérifications réellement réalisées.

La réussite de ces commandes atteste du fonctionnement de l'audit et de la vérification des paires. Elle ne valide pas à elle seule la reproductibilité E1 du pipeline complet.

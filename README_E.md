# Section E : réaliser et valider le pipeline

Mesures du 28 décembre 2026, sur les fichiers complets de mai 2024 et mai 2025 (Yellow et HVFHV).
Réalisé par GHIZLANE AFAILAL TREBAK

## Ce que contient cette partie

- E1 : exécution de bout en bout, journal des durées et comparaison de deux exécutions indépendantes.
- E2 : comparaison entre l'architecture proposée en D et le prototype réellement implémenté.
- E3 : bilan des lignes conservées, écartées et signalées selon les règles C4.
- E4 : mesure de la qualité avant et après transformation, avec les mêmes définitions.
- E5 : exécution des six questions analytiques définies en A4.
- E6 (bonus) : comparaison des volumes avec les agrégats mensuels officiels de la TLC.

L'objectif est de démontrer que le pipeline ELT (DuckDB et Parquet) fonctionne, que les règles d'intégration sont traçables et que les résultats sont reproductibles.

## Fichiers

| Fichier | Rôle |
|---|---|
| `run_all.py` | Lanceur unique, journaux d'exécution et comparaison de deux passages |
| `src/etape3_transformer.py` | Mapping, transformation, application des règles C4 et construction du fait course |
| `src/empreinte.py` | Calcule la signature logique E1 des tables, des sources, de la configuration et des CSV |
| `src/etape4_qualite.py` | Calcule le bilan E3 et les indicateurs E4 |
| `src/commun_efg.py` | Construit les vues DuckDB du brut harmonisé, du fait course et de la dimension zone |
| `src/etape5_analyser.py` | Exécute les six requêtes A4 et exporte leurs résultats |
| `sql/questions_A4_E5.sql` | Requêtes SQL des questions Q1 à Q6 |
| `src/etape6_comparer_tlc.py` | Compare les volumes bruts et intégrés avec le rapport officiel |
| `docs/tlc_mensuel.csv` | Copie du rapport mensuel officiel TLC utilisé pour E6 |
| `src/visualiser.py` | Génère les graphiques de qualité et des analyses E5 |
| `src/organisation_resultats.py` | Centralise les chemins des résultats et des journaux A–G |
| `config/config.yaml` | Périodes, seuils de qualité et paramètres du pipeline |
| `resultats/Partie_5_E/` | Tous les résultats principaux de E |
| `resultats/Partie_3_C/bilan_regles.json` | Bilan C4 utilisé pour calculer E3 |
| `tests/test_organisation_resultats.py`, `tests/test_projet.py` | Contrôles de routage, de règles et de résultats |

## Exécution

Après l'installation décrite dans `README.md`, lancer à la racine du projet (environnement virtuel activé) :

```powershell
python run_all.py --plan
python run_all.py --reutiliser-mta
python run_all.py --reproductibilite --reutiliser-mta --sans-ia
python src/visualiser.py
```

La première exécution reconstruit les données intégrées et calcule les résultats du pipeline principal A–G. Pour inclure également les diagnostics complémentaires A/B et les mesures C/D : `python run_all.py --audit-complet --reutiliser-mta`.

La deuxième exécution du lanceur réalise deux passages isolés E/G, sans réentraîner l'IA. L'option `--reutiliser-mta` nécessite un contrôle MTA local valide ; sinon, relancer sans cette option pour contrôler les zones en ligne.

Si les données intégrées existent déjà, les calculs E peuvent être rejoués individuellement :

```powershell
python src/etape4_qualite.py
python src/etape5_analyser.py
python src/etape6_comparer_tlc.py
python src/etape8_vie_privee.py
python src/empreinte.py
python src/visualiser.py
```

La partie G est recalculée avant l'empreinte, car sa signature comprend aussi les CSV de G. Les données brutes et intégrées sont nécessaires ; les seuls CSV de résultats ne suffisent pas à reconstruire le pipeline.

## Réalisation par question

### E1 — Exécution et reproductibilité

**Dans le code :** `run_all.py` lance les scripts dans l'ordre, mesure chaque durée, enregistre la sortie et le code retour, puis s'arrête en cas d'échec. Avec `--reproductibilite`, les deux passages utilisent des répertoires de données distincts (`data/repro1/` et `data/repro2/`) et des dossiers de résultats distincts. `src/empreinte.py` compare les schémas, effectifs et agrégats de hachages des tables, ainsi que les SHA-256 des sources, de la configuration et des CSV.

**Résultats archivés :**

| Exécution | Étapes réussies | Durée |
|---|---:|---:|
| Pipeline principal avec F | 11/11 | 386,122 s |
| Rejeu E/G n° 1 | 9/9 | 375,290 s |
| Rejeu E/G n° 2 | 9/9 | 442,952 s |

Les deux passages E/G du 28 décembre 2026 (Windows, Python 3.11.0) ont des signatures identiques et 13 CSV signés identiques octet pour octet. Les durées correspondent à la somme des durées enregistrées, non au temps d'installation.

**Preuves :** `resultats/Partie_5_E/execution_pipeline/journal.json`, `empreinte_E1.json` et `reproductibilite/comparaison.json` dans ce même dossier E ; journaux et empreintes propres à chaque passage dans `reproductibilite/run1/` et `run2/`.

### E2 — Écart entre l'architecture et le prototype

| Composant de D | État | Réalisation / justification |
|---|---|---|
| Ingestion et couche brute | Implémenté | `etape1_telecharger.py` : fichiers sources et métadonnées |
| ELT, mapping et Parquet raffiné | Implémenté | `etape3_transformer.py` : DuckDB, règles C4 et partitions |
| `fait_course` et `dim_zone` | Implémenté | Tables Parquet au grain course et référentiel géographique |
| `dim_date` et `dim_operateur` | Décrit | Attributs présents dans le fait ; pas de tables séparées |
| Batch mensuel | Implémenté | `config/config.yaml` et lancement local |
| Qualité, SQL et publication | Implémenté | Étapes 4, 5 et 8 ; agrégats et contrôles |
| Gouvernance et traçabilité | Implémenté partiellement | Sources, mapping, règles, configuration et journaux ; pas de catalogue DCAT indépendant |
| Ordonnanceur industriel et streaming | Non implémenté | Prototype local batch, pas d'infrastructure de production |

Aucun composant simulé n'est déclaré dans ce tableau. Les composants décrits ou non implémentés ne sont pas présentés comme opérationnels.

### E3 — Bilan quantitatif des règles C4

**Dans le code :** `etape3_transformer.py` attribue un motif de rejet unique, selon l'ordre : hors période, total négatif, durée négative, doublon strict. `etape4_qualite.py` lit le bilan C4, calcule les pourcentages et vérifie la conservation des effectifs.

| Décision | Yellow 2024 | Yellow 2025 | HVFHV 2024 | HVFHV 2025 | Total |
|---|---:|---:|---:|---:|---:|
| Total négatif | 48 992 | 112 544 | 101 | 161 | 161 798 |
| Durée négative | 42 | 101 | 0 | 0 | 143 |
| Hors période | 33 | 24 | 0 | 0 | 57 |
| Doublon strict | 0 | 0 | 0 | 0 | 0 |
| Conservées | 3 674 766 | 4 479 176 | 20 704 437 | 21 091 032 | 49 949 411 |

Sur 50 111 409 lignes brutes, 161 998 sont écartées (0,323 %). Les lignes conservées peuvent également recevoir plusieurs signalements :

| Signalement / traitement | Nombre |
|---|---:|
| Durées invalidées pour les analyses (durée nulle ou vitesse > 80 mph) | 67 696 |
| Distances signalées (nulles en valeur ou supérieures à 200 miles dans les résultats observés) | 182 151 |
| Courses positives marquées comme paires opposées | 111 887 |
| Tarifs incohérents signalés | 237 045 |
| Confiance géographique réduite | 1 918 979 |

Ces effectifs ne doivent pas être additionnés : les signalements peuvent se chevaucher. Les valeurs douteuses ne sont pas imputées artificiellement.

**Résultats :** `E3_bilan.csv`, `E3_signales.csv` et le bilan de C4.

### E4 — Qualité avant et après

**Dans le code :** `etape4_qualite.py` calcule les métriques par catégorie et année, d'abord sur la vue brute harmonisée, puis sur le fait course.

| Métrique | Définition |
|---|---|
| Complétude | Cellules renseignées / cellules attendues : opérateur, départ, arrivée, zones de départ et d'arrivée, distance, tarif de base, montant hors pourboire ; mode de paiement en plus pour Yellow |
| Unicité | Clés distinctes / lignes : hash de la clé métier avant, `id_course` après |
| Validité | Courses avec total ≥ 0, arrivée ≥ départ et départ dans le mois source / lignes |
| Cohérence stricte Yellow | Écart absolu entre total déclaré et somme des composantes ≤ 0,05 $ / lignes |
| Cohérence expliquée Yellow | Cas strictement cohérents ou écarts expliqués par une surcharge absente ou incluse dans `extra` (règles C3) / lignes |
| Cohérence HVFHV | Tarif de base positif et suppléments non négatifs / lignes ; total reconstruit, sans total indépendant de référence |
| Intégrité référentielle | Courses dont les deux clés de zone existent dans `dim_zone` / lignes |
| Géographie exploitable | Courses dont les deux zones sont comprises entre 1 et 263 / lignes |

Chaque ratio est exprimé en pourcentage. Une durée de zéro est tolérée par la métrique de validité, mais n'est pas fiable pour Q4.

| Métrique (%) | Yellow 2024 | Yellow 2025 | HVFHV 2024 | HVFHV 2025 |
|---|---:|---:|---:|---:|
| Complétude | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| Unicité | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| Validité | 98,682 → 100 | 97,546 → 100 | 99,9995 → 100 | 99,9992 → 100 |
| Cohérence stricte | 70,165 → 69,773 | 63,752 → 63,306 | 99,9981 → 99,9986 | 99,9978 → 99,9986 |
| Cohérence expliquée | 99,807 → 99,810 | 94,946 → 94,877 | 99,9981 → 99,9986 | 99,9978 → 99,9986 |
| Intégrité référentielle | 100 → 100 | 100 → 100 | 100 → 100 | 100 → 100 |
| Géographie exploitable | 98,960 → 98,965 | 99,243 → 99,252 | 95,7822 → 95,7822 | 95,3812 → 95,3811 |

La validité atteint 100 % selon la définition retenue. La cohérence stricte Yellow baisse légèrement : le filtrage n'est pas destiné à supprimer tous les écarts tarifaires. Les zones 264 et 265 existent dans le référentiel, mais ne sont pas des zones géographiques exploitables pour les analyses locales.

**Résultats :** `qualite_avant_apres.csv`, `qualite.json` et `figures/E4_qualite.png`.

### E5 — Réponses aux six questions A4

**Dans le code :** `etape5_analyser.py` lit les six blocs SQL de `sql/questions_A4_E5.sql`, les exécute sur le fait intégré et exporte un CSV par question, ainsi qu'une synthèse JSON.

| Question A4 | Traitement SQL | Résultat principal (2024 → 2025) | Fichier |
|---|---|---|---|
| Q1 : volumes | Comptage par catégorie et année | Yellow : 3 674 766 → 4 479 176 (+21,89 %) ; HVFHV : 20 704 437 → 21 091 032 (+1,87 %) | `Q1_volumes.csv` |
| Q2 : demande horaire | Heure de départ, semaine/week-end | Pics en semaine : Yellow 18 h, HVFHV 8 h, les deux années ; week-end 2025 : 18 h pour les deux | `Q2_heures.csv` |
| Q3 : zones de départ | Jointure zone, classement top 10 | Yellow : Upper East Side South, 181 572 → 203 997 ; HVFHV : LaGuardia Airport, 434 599 → 465 315 | `Q3_top_zones.csv` |
| Q4 : durée par borough | Médiane des durées fiables, zones valides | Manhattan : Yellow 12,3 → 12,9 min ; HVFHV 18,3 → 18,2 min | `Q4_duree.csv` |
| Q5 : prix hors pourboire par mile | Médiane du montant / distance fiable, tarif de base positif | Yellow 10,21 → 10,13 $/mile ; HVFHV 7,43 → 7,60 $/mile | `Q5_prix_mile.csv` |
| Q6 : destinations vers ou hors zone de péage | Comptage par catégorie, destination et année, zones valides | Vers zone : Yellow +19,7 %, HVFHV −5,8 % ; hors zone : Yellow +25,4 %, HVFHV +3,8 % | `Q6_peage.csv` |

Pour Q1, hors code de paiement 0, le volume Yellow passe de 3 270 148 à 3 317 492 (+1,45 %). Q2 utilise des comptes cumulés, pas des moyennes par jour. Q6 est une comparaison descriptive et ne démontre pas un effet causal du péage.

**Résultats :** CSV Q1 à Q6, `analyses.json` et graphiques correspondants dans `figures/`.

### E6 — Bonus : comparaison avec la TLC

**Dans le code :** `etape6_comparer_tlc.py` lit le champ `Trips Per Day` de `docs/tlc_mensuel.csv`, multiplie cette moyenne journalière par les 31 jours de mai, puis calcule l'écart relatif : 100 × (volume / estimation TLC − 1).

| Catégorie / année | Estimation TLC | Brut | Intégré | Écart brut | Écart intégré |
|---|---:|---:|---:|---:|---:|
| Yellow 2024 | 3 683 389 | 3 723 833 | 3 674 766 | +1,0980 % | −0,2341 % |
| Yellow 2025 | 4 540 942 | 4 591 845 | 4 479 176 | +1,1210 % | −1,3602 % |
| HVFHV 2024 | 20 704 466 | 20 704 538 | 20 704 437 | +0,0003 % | −0,0001 % |
| HVFHV 2025 | 21 091 129 | 21 091 193 | 21 091 032 | +0,0003 % | −0,0005 % |

Les volumes HVFHV sont très proches de l'estimation officielle. Pour Yellow, le retrait des totaux négatifs contribue aux écarts entre brut et intégré. Des différences de définition, de périmètre, de révision des données ou de traitement des annulations peuvent également intervenir. La moyenne journalière officielle est arrondie ; elle ne constitue pas un comptage mensuel exact.

**Résultats :** `E6_comparaison_TLC.csv` et `E6_comparaison_TLC.json` (inclut l'URL de la source et son empreinte SHA-256).

## Organisation des résultats

```text
resultats/Partie_5_E/
├── empreinte_E1.json              # E1 : signature de l'exécution
├── execution_pipeline/
│   ├── journal.json               # E1 : journal global
│   └── *.log                      # Journaux des étapes de E
├── reproductibilite/
│   ├── comparaison.json           # E1 : égalité des signatures
│   ├── run1/                      # Sorties et journaux isolés A–G (sans F)
│   └── run2/
├── E3_bilan.csv                   # E3 : décisions exclusives
├── E3_signales.csv                # E3 : signalements cumulables
├── qualite_avant_apres.csv         # E4 : tableau des métriques
├── qualite.json                   # E4 : métriques au format JSON
├── Q1_volumes.csv                 # E5 : volumes
├── Q2_heures.csv                  # E5 : demande horaire
├── Q3_top_zones.csv               # E5 : zones de départ
├── Q4_duree.csv                   # E5 : durées
├── Q5_prix_mile.csv               # E5 : prix par mile
├── Q6_peage.csv                   # E5 : destinations vers/hors péage
├── analyses.json                  # E5 : synthèse des six requêtes
├── E6_comparaison_TLC.csv         # E6 : comparaison chiffrée
├── E6_comparaison_TLC.json        # E6 : résultats et métadonnées
├── figures/                       # Graphiques E4 et E5
├── execution_historique/         # Journaux des mesures antérieures
└── validation_conformite.json      # Bilan historique des vérifications
```

E2 est documentée dans le rapport et dans le tableau ci-dessus ; elle ne produit pas de CSV dédié. Les journaux des autres étapes sont classés dans leurs parties respectives.

## Limites

- Les durées dépendent de la machine ; les journaux E1 attestent des exécutions archivées, pas d'une installation neuve sur un autre ordinateur.
- La reproductibilité repose sur les mêmes sources, versions et paramètres ; la signature logique n'est pas une preuve cryptographique d'égalité parfaite des tables.
- Les indicateurs de qualité sont définis sur le schéma harmonisé, non sur toutes les colonnes brutes. Une métrique à 100 % ne garantit pas l'absence d'anomalies.
- Les résultats E couvrent deux mois complets, pas tout l'historique TLC. Aucune extrapolation annuelle ni causalité du péage ne peut être déduite de ces seules mesures.
- La partie E ne valide pas à elle seule les annotations humaines et les performances de F.

Les chiffres présentés proviennent des CSV et journaux conservés dans le projet. Les commandes permettent de rejouer les mesures ; aucune nouvelle exécution complète du pipeline n'a été réalisée pour rédiger ce README.

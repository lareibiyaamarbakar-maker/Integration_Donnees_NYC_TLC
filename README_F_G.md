# Sections F et G : intelligence artificielle, éthique et passage à l'échelle

Mesures du 28 décembre 2026, sur les données Yellow et HVFHV de mai 2024 et mai 2025.
Réalisé par ACHRAF ELBOUMASHOULI

## Ce que contient cette partie

**Section F, intelligence artificielle appliquée à l'intégration**

- F1 : cartographie des usages de l'IA dans le cycle d'intégration.
- F2 : détection non supervisée d'anomalies avec Isolation Forest, paramètres et échantillonnage reproductibles.
- F3 : protocole de vérité terrain, 300 cas et 50 cas communs.
- F4 : comparaison des performances du modèle et de la base de référence par règles.
- F5 : analyse qualitative de cinq cas d'échec.
- F6 : risques, limites et validations humaines nécessaires.
- F7 : déclaration des usages de l'IA générative.

**Section G, discussion, éthique et passage à l'échelle**

- G1 : comparaison chiffrée de l'ELT matérialisé et de la virtualisation.
- G2 : quantification du risque de ré-identification à partir des groupes rares.
- G3 : minimisation des données et conditions de réutilisation.
- G4 : limites du prototype et trois évolutions pour traiter l'historique pluriannuel.


## Fichiers

| Fichier | Rôle |
|---|---|
| `src/etape7_ia.py` | Prépare les échantillons, entraîne les modèles et calcule les prédictions |
| `src/evaluer_ia.py` | Calcule l'accord, le kappa, les performances et les exemples d'erreurs |
| `annotations/protocole.md` | Instructions pour l'annotation humaine |
| `annotations/cas_a_annoter.csv` | Les 300 cas, sans prédictions du modèle |
| `annotations/annotateur_A.csv` | Feuille de travail A : 300 cas |
| `annotations/annotateur_B.csv` | Feuille de travail B : 50 cas communs |
| `annotations/verite_terrain.csv` | Labels finaux après arbitrage |
| `resultats/Partie_6_F/` | Modèles, prédictions, résultats F et journaux |
| `src/etape8_vie_privee.py` | Calcule le risque G2 et les agrégats G3 |
| `src/mesures_D.py` | Benchmark utilisé pour la comparaison G1 |
| `resultats/Partie_4_D/mesures_D.json` | Mesures initiales D1/D2/D4/D5 utilisées en G1 |
| `resultats/Partie_4_D/rejoue/mesures_D.json` | Second benchmark utilisé en G1 |
| `resultats/Partie_7_G/` | Résultats G2/G3, figure et journal |
| `src/visualiser.py` | Génère notamment le graphique de risque G2 |
| `config/config.yaml` | Graine, seuils, tailles des échantillons et seuil k |
| `requirements.txt` | Versions des dépendances Python |
| `run_all.py` | Lanceur du pipeline et gestion des journaux |

## Exécution

Après l'installation décrite dans `README.md`, activer l'environnement virtuel et lancer le pipeline depuis la racine du projet :

```powershell
python run_all.py --reutiliser-mta
```

Pour inclure les diagnostics A/B et les benchmarks C/D :

```powershell
python run_all.py --audit-complet --reutiliser-mta
```

Si les fichiers bruts et intégrés sont déjà disponibles, les sections F et G peuvent être rejouées individuellement :

```powershell
python src/etape7_ia.py
python src/etape8_vie_privee.py
python src/visualiser.py
```

Après l'annotation humaine indépendante et l'arbitrage, exécuter :

```powershell
python src/evaluer_ia.py
```

Pour rejouer le benchmark G1, après transformation :

```powershell
python src/mesures_D.py --avec-transformation
```

Ce dernier script relance la transformation et remplace les mesures D principales. Les temps dépendent du matériel. Avant de relancer F, conserver une copie des résultats de simulation historiques : `evaluer_ia.py` réécrit `F_evaluation.json` et, si l'évaluation est complète, `F_erreurs.csv`. Sans labels suffisants, il produit un statut `en_attente` ; un ancien fichier d'erreurs peut subsister et ne doit pas être interprété comme une nouvelle évaluation.

## Section F — Réalisation par question

### F1 — Usages de l'IA dans l'intégration

| Étape | Usage possible | État dans le prototype |
|---|---|---|
| Audit des sources (B) | Détecter des valeurs ou combinaisons atypiques | Retenu dans F2 |
| Alignement (C2) | Proposer des correspondances entre schémas | Non implémenté ; mapping explicite |
| Transformation (C4) | Proposer des imputations ou normalisations | Non implémenté ; règles métier privilégiées |
| Validation (E) | Prioriser les anomalies pour inspection | Retenu via scores F |
| Publication (G) | Détecter des groupes rares | Calcul SQL déterministe, pas d'IA nécessaire |

Le modèle complète les règles métier ; ses prédictions ne déclenchent pas de suppression automatique dans le pipeline.

### F2 — Fiche technique reproductible

**Dans le code :** `etape7_ia.py` entraîne un Isolation Forest par catégorie sur les données brutes harmonisées, avant filtrage. Le modèle isole les observations atypiques avec des arbres aléatoires.

| Paramètre | Valeur |
|---|---|
| Modèle | IsolationForest (scikit-learn 1.8.0) |
| Graine / random_state | 42 |
| n_estimators | 200 |
| max_samples | 2 048 |
| contamination | 0,01 |
| n_jobs | 2 |
| Entraînement | 100 000 courses (25 000 par catégorie et année) |
| Candidats de test distincts de l'entraînement | 16 000 (4 000 par catégorie et année) |
| Variables | Durée en secondes, distance en miles, tarif de base, montant hors pourboire, vitesse, prix/mile, heure |
| Prétraitement | Valeurs non finies remplacées par NaN, puis médiane d'entraînement (0 si médiane indisponible) |
| Score | Moins la decision_function ; anomalie si score > 0 |
| Prompt | Non applicable : modèle statistique non génératif |

Les données sont sélectionnées par clé métier dédupliquée, ordonnée par hash avec la graine 42. Le script vérifie que les clés d'entraînement et de test ne se chevauchent pas. Le fichier `F_modele.json` conserve les empreintes SHA-256 des échantillons d'entraînement ; les scripts, sources et versions fixées permettent leur reconstruction.

**Base de référence :** durée ≤ 0, distance ≤ 0 ou > 200 miles, vitesse > 80 mph, total ou tarif de base négatif, ou valeur requise manquante.

| Catégorie | Entraînement | Candidats | Temps fit | Taux de signalement IA | Taux règles |
|---|---:|---:|---:|---:|---:|
| Yellow | 50 000 | 8 000 | 1,128 s | 0,950 % | 6,463 % |
| HVFHV | 50 000 | 8 000 | 1,281 s | 0,825 % | 0,0375 % |

Les taux de signalement ne mesurent pas la précision : tous les candidats ne sont pas étiquetés.

**Résultats :** `F_modele.json`, `modeles_ia.pkl`, `F_predictions.csv`. Ne charger le fichier pickle que s'il provient d'une source de confiance.

### F3 — Constitution de la vérité terrain

**Dans le code :** `etape7_ia.py` sélectionne 300 cas à graine 42, soit 75 par catégorie et année, en enrichissant l'échantillon en signalements et désaccords entre les règles et l'IA. Les dates exactes, zones et identifiants d'origine ne sont pas exportés dans les feuilles d'annotation.

**Protocole humain à réaliser :**

1. Désigner les deux annotateurs du groupe. A reçoit `annotateur_A.csv` (300 cas) et B reçoit `annotateur_B.csv` (50 cas communs).
2. Chacun renseigne indépendamment les colonnes `label` et `justification`, sans consulter les prédictions, les labels simulés ou les réponses de l'autre.
3. Utiliser le label 0 pour une course plausible et 1 pour une anomalie de qualité plausible. Une course rare n'est pas automatiquement erronée.
4. Comparer les 50 cas communs après la phase indépendante. Conserver les annotations initiales pour mesurer l'accord.
5. Arbitrer les désaccords et renseigner les 300 labels finaux dans `verite_terrain.csv`, avec justification. Ne modifier ni les `case_id`, ni les valeurs des cas.
6. Lancer `python src/evaluer_ia.py`, puis intégrer les nouvelles métriques et interprétations au rapport.

Le programme exige au moins 200 labels finaux et 50 doubles annotations. Le projet prévoit les 300 labels finaux. Le kappa de Cohen est calculé avant arbitrage : κ = (accord observé − accord attendu par hasard) / (1 − accord attendu).

| État vérifié dans les fichiers actuels | Résultat |
|---|---|
| Labels humains A / B / finaux | 0 / 0 / 0 renseignés |
| Archive de simulation IA | 300 labels A, 50 labels B, 300 finaux |
| Accord simulé | 50/50 (100 %) |
| Kappa simulé | 1,000 |


### F4 — Performances comparées

**Dans le code :** `evaluer_ia.py` joint les labels finaux et les prédictions par `case_id`. Il calcule la précision (VP/(VP+FP)), le rappel (VP/(VP+FN)), le F1 (2 × VP/(2 × VP+FP+FN)) et la matrice de confusion [[VN, FP], [FN, VP]].


| Méthode | Précision | Rappel | F1 | VN / FP / FN / VP |
|---|---:|---:|---:|---:|
| Règles métier | 90,32 % | 80,00 % | 0,8485 | 224 / 6 / 14 / 56 |
| Isolation Forest | 38,30 % | 51,43 % | 0,4390 | 172 / 58 / 34 / 36 |

Les règles obtiennent un F1 supérieur de 0,4095 point. L'IA ne doit pas remplacer les règles. Cette comparaison reste exploratoire et doit être recalculée sur les vrais labels humains.

**Test technique séparé sur anomalies injectées :** par catégorie, 300 cas sans modification et 300 copies corrompues (durée −60 s, distance 500 miles ou montant 10 000 $).

| Catégorie | Méthode | Précision | Rappel | F1 |
|---|---|---:|---:|---:|
| Yellow | Règles | 100 % | 66,67 % | 0,8000 |
| Yellow | Isolation Forest | 99,02 % | 67,33 % | 0,8016 |
| HVFHV | Règles | 100 % | 66,67 % | 0,8000 |
| HVFHV | Isolation Forest | 100 % | 66,67 % | 0,8000 |

Les cas non modifiés sont présélectionnés sans signalement des règles, et non certifiés normaux par des humains. Le test d'injection ne remplace donc pas F3.

**Résultats :** `F_evaluation.json`, `F_modele.json` (test d'injection), `F_predictions.csv`.

### F5 — Analyse des échecs typiques

**Dans le code :** `evaluer_ia.py` exporte jusqu'à cinq désaccords entre les labels finaux et les prédictions. Les exemples ci-dessous proviennent de la simulation archivée ; leurs interprétations sont des hypothèses métier à confirmer.

| Cas | Valeurs observées | Label / IA / règle | Interprétation |
|---|---|---|---|
| C008 | 4 s, 0,04 mile, tarif de base 85 $ | 1 / 1 / 0 | Faux négatif des règles : prix/mile extrême sans seuil tarifaire relatif |
| C010 | 5 157 s, 38,85 miles, montant 168,14 $ | 0 / 1 / 0 | Faux positif IA : trajet long, potentiellement légitime |
| C014 | 1 102 s, 7,1 miles, total −35,30 $ | 1 / 0 / 1 | Faux négatif IA : le total n'est pas directement une variable du modèle |
| C015 | 3 132 s, 27,67 miles, montant 191,88 $ | 0 / 1 / 0 | Faux positif IA : combinaison rare sans preuve d'erreur |
| C022 | 850 s, 2,6 miles, total −2,30 $ | 1 / 0 / 1 | Faux négatif IA : le score statistique n'impose pas la contrainte métier sur le signe |

Une anomalie signalée peut correspondre à un remboursement, une annulation ou un trajet légitime atypique. Il faut vérifier le contexte avant de changer une règle.

**Résultats :** `F_erreurs.csv`, `F_erreurs_injection.csv`.

### F6 — Risques et validations humaines

| Risque | Contrôle |
|---|---|
| Faux positifs | Revue avant rejet, conserver les cas atypiques légitimes |
| Faux négatifs | Maintenir les règles C4, tester les anomalies connues |
| Biais | Modèles par catégorie, mesurer les performances par strate |
| Opacité | Examiner variables, valeurs observées et scores ; ne pas traiter le score comme une preuve |
| Hallucinations | Isolation Forest ne génère pas de texte ; contrôler les justifications produites par IA générative |
| Coût | Mesurer temps d'entraînement, de prédiction et ressources |
| Dérive / reproductibilité | Figer versions et graine, conserver empreintes, valider les réentraînements |


### F7 — Déclaration d'usage de l'IA générative

ChatGPT GPT-6.2 a assisté les vérifications et la rédaction du rapport et .md . 

## Section G — Réalisation par question

### G1 — Comparaison de l'architecture retenue et de l'alternative

**Dans le code :** `mesures_D.py` compare une vue sur les Parquet matérialisés à une vue recalculant le mapping et les principaux filtres sur les fichiers bruts. Après échauffement, trois essais sont réalisés et leur médiane est conservée. La virtualisation testée ne rejoue pas le contrôle de doublons ; les résultats des trois requêtes comparées sont néanmoins identiques sur ce périmètre.

| Requête | Matérialisé / virtuel (initial) | Matérialisé / virtuel (rejeu) | Gain au rejeu |
|---|---:|---:|---:|
| Q1 : volumes | 0,074 / 3,943 s | 0,031 / 3,518 s | 113,5 × |
| Q3 : départs | 0,537 / 3,656 s | 0,435 / 4,509 s | 10,4 × |
| Q5 : prix/mile | 3,027 / 5,847 s | 1,632 / 4,499 s | 2,8 × |

| Critère | ELT matérialisé | Alternative virtualisée |
|---|---|---|
| Temps | Transformation initiale : 139,8 s au benchmark C/D ; 278,040 s lors du pipeline principal Windows | Recalcul au moment des requêtes |
| Disque | 1 156,4 Mo de brut + 2 293,3 Mo de raffiné (rejeu) | Évite le stockage raffiné |
| Qualité | Règles appliquées lors de la construction ; cinq contrôles C à zéro | Règles recalculées à la demande ; résultats identiques sur les trois tests |
| Complexité | Gestion des partitions, mises à jour et stockage | Moins de matérialisation, mais requêtes de transformation répétées |

Le gain moyen initial est d'environ 3,27 s par requête, soit environ 43 requêtes pour amortir 139,8 s de transformation, pour ce mélange de requêtes uniquement. DuckDB et Polars ont également été comparés sur une requête : 1,040 s contre 0,905 s au rejeu. Ce n'est pas une comparaison de pipelines complets. La limite mémoire DuckDB lue dans la configuration est de l'ordre de 2,7 GiB (3 GB), et non une mesure de pic mémoire utilisé. Aucun coût monétaire ni énergétique n'a été mesuré.

**Résultats :** `resultats/Partie_4_D/mesures_D.json`, `resultats/Partie_4_D/rejoue/mesures_D.json` et journaux E1.

### G2 — Mesure du risque de ré-identification

**Dans le code :** `etape8_vie_privee.py` utilise les 49 949 411 courses intégrées. Le SQL regroupe les courses par zone de départ, zone d'arrivée et heure datée (`date_trunc('hour', depart_a)`), puis compte les groupes dont l'effectif est inférieur à 5. Une correspondance avec des informations externes peut faciliter la ré-identification ; le calcul ne prouve pas qu'une personne a été identifiée.

| Mesure globale | Résultat |
|---|---:|
| Groupes distincts | 15 219 222 |
| Groupes de moins de 5 courses | 12 431 771 (81,68 %) |
| Courses dans les groupes rares | 20 183 262 |
| Total des courses | 49 949 411 |
| Part des courses à risque | 40,41 % |

Le script étudie aussi l'effet de la généralisation, avec ventilation par catégorie et année :

| Granularité — % des courses dans des groupes rares | Yellow 2024 | Yellow 2025 | HVFHV 2024 | HVFHV 2025 |
|---|---:|---:|---:|---:|
| Zone de départ × zone d'arrivée × heure datée | 49,73 % | 51,54 % | 47,70 % | 46,93 % |
| Zones × date et tranche horaire | 19,04 % | 22,30 % | 18,48 % | 18,18 % |
| Zones × date | 6,92 % | 9,60 % | 5,65 % | 5,55 % |
| Boroughs × heure datée | 0,35 % | 0,27 % | 0,04 % | 0,03 % |

La ventilation par catégorie et année crée des groupes plus petits que le regroupement global. Remplacer les zones par des boroughs réduit fortement la part de courses en groupes rares, mais réduit la précision spatiale.

**Résultats :** `G2_global.csv`, `vie_privee.csv`, `vie_privee.json`, `figures/G2_risque.png`.

### G3 — Minimisation et conditions de réutilisation

**Dans le code :** `etape8_vie_privee.py` joint les zones de départ et d'arrivée à `dim_zone`, conserve les courses de confiance géographique élevée, agrège et applique le seuil `HAVING count(*) >= 5`.

La sortie contient uniquement : catégorie, année, borough de départ, borough d'arrivée, tranche horaire et nombre de courses. Identifiants de course, dates exactes, zones détaillées, distances et tarifs individuels ne sont pas exportés. Les trois mesures principales sont donc l'agrégation, la généralisation géographique et horaire, et la suppression de champs détaillés.

| Contrôle de publication | Résultat |
|---|---:|
| Groupes publiés | 556 |
| Effectif minimal par groupe | 5 |
| Courses représentées | 48 030 350 (96,16 %) |
| Courses hors publication | 1 919 061 |

Le seuil k = 5 réduit les groupes rares mais ne garantit pas l'anonymat absolu. Les croisements avec des données externes et les publications répétées peuvent présenter des risques résiduels. Restreindre l'accès au brut et privilégier les agrégats.

**Note de conformité :** d'après les sources documentées dans le rapport EFG, la FAQ NYC Open Data indique que les données publiées sur le portail sont réutilisables sans restriction. La TLC ne garantit pas leur exactitude. Le rapport ne confirme pas de licence spécifique aux fichiers Parquet directement hébergés par TLC ; vérifier les conditions applicables avant une redistribution. Citer la source.

Sources documentées : [FAQ NYC Open Data](https://www.nyc.gov/opendata/get-started/FAQs) et [TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).

**Résultat :** `G3_publication.csv`.

### G4 — Limites et passage à l'échelle

Le périmètre porte sur deux mois complets, et non un historique annuel. E/G n'utilisent pas d'échantillon à l'intérieur de ce périmètre. En F, les 100 000 courses d'entraînement et les 300 cas à annoter ne permettent pas d'extrapoler directement la prévalence d'anomalies : l'échantillon d'annotation est enrichi en désaccords. Les durées des benchmarks varient avec le matériel, et le total HVFHV est reconstruit à partir des composantes.

| Évolution concrète | Mise en œuvre et critère de validation |
|---|---|
| 1. Intégration incrémentale de l'historique | Partitionner par mois et catégorie ; registre de schémas et empreintes ; retraiter seulement les mois modifiés et contrôler les comptes |
| 2. Orchestration et capacité | Planifier les lots mensuels ; tester d'abord 12 mois ; mesurer temps, disque et mémoire ; envisager Spark si DuckDB par lots ne suffit plus |
| 3. Qualité, IA et gouvernance | Tests de dérive de schéma et de données, annotations humaines stratifiées périodiques, validation des modèles, contrôles k ≥ 5 avant diffusion et accès restreints |

Ces trois évolutions sont des propositions d'industrialisation, pas des fonctionnalités déjà déployées.

## Organisation des résultats

```text
annotations/
├── cas_a_annoter.csv        # F3 : 300 cas anonymisés des identifiants d'origine
├── annotateur_A.csv         # F3 : 300 labels humains à renseigner
├── annotateur_B.csv         # F3 : 50 labels humains indépendants à renseigner
├── verite_terrain.csv       # F3 : 300 labels finaux à arbitrer



resultats/
├── Partie_6_F/
│   ├── F_modele.json        # F2/F4 : paramètres, empreintes et injections
│   ├── modeles_ia.pkl       # F2 : deux modèles et médianes d'entraînement
│   ├── F_predictions.csv    # F2 : scores et prédictions sur les 300 cas
│   ├── F_evaluation.json    # F3/F4 : accord et performances (simulation actuelle)
│   ├── F_erreurs.csv        # F5 : exemples d'échecs sur les labels disponibles
│   ├── F_erreurs_injection.csv # F4/F5 : erreurs du test technique
│   ├── execution_pipeline/ # Journaux étapes IA et évaluation
│   └── execution_historique/ # Journaux des mesures anciennes
└── Partie_7_G/
    ├── G2_global.csv        # G2 : mesure globale du risque
    ├── vie_privee.csv       # G2 : comparaison des granularités
    ├── vie_privee.json      # G2 : mêmes mesures en JSON
    ├── G3_publication.csv   # G3 : agrégats à seuil k >= 5
    ├── figures/
    │   └── G2_risque.png    # Graphique de généralisation
    └── execution_pipeline/
        └── etape8_vie_privee.log # Journal des calculs G
```

F1, F6, F7 et G4 sont documentés dans le rapport et ce README ; ils ne produisent pas de fichiers de calcul dédiés. G1 réutilise les mesures de D et les journaux de E.


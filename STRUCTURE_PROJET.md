# NYC TLC — Structure du projet et dictionnaire des fichiers

## Vue d’ensemble

```text
NYC_TLC/
├── annotations/                 # cas humains vierges 
├── config/                      # paramètres
├── data/                         #  données reconstruites localement
├── docs/                         # énoncé, sources, schémas et correspondance des chemins
├── rapport/                      # rapports et générateur
├── reference/                    # références historiques
├── resultats/
│   ├── Partie_1_A/                 # acquisition
│   ├── Partie_2_B/                 # audit et sensibilité
│   ├── Partie_3_C/                 # règles et intégration
│   ├── Partie_4_D/                 # architecture et benchmarks
│   ├── Partie_5_E/                 # qualité, SQL, TLC, reproductibilité
│   ├── Partie_6_F/                 # IA et évaluation
│   └── Partie_7_G/                 # confidentialité et publication
├── sql/
├── src/
├── tests/
├── run_all.py
├── run_ab.py
├── requirements.txt
└── README.md et guides
```


## Inventaire exhaustif des fichiers

### Racine

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `.gitignore` | Exclusions Git (données volumineuses, caches, environnement). |
| `README_A_B.md` | Documentation des étapes A et B. |
| `README_C_D.md` | Documentation technique des sections C et D. |
| `STRUCTURE_PROJET.md` | Ce guide, arbre et description de chaque fichier livré. |
| `requirements.txt` | Versions des bibliothèques attendues par le projet. |
| `run_ab.py` | Lanceur spécialisé A/B et vérification MTA locale. |
| `run_all.py` | Lanceur principal A–G avec journaux, options de reproduction et contrôle MTA. |

### annotations

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `annotations/annotateur_A.csv` | Les 300 cas de référence |
| `annotations/annotateur_B.csv` | Les 50 cas communs. |
| `annotations/cas_a_annoter.csv` | Cas neutres avec identifiants anonymes et variables d’annotation. |
| `annotations/protocole.md` | Procédure d’annotation. |
| `annotations/verite_terrain.csv` | Modèle d’arbitrage des labels finaux. |

### config

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `config/config.yaml` | Périodes, chemins sources, seuils qualité, IA, mémoire et graine. |

### data

| Fichier (chemin relatif à NYC_TLC) 

### docs

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `docs/CORRESPONDANCE_RESULTATS.csv` | Correspondance ancien/nouveau chemin et SHA-256 de chaque fichier initial. |
| `docs/schemas/A3_schema_conceptuel.png` | Schéma conceptuel A3. |
| `docs/schemas/C1_modele_cible.png` | Schéma relationnel cible en étoile C1. |
| `docs/schemas/D3_architecture.png` | Schéma des flux d’architecture D3. |
| `docs/sources.csv` | Manifeste des sources TLC : URL, taille, lignes, SHA-256 et date. |
| `docs/tlc_mensuel.csv` | Référence mensuelle officielle TLC utilisée en E6. |
| `docs/zones_peage.csv` | Liste des zones de péage servant à Q6. |


### reference

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `reference/Q1_volumes.csv` | Référence historique : Volumes intégrés par catégorie et année. |
| `reference/Q2_heures.csv` | Référence historique : Volumes horaires, semaine/week-end, par catégorie et année. |
| `reference/Q3_top_zones.csv` | Référence historique : Dix zones de départ dominantes par catégorie et année. |
| `reference/Q4_duree.csv` | Référence historique : Durées médianes par borough, catégorie et année. |
| `reference/Q5_prix_mile.csv` | Référence historique : Prix médian hors pourboire par mile. |
| `reference/Q6_peage.csv` | Référence historique : Évolution des destinations vers/hors zone de péage. |
| `reference/analyses.json` | Référence historique : Ensemble des résultats des six requêtes E5. |
| `reference/audit.json` | Référence historique : B1–B6 : schémas, valeurs manquantes, doublons, anomalies et géographie. |
| `reference/bilan_regles.json` | Référence historique : Effectifs de transformation C4, conservés ou rejetés par motif. |
| `reference/complements_B.json` | Référence historique : Statistiques complémentaires sur paires, vitesses, distances et trip_time. |
| `reference/controle_MTA.json` | Référence historique : Contrôle des 38 zones de péage MTA contre le référentiel local. |
| `reference/impact_b8.json` | Référence historique : Analyse d’impact des anomalies sur les questions analytiques. |
| `reference/matrice_B8.csv` | Référence historique : Synthèse de sensibilité B8, par question analytique. |
| `reference/qualite.json` | Référence historique : Métriques de qualité harmonisées avant/après (JSON). |
| `reference/requirements_origine.txt` | Versions de dépendances de référence historique. |
| `reference/sensibilite.csv` | Référence historique : Mesures de sensibilité détaillées par source, période, filtre et question. |
| `reference/sources.csv` | Référence historique : Manifeste des sources TLC : URL, taille, lignes, SHA-256 et date. |
| `reference/sources_origine.csv` | Manifeste historique des sources d’origine. |
| `reference/vie_privee.json` | Référence historique : Mêmes statistiques de vie privée au format JSON. |

### resultats/Partie_1_A

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `resultats/Partie_1_A/controle_MTA.json` | Contrôle des 38 zones de péage MTA contre le référentiel local. |
| `resultats/Partie_1_A/execution_historique/MTA_rejoue.log` | Journal : rejeu historique du contrôle MTA. |
| `resultats/Partie_1_A/execution_historique/ingestion.log` | Journal : ingestion historique. |
| `resultats/Partie_1_A/execution_pipeline/etape1_telecharger.log` | Journal : acquisition et vérification des fichiers sources. |
| `resultats/Partie_1_A/rejoue/controle_MTA.json` | Mesure archivée d’un rejeu : Contrôle des 38 zones de péage MTA contre le référentiel local. |
| `resultats/Partie_1_A/sources.csv` | Manifeste des sources TLC : URL, taille, lignes, SHA-256 et date. |

### resultats/Partie_2_B

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `resultats/Partie_2_B/audit.json` | B1–B6 : schémas, valeurs manquantes, doublons, anomalies et géographie. |
| `resultats/Partie_2_B/complements_B.json` | Statistiques complémentaires sur paires, vitesses, distances et trip_time. |
| `resultats/Partie_2_B/execution_historique/audit_rejoue.log` | Journal : rejeu historique de l’audit. |
| `resultats/Partie_2_B/execution_historique/complements.log` | Journal : diagnostics complémentaires historiques B. |
| `resultats/Partie_2_B/execution_pipeline/etape2_auditer.log` | Journal : audit initial des données brutes. |
| `resultats/Partie_2_B/execution_pipeline/verif_paires.log` | Journal : contrôles des paires opposées. |
| `resultats/Partie_2_B/impact_b8.json` | Analyse d’impact des anomalies sur les questions analytiques. |
| `resultats/Partie_2_B/matrice_B8.csv` | Synthèse de sensibilité B8, par question analytique. |
| `resultats/Partie_2_B/paires_paiements.csv` | Paires opposées : effectifs par code de paiement. |
| `resultats/Partie_2_B/paires_volumes.csv` | Volumes avec et sans positives signalées comme paires opposées. |
| `resultats/Partie_2_B/rejoue/audit.json` | Mesure archivée d’un rejeu : B1–B6 : schémas, valeurs manquantes, doublons, anomalies et géographie. |
| `resultats/Partie_2_B/sensibilite.csv` | Mesures de sensibilité détaillées par source, période, filtre et question. |
| `resultats/Partie_2_B/verification_paires.json` | Contrôles et synthèse des paires opposées. |

### resultats/Partie_3_C

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `resultats/Partie_3_C/MESURES_C.md` | Lecture Markdown des mesures C. |
| `resultats/Partie_3_C/bilan_regles.json` | Effectifs de transformation C4, conservés ou rejetés par motif. |
| `resultats/Partie_3_C/execution_historique/transformation.log` | Journal : transformation historique. |
| `resultats/Partie_3_C/execution_pipeline/etape3_transformer.log` | Journal : transformation et filtrage C4. |
| `resultats/Partie_3_C/mesures_C.json` | Mesures C1, C3–C6 et contrôles métier. |
| `resultats/Partie_3_C/rejoue/MESURES_C.md` | Mesure archivée d’un rejeu : Lecture Markdown des mesures C. |
| `resultats/Partie_3_C/rejoue/bilan_regles.json` | Mesure archivée d’un rejeu : Effectifs de transformation C4, conservés ou rejetés par motif. |
| `resultats/Partie_3_C/rejoue/mesures_C.json` | Mesure archivée d’un rejeu : Mesures C1, C3–C6 et contrôles métier. |

### resultats/Partie_4_D

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `resultats/Partie_4_D/MESURES_D.md` | Lecture Markdown des mesures D. |
| `resultats/Partie_4_D/execution_historique/CD_rejoue.log` | Journal : rejeu historique conjoint C et D. |
| `resultats/Partie_4_D/mesures_D.json` | Benchmarks D1–D5 : durée, stockage, alternatives et lignage. |
| `resultats/Partie_4_D/rejoue/MESURES_D.md` | Mesure archivée d’un rejeu : Lecture Markdown des mesures D. |
| `resultats/Partie_4_D/rejoue/mesures_D.json` | Mesure archivée d’un rejeu : Benchmarks D1–D5 : durée, stockage, alternatives et lignage. |

### resultats/Partie_5_E

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `resultats/Partie_5_E/E3_bilan.csv` | Effectifs de lignes conservées/rejetées, par décision et catégorie/année. |
| `resultats/Partie_5_E/E3_signales.csv` | Signalements non exclusifs sur les courses conservées. |
| `resultats/Partie_5_E/E6_comparaison_TLC.csv` | Comparaison des volumes bruts et intégrés au rapport officiel TLC. |
| `resultats/Partie_5_E/E6_comparaison_TLC.json` | Métadonnées, empreinte, méthode et comparaison TLC. |
| `resultats/Partie_5_E/Q1_volumes.csv` | Volumes intégrés par catégorie et année. |
| `resultats/Partie_5_E/Q2_heures.csv` | Volumes horaires, semaine/week-end, par catégorie et année. |
| `resultats/Partie_5_E/Q3_top_zones.csv` | Dix zones de départ dominantes par catégorie et année. |
| `resultats/Partie_5_E/Q4_duree.csv` | Durées médianes par borough, catégorie et année. |
| `resultats/Partie_5_E/Q5_prix_mile.csv` | Prix médian hors pourboire par mile. |
| `resultats/Partie_5_E/Q6_peage.csv` | Évolution des destinations vers/hors zone de péage. |
| `resultats/Partie_5_E/analyses.json` | Ensemble des résultats des six requêtes E5. |
| `resultats/Partie_5_E/empreinte_E1.json` | Signature logique des tables, sources, configuration et sorties CSV. |
| `resultats/Partie_5_E/execution_historique/dependances.log` | Journal : installation historique des versions. |
| `resultats/Partie_5_E/execution_historique/empreinte_finale.log` | Journal : signature historique finale. |
| `resultats/Partie_5_E/execution_historique/plan_lanceur.log` | Journal : ordre historique des scripts. |
| `resultats/Partie_5_E/execution_historique/repro.log` | Journal : preuve historique de reproductibilité. |
| `resultats/Partie_5_E/execution_historique/tests.log` | Journal : tests historiques et leurs résultats. |
| `resultats/Partie_5_E/execution_historique/validation.log` | Journal : validation historique de la qualité et du pipeline. |
| `resultats/Partie_5_E/execution_pipeline/empreinte.log` | Journal : calcul de l’empreinte E1. |
| `resultats/Partie_5_E/execution_pipeline/etape4_qualite.log` | Journal : métriques avant/après et bilan E3. |
| `resultats/Partie_5_E/execution_pipeline/etape5_analyser.log` | Journal : exécution des six questions. |
| `resultats/Partie_5_E/execution_pipeline/etape6_comparer_tlc.log` | Journal : validation contre les agrégats TLC. |
| `resultats/Partie_5_E/execution_pipeline/journal.json` | Journal global du lancement : environnement, durée et code retour de chaque étape. |
| `resultats/Partie_5_E/figures/E4_qualite.png` | Graphique de qualité avant/après pour Yellow. |
| `resultats/Partie_5_E/figures/Q1_volumes.png` | Graphique de volumes intégrés par catégorie et année. |
| `resultats/Partie_5_E/figures/Q2_heures.png` | Graphique de volumes horaires, semaine/week-end, par catégorie et année. |
| `resultats/Partie_5_E/figures/Q3_top_zones.png` | Graphique de dix zones de départ dominantes par catégorie et année. |
| `resultats/Partie_5_E/figures/Q4_duree.png` | Graphique de durées médianes par borough, catégorie et année. |
| `resultats/Partie_5_E/figures/Q5_prix_mile.png` | Graphique de prix médian hors pourboire par mile. |
| `resultats/Partie_5_E/figures/Q6_peage.png` | Graphique de évolution des destinations vers/hors zone de péage. |
| `resultats/Partie_5_E/qualite.json` | Métriques de qualité harmonisées avant/après (JSON). |
| `resultats/Partie_5_E/qualite_avant_apres.csv` | Mêmes métriques de qualité avant/après en CSV. |
| `resultats/Partie_5_E/reproductibilite/comparaison.json` | Comparaison des signatures de run1 et run2. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_1_A/execution_pipeline/etape1_telecharger.log` | Journal : acquisition et vérification des fichiers sources. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_2_B/audit.json` | Sortie isolée du passage correspondant : B1–B6 : schémas, valeurs manquantes, doublons, anomalies et géographie. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_2_B/execution_pipeline/etape2_auditer.log` | Journal : audit initial des données brutes. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_2_B/execution_pipeline/verif_paires.log` | Journal : contrôles des paires opposées. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_2_B/paires_paiements.csv` | Sortie isolée du passage correspondant : Paires opposées : effectifs par code de paiement. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_2_B/paires_volumes.csv` | Sortie isolée du passage correspondant : Volumes avec et sans positives signalées comme paires opposées. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_2_B/verification_paires.json` | Sortie isolée du passage correspondant : Contrôles et synthèse des paires opposées. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_3_C/bilan_regles.json` | Sortie isolée du passage correspondant : Effectifs de transformation C4, conservés ou rejetés par motif. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_3_C/execution_pipeline/etape3_transformer.log` | Journal : transformation et filtrage C4. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/E3_bilan.csv` | Sortie isolée du passage correspondant : Effectifs de lignes conservées/rejetées, par décision et catégorie/année. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/E3_signales.csv` | Sortie isolée du passage correspondant : Signalements non exclusifs sur les courses conservées. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/E6_comparaison_TLC.csv` | Sortie isolée du passage correspondant : Comparaison des volumes bruts et intégrés au rapport officiel TLC. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/E6_comparaison_TLC.json` | Sortie isolée du passage correspondant : Métadonnées, empreinte, méthode et comparaison TLC. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/Q1_volumes.csv` | Sortie isolée du passage correspondant : Volumes intégrés par catégorie et année. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/Q2_heures.csv` | Sortie isolée du passage correspondant : Volumes horaires, semaine/week-end, par catégorie et année. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/Q3_top_zones.csv` | Sortie isolée du passage correspondant : Dix zones de départ dominantes par catégorie et année. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/Q4_duree.csv` | Sortie isolée du passage correspondant : Durées médianes par borough, catégorie et année. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/Q5_prix_mile.csv` | Sortie isolée du passage correspondant : Prix médian hors pourboire par mile. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/Q6_peage.csv` | Sortie isolée du passage correspondant : Évolution des destinations vers/hors zone de péage. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/analyses.json` | Sortie isolée du passage correspondant : Ensemble des résultats des six requêtes E5. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/empreinte_E1.json` | Sortie isolée du passage correspondant : Signature logique des tables, sources, configuration et sorties CSV. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/execution_pipeline/empreinte.log` | Journal : calcul de l’empreinte E1. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/execution_pipeline/etape4_qualite.log` | Journal : métriques avant/après et bilan E3. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/execution_pipeline/etape5_analyser.log` | Journal : exécution des six questions. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/execution_pipeline/etape6_comparer_tlc.log` | Journal : validation contre les agrégats TLC. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/execution_pipeline/journal.json` | Sortie isolée du passage correspondant : Journal global du lancement : environnement, durée et code retour de chaque étape. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/qualite.json` | Sortie isolée du passage correspondant : Métriques de qualité harmonisées avant/après (JSON). |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_5_E/qualite_avant_apres.csv` | Sortie isolée du passage correspondant : Mêmes métriques de qualité avant/après en CSV. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_7_G/G2_global.csv` | Sortie isolée du passage correspondant : Nombre de combinaisons rares et courses concernées (périmètre global). |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_7_G/G3_publication.csv` | Sortie isolée du passage correspondant : Agrégats publiables : boroughs, tranches horaires et seuil k ≥ 5. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_7_G/execution_pipeline/etape8_vie_privee.log` | Journal : risque et agrégats de publication. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_7_G/vie_privee.csv` | Sortie isolée du passage correspondant : Statistiques de risque par niveau de généralisation, catégorie et année. |
| `resultats/Partie_5_E/reproductibilite/run1/Partie_7_G/vie_privee.json` | Sortie isolée du passage correspondant : Mêmes statistiques de vie privée au format JSON. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_1_A/execution_pipeline/etape1_telecharger.log` | Journal : acquisition et vérification des fichiers sources. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_2_B/audit.json` | Sortie isolée du passage correspondant : B1–B6 : schémas, valeurs manquantes, doublons, anomalies et géographie. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_2_B/execution_pipeline/etape2_auditer.log` | Journal : audit initial des données brutes. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_2_B/execution_pipeline/verif_paires.log` | Journal : contrôles des paires opposées. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_2_B/paires_paiements.csv` | Sortie isolée du passage correspondant : Paires opposées : effectifs par code de paiement. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_2_B/paires_volumes.csv` | Sortie isolée du passage correspondant : Volumes avec et sans positives signalées comme paires opposées. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_2_B/verification_paires.json` | Sortie isolée du passage correspondant : Contrôles et synthèse des paires opposées. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_3_C/bilan_regles.json` | Sortie isolée du passage correspondant : Effectifs de transformation C4, conservés ou rejetés par motif. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_3_C/execution_pipeline/etape3_transformer.log` | Journal : transformation et filtrage C4. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/E3_bilan.csv` | Sortie isolée du passage correspondant : Effectifs de lignes conservées/rejetées, par décision et catégorie/année. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/E3_signales.csv` | Sortie isolée du passage correspondant : Signalements non exclusifs sur les courses conservées. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/E6_comparaison_TLC.csv` | Sortie isolée du passage correspondant : Comparaison des volumes bruts et intégrés au rapport officiel TLC. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/E6_comparaison_TLC.json` | Sortie isolée du passage correspondant : Métadonnées, empreinte, méthode et comparaison TLC. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/Q1_volumes.csv` | Sortie isolée du passage correspondant : Volumes intégrés par catégorie et année. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/Q2_heures.csv` | Sortie isolée du passage correspondant : Volumes horaires, semaine/week-end, par catégorie et année. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/Q3_top_zones.csv` | Sortie isolée du passage correspondant : Dix zones de départ dominantes par catégorie et année. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/Q4_duree.csv` | Sortie isolée du passage correspondant : Durées médianes par borough, catégorie et année. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/Q5_prix_mile.csv` | Sortie isolée du passage correspondant : Prix médian hors pourboire par mile. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/Q6_peage.csv` | Sortie isolée du passage correspondant : Évolution des destinations vers/hors zone de péage. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/analyses.json` | Sortie isolée du passage correspondant : Ensemble des résultats des six requêtes E5. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/empreinte_E1.json` | Sortie isolée du passage correspondant : Signature logique des tables, sources, configuration et sorties CSV. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/execution_pipeline/empreinte.log` | Journal : calcul de l’empreinte E1. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/execution_pipeline/empreinte_finale.log` | Journal : signature historique finale. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/execution_pipeline/etape4_qualite.log` | Journal : métriques avant/après et bilan E3. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/execution_pipeline/etape5_analyser.log` | Journal : exécution des six questions. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/execution_pipeline/etape6_comparer_tlc.log` | Journal : validation contre les agrégats TLC. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/execution_pipeline/journal.json` | Sortie isolée du passage correspondant : Journal global du lancement : environnement, durée et code retour de chaque étape. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/qualite.json` | Sortie isolée du passage correspondant : Métriques de qualité harmonisées avant/après (JSON). |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_5_E/qualite_avant_apres.csv` | Sortie isolée du passage correspondant : Mêmes métriques de qualité avant/après en CSV. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_7_G/G2_global.csv` | Sortie isolée du passage correspondant : Nombre de combinaisons rares et courses concernées (périmètre global). |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_7_G/G3_publication.csv` | Sortie isolée du passage correspondant : Agrégats publiables : boroughs, tranches horaires et seuil k ≥ 5. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_7_G/execution_pipeline/etape8_vie_privee.log` | Journal : risque et agrégats de publication. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_7_G/vie_privee.csv` | Sortie isolée du passage correspondant : Statistiques de risque par niveau de généralisation, catégorie et année. |
| `resultats/Partie_5_E/reproductibilite/run2/Partie_7_G/vie_privee.json` | Sortie isolée du passage correspondant : Mêmes statistiques de vie privée au format JSON. |
| `resultats/Partie_5_E/validation_conformite.json` | Bilan historique des contrôles ; statut de l’annotation à sa date, pas un état actuel. |

### resultats/Partie_6_F

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `resultats/Partie_6_F/F_erreurs.csv` | Jusqu’à cinq erreurs illustratives sur les labels disponibles (simulation IA actuelle). |
| `resultats/Partie_6_F/F_erreurs_injection.csv` | Erreurs détectées lors des tests techniques sur anomalies injectées. |
| `resultats/Partie_6_F/F_evaluation.json` | Kappa, accord et métriques F4 ; résultats actuels issus de labels simulés par IA. |
| `resultats/Partie_6_F/F_modele.json` | Configuration Isolation Forest, entraînement et test d’injections. |
| `resultats/Partie_6_F/F_predictions.csv` | Scores et prédictions règles/IA sur les 300 cas. |
| `resultats/Partie_6_F/execution_historique/ia.log` | Journal : entraînement IA historique. |
| `resultats/Partie_6_F/execution_historique/ia_rejoue.log` | Journal : rejeu IA historique. |
| `resultats/Partie_6_F/execution_pipeline/etape7_ia.log` | Journal : entraînement et prédictions IA. |
| `resultats/Partie_6_F/execution_pipeline/evaluer_ia.log` | Journal : évaluation sur les labels disponibles. |
| `resultats/Partie_6_F/modeles_ia.pkl` | Modèles sérialisés ; charger uniquement s’ils proviennent d’une source de confiance. |

### resultats/Partie_7_G

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `resultats/Partie_7_G/G2_global.csv` | Nombre de combinaisons rares et courses concernées (périmètre global). |
| `resultats/Partie_7_G/G3_publication.csv` | Agrégats publiables : boroughs, tranches horaires et seuil k ≥ 5. |
| `resultats/Partie_7_G/execution_pipeline/etape8_vie_privee.log` | Journal : risque et agrégats de publication. |
| `resultats/Partie_7_G/figures/G2_risque.png` | Graphique de réduction du risque selon la granularité. |
| `resultats/Partie_7_G/vie_privee.csv` | Statistiques de risque par niveau de généralisation, catégorie et année. |
| `resultats/Partie_7_G/vie_privee.json` | Mêmes statistiques de vie privée au format JSON. |

### sql

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `sql/questions_A4_E5.sql` | Six requêtes SQL analytiques A4/E5. |

### src

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `src/commun.py` | Configuration, connexion DuckDB, chemins et écriture JSON partagés. |
| `src/commun_efg.py` | Vues DuckDB brutes/intégrées, export CSV et clé métier partagés. |
| `src/complement_AB.py` | Script : sensibilité B. |
| `src/empreinte.py` | Script : calcul de l’empreinte E1. |
| `src/etape1_telecharger.py` | Script : acquisition et vérification des fichiers sources. |
| `src/etape2_auditer.py` | Script : audit initial des données brutes. |
| `src/etape2b_impact.py` | Script : analyse des impacts B8. |
| `src/etape2c_complements_B.py` | Script : diagnostics complémentaires B. |
| `src/etape3_transformer.py` | Script : transformation et filtrage C4. |
| `src/etape4_qualite.py` | Script : métriques avant/après et bilan E3. |
| `src/etape5_analyser.py` | Script : exécution des six questions. |
| `src/etape6_comparer_tlc.py` | Script : validation contre les agrégats TLC. |
| `src/etape7_ia.py` | Script : entraînement et prédictions IA. |
| `src/etape8_vie_privee.py` | Script : risque et agrégats de publication. |
| `src/evaluer_ia.py` | Script : évaluation sur les labels disponibles. |
| `src/matrice_B8.py` | Script : synthèse de la sensibilité. |
| `src/mesures_C.py` | Script : mesures détaillées C. |
| `src/mesures_D.py` | Script : benchmarks D. |
| `src/organisation_resultats.py` | Registre central des chemins A–G, journaux et compatibilité historique. |
| `src/verif_paires.py` | Script : contrôles des paires opposées. |
| `src/verifier_mta.py` | Script : contrôle en ligne des zones MTA. |
| `src/visualiser.py` | Génération des graphiques E/G à partir des résultats agrégés. |

### tests

| Fichier (chemin relatif à NYC_TLC) | Description |
|---|---|
| `tests/test_organisation_resultats.py` | Tests de routage, lanceur sur fixture, intégrité des signatures et agrégats archivés. |
| `tests/test_projet.py` | Tests existants des règles, de l’IA et des résultats. |

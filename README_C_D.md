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
| `resultats/Partie_3_C/MESURES_C.md`, `resultats/Partie_3_C/mesures_C.json` | Résultats de la section C |
| `resultats/Partie_4_D/MESURES_D.md`, `resultats/Partie_4_D/mesures_D.json` | Résultats de la section D |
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

## Limites

- Les tables `dim_date` et `dim_operateur` sont décrites, mais non créées.
- En 2025, 229 454 courses Yellow gardent un écart de total inexpliqué. Elles sont signalées.
- Les comparaisons de vitesse ont été faites sur un seul ordinateur.

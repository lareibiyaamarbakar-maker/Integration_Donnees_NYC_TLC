# Mesures de la section D

## D2_duree_transformation_s

139.8

## D1_materialisee_virtualisee

| question | materialisee_s | virtualisee_s | rapport | resultats_identiques |
|---|---|---|---|---|
| Q1_volumes | 0.074 | 3.943 | 53.3 | True |
| Q3_departs | 0.537 | 3.656 | 6.8 | True |
| Q5_prix_mile | 3.027 | 5.847 | 1.9 | True |

## D1_duckdb_polars

- duckdb_s : 1.023
- polars_s : 0.522
- resultats_identiques : True

## D4_stockage

- brut_mo : 1156.4
- traite_mo : 2290.4
- memoire_max : 2.7 GiB

## D5_lignage

- fichier : yellow_tripdata_2025-05.parquet
- url : https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-05.parquet
- sha256 : 7ef46bcd0fceee7f8c0bb38a532be05bceefabb512d4bb0b32a7727dd862b15c
- telecharge_le : 2026-12-27
- valeurs_brutes :
  - VendorID : 7
  - tpep_pickup_datetime : 2025-05-08 19:42:05
  - tpep_dropoff_datetime : 2025-05-08 19:42:05
  - PULocationID : 229
  - DOLocationID : 13
  - trip_distance : 6.45
  - fare_amount : 31.7
  - tip_amount : 2.5
  - total_amount : 41.45
  - payment_type : 1
- valeurs_integrees :
  - id_course : 68316069052570
  - categorie : yellow
  - annee : 2025
  - operateur : 7
  - depart_a : 2025-05-08 19:42:05
  - distance_miles : 6.45
  - montant_hors_pourboire : 38.95
  - duree_min : None
  - duree_fiable : False
  - confiance_zone : eleve
  - paire_opposee : False
  - vers_zone_peage : True

# Rapport — Lab 5 : serving avec KServe

Binôme : Hilali Mariem et Dardouri Chaima · Dataset : `german-credit` · Modèle : `scoring-model` v8 ·
Seuil de décision servi : `0.3182`

## 1. Résumé

Le modèle `scoring-model` a été déployé avec KServe en mode Knative, à partir d'une API FastAPI utilisant ONNX Runtime et de l'image Docker `localhost:5001/scoring-api:2.0.0`. Le trafic est acheminé via la passerelle Kourier et l'autoscaling Knative KPA est configuré de 0 à 5 réplicas, avec une cible de 200 requêtes/s par pod. À la fin du lab, la version API 2.0.0 est promue à 100 % du trafic et utilise le modèle MLflow version 8.

## 2. Benchmark de latence

Résultats de `uv run python serving/locust_report.py` (requêtes `/predict` uniquement).

| Run | Requêtes | RPS | P50 (ms) | P95 (ms) | P99 (ms) | Erreurs (%) |
|---|---:|---:|---:|---:|---:|---:|
| run_100 | 13713 | 115.1 | 330 | 820 | 1500 | 0.00 |
| run_500 | 37714 | 211.0 | 2100 | 2800 | 4400 | 0.00 |
| run_1000 | 32913 | 183.9 | 4200 | 9700 | 31000 | 0.02 |

Point de saturation : la dégradation devient nette entre 500 et 1000 utilisateurs. Le P99 passe de 4,4 s à 31 s, tandis que le débit diminue de 211 à 183,9 requêtes/s. Le débit maximal mesuré est de 211 requêtes/s lors du run à 500 utilisateurs. Le taux d'erreur reste très faible (0,02 % au maximum).

## 3. Scale-up observé

Configuration de l'autoscaler Knative KPA :

- Métrique : RPS.
- Cible : 200 requêtes/s par pod (cible effective à 70 % : 140 RPS).
- Minimum : 0 réplica ; maximum : 5 réplicas.
- Fenêtre de mesure : 60 s.
- Délai de scale-down configuré : 30 s.
- Ressources du conteneur : CPU request 200m / limit 1 CPU ; mémoire request 256 MiB / limit 512 MiB.

| Run | Pods (max observé) | CPU moyen par pod | Temps pour atteindre ce nombre de pods |
|---|---|---|---|
| run_100 | Non enregistré | Non enregistré | Non enregistré |
| run_500 | Non enregistré | Non enregistré | Non enregistré |
| run_1000 | Non enregistré | Non enregistré | Non enregistré |

Les mesures historiques de pods, de CPU moyen et de durée de scale-up n'ont pas été enregistrées pendant les tests Locust.

État observé après les tests : la révision active `scoring-model-predictor-00003` avait 1 pod désiré et 1 pod prêt. Les deux anciennes révisions avaient 0 pod (`NoTraffic`). La mesure instantanée du pod actif indiquait 2m CPU et 78 MiB de mémoire pour le conteneur KServe, et 1m CPU et 6 MiB pour le queue-proxy.

Scale-to-zero : les anciennes révisions ont été observées à 0 pod, mais le délai exact n'a pas été mesuré. Démarrage à froid (`curl -w`) : non mesuré.

## 4. Analyse canary

- Répartition observée sur 200 requêtes : 181 requêtes vers la version 1.0.0 / 19 requêtes vers la version 2.0.0.
- Répartition observée : 90,5 % / 9,5 %, contre 90 % / 10 % attendus. L'écart est de 0,5 point de pourcentage pour chaque version ; cette répartition est cohérente avec le canary configuré à 10 %.
- Décision : promotion de la version 2.0.0 à 100 % du trafic après validation du test canary. La révision active est `scoring-model-predictor-00003`, avec le modèle MLflow version 8 et le seuil de décision 0.3182.

## 5. Points d'amélioration

- Enregistrer les métriques KPA, le nombre de pods et les métriques CPU/mémoire pendant chaque test Locust afin de mesurer précisément le scale-up.
- Mesurer le délai de scale-to-zero et la latence de démarrage à froid.
- Étudier une augmentation de `maxReplicas` et ajuster `scaleTarget` selon les résultats de charge.
- Surveiller les percentiles P95/P99 et tester des charges intermédiaires entre 500 et 1000 utilisateurs pour mieux caractériser la saturation.
- Évaluer l'augmentation des ressources CPU/mémoire ou l'optimisation de l'API si la latence reste élevée sous forte charge.

## 6. Comparatif des serveurs et bonus batch (optionnel)

Non réalisé : l'étape 8 optionnelle (Triton et BentoML) a été sautée. Aucun résultat comparatif ni benchmark batch n'est donc disponible.

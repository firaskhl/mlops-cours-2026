# Mission autonome Lab 3 : refuser les demandes dupliquées

Binôme : Ghofrane Khadhar et Nour Garali

## 1. Le problème

Un export rejoué ou une double ingestion peut dupliquer des lignes entières.
Chaque valeur reste dans son domaine : la suite de 67 expectations acceptait donc
un fichier de 1000 lignes contenant 500 doublons.

## 2. La démarche

- Reproduire le défaut : tirer 500 lignes de data/raw/dataset.csv (random_state=42)
  et les copier deux fois dans /tmp/doublons.csv.
- Ajouter dans build_expectations (src/validate_data.py) la règle
  ExpectCompoundColumnsToBeUnique sur toutes les colonnes du contrat.
- Tolérance : le taux de doublons des données de référence, plus 1 point.
- Régénérer la suite (`python -m src.validate_data --build-suite`) : 68 expectations.

## 3. La preuve

### Avant

```text
$ python -m src.validate_data /tmp/doublons.csv
{
  "success": true,
  "n_checks": 67,
  "n_failed": 0,
  "failed": [],
  "rows": 1000,
  "positive_rate": 0.294,
  "suite": "scoring_contract"
}
code retour : 0
```

### Après : données propres puis fichier dupliqué

```text
$ python -m src.validate_data
{
  "success": true,
  "n_checks": 68,
  "n_failed": 0,
  "failed": [],
  "rows": 1000,
  "positive_rate": 0.3,
  "suite": "scoring_contract"
}
code retour : 0
$ python -m src.validate_data /tmp/doublons.csv
{
  "success": false,
  "n_checks": 68,
  "n_failed": 1,
  "failed": [
    "expect_compound_columns_to_be_unique : Pas de demandes dupliquées (lignes entières)"
  ],
  "rows": 1000,
  "positive_rate": 0.294,
  "suite": "scoring_contract"
}
code retour : 1
```

### Non-régression : données corrompues

```text
$ python -m src.simulate corrupt data/raw/dataset.csv /tmp/dataset_corrupted.csv
corrupt : 1000 lignes -> /tmp/dataset_corrupted.csv
$ python -m src.validate_data /tmp/dataset_corrupted.csv
{
  "success": false,
  "n_checks": 68,
  "n_failed": 3,
  "failed": [
    "expect_column_values_to_be_between(duration)",
    "expect_column_values_to_be_in_set(checking_status)",
    "expect_column_values_to_not_be_null(credit_risk)"
  ],
  "rows": 1000,
  "positive_rate": 0.284,
  "suite": "scoring_contract"
}
code retour : 1
```

## 4. Les limites

- Une colonne mélangée ou des montants rééchelonnés, mais restant dans les bornes,
  peuvent encore être acceptés.
- Les quasi-doublons (une seule valeur différente) ne sont pas détectés.
- Une faible part de doublons, sous la tolérance, reste acceptée.
- Pour un jeu avec des doublons légitimes, il faut régénérer la suite à partir de
  données de référence représentatives.
- Les runs Kubeflow n'utilisent la nouvelle suite qu'avec une nouvelle image (1.3.0).

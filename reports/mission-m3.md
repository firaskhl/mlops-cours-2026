# Mission autonome M3 — Renforcement de la validation des données

## 1. Le problème

Au cours de cette mission, nous avons cherché à identifier une anomalie réaliste dans les données que notre système de validation pouvait accepter malgré son caractère incorrect.

Nous avons constaté que certaines attentes Great Expectations utilisaient le paramètre `mostly=0.99`. Cela autorisait jusqu'à 1 % de valeurs inconnues dans les colonnes catégorielles sans faire échouer la validation.

Pour illustrer ce problème, nous avons choisi une erreur de saisie dans la colonne `purpose` : remplacer la valeur correcte `new car` par `new cars`.

Cette valeur incorrecte était acceptée par notre validateur, ce qui révélait une faiblesse dans notre contrat de validation des données.

## 2. La démarche

Pour reproduire cette anomalie, nous avons créé une copie temporaire du jeu de données d'entraînement, sans modifier les données originales.

Nous avons remplacé une seule valeur dans la colonne `purpose` :

- Valeur initiale : `new car`
- Valeur erronée : `new cars`
- Fichier de test : `/tmp/mission-m3-typo.csv`

Avant notre correction, nous avons exécuté la commande suivante :

```bash
uv run python -m src.validate_data /tmp/mission-m3-typo.csv
```

Le résultat indiquait que les données étaient acceptées :

```json
{
  "success": true,
  "n_checks": 67,
  "n_failed": 0,
  "failed": [],
  "rows": 800,
  "positive_rate": 0.3,
  "suite": "scoring_contract"
}
```

Nous avons ensuite analysé la règle responsable de ce comportement. Le paramètre `mostly=0.99` permettait à la valeur inconnue de passer le contrôle.

Pour résoudre ce problème, nous avons supprimé le paramètre `mostly` des attentes concernant les colonnes catégorielles dans `src/validate_data.py`.

Nous avons également mis à jour la suite Great Expectations dans `gx/expectations/scoring_contract.json`, en supprimant ce paramètre des 13 attentes catégorielles tout en conservant les identifiants existants.

Lors de notre démarche, une première régénération complète de la suite a entraîné des modifications inutiles des identifiants. Nous avons donc choisi de préserver les identifiants d'origine et de modifier directement les paramètres nécessaires dans le fichier JSON.

## 3. La preuve

### Test avec les données erronées après correction

Nous avons relancé la validation sur le fichier contenant la faute de saisie :

```bash
uv run python -m src.validate_data /tmp/mission-m3-typo.csv
```

Résultat obtenu :

```json
{
  "success": false,
  "n_checks": 67,
  "n_failed": 1,
  "failed": [
    "expect_column_values_to_be_in_set(purpose)"
  ],
  "rows": 800,
  "positive_rate": 0.3,
  "suite": "scoring_contract"
}
```

La validation détecte maintenant correctement la valeur inconnue `new cars`.

### Test avec les données propres

Nous avons ensuite vérifié que les données d'entraînement originales étaient toujours acceptées :

```bash
uv run python -m src.validate_data data/processed/train.csv
```

Résultat :

```json
{
  "success": true,
  "n_checks": 67,
  "n_failed": 0,
  "failed": [],
  "rows": 800,
  "positive_rate": 0.3,
  "suite": "scoring_contract"
}
```

### Test avec le dataset original

Nous avons également exécuté la validation sur le dataset original :

```bash
uv run python -m src.validate_data
```

Résultat :

```json
{
  "success": true,
  "n_checks": 67,
  "n_failed": 0,
  "failed": [],
  "rows": 1000,
  "positive_rate": 0.3,
  "suite": "scoring_contract"
}
```

Ces résultats confirment que notre correction rejette les données contenant une catégorie inconnue tout en acceptant les données propres.

### Vérifications complémentaires

Nous avons exécuté les tests comportementaux du modèle :

```bash
uv run pytest tests/test_model_behavior.py -q
```

Résultat : `8 passed`.

Nous avons également lancé la vérification globale :

```bash
make check-m3
```

Résultat : 18 vérifications réussies sur 20.

Les deux échecs concernent les scénarios KFP `scoring-bad-data-test` et `scoring-drift-demo`. Ces problèmes étaient déjà présents dans les vérifications précédentes et restent à résoudre séparément.

## 4. Les limites

La règle stricte que nous avons mise en place permet de détecter les fautes de saisie et les catégories inconnues. Cependant, elle repose sur un ensemble fermé de catégories définies à partir des données de référence.

Par conséquent, une nouvelle catégorie métier, même parfaitement valide, pourrait être rejetée par le système.

Pour gérer cette situation, nous devrons examiner les nouvelles valeurs, vérifier leur validité et mettre à jour de manière contrôlée les données de référence ainsi que le contrat de validation.

Cette amélioration renforce donc la fiabilité de notre pipeline et la qualité des données, mais nécessite une maintenance régulière lorsque les catégories métier évoluent.

# Projet-Dev-MethodeCollab
# GestBiblio

Application de gestion de bibliothèque en ligne de commande (Python, stockage JSON).
Projet « Développement et méthodes de collaboration », groupe 4, S5D-IA.

## Lancer le programme

    python main.py

## Lancer les tests

    python -m unittest discover tests

Sous Ubuntu, utiliser `python3`. Aucune bibliothèque externe n'est nécessaire.

## Fonctionnalités

| Module | Fichier | Contenu |
|---|---|---|
| Livres | `livres.py` | Ajouter, lister, rechercher, modifier, supprimer |
| Membres | `membres.py` | Inscrire, modifier, désinscrire, lister |
| Emprunts | `emprunts.py` | Emprunter, rendre, emprunts en cours, rendus, en retard, historique |
| Statistiques | `stats.py` | Livres les plus empruntés, membres les plus actifs, taux d'occupation |
| Stockage | `stockage.py` | Lecture et écriture des fichiers JSON |

## Règles de gestion

- Un emprunt dure 21 jours.
- Un livre est disponible si ses emprunts en cours sont inférieurs à son nombre d'exemplaires.
- Un membre ne peut pas avoir deux fois le même livre en même temps.
- Un livre emprunté ne peut pas être supprimé, ni un membre ayant un emprunt désinscrit.
- Taux d'occupation = emprunts en cours / total des exemplaires.

## Données

Les fichiers `livres.json`, `membres.json` et `emprunts.json` sont créés dans `data/`.
Les dates sont au format AAAA-MM-JJ ; `date_retour` vaut `null` tant que le livre n'est pas rendu.

## Méthode de travail

- Tâches suivies sur [Trello](https://trello.com/b/GdDw6Esl/gestbiblio-groupe4-s5d-ia).
- Une branche par tâche (`type/description`), puis une pull request vers `main`.
- Commits au format `type: description` (`feat`, `fix`, `docs`, `test`).
- Détails dans [la charte d'équipe](docs/charte.md).

## Retour d’expérience : livres et tests des emprunts

**Module Livres (`livres.py`).** Gestion des livres du catalogue et de leurs exemplaires, notamment pour savoir si un exemplaire est disponible ou emprunté. Cette partie sert de base aux emprunts : sans exemplaire disponible, aucun nouvel emprunt n’est enregistré.

**Tests du module Emprunts (`tests/test_emprunts.py`).** 13 tests couvrent les cas principaux :

- emprunt réussi et vérification des dates d’emprunt et de retour prévu ;
- livre ou membre introuvable, aucun exemplaire disponible, même livre emprunté deux fois ;
- retour d’un livre et double retour d’un même emprunt ;
- gestion des retards, qui restent enregistrés après le retour.

Tous les tests passent. Le travail a été poussé sur la branche `test/emprunts` et fusionné dans `main` (PR n° 15).

**Difficulté rencontrée.** Le fichier de test se trouvait d’abord hors du dépôt Git, qui ne le détectait donc pas. Il a fallu le déplacer dans le projet, vérifier que les dossiers `__pycache__` et `data` n’étaient pas commités, puis relancer les tests depuis le bon dossier avant de pousser.

## Équipe

| Membre | GitHub | Module |
|---|---|---|
| GNIMINOU Guillaume | Guillaume-GNIMINOU | Emprunts |
| NDJIKI Nathan | Ebouemnathan4 | Emprunts |
| KARGOUGOU Sidi | sidikargougou3-star | Livres |
| OUALBEOGO Julie | julie466 | Membres |
| KINDA Steve | SteveKinda | Statistiques |

# GestBiblio-Groupe4-S5D-IA

Application en ligne de commande, écrite en Python, qui gère la bibliothèque de l'école : les livres, les membres, les emprunts et les statistiques. Les données sont enregistrées dans des fichiers JSON.

Projet d'équipe du module **Méthodes collaboratives** (2iE, S5, décembre 2026) — Groupe 4, S5D-IA.

**Tableau Trello du projet :** <https://trello.com/b/GdDw6Esl/gestbiblio-groupe4-s5d-ia>

## Sommaire

1. [Fonctionnalités](#fonctionnalités)
2. [Prérequis](#prérequis)
3. [Installation](#installation)
4. [Utilisation](#utilisation)
5. [Structure du projet](#structure-du-projet)
6. [Architecture](#architecture)
7. [Format des données](#format-des-données)
8. [Règles de gestion](#règles-de-gestion)
9. [Référence des modules](#référence-des-modules)
10. [Tests](#tests)
11. [Organisation de l'équipe](#organisation-de-léquipe)
12. [Contribuer](#contribuer)
13. [Limites connues et pistes d'amélioration](#limites-connues-et-pistes-damélioration)

## Fonctionnalités

| Module           | Ce que permet l'application                                                                               |
|------------------|-----------------------------------------------------------------------------------------------------------|
| **Livres**       | Ajouter, modifier, supprimer, lister, rechercher par titre ou par auteur                                  |
| **Membres**      | Inscrire, modifier, désinscrire, lister                                                                   |
| **Emprunts**     | Emprunter (21 jours), rendre, consulter les emprunts en cours, rendus, en retard, et l'historique complet |
| **Statistiques** | Livres les plus empruntés, membres les plus actifs, taux d'occupation                                     |

L'écran d'accueil affiche aussi une synthèse : nombre de livres, de membres, d'emprunts en cours et d'emprunts en retard.

## Prérequis

- Python 3.8 ou plus récent
- Git, pour récupérer le projet

Aucune bibliothèque externe n'est nécessaire : le projet n'utilise que la bibliothèque standard de Python.

## Installation

```bash
git clone https://github.com/Guillaume-GNIMINOU/GestBiblio-Groupe4-S5D-IA.git
cd GestBiblio-Groupe4-S5D-IA
python --version
```

Il n'y a rien d'autre à installer. Sur certains systèmes, la commande s'appelle `python3` au lieu de `python`.

## Utilisation

Lancer l'application depuis la racine du projet :

```bash
python main.py
```

Le menu principal s'affiche :

```text
============================================
              GestBiblio v1.0
============================================
n livre(s) | n membre(s) | n emprunt(s) en cours | n en retard
--------------------------------------------
1. Livres
2. Membres
3. Emprunts
4. Statistiques
0. Quitter
Votre choix :
```

Tape le numéro d'une entrée pour ouvrir le menu du module correspondant, puis suis les questions affichées. La touche de retour de chaque sous-menu te ramène au menu principal. Ctrl+C quitte l'application proprement.

**Scénario type**

1. Dans *Livres*, ajoute un livre : titre, auteur, libellé et nombre d'exemplaires.
2. Dans *Membres*, inscris un membre.
3. Dans *Emprunts*, enregistre l'emprunt avec l'identifiant du membre et celui du livre. La date de retour prévue s'affiche.
4. Au retour du livre, utilise l'option *Rendre*.
5. Dans *Statistiques*, consulte les classements et le taux d'occupation.

**Où sont les données ?** Dans le dossier `data/`, créé automatiquement à la première sauvegarde : `livres.json`, `membres.json` et `emprunts.json`. Ce sont des fichiers texte que l'on peut ouvrir et lire. Pour repartir de zéro, il suffit de supprimer le dossier `data/`.

## Structure du projet

```text
GestBiblio-Groupe4-S5D-IA/
├── main.py            Menu principal
├── stockage.py        Lecture et écriture des fichiers JSON
├── livres.py          Module Livres
├── membres.py         Module Membres
├── emprunts.py        Module Emprunts
├── stats.py           Module Statistiques
├── tests/
│   ├── __init__.py
│   ├── test_stockage.py
│   ├── test_livres.py
│   ├── test_membres.py
│   ├── test_emprunts.py
│   └── test_stats.py
├── docs/
│   └── charte.md      Charte d'équipe
├── data/              Créé à l'exécution (données de l'application)
└── README.md
```

## Architecture

```mermaid
flowchart TD
    main[main.py] --> livres[livres.py]
    main --> membres[membres.py]
    main --> emprunts[emprunts.py]
    main --> stats[stats.py]
    livres --> stockage[stockage.py]
    membres --> stockage
    emprunts --> stockage
    stats --> livres
    stats --> membres
    stats --> emprunts
    stockage --> data[(data/*.json)]
```

Trois principes guident le code :

- **Un seul point d'accès aux données.** Aucun module ne touche directement aux fichiers JSON : tous passent par `stockage.py`.
- **Le même cycle partout :** charger la liste, la modifier, la sauvegarder.
- **La logique est séparée de l'affichage.** Seule la fonction `menu()` de chaque module utilise `print` et `input`. Les autres fonctions prennent des paramètres et renvoient des résultats, ce qui permet de les tester sans interface.

`main.py` ne contient aucune logique métier. Si un module est absent, n'a pas de `menu()` ou plante, l'application affiche un message et revient au menu principal au lieu de s'arrêter.

> **À savoir :** dans `stats.py`, les `import` sont volontairement écrits à l'intérieur des fonctions. Les tests remplacent ainsi les modules `livres`, `membres` et `emprunts` par de faux modules. Ne les déplacez pas en haut du fichier.

## Format des données

Chaque fichier contient une liste de dictionnaires. Les dates sont au format texte `AAAA-MM-JJ`.

**`livres.json`**

| Champ         | Type   | Description                        |
|---------------|------  |------------------------------------|
| `id`          | entier | Identifiant généré automatiquement |
| `titre`       | texte  | Obligatoire                        |
| `auteur`      | texte  | Obligatoire                        |
| `libelle`     | texte  | Catégorie ou description libre     |
| `exemplaires` | entier | Nombre d'exemplaires, zéro ou plus |

**`membres.json`**

| Champ       | Type   | Description                        |
|-------------|--------|------------------------------------|
| `id`        | entier | Identifiant généré automatiquement |
| `nom`       | texte  | Obligatoire                        |
| `prenom`    | texte  |                                    |
| `email`     | texte  |                                    |
| `telephone` | texte  |                                    |

**`emprunts.json`**

| Champ                | Type           | Description                              |
|----------------------|----------------|------------------------------------------|
| `id`                 | entier         | Identifiant généré automatiquement       |
| `livre_id`           | entier         | Identifiant du livre emprunté            |
| `membre_id`          | entier         | Identifiant du membre                    |
| `date_emprunt`       | date           | Jour de l'emprunt                        |
| `date_retour_prevue` | date           | Date d'emprunt + 21 jours                |
| `date_retour`        | date ou `null` | `null` tant que le livre n'est pas rendu |

Exemple :

```json
[
  {
    "id": 1,
    "livre_id": 2,
    "membre_id": 1,
    "date_emprunt": "2026-12-20",
    "date_retour_prevue": "2027-01-10",
    "date_retour": null
  }
]
```

## Règles de gestion

- **Durée d'un emprunt :** 21 jours (constante `DUREE_JOURS` dans `emprunts.py`).
- **Disponibilité :** un livre est disponible tant que le nombre d'emprunts en cours est inférieur à son nombre d'exemplaires. Il n'existe pas de champ « disponible » : la valeur est calculée.
- **Emprunt refusé** si le livre ou le membre n'existe pas, s'il ne reste aucun exemplaire, ou si le membre a déjà ce livre en cours.
- **Suppression d'un livre** refusée tant qu'un emprunt est en cours pour ce livre.
- **Désinscription d'un membre** refusée tant qu'il a un emprunt en cours.
- **Retard :** un emprunt non rendu dont la date de retour prévue est dépassée.
- **Taux d'occupation :** emprunts en cours ÷ nombre total d'exemplaires, affiché en pourcentage. Il vaut 0 s'il n'y a aucun exemplaire.
- **Classements :** les statistiques comptent tous les emprunts, y compris ceux déjà rendus. Un livre supprimé apparaît comme « Livre supprimé », un membre désinscrit comme « Membre désinscrit ».
- **Identifiants :** générés automatiquement (plus grand identifiant existant + 1), jamais saisis à la main.

## Référence des modules

**Conventions communes à tous les modules**

- Ajouter, inscrire, emprunter : renvoient le dictionnaire créé.
- Trouver : renvoie le dictionnaire, ou `None`.
- Modifier, supprimer, désinscrire, rendre : renvoient `True` ou `False`.
- Une saisie invalide lève une `ValueError` avec un message clair.
- Aucun `print` en dehors de `menu()`.

### `stockage.py`

| Fonction                    | Rôle                                                                |
|-----------------------------|---------------------------------------------------------------------|
| `charger(nom)`              | Renvoie la liste du fichier `nom`, ou `[]` s'il n'existe pas encore |
| `sauvegarder(nom, donnees)` | Écrit la liste dans un fichier temporaire, puis remplace l'ancien : 
                               un plantage en cours d'écriture n'abîme pas les données              |
| `prochain_id(donnees)`      | Renvoie un nouvel identifiant                                       |

Les noms valides sont `LIVRES`, `MEMBRES` et `EMPRUNTS` ; tout autre nom lève une `ValueError`.

### `livres.py`

| Fonction                                                  | Rôle                                                               |
|-----------------------------------------------------------|--------------------------------------------------------------------|
| `ajouter_livre(titre, auteur, libelle, exemplaires)`      | Ajoute un livre                                                    |
| `modifier_livre(id, titre, auteur, libelle, exemplaires)` | Modifie un livre                                                   |
| `supprimer_livre(id)`                                     | Supprime un livre (refusé s'il est emprunté)                       |
| `lister_livres()`                                         | Renvoie tous les livres                                            |
| `rechercher_livres(texte)`                                | Recherche dans le titre ou l'auteur, sans tenir compte de la casse |
| `trouver_livre(id)`                                       | Renvoie un livre, ou `None`                                        |
| `menu()`                                                  | Menu interactif                                                    |

### `membres.py`

| Fonction                                             | Rôle                                                    |
|------------------------------------------------------|---------------------------------------------------------|
| `inscrire_membre(nom, prenom, email, telephone)`     | Inscrit un membre                                       |
| `modifier_membre(id, nom, prenom, email, telephone)` | Modifie un membre                                       |
| `desinscrire_membre(id)`                             | Désinscrit un membre (refusé s'il a un emprunt en cours)|
| `lister_membres()`                                   | Renvoie tous les membres                                |
| `trouver_membre(id)`                                 | Renvoie un membre, ou `None`                            |
| `menu()`                                             | Menu interactif                                         |

### `emprunts.py`

| Fonction                         | Rôle                                                 |
|----------------------------------|------------------------------------------------------|
| `emprunter(livre_id, membre_id)` | Enregistre un emprunt daté d'aujourd'hui             |
| `rendre(emprunt_id)`             | Enregistre le retour                                 |
| `lister_emprunts()`              | Historique complet                                   |
| `emprunts_en_cours()`            | Emprunts non rendus                                  |
| `emprunts_rendus()`              | Emprunts rendus                                      |
| `emprunts_en_retard()`           | Emprunts non rendus dont la date prévue est dépassée |
| `jours_de_retard(emprunt)`       | Nombre de jours de retard d'un emprunt               |
| `menu()`                         | Menu interactif                                      |

### `stats.py`

| Fonction                     | Rôle                                                                     |
|------------------------------|--------------------------------------------------------------------------|
| `livres_plus_empruntes(n=5)` | Liste de couples (titre, nombre d'emprunts), du plus grand au plus petit |
| `membres_plus_actifs(n=5)`   | Liste de couples (nom complet, nombre d'emprunts)                        |
| `taux_occupation()`          | Nombre entre 0 et 1                                                      |
| `menu()`                     | Menu interactif                                                          |

## Tests

Pour lancer tous les tests, depuis la racine du projet :

```bash
python -m unittest discover tests
```

Pour lancer les tests d'un seul module :

```bash
python -m unittest tests.test_livres
```

Les tests écrivent dans un dossier temporaire : ils ne modifient jamais le dossier `data/`. Chaque module est testé par un autre membre de l'équipe que son responsable.

## Organisation de l'équipe

| Membre             | Pseudo GitHub        | Module       |
|--------------------|----------------------|--------------|
| GNIMINOU Guillaume | `Guillaume-GNIMINOU` | Emprunts     |
| KARGOUGOU Sidi     | `sidikargougou3-star`| Livres       |
| KINDA Steve        | `SteveKinda`         | Statistiques |
| NDJIKI Nathan      | `Ebouemnathan4`      | Emprunts     |
| OUALBEOGO Julie    | `Julie466`           | Membres      |

Le travail est planifié et suivi sur le [tableau Trello](https://trello.com/b/GdDw6Esl/gestbiblio-groupe4-s5d-ia). Les règles de fonctionnement de l'équipe sont dans la charte : [`docs/charte.md`](docs/charte.md).

Le projet avance en quatre jalons : mise en place, modules de base, intégration, finalisation. Les rôles d'équipe (coordinateur, intégrateur, responsable qualité, documentaliste) tournent à chaque jalon.

## Contribuer

Les règles sont obligatoires :

1. La branche `main` est protégée : toute modification passe par une pull request approuvée par au moins un autre membre.
2. **Une carte Trello = une branche = une pull request.**
3. Les branches s'appellent `type/description`, par exemple `feature/emprunter-livre`.
4. Les messages de commit suivent le format `type: description`, avec les types `feat`, `fix`, `docs` et `test`.
5. Une revue de code commente le code, pas la personne, et propose une solution quand elle signale un problème.

Cycle de travail pour une tâche :

```bash
git switch main
git pull
git switch -c feature/ma-tache
# ... modifier les fichiers, lancer les tests ...
git add fichier_modifie.py
git commit -m "feat: décrire ce qui a été fait"
git push -u origin feature/ma-tache
```

Ensuite, ouvrir la pull request sur GitHub avec le lien de la carte Trello dans la description, l'attacher à la carte avec le Power-Up GitHub, puis déplacer la carte dans « En revue ». La carte passe dans « Terminé » seulement après la fusion.

## Limites connues et pistes d'amélioration

- L'application est conçue pour un seul poste : deux instances lancées en même temps pourraient s'écraser mutuellement les données, car il n'y a pas de verrouillage des fichiers.
- Les fichiers JSON conviennent à une petite bibliothèque. Au-delà de quelques milliers d'entrées, une base de données (SQLite par exemple) serait plus adaptée.
- Il n'y a pas de gestion des utilisateurs, ni de mot de passe pour le bibliothécaire.
- Les retards ne donnent lieu à aucune pénalité, et il n'y a ni réservation, ni prolongation d'emprunt.
- L'interface est uniquement en ligne de commande.

## Contexte

Projet collectif réalisé dans un cadre pédagogique, à l'institut 2iE, pour le module *Méthodes collaboratives* enseigner par M. ZONGO Sylvain.

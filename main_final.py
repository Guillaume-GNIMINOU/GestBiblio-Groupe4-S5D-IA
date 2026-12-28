"""GestBiblio : gestion de la bibliothèque de l'école, en ligne de commande.

Lancer l'application :  python main.py

Ce fichier ne contient aucune logique métier : il affiche le menu principal
et délègue chaque entrée à la fonction menu() du module correspondant
(livres.py, membres.py, emprunts.py, stats.py).
"""

import importlib
from datetime import date

import stockage

VERSION = "1.0"

# (touche, libellé affiché, nom du fichier du module), dans l'ordre du menu.
MODULES = (
    ("1", "Livres", "livres"),
    ("2", "Membres", "membres"),
    ("3", "Emprunts", "emprunts"),
    ("4", "Statistiques", "stats"),
)

LARGEUR = 44


def resume():
    """Renvoie une ligne de synthèse pour l'écran d'accueil.

    Cette fonction ne doit jamais empêcher l'application de démarrer : si les
    données sont illisibles, elle renvoie un message au lieu de planter.
    """
    try:
        aujourdhui = date.today().isoformat()
        en_cours = [e for e in stockage.charger(stockage.EMPRUNTS)
                    if e.get("date_retour") is None]
        # Les dates sont au format AAAA-MM-JJ : la comparaison de textes suffit.
        en_retard = [e for e in en_cours if e["date_retour_prevue"] < aujourdhui]
        return (f"{len(stockage.charger(stockage.LIVRES))} livre(s) | "
                f"{len(stockage.charger(stockage.MEMBRES))} membre(s) | "
                f"{len(en_cours)} emprunt(s) en cours | "
                f"{len(en_retard)} en retard")
    except Exception:
        return "Données illisibles : vérifiez les fichiers du dossier data/."


def afficher_menu():
    print("\n" + "=" * LARGEUR)
    print(f"GestBiblio v{VERSION}".center(LARGEUR))
    print("=" * LARGEUR)
    print(resume())
    print("-" * LARGEUR)
    for touche, libelle, _ in MODULES:
        print(f"{touche}. {libelle}")
    print("0. Quitter")


def ouvrir(libelle, nom_module):
    """Ouvre le menu d'un module, sans jamais faire tomber l'application.

    Un module absent, sans menu() ou en erreur donne un message clair et
    ramène au menu principal.
    """
    try:
        module = importlib.import_module(nom_module)
    except ModuleNotFoundError as erreur:
        if erreur.name != nom_module:
            raise  # un autre module manque : c'est un vrai problème à voir
        print(f"Le module {libelle} ({nom_module}.py) n'est pas encore disponible.")
        return

    menu = getattr(module, "menu", None)
    if not callable(menu):
        print(f"Le module {libelle} n'a pas de fonction menu().")
        return

    try:
        menu()
    except EOFError:
        raise  # fin de la saisie : on laisse main() quitter proprement
    except Exception as erreur:
        print(f"Erreur inattendue dans le module {libelle} : "
              f"{type(erreur).__name__} : {erreur}")


def main():
    actions = {touche: (libelle, nom) for touche, libelle, nom in MODULES}
    try:
        while True:
            afficher_menu()
            choix = input("Votre choix : ").strip()
            if choix == "0":
                break
            if choix in actions:
                ouvrir(*actions[choix])
            else:
                print("Choix invalide : entrez un numéro du menu.")
    except (KeyboardInterrupt, EOFError):
        print()  # Ctrl+C ou fin de la saisie : sortie propre
    print("Au revoir !")


if __name__ == "__main__":
    main()

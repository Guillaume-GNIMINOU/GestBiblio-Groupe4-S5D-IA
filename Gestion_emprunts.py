"""Module Emprunts : prêts, retours, historique et retards."""
from datetime import date, timedelta

from stockage import charger, sauvegarder, prochain_id, LIVRES, MEMBRES, EMPRUNTS

DUREE_JOURS = 21


def _trouver(nom, id):
    return next((x for x in charger(nom) if x["id"] == id), None)


def emprunter(livre_id, membre_id):
    """Enregistre un emprunt daté d'aujourd'hui et le renvoie."""
    if _trouver(MEMBRES, membre_id) is None:
        raise ValueError("Membre introuvable.")
    livre = _trouver(LIVRES, livre_id)
    if livre is None:
        raise ValueError("Livre introuvable.")
    emprunts = charger(EMPRUNTS)
    en_cours = [e for e in emprunts
                if e["livre_id"] == livre_id and e["date_retour"] is None]
    if any(e["membre_id"] == membre_id for e in en_cours):
        raise ValueError("Ce membre a déjà ce livre.")
    if len(en_cours) >= int(livre["exemplaires"]):
        raise ValueError("Aucun exemplaire disponible.")
    aujourdhui = date.today()
    emprunt = {
        "id": prochain_id(emprunts),
        "membre_id": membre_id,
        "livre_id": livre_id,
        "date_emprunt": aujourdhui.isoformat(),
        "date_retour_prevue": (aujourdhui + timedelta(days=DUREE_JOURS)).isoformat(),
        "date_retour": None,
    }
    emprunts.append(emprunt)
    sauvegarder(EMPRUNTS, emprunts)
    return emprunt


def jours_de_retard(emprunt):
    """Retard en jours, pour un emprunt en cours ou déjà rendu."""
    fin = emprunt["date_retour"]
    fin = date.fromisoformat(fin) if fin else date.today()
    prevue = date.fromisoformat(emprunt["date_retour_prevue"])
    return max((fin - prevue).days, 0)


def rendre(emprunt_id):
    """Enregistre le retour. False si l'emprunt est introuvable ou déjà rendu."""
    emprunts = charger(EMPRUNTS)
    for e in emprunts:
        if e["id"] == emprunt_id and e["date_retour"] is None:
            e["date_retour"] = date.today().isoformat()
            sauvegarder(EMPRUNTS, emprunts)
            return True
    return False


def lister_emprunts():
    return charger(EMPRUNTS)


def emprunts_en_cours():
    return [e for e in charger(EMPRUNTS) if e["date_retour"] is None]


def emprunts_rendus():
    return [e for e in charger(EMPRUNTS) if e["date_retour"] is not None]


def emprunts_en_retard():
    return [e for e in emprunts_en_cours() if jours_de_retard(e) > 0]


def _decrire(e):
    """Texte d'une ligne décrivant un emprunt."""
    membre = _trouver(MEMBRES, e["membre_id"])
    livre = _trouver(LIVRES, e["livre_id"])
    qui = f"{membre['nom']} {membre['prenom']}" if membre else "Membre supprimé"
    quoi = livre["titre"] if livre else "Livre supprimé"
    ligne = (f"#{e['id']} | {qui} | {quoi} | emprunté le {e['date_emprunt']}"
             f" | à rendre le {e['date_retour_prevue']}")
    if e["date_retour"]:
        ligne += f" | rendu le {e['date_retour']}"
    retard = jours_de_retard(e)
    if retard:
        ligne += f" | {retard} jour(s) de retard"
    return ligne


def menu():
    listes = {
        "3": emprunts_en_cours,
        "4": emprunts_rendus,
        "5": emprunts_en_retard,
        "6": lister_emprunts,
    }
    while True:
        print("\n--- Emprunts ---")
        print("1. Emprunter\n2. Rendre\n3. En cours\n4. Rendus\n"
              "5. En retard\n6. Historique complet\n0. Retour")
        choix = input("Choix : ").strip()
        try:
            if choix == "1":
                membre_id = int(input("Id du membre : "))
                livre_id = int(input("Id du livre : "))
                e = emprunter(livre_id, membre_id)
                print(f"Emprunt #{e['id']}, à rendre le {e['date_retour_prevue']}.")
            elif choix == "2":
                for e in emprunts_en_cours():
                    print(_decrire(e))
                ok = rendre(int(input("Id de l'emprunt : ")))
                print("Retour enregistré." if ok else
                      "Emprunt introuvable ou déjà rendu.")
            elif choix in listes:
                resultats = listes[choix]()
                if not resultats:
                    print("Aucun emprunt.")
                for e in resultats:
                    print(_decrire(e))
            elif choix == "0":
                return
            else:
                print("Choix invalide.")
        except ValueError as erreur:
            print(f"Erreur : {erreur}")


if __name__ == "__main__":
    menu()

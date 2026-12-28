from collections import Counter


def livres_plus_empruntes(n=5):
    """Renvoie une liste de (titre, nombre d'emprunts), du plus grand au plus petit."""
    import emprunts
    import livres

    titres = {l["id"]: l["titre"] for l in livres.lister_livres()}
    compte = Counter(e["livre_id"] for e in emprunts.lister_emprunts())
    return [(titres.get(i, "Livre supprimé"), total)
            for i, total in compte.most_common(n)]


def membres_plus_actifs(n=5):
    """Renvoie une liste de (nom complet, nombre d'emprunts)."""
    import emprunts
    import membres

    noms = {m["id"]: f"{m['prenom']} {m['nom']}" for m in membres.lister_membres()}
    compte = Counter(e["membre_id"] for e in emprunts.lister_emprunts())
    return [(noms.get(i, "Membre désinscrit"), total)
            for i, total in compte.most_common(n)]


def taux_occupation():
    """Renvoie emprunts en cours / total des exemplaires (entre 0 et 1)."""
    import emprunts
    import livres

    total = sum(l["exemplaires"] for l in livres.lister_livres())
    if total == 0:
        return 0.0
    return len(emprunts.emprunts_en_cours()) / total


def menu():
    """Menu des statistiques."""

    def afficher(classement):
        if not classement:
            print("Aucun emprunt enregistré.")
        for rang, (nom, total) in enumerate(classement, start=1):
            print(f"{rang}. {nom} : {total} emprunt(s)")

    while True:
        print("\n=== Statistiques ===\n1. Livres les plus empruntés"
              "\n2. Membres les plus actifs\n3. Taux d'occupation\n0. Retour")
        choix = input("Votre choix : ").strip()
        if choix == "1":
            afficher(livres_plus_empruntes())
        elif choix == "2":
            afficher(membres_plus_actifs())
        elif choix == "3":
            print(f"Taux d'occupation : {taux_occupation():.0%}")
        elif choix == "0":
            break
        else:
            print("Choix invalide.")

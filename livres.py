"""Gestion des livres de GestBiblio."""

from stockage import charger, sauvegarder, prochain_id, LIVRES, EMPRUNTS

def _verifier(titre, auteur, libelle, exemplaires):
    """Nettoie les champs d'un livre ; lève ValueError s'ils sont invalides."""
    titre, auteur, libelle = titre.strip(), auteur.strip(), libelle.strip()
    exemplaires = str(exemplaires).strip()
    if not titre or not auteur:
        raise ValueError("Le titre et l'auteur sont obligatoires.")
    if not exemplaires.isdecimal():
        raise ValueError("Le nombre d'exemplaires doit être un entier positif ou nul.")
    return titre, auteur, libelle, int(exemplaires)

def _nombre_en_cours(livre_id):
    """Nombre d'emprunts non rendus pour ce livre."""
    return sum(
        1 for e in charger(EMPRUNTS)
        if e["livre_id"] == livre_id
        and e.get("date_retour", e.get("date-retour")) is None
    )

def ajouter_livre(titre, auteur, libelle, exemplaires):
    """Ajoute un livre et renvoie le dictionnaire créé."""
    titre, auteur, libelle, exemplaires = _verifier(titre, auteur, libelle, exemplaires)
    livres = charger(LIVRES)
    livre = {
        "id": prochain_id(livres),
        "titre": titre,
        "auteur": auteur,
        "libelle": libelle,
        "exemplaires": exemplaires,
    }
    livres.append(livre)
    sauvegarder(LIVRES, livres)
    return livre

def modifier_livre(id, titre, auteur, libelle, exemplaires):
    """Modifie un livre. Renvoie False s'il est introuvable."""
    titre, auteur, libelle, exemplaires = _verifier(titre, auteur, libelle, exemplaires)
    livres = charger(LIVRES)
    for livre in livres:
        if livre["id"] == id:
            livre.update(titre=titre, auteur=auteur, libelle=libelle, exemplaires=exemplaires)
            sauvegarder(LIVRES, livres)
            return True
    return False

def supprimer_livre(id):
    """Supprime un livre. Renvoie False s'il est introuvable ou emprunté."""
    livres = charger(LIVRES)
    restants = [livre for livre in livres if livre["id"] != id]
    if len(restants) == len(livres) or _nombre_en_cours(id):
        return False
    sauvegarder(LIVRES, restants)
    return True

def lister_livres():
    """Renvoie la liste de tous les livres."""
    return charger(LIVRES)

def rechercher_livres(texte):
    """Renvoie les livres dont le titre ou l'auteur contient le texte."""
    texte = texte.strip().lower()
    return [
        livre for livre in charger(LIVRES)
        if texte in livre["titre"].lower() or texte in livre["auteur"].lower()
    ]

def trouver_livre(id):
    """Renvoie le livre portant cet id, ou None."""
    for livre in charger(LIVRES):
        if livre["id"] == id:
            return livre
    return None

def menu():
    """Menu de gestion des livres, appelé par main.py."""
    while True:
        print("""
========== GESTION DES LIVRES ==========
1. Ajouter un livre
2. Lister les livres
3. Rechercher un livre
4. Modifier un livre
5. Supprimer un livre
6. Retour
========================================""")
        choix = input("Votre choix : ").strip()
        try:
            if choix == "1":
                livre = ajouter_livre(
                    input("Titre : "),
                    input("Auteur : "),
                    input("Libellé : "),
                    input("Nombre d'exemplaires : "),
                )
                print(f"Livre ajouté avec l'ID {livre['id']}.")
            elif choix in ("2", "3"):
                if choix == "2":
                    resultats = lister_livres()
                else:
                    resultats = rechercher_livres(input("Titre ou auteur : "))
                if not resultats:
                    print("Aucun livre trouvé.")
                for livre in resultats:
                    en_cours = _nombre_en_cours(livre["id"])
                    print(f"""
ID            : {livre['id']}
Titre         : {livre['titre']}
Auteur        : {livre['auteur']}
Libellé       : {livre.get('libelle', '')}
Exemplaires   : {livre['exemplaires']} (empruntés : {en_cours})
Disponibilité : {"Disponible" if en_cours < int(livre['exemplaires']) else "Indisponible"}
----------------------------------------""")
            elif choix == "4":
                livre = trouver_livre(int(input("ID du livre à modifier : ")))
                if livre is None:
                    print("Livre introuvable.")
                    continue
                print("Laissez vide pour garder la valeur actuelle.")
                modifier_livre(
                    livre["id"],
                    input(f"Titre ({livre['titre']}) : ").strip() or livre["titre"],
                    input(f"Auteur ({livre['auteur']}) : ").strip() or livre["auteur"],
                    input(f"Libellé ({livre.get('libelle', '')}) : ").strip() or livre.get('libelle', ''),
                    input(f"Exemplaires ({livre['exemplaires']}) : ").strip() or livre["exemplaires"],
                )
                print("Livre modifié avec succès.")
            elif choix == "5":
                if supprimer_livre(int(input("ID du livre à supprimer : "))):
                    print("Livre supprimé avec succès.")
                else:
                    print("Suppression impossible : livre introuvable ou emprunté.")
            elif choix == "6":
                break
            else:
                print("Choix invalide.")
        except ValueError as erreur:
            print(f"Erreur : {erreur}")

if __name__ == "__main__":
    menu()
"""Module Membres : inscription, modification et désinscription."""
import stockage


def _verifier_texte(valeur, champ):
    valeur = valeur.strip()
    if not valeur:
        raise ValueError(f"Le {champ} est obligatoire.")
    return valeur


def _verifier_telephone(telephone):
    telephone = telephone.strip()
    if not telephone.replace(" ", "").removeprefix("+").isdecimal():
        raise ValueError("Numéro de téléphone invalide.")
    return telephone


def _verifier_email(email, membres, id_ignore=None):
    email = email.strip()
    if "@" not in email:
        raise ValueError("Email invalide.")
    for m in membres:
        if m["id"] != id_ignore and m["email"].lower() == email.lower():
            raise ValueError("Cet email est déjà utilisé.")
    return email


def inscrire_membre(nom, prenom, email, telephone):
    membres = stockage.charger("membres")
    # Les ids présents dans les emprunts ne sont jamais réattribués
    ids = [m["id"] for m in membres]
    ids += [e["membre_id"] for e in stockage.charger("emprunts")]
    membre = {
        "id": max(ids, default=0) + 1,
        "nom": _verifier_texte(nom, "nom"),
        "prenom": _verifier_texte(prenom, "prénom"),
        "email": _verifier_email(email, membres),
        "telephone": _verifier_telephone(telephone),
    }
    membres.append(membre)
    stockage.sauvegarder("membres", membres)
    return membre


def modifier_membre(id, nom=None, prenom=None, email=None, telephone=None):
    membres = stockage.charger("membres")
    for m in membres:
        if m["id"] == id:
            # On vérifie tout avant de modifier le membre
            changements = {}
            if nom is not None:
                changements["nom"] = _verifier_texte(nom, "nom")
            if prenom is not None:
                changements["prenom"] = _verifier_texte(prenom, "prénom")
            if email is not None:
                changements["email"] = _verifier_email(email, membres, id)
            if telephone is not None:
                changements["telephone"] = _verifier_telephone(telephone)
            m.update(changements)
            stockage.sauvegarder("membres", membres)
            return True
    return False


def desinscrire_membre(id):
    for e in stockage.charger("emprunts"):
        if e["membre_id"] == id and e["date_retour"] is None:
            return False
    membres = stockage.charger("membres")
    restants = [m for m in membres if m["id"] != id]
    if len(restants) == len(membres):
        return False
    stockage.sauvegarder("membres", restants)
    return True


def lister_membres():
    return stockage.charger("membres")


def trouver_membre(id):
    return next((m for m in lister_membres() if m["id"] == id), None)


def menu():
    while True:
        print("\n--- Membres ---")
        print("1. Inscrire  2. Modifier  3. Désinscrire  4. Lister  0. Retour")
        choix = input("Choix : ").strip()
        try:
            if choix == "1":
                nouveau = inscrire_membre(input("Nom : "), input("Prénom : "),
                                          input("Email : "), input("Téléphone : "))
                print(f"Membre inscrit avec l'id {nouveau['id']}.")
            elif choix == "2":
                id = int(input("Id : "))
                print("Laissez vide pour ne pas changer.")
                nom = input("Nom : ").strip()
                prenom = input("Prénom : ").strip()
                email = input("Email : ").strip()
                telephone = input("Téléphone : ").strip()
                ok = modifier_membre(id, nom or None, prenom or None,
                                     email or None, telephone or None)
                print("Membre modifié." if ok else "Membre introuvable.")
            elif choix == "3":
                ok = desinscrire_membre(int(input("Id : ")))
                print("Membre désinscrit." if ok else
                      "Impossible : membre introuvable ou emprunt en cours.")
            elif choix == "4":
                for m in lister_membres():
                    print(f"{m['id']} - {m['nom']} {m.get('prenom', '')} "
                          f"({m['email']}, {m.get('telephone', '')})")
            elif choix == "0":
                return
            else:
                print("Choix invalide.")
        except ValueError as erreur:
            print(f"Erreur : {erreur}")

"""Tests du module livres (livres.py).

Lancer : python -m unittest discover tests
Les tests écrivent dans un dossier temporaire, jamais dans data/.
"""

import tempfile
import unittest
from pathlib import Path

import livres
import stockage


def ajouter(titre="Une si longue lettre", auteur="Mariama Bâ", libelle="Roman", exemplaires=2):
    """Ajoute un livre en nommant les paramètres (sans dépendre de leur ordre)."""
    return livres.ajouter_livre(
        titre=titre, auteur=auteur, libelle=libelle, exemplaires=exemplaires
    )


def emprunt(livre_id, rendu=False, membre_id=1, id=1):
    return {"id": id, "livre_id": livre_id, "membre_id": membre_id,
            "date_emprunt": "2026-12-01", "date_retour_prevue": "2026-12-22",
            "date_retour": "2026-12-10" if rendu else None}


class TestLivres(unittest.TestCase):
    def setUp(self):
        self._ancien = stockage.DOSSIER
        self._tmp = tempfile.TemporaryDirectory()
        stockage.DOSSIER = Path(self._tmp.name)

    def tearDown(self):
        stockage.DOSSIER = self._ancien
        self._tmp.cleanup()

    # --- ajouter_livre ---------------------------------------------------
    def test_ajouter_renvoie_le_livre_cree(self):
        livre = ajouter()
        self.assertEqual(livre["titre"], "Une si longue lettre")
        self.assertEqual(livre["auteur"], "Mariama Bâ")
        self.assertEqual(livre["libelle"], "Roman")
        self.assertEqual(livre["exemplaires"], 2)
        self.assertEqual(livre["id"], 1)

    def test_ajouter_a_exactement_les_champs_de_la_convention(self):
        self.assertEqual(
            set(ajouter()), {"id", "titre", "auteur", "libelle", "exemplaires"}
        )

    def test_ajouter_donne_des_identifiants_croissants(self):
        self.assertEqual(ajouter(titre="A")["id"], 1)
        self.assertEqual(ajouter(titre="B")["id"], 2)

    def test_ajouter_enregistre_dans_le_fichier(self):
        ajouter()
        self.assertEqual(len(stockage.charger(stockage.LIVRES)), 1)

    def test_ajouter_nettoie_les_espaces(self):
        livre = ajouter(titre="  La Peste ", auteur=" Albert Camus  ", libelle=" Roman ")
        self.assertEqual(
            (livre["titre"], livre["auteur"], livre["libelle"]),
            ("La Peste", "Albert Camus", "Roman"),
        )

    def test_exemplaires_est_un_entier(self):
        livre = ajouter(exemplaires="3")
        self.assertEqual(livre["exemplaires"], 3)
        self.assertIsInstance(livre["exemplaires"], int)

    def test_zero_exemplaire_est_accepte(self):
        self.assertEqual(ajouter(exemplaires=0)["exemplaires"], 0)

    def test_libelle_vide_est_accepte(self):
        self.assertEqual(ajouter(libelle="")["libelle"], "")

    def test_titre_vide_refuse(self):
        with self.assertRaises(ValueError):
            ajouter(titre="   ")

    def test_auteur_vide_refuse(self):
        with self.assertRaises(ValueError):
            ajouter(auteur="")

    def test_exemplaires_invalides_refuses(self):
        for valeur in ("abc", "-1", "", "2.5"):
            with self.subTest(valeur=valeur):
                with self.assertRaises(ValueError):
                    ajouter(exemplaires=valeur)

    def test_refus_n_enregistre_rien(self):
        with self.assertRaises(ValueError):
            ajouter(titre="")
        self.assertEqual(stockage.charger(stockage.LIVRES), [])

    # --- lister_livres / trouver_livre -----------------------------------
    def test_lister_vide(self):
        self.assertEqual(livres.lister_livres(), [])

    def test_lister_renvoie_tous_les_livres(self):
        ajouter(titre="A")
        ajouter(titre="B")
        self.assertEqual([l["titre"] for l in livres.lister_livres()], ["A", "B"])

    def test_trouver_livre_existant(self):
        livre = ajouter()
        self.assertEqual(livres.trouver_livre(livre["id"]), livre)

    def test_trouver_livre_introuvable_renvoie_none(self):
        self.assertIsNone(livres.trouver_livre(99))

    # --- rechercher_livres -----------------------------------------------
    def test_rechercher_par_titre(self):
        ajouter(titre="L'Étranger", auteur="Albert Camus")
        ajouter(titre="La Peste", auteur="Albert Camus")
        self.assertEqual(len(livres.rechercher_livres("peste")), 1)

    def test_rechercher_par_auteur_sans_tenir_compte_de_la_casse(self):
        ajouter(titre="L'Étranger", auteur="Albert Camus")
        ajouter(titre="Une si longue lettre", auteur="Mariama Bâ")
        self.assertEqual(len(livres.rechercher_livres("CAMUS")), 1)

    def test_rechercher_morceau_de_mot(self):
        ajouter(titre="L'Étranger", auteur="Albert Camus")
        self.assertEqual(len(livres.rechercher_livres("tran")), 1)

    def test_rechercher_sans_resultat(self):
        ajouter()
        self.assertEqual(livres.rechercher_livres("zzz"), [])

    # --- modifier_livre --------------------------------------------------
    def test_modifier_change_tous_les_champs(self):
        livre = ajouter(titre="Ancien", auteur="X", libelle="Roman", exemplaires=1)
        ok = livres.modifier_livre(
            id=livre["id"], titre="Nouveau", auteur="Y", libelle="Essai", exemplaires=5
        )
        self.assertTrue(ok)
        modifie = livres.trouver_livre(livre["id"])
        self.assertEqual(
            (modifie["titre"], modifie["auteur"], modifie["libelle"], modifie["exemplaires"]),
            ("Nouveau", "Y", "Essai", 5),
        )

    def test_modifier_garde_l_identifiant(self):
        livre = ajouter()
        livres.modifier_livre(
            id=livre["id"], titre="T", auteur="A", libelle="", exemplaires=1
        )
        self.assertEqual(livres.trouver_livre(livre["id"])["id"], livre["id"])

    def test_modifier_n_affecte_pas_les_autres_livres(self):
        a = ajouter(titre="A")
        b = ajouter(titre="B")
        livres.modifier_livre(id=a["id"], titre="A2", auteur="X", libelle="", exemplaires=1)
        self.assertEqual(livres.trouver_livre(b["id"])["titre"], "B")

    def test_modifier_livre_introuvable_renvoie_false(self):
        self.assertFalse(
            livres.modifier_livre(id=99, titre="T", auteur="A", libelle="", exemplaires=1)
        )

    def test_modifier_avec_titre_vide_refuse(self):
        livre = ajouter()
        with self.assertRaises(ValueError):
            livres.modifier_livre(
                id=livre["id"], titre="", auteur="A", libelle="", exemplaires=1
            )

    # --- supprimer_livre -------------------------------------------------
    def test_supprimer_livre(self):
        livre = ajouter()
        self.assertTrue(livres.supprimer_livre(livre["id"]))
        self.assertIsNone(livres.trouver_livre(livre["id"]))

    def test_supprimer_ne_touche_pas_aux_autres(self):
        a = ajouter(titre="A")
        b = ajouter(titre="B")
        livres.supprimer_livre(a["id"])
        self.assertEqual([l["id"] for l in livres.lister_livres()], [b["id"]])

    def test_supprimer_livre_introuvable_renvoie_false(self):
        self.assertFalse(livres.supprimer_livre(99))

    def test_supprimer_refuse_si_emprunt_en_cours(self):
        livre = ajouter()
        stockage.sauvegarder(stockage.EMPRUNTS, [emprunt(livre["id"])])
        self.assertFalse(livres.supprimer_livre(livre["id"]))
        self.assertIsNotNone(livres.trouver_livre(livre["id"]))

    def test_supprimer_accepte_si_emprunt_rendu(self):
        livre = ajouter()
        stockage.sauvegarder(stockage.EMPRUNTS, [emprunt(livre["id"], rendu=True)])
        self.assertTrue(livres.supprimer_livre(livre["id"]))

    def test_supprimer_accepte_si_emprunt_d_un_autre_livre(self):
        livre = ajouter()
        stockage.sauvegarder(stockage.EMPRUNTS, [emprunt(livre["id"] + 1)])
        self.assertTrue(livres.supprimer_livre(livre["id"]))


if __name__ == "__main__":
    unittest.main()

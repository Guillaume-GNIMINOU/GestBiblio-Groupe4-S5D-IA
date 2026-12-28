"""Tests unitaires du module Emprunts.

Les données sont gardées en mémoire : les vrais fichiers ne sont pas modifiés.
"""
import copy
import unittest
from datetime import date, timedelta
from unittest.mock import patch

import emprunts as emp


class BaseEmprunts(unittest.TestCase):
    """Prépare avant chaque test : 2 livres, 3 membres, aucun emprunt."""

    def setUp(self):
        self.donnees = {
            emp.LIVRES: [
                {"id": 1, "titre": "Python", "exemplaires": 2},
                {"id": 2, "titre": "Algorithmique", "exemplaires": 1},
            ],
            emp.MEMBRES: [
                {"id": 1, "nom": "Ouedraogo", "prenom": "Awa"},
                {"id": 2, "nom": "Traore", "prenom": "Ali"},
                {"id": 3, "nom": "Sawadogo", "prenom": "Issa"},
            ],
            emp.EMPRUNTS: [],
        }
        # Remplacement temporaire, annulé automatiquement après chaque test
        for nom, faux in (("charger", self._charger),
                          ("sauvegarder", self._sauvegarder)):
            remplacement = patch.object(emp, nom, faux)
            remplacement.start()
            self.addCleanup(remplacement.stop)

    def _charger(self, nom):
        return copy.deepcopy(self.donnees[nom])

    def _sauvegarder(self, nom, liste):
        self.donnees[nom] = copy.deepcopy(liste)


class TestEmprunter(BaseEmprunts):

    def test_emprunt_enregistre(self):
        e = emp.emprunter(1, 1)
        self.assertEqual(emp.lister_emprunts(), [e])
        self.assertEqual((e["livre_id"], e["membre_id"]), (1, 1))
        self.assertIsNone(e["date_retour"])

    def test_dates(self):
        e = emp.emprunter(1, 1)
        self.assertEqual(e["date_emprunt"], date.today().isoformat())
        self.assertEqual(e["date_retour_prevue"],
                         (date.today() + timedelta(days=21)).isoformat())

    def test_membre_introuvable(self):
        with self.assertRaisesRegex(ValueError, "Membre introuvable"):
            emp.emprunter(1, 99)
        self.assertEqual(emp.lister_emprunts(), [])

    def test_livre_introuvable(self):
        with self.assertRaisesRegex(ValueError, "Livre introuvable"):
            emp.emprunter(99, 1)
        self.assertEqual(emp.lister_emprunts(), [])

    def test_meme_livre_deux_fois(self):
        emp.emprunter(1, 1)
        with self.assertRaisesRegex(ValueError, "a déjà ce livre"):
            emp.emprunter(1, 1)
        self.assertEqual(len(emp.lister_emprunts()), 1)

    def test_aucun_exemplaire_disponible(self):
        emp.emprunter(1, 1)
        emp.emprunter(1, 2)
        with self.assertRaisesRegex(ValueError, "Aucun exemplaire"):
            emp.emprunter(1, 3)
        self.assertEqual(len(emp.lister_emprunts()), 2)


class TestRendre(BaseEmprunts):

    def test_retour(self):
        e = emp.emprunter(1, 1)
        self.assertTrue(emp.rendre(e["id"]))
        self.assertEqual(emp.emprunts_en_cours(), [])
        self.assertEqual(len(emp.emprunts_rendus()), 1)

    def test_rendre_deux_fois(self):
        e = emp.emprunter(1, 1)
        emp.rendre(e["id"])
        self.assertFalse(emp.rendre(e["id"]))

    def test_emprunt_introuvable(self):
        self.assertFalse(emp.rendre(999))

    def test_exemplaire_de_nouveau_disponible(self):
        e = emp.emprunter(2, 1)
        emp.rendre(e["id"])
        self.assertEqual(emp.emprunter(2, 2)["membre_id"], 2)


class TestRetards(BaseEmprunts):

    def _emprunt_prevu_il_y_a(self, jours):
        emp.emprunter(2, 1)
        prevue = date.today() - timedelta(days=jours)
        self.donnees[emp.EMPRUNTS][0]["date_retour_prevue"] = prevue.isoformat()
        return emp.lister_emprunts()[0]

    def test_pas_de_retard_le_jour_prevu(self):
        e = self._emprunt_prevu_il_y_a(0)
        self.assertEqual(emp.jours_de_retard(e), 0)
        self.assertEqual(emp.emprunts_en_retard(), [])

    def test_emprunt_en_retard(self):
        e = self._emprunt_prevu_il_y_a(5)
        self.assertEqual(emp.jours_de_retard(e), 5)
        self.assertEqual(emp.emprunts_en_retard(), [e])

    def test_retard_garde_apres_retour(self):
        e = self._emprunt_prevu_il_y_a(5)
        emp.rendre(e["id"])
        self.assertEqual(emp.emprunts_en_retard(), [])
        self.assertEqual(emp.jours_de_retard(emp.lister_emprunts()[0]), 5)


if __name__ == "__main__":
    unittest.main()

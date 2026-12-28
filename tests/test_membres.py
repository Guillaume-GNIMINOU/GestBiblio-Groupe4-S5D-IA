import tempfile
import unittest
from pathlib import Path

import membres
import stockage


class TestMembres(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.addCleanup(setattr, stockage, "DOSSIER", stockage.DOSSIER)
        stockage.DOSSIER = Path(dossier.name)
        self.awa = membres.inscrire_membre("Test", "Awa", "awa@test.com", "70000000")

    def test_inscrire_et_trouver(self):
        self.assertEqual(membres.lister_membres(), [self.awa])
        self.assertEqual(membres.trouver_membre(self.awa["id"]), self.awa)
        self.assertIsNone(membres.trouver_membre(999))

    def test_saisies_invalides(self):
        cas = [
            (" ", "B", "b@test.com", "70000000"),
            ("A", "", "b@test.com", "70000000"),
            ("A", "B", "btest.com", "70000000"),
            ("A", "B", "AWA@test.com", "70000000"),
            ("A", "B", "b@test.com", "abc"),
        ]
        for valeurs in cas:
            with self.subTest(valeurs=valeurs), self.assertRaises(ValueError):
                membres.inscrire_membre(*valeurs)

    def test_modifier(self):
        self.assertTrue(membres.modifier_membre(self.awa["id"], nom="Nouveau"))
        self.assertEqual(membres.trouver_membre(self.awa["id"])["nom"], "Nouveau")
        self.assertFalse(membres.modifier_membre(999, nom="Z"))

    def test_desinscrire(self):
        self.assertTrue(membres.desinscrire_membre(self.awa["id"]))
        self.assertFalse(membres.desinscrire_membre(self.awa["id"]))

    def test_desinscrire_avec_emprunt_en_cours(self):
        stockage.sauvegarder("emprunts", [
            {"id": 1, "livre_id": 1, "membre_id": self.awa["id"], "date_retour": None}
        ])
        self.assertFalse(membres.desinscrire_membre(self.awa["id"]))


if __name__ == "__main__":
    unittest.main()

import sys
import unittest
from types import SimpleNamespace as Faux
from unittest.mock import patch

import stats

LIVRES = [{"id": 1, "titre": "Python", "exemplaires": 3},
          {"id": 2, "titre": "Java", "exemplaires": 2}]
MEMBRES = [{"id": 1, "prenom": "Awa", "nom": "Traore"},
           {"id": 2, "prenom": "Issa", "nom": "Sawadogo"}]
PAIRES = [(1, 1), (1, 1), (1, 1), (2, 2), (2, 2), (99, 99)]
EMPRUNTS = [{"livre_id": l, "membre_id": m} for l, m in PAIRES]


class TestStats(unittest.TestCase):

    def preparer(self, livres, membres, emprunts, en_cours):
        """Installe de faux modules, retirés automatiquement après le test."""
        faux = patch.dict(sys.modules, {
            "livres": Faux(lister_livres=lambda: livres),
            "membres": Faux(lister_membres=lambda: membres),
            "emprunts": Faux(lister_emprunts=lambda: emprunts,
                             emprunts_en_cours=lambda: en_cours),
        })
        faux.start()
        self.addCleanup(faux.stop)

    def test_classements_et_taux(self):
        self.preparer(LIVRES, MEMBRES, EMPRUNTS, EMPRUNTS[:2])
        self.assertEqual(stats.livres_plus_empruntes(),
                         [("Python", 3), ("Java", 2), ("Livre supprimé", 1)])
        self.assertEqual(stats.membres_plus_actifs(),
                         [("Awa Traore", 3), ("Issa Sawadogo", 2),
                          ("Membre désinscrit", 1)])
        self.assertEqual(stats.livres_plus_empruntes(1), [("Python", 3)])
        self.assertAlmostEqual(stats.taux_occupation(), 0.4)

    def test_sans_donnees(self):
        self.preparer([], [], [], [])
        self.assertEqual(stats.livres_plus_empruntes(), [])
        self.assertEqual(stats.membres_plus_actifs(), [])
        self.assertEqual(stats.taux_occupation(), 0.0)


if __name__ == "__main__":
    unittest.main()

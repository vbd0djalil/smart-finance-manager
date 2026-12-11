import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from analytics import budget_status, detect_anomalies, forecast_next_month, month_summary
from categorizer import Categorizer
from database import Database


class TestFinance(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp.close()
        self.db = Database(self.tmp.name)

    def tearDown(self):
        self.db.conn.close()
        os.unlink(self.tmp.name)

    def test_summary(self):
        self.db.add_transaction(1000, "revenu", "Salaire", "", "2026-01-05")
        self.db.add_transaction(250, "depense", "Transport", "", "2026-01-10")
        s = month_summary(self.db, "2026-01")
        self.assertEqual(s["solde"], 750)
        self.assertAlmostEqual(s["taux_epargne"], 75.0)

    def test_budget(self):
        self.db.set_budget("Transport", 100)
        self.db.add_transaction(120, "depense", "Transport", "", "2026-01-10")
        self.assertEqual(budget_status(self.db, "2026-01")[0]["niveau"], "DEPASSE")

    def test_categorizer(self):
        self.assertEqual(Categorizer(self.db).suggest("Pizza avec amis"), "Restaurant")

    def test_learning(self):
        for _ in range(2):
            self.db.add_transaction(10, "depense", "Loisirs", "abonnement truc", "2026-01-01")
        self.assertEqual(Categorizer(self.db).suggest("abonnement truc"), "Loisirs")

    def test_anomaly(self):
        for a in [20, 22, 21, 19, 20, 21, 20, 22, 19, 20, 500]:
            self.db.add_transaction(a, "depense", "Alimentation", "x", "2026-01-10")
        self.assertEqual(len(detect_anomalies(self.db)), 1)

    def test_forecast(self):
        for i, v in enumerate([100, 200, 300], start=1):
            self.db.add_transaction(v, "depense", "A", "", f"2026-0{i}-10")
        self.assertAlmostEqual(forecast_next_month(self.db), 400, places=3)


if __name__ == "__main__":
    unittest.main()
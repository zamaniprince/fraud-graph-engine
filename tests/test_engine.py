import tempfile
import unittest
from pathlib import Path
from risk_engine.engine import FraudRiskEngine
from risk_engine.storage import SQLiteStore


class EngineTests(unittest.TestCase):
    def sample(self):
        e = FraudRiskEngine()
        for eid, kind in [("a1","account"),("a2","account"),("a3","account"),
                          ("d1","device"),("d2","device")]:
            e.add_entity(eid, kind)
        e.add_relationship("a1","d1","USES_DEVICE")
        e.add_relationship("a2","d1","USES_DEVICE")
        e.add_relationship("a3","d1","USES_DEVICE")
        e.add_relationship("a1","d2","USES_DEVICE")
        return e

    def test_shared_device_group_is_deterministic(self):
        groups = self.sample().shared_device_groups()
        self.assertEqual(groups[0]["accounts"], ["a1","a2","a3"])
        self.assertEqual(groups[0]["devices"], ["d1","d2"])

    def test_shared_device_risk_is_explained(self):
        result = self.sample().analyze_account("a1")
        self.assertGreaterEqual(result["risk_score"], 20)
        self.assertEqual(result["signals"][0]["code"], "SHARED_DEVICE_CLUSTER")
        self.assertIn("not proof", result["disclaimer"])

    def test_unknown_endpoint_rejected(self):
        e = FraudRiskEngine()
        with self.assertRaises(ValueError):
            e.add_relationship("missing","also-missing","TRANSFERRED_TO")

    def test_entity_type_conflict_rejected(self):
        e = FraudRiskEngine()
        e.add_entity("x","account")
        with self.assertRaises(ValueError):
            e.add_entity("x","device")

    def test_sqlite_round_trip(self):
        e = self.sample()
        with tempfile.TemporaryDirectory() as tmp:
            store = SQLiteStore(str(Path(tmp) / "test.db"))
            store.save(e)
            restored = store.load()
            self.assertEqual(restored.summary()["entity_count"], 5)
            self.assertEqual(restored.shared_device_groups(), e.shared_device_groups())


if __name__ == "__main__":
    unittest.main()

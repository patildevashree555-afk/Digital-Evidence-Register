import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from storage import JSONStorage, StorageError
from services import EvidenceService, sha256_file

class EvidenceRegisterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.storage = JSONStorage(self.root / "register.json")
        self.service = EvidenceService(self.storage)
        self.sample = self.root / "sample.txt"
        self.sample.write_text("Sample evidence for testing.", encoding="utf-8")
        self.service.register_case("CASE-001", "2026-12-11T10:00:00+05:30",
                                   "Test Department", "Test case")

    def tearDown(self):
        self.temp.cleanup()

    def test_register_evidence_and_sha256(self):
        item = self.service.register_evidence("EVD-001", "CASE-001", self.sample)
        self.assertEqual(item.sha256, sha256_file(self.sample))
        self.assertEqual(item.file_size, self.sample.stat().st_size)

    def test_duplicate_case_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.service.register_case("CASE-001", "2026-12-11T10:00:00+05:30",
                                       "Person", "Duplicate")

    def test_unknown_case_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown Case"):
            self.service.register_evidence("EVD-002", "CASE-999", self.sample)

    def test_missing_evidence_file(self):
        with self.assertRaises(FileNotFoundError):
            self.service.register_evidence("EVD-003", "CASE-001", self.root / "missing.bin")

    def test_custody_events_are_append_only(self):
        self.service.register_evidence("EVD-001", "CASE-001", self.sample)
        first = self.service.record_custody("EVD-001", "Officer A", "Officer B",
                                            "Initial handover")
        second = self.service.record_custody("EVD-001", "Officer B", "Examiner C",
                                             "Examination")
        report = self.service.custody_report("EVD-001")
        self.assertEqual(len(report["custody_events"]), 2)
        self.assertEqual(report["custody_events"][0]["event_id"], first.event_id)
        self.assertEqual(report["custody_events"][1]["event_id"], second.event_id)

    def test_invalid_datetime_rejected(self):
        with self.assertRaisesRegex(ValueError, "ISO format"):
            self.service.register_case("CASE-002", "not-a-date", "Person", "Description")

    def test_malformed_json_reported(self):
        self.storage.path.write_text("{broken json", encoding="utf-8")
        with self.assertRaisesRegex(StorageError, "Malformed JSON"):
            self.storage.load()

    def test_hash_changes_when_file_changes(self):
        before = sha256_file(self.sample)
        self.sample.write_text("Changed evidence content.", encoding="utf-8")
        after = sha256_file(self.sample)
        self.assertNotEqual(before, after)

if __name__ == "__main__":
    unittest.main()

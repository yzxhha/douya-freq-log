"""本地 JSON 存储的标准库单元测试。"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "源代码" / "主程序"))

from storage import JsonLogStorage, StorageError


def sample_entry(identifier="test-entry"):
    return {
        "id": identifier,
        "frequency_mhz": 145.5,
        "timestamp": "2026-12-29T19:30:00",
        "signal_strength": 4,
        "callsign": "BG7豆芽",
        "notes": "收到清晰的中文呼叫",
        "location": "杭州",
        "mode": "FM",
    }


class JsonLogStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "nested" / "logs.json"
        self.storage = JsonLogStorage(self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_missing_file_loads_empty_list(self):
        self.assertEqual(self.storage.load(), [])

    def test_save_and_load_preserve_chinese(self):
        entry = sample_entry()
        self.storage.save([entry])
        self.assertEqual(self.storage.load(), [entry])
        self.assertIn("豆芽", self.path.read_text(encoding="utf-8"))

    def test_import_validates_and_rejects_bad_signal_strength(self):
        imported = Path(self.temp.name) / "import.json"
        payload = {"app": "douya-freq-log", "schema_version": 1, "entries": [sample_entry()]}
        imported.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(JsonLogStorage.read_import_file(imported), [sample_entry()])
        payload["entries"][0]["signal_strength"] = 6
        imported.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        with self.assertRaises(StorageError):
            JsonLogStorage.read_import_file(imported)

    def test_invalid_save_does_not_replace_existing_data(self):
        original = sample_entry()
        self.storage.save([original])
        invalid = sample_entry("invalid-entry")
        invalid["frequency_mhz"] = float("nan")
        with self.assertRaises(StorageError):
            self.storage.save([invalid])
        self.assertEqual(self.storage.load(), [original])

    def test_corrupt_json_is_reported(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text("{", encoding="utf-8")
        with self.assertRaises(StorageError):
            self.storage.load()

    def test_duplicate_ids_are_rejected(self):
        with self.assertRaises(StorageError):
            self.storage.save([sample_entry(), sample_entry()])


if __name__ == "__main__":
    unittest.main()

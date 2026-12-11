"""JSON persistence. Custody events are appended, never replaced by an update."""
import json
from pathlib import Path

INITIAL_DATA = {"cases": [], "evidence": [], "custody_events": []}

class StorageError(Exception):
    """Raised when register data cannot safely be read or written."""

class JSONStorage:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            self.save(INITIAL_DATA)
            return {key: [] for key in INITIAL_DATA}
        try:
            raw = self.path.read_text(encoding="utf-8")
            if not raw.strip():
                raise StorageError("Data file is empty; restore a valid backup before continuing.")
            data = json.loads(raw)
            if not isinstance(data, dict) or any(
                key not in data or not isinstance(data[key], list) for key in INITIAL_DATA
            ):
                raise StorageError("Malformed register: expected cases, evidence and custody_events lists.")
            return data
        except json.JSONDecodeError as exc:
            raise StorageError(f"Malformed JSON at line {exc.lineno}, column {exc.colno}.") from None
        except OSError as exc:
            raise StorageError(f"Cannot read data file: {exc}") from None

    def save(self, data):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp_path = self.path.with_suffix(self.path.suffix + ".tmp")
            temp_path.write_text(json.dumps(data, indent=4), encoding="utf-8")
            temp_path.replace(self.path)
        except OSError as exc:
            raise StorageError(f"Cannot write data file: {exc}") from None

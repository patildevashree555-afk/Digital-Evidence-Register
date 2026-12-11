"""Application rules for cases, evidence and custody events."""
import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path
from models import CaseRecord, EvidenceRecord, CustodyEvent
from storage import StorageError

def now_iso():
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")

def sha256_file(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Evidence file not found: {path}")
    try:
        with path.open("rb") as file_obj:
            return hashlib.file_digest(file_obj, "sha256").hexdigest()
    except PermissionError:
        raise PermissionError(f"No permission to read evidence file: {path}") from None
    except OSError as exc:
        raise OSError(f"Could not read evidence file: {exc}") from None

class EvidenceService:
    def __init__(self, storage):
        self.storage = storage

    def register_case(self, case_id, received_at, submitted_by, description):
        data = self.storage.load()
        if any(item["case_id"] == case_id.strip() for item in data["cases"]):
            raise ValueError("Duplicate Case ID. Use a unique ID.")
        case = CaseRecord(case_id, received_at, submitted_by, description)
        data["cases"].append(case.to_dict())
        self.storage.save(data)
        return case

    def register_evidence(self, evidence_id, case_id, file_path):
        data = self.storage.load()
        if not any(item["case_id"] == case_id for item in data["cases"]):
            raise ValueError(f"Unknown Case ID: {case_id}")
        if any(item["evidence_id"] == evidence_id.strip() for item in data["evidence"]):
            raise ValueError("Duplicate Evidence ID. Use a unique ID.")
        path = Path(file_path)
        digest = sha256_file(path)
        record = EvidenceRecord(
            evidence_id, case_id, path.name, path.stat().st_size, digest, now_iso()
        )
        data["evidence"].append(record.to_dict())
        self.storage.save(data)
        return record

    def record_custody(self, evidence_id, giver, receiver, purpose, timestamp=None):
        data = self.storage.load()
        if not any(item["evidence_id"] == evidence_id for item in data["evidence"]):
            raise ValueError(f"Unknown Evidence ID: {evidence_id}")
        event = CustodyEvent(
            "EVT-" + uuid.uuid4().hex[:8].upper(),
            evidence_id, giver, receiver, timestamp or now_iso(), purpose
        )
        # Append only: existing events are retained unchanged.
        data["custody_events"].append(event.to_dict())
        self.storage.save(data)
        return event

    def search(self, query):
        data = self.storage.load()
        query = query.strip().casefold()
        if not query:
            raise ValueError("Search value cannot be empty.")
        cases = [c for c in data["cases"] if query in c["case_id"].casefold()]
        evidence = [e for e in data["evidence"] if query in e["evidence_id"].casefold()
                    or query in e["case_id"].casefold()]
        return {"cases": cases, "evidence": evidence}

    def custody_report(self, evidence_id):
        data = self.storage.load()
        evidence = next((e for e in data["evidence"] if e["evidence_id"] == evidence_id), None)
        if evidence is None:
            raise ValueError(f"Unknown Evidence ID: {evidence_id}")
        events = [event for event in data["custody_events"]
                  if event["evidence_id"] == evidence_id]
        return {"evidence": evidence, "custody_events": events}

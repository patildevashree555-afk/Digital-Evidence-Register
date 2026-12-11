"""Data models for the digital evidence register."""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any

def validate_text(value: str, field: str) -> str:
    value = str(value).strip()
    if not value:
        raise ValueError(f"{field} cannot be empty.")
    return value

def validate_datetime(value: str, field: str = "Timestamp") -> str:
    try:
        parsed = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field} must be a valid ISO format date/time.") from None
    if parsed.tzinfo is None:
        raise ValueError(f"{field} must include a timezone offset.")
    return parsed.isoformat(timespec="seconds")

@dataclass
class CaseRecord:
    case_id: str
    received_at: str
    submitted_by: str
    description: str

    def __post_init__(self):
        self.case_id = validate_text(self.case_id, "Case ID")
        self.received_at = validate_datetime(self.received_at, "Received date/time")
        self.submitted_by = validate_text(self.submitted_by, "Submitting person")
        self.description = validate_text(self.description, "Description")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class EvidenceRecord:
    evidence_id: str
    case_id: str
    original_filename: str
    file_size: int
    sha256: str
    registered_at: str

    def __post_init__(self):
        for field in ("evidence_id", "case_id", "original_filename", "sha256"):
            setattr(self, field, validate_text(getattr(self, field), field.replace("_", " ").title()))
        if not isinstance(self.file_size, int) or self.file_size < 0:
            raise ValueError("File size must be a non-negative integer.")
        self.registered_at = validate_datetime(self.registered_at, "Registered date/time")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class CustodyEvent:
    event_id: str
    evidence_id: str
    giver: str
    receiver: str
    timestamp: str
    purpose: str

    def __post_init__(self):
        for field in ("event_id", "evidence_id", "giver", "receiver", "purpose"):
            setattr(self, field, validate_text(getattr(self, field), field.replace("_", " ").title()))
        self.timestamp = validate_datetime(self.timestamp)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

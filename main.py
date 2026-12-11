"""Command-line interface for the Digital Evidence Intake Register."""
from pathlib import Path
import json
from models import CaseRecord
from storage import JSONStorage, StorageError
from services import EvidenceService

BASE = Path(__file__).resolve().parents[1]
DATA_FILE = BASE / "data" / "register.json"
SAMPLE_EVIDENCE = BASE / "data" / "evidence_files" / "sample_note.txt"
REPORT_FILE = BASE / "reports" / "custody_report.json"

def show_menu():
    print("\\n=== DIGITAL EVIDENCE INTAKE & CUSTODY REGISTER ===")
    print("1. Register a case")
    print("2. Register evidence file")
    print("3. Record custody transfer")
    print("4. Search case/evidence")
    print("5. Generate custody report")
    print("6. Verify evidence file hash")
    print("0. Exit")

def register_case(service):
    case_id = input("Case ID: ")
    received = input("Received date/time (e.g. 2026-12-11T10:00:00+05:30): ")
    person = input("Submitting person/department: ")
    description = input("Brief description: ")
    print("Registered:", service.register_case(case_id, received, person, description))

def register_evidence(service):
    evidence_id = input("Evidence ID: ")
    case_id = input("Linked Case ID: ")
    path = input("Evidence file path (Enter for sample file): ").strip() or str(SAMPLE_EVIDENCE)
    print("Registered:", service.register_evidence(evidence_id, case_id, path))

def record_transfer(service):
    evidence_id = input("Evidence ID: ")
    giver = input("Giver: ")
    receiver = input("Receiver: ")
    purpose = input("Purpose: ")
    print("Recorded:", service.record_custody(evidence_id, giver, receiver, purpose))

def search_records(service):
    result = service.search(input("Enter Case ID or Evidence ID: "))
    print(json.dumps(result, indent=4))

def make_report(service):
    report = service.custody_report(input("Evidence ID: "))
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text(json.dumps(report, indent=4), encoding="utf-8")
    print(f"Report saved to: {REPORT_FILE}")

def verify_hash(service):
    evidence_id = input("Evidence ID: ")
    data = service.storage.load()
    record = next((e for e in data["evidence"] if e["evidence_id"] == evidence_id), None)
    if record is None:
        raise ValueError(f"Unknown Evidence ID: {evidence_id}")
    file_path = BASE / "data" / "evidence_files" / record["original_filename"]
    from services import sha256_file
    current = sha256_file(file_path)
    print("Original SHA-256:", record["sha256"])
    print("Current  SHA-256:", current)
    print("RESULT:", "MATCH - no content difference detected" if current == record["sha256"]
          else "MISMATCH - file content may have changed")

def main():
    service = EvidenceService(JSONStorage(DATA_FILE))
    actions = {
        "1": register_case, "2": register_evidence, "3": record_transfer,
        "4": search_records, "5": make_report, "6": verify_hash
    }
    while True:
        show_menu()
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Exiting register. Goodbye!")
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid menu option. Choose 0 to 6.")
            continue
        try:
            action(service)
        except (ValueError, OSError, StorageError) as exc:
            print("ERROR:", exc)

if __name__ == "__main__":
    main()

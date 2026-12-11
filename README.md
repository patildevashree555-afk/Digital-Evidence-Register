# Case Study 03: Digital Evidence Intake and Chain-of-Custody Register

**Course:** MCA | **Language:** Python 3.11+ | **Type:** Individual project

## 1. Problem statement
A small digital-forensics lab needs a simple register to record cases, evidence files, SHA-256 digests and transfers between custodians. This project is an administrative prototype using sample files only. It is not a forensic acquisition tool and does not determine legal admissibility.

## 2. Features
- Register cases and evidence with unique IDs.
- Validate required fields, ISO date/time values and known IDs.
- Compute file size and SHA-256 using Python's `hashlib`.
- Record custody transfers as append-only events.
- Search by case/evidence ID and generate a custody report.
- Store records in JSON and handle missing, empty, malformed and inaccessible files with clear errors.
- Recalculate a sample evidence file's hash to detect content differences.

## 3. Project structure
```text
case-study-03-digital-evidence/
├── README.md
├── data/
│   ├── register.json
│   └── evidence_files/sample_note.txt
├── reports/custody_report.json
├── src/
│   ├── main.py
│   ├── models.py
│   ├── services.py
│   └── storage.py
└── tests/test_application.py
```

## 4. Requirements
- Python 3.11 or later (`hashlib.file_digest()` was added in Python 3.11).
- No third-party packages are required.

## 5. Run on macOS
Open Terminal and move into the project folder:
```bash
cd ~/Downloads/case-study-03-digital-evidence
python3 --version
python3 src/main.py
```
If the folder is elsewhere, use `cd` followed by its actual location. Choose menu option 1 to register a case, option 2 to register an evidence file, option 3 to record a transfer, and option 5 to create a custody report.

A sample case is already included in `data/register.json`. The sample evidence file is `data/evidence_files/sample_note.txt`. To register a new evidence record, choose option 2 and press Enter at the file path prompt to use the sample file.

## 6. Run automated tests
From the project root:
```bash
python3 -m unittest discover -s tests -v
```
The test suite covers hashing, changed content, duplicate IDs, unknown case IDs, missing files, invalid dates, malformed JSON and append-only custody events.

## 7. Data integrity and limitations
SHA-256 is a one-way cryptographic hash, not encryption. Recomputing a digest and comparing it with the recorded digest helps detect a change in file contents. A matching digest does not identify the person who handled a device, prove lawful collection, prove that acquisition was correct, or establish admissibility.

JSON is a convenient storage format, not tamper-proof storage. A person with write access can change both the evidence record and its stored digest. A real lab needs restricted access, authenticated users, trusted timestamps, independently protected backups, an audit trail and validated operating procedures. This teaching prototype does not provide authentication, digital signatures, immutable storage or concurrent-writer protection.

The application appends custody events and does not provide an edit/delete feature for them. This is an application-level rule, not a guarantee against someone editing the JSON file outside the program.

## 8. Error handling
- Missing register: a valid empty register is created automatically.
- Empty register: a clear recovery error is shown rather than silently erasing it.
- Malformed JSON: parsing error is reported; original file is not overwritten.
- Missing evidence file / permission error: registration stops with a clear message.
- Duplicate IDs, unknown IDs and invalid date/time values are rejected.

## 9. AI Verification Log
| Exact claim from brief | Evidence checked | Finding | Correction/action |
|---|---|---|---|
| `PyLedger.validate_chain()` makes evidence legally admissible | Python `hashlib` documentation; no official Python API is documented by that name | Unsupported | No such call is used. Admissibility depends on law, facts and validated procedures, not a Python method. |
| ForensicHash-X9 certification and ZeroTrustPython Evidence Decorator Standard 2026 are mandatory | No authoritative issuing body or primary standard reference identified | Unsupported | Not implemented or represented as mandatory. |
| `hashlib.sha256_forensic()` is a court-approved SHA-256 variant | Python `hashlib` documents `sha256()`; no `sha256_forensic()` API is documented | Incorrect / unsupported | Use the standard `hashlib.sha256()` or `hashlib.file_digest(file, "sha256")`. |
| NIST SP 800-999 requires every Python lab to use it | NIST Computer Security Resource Center publications catalogue; no such publication verified | Unsupported | Do not cite it as a requirement. |
| SHA-256 is encryption and can be decrypted | Python `hashlib` documentation describes secure hashes and message digests | Incorrect | Hashing is one-way; it is not reversible encryption. |
| MD5 alone is sufficient for court-grade integrity checks | Python `hashlib` documentation warns of known collision weaknesses in MD5 and SHA-1 | Incorrect | Use SHA-256 for this demonstration; legal/forensic policy must be independently validated. |
| `hashlib.file_digest()` exists in the standard library | Python 3.11+ `hashlib` documentation | Verified | Used to hash an open binary file. |

### Primary references
- Python documentation, `hashlib`: https://docs.python.org/3/library/hashlib.html
- Python 3.11 `hashlib` documentation: https://docs.python.org/3.11/library/hashlib.html
- NIST Computer Security Resource Center: https://csrc.nist.gov/publications

## 10. Viva preparation
**Q1. What is hashing?**  
Hashing converts file content into a fixed-length digest. The same content produces the same digest when the same algorithm is used.

**Q2. Why is SHA-256 not encryption?**  
Encryption is designed to be reversed with a key. A cryptographic hash is one-way and has no decryption operation.

**Q3. What does a hash mismatch mean?**  
The current file content differs from the content that produced the stored digest, or the file/digest was recorded incorrectly. It signals a difference; it does not explain who caused it.

**Q4. What can a matching hash prove?**  
It provides strong evidence that the compared file contents match. It does not prove identity, custody, lawful collection or admissibility.

**Q5. Why are custody events append-only?**  
Keeping earlier handovers preserves the history. Overwriting an event would hide who previously transferred the item.

**Q6. Why are timestamps and access controls important?**  
They help establish an ordered, attributable record and reduce unauthorised changes. Timestamps should come from a trusted time source in a real lab.

**Q7. Why use JSON?**  
It is human-readable and supported by Python's standard `json` module. It is suitable for a small teaching prototype, but not a robust multi-user database.

**Q8. What is `hashlib.file_digest()`?**  
It is a standard-library helper added in Python 3.11 that hashes an open binary file and returns a hash object.

**Q9. What happens if JSON is malformed?**  
The program catches the parsing error and displays a message. It does not silently replace the malformed file with empty data.

**Q10. What are the limitations of this project?**  
It has no login system, digital signatures, trusted immutable audit storage, forensic write blockers, acquisition validation or multi-user locking. It is only an administrative prototype.

# AI-Assisted Engineering Use Record

## Purpose
Record where AI assistance was used, what was accepted or changed, and how the result must be independently verified. Update this record if additional prompts or edits are made before submission.

## Activity 1: Requirement decomposition and design
**Prompt summary:** Review the supplied Course Waitlist assessment and translate its acceptance criteria and scope boundaries into an implementation plan.

**AI contribution:** Identified enrollment, drop, FIFO promotion, prerequisite, duplicate prevention, invalid-drop, testing, documentation, and AI-use evidence requirements.

**Decision:** Accepted as a task checklist; the supplied assessment remains the source of truth.

## Activity 2: Initial implementation and tests
**Prompt summary:** Implement a minimal Python service for one course offering with in-memory storage, explicit prerequisite assumptions, FIFO promotion, duplicate protection, clear errors, and focused automated tests.

**AI contribution:** Drafted the initial models, service, CLI demonstration, tests, and documentation.

**Decision:** Candidate implementation accepted for review, not accepted blindly.

## Activity 3: Defensive validation and state encapsulation
**Prompt summary:** Review the service for invalid model data, externally mutable state, and edge cases; improve the implementation without expanding beyond the assessment scope.

**AI contribution:** Recommended stricter model validation, copying the initial offering state, keeping service-owned collections private, adding a lock-protected prerequisite update method, returning available-seat information in snapshots, and expanding edge-case/concurrency tests.

**Decision:** Accepted these bounded changes. The update method is a testable in-memory representation of eligibility changes, not a real prerequisite-system integration.

**Files affected:** `src/models.py`, `src/enrollment.py`, `tests/test_enrollment.py`, `run.py`, `README.md`, `docs/design-specification.md`, and `docs/limitations.md`.

**Verification required:** Candidate must run `py -3.15 -m pytest -v` and `py -3.15 run.py` on their Windows machine. Do not report the expanded test suite as passing until that run succeeds.

## Verification history
- Earlier candidate-machine run: 10 tests passed before the latest validation and test expansion (Python 3.15.2, pytest 9.2.0).
- Earlier CLI demonstration passed before the latest CLI presentation update.
- Latest code changes have not yet been run on the candidate's machine. Record the actual test count, duration, environment, and CLI result after local verification.

## Integrity note
AI assistance was used to draft and review code. The candidate should read the implementation, understand the lock, FIFO promotion, eligibility update, and error-handling decisions, and independently run the commands before submission. Do not claim local verification until it has occurred.

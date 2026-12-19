# AI-Assisted Engineering Use Record

## Purpose
Record where AI assistance was used, what was accepted or changed, and how the result must be independently verified. This record is intentionally candid and should be updated if additional tools or prompts are used before submission.

## Activity 1: Requirement decomposition and design
**Prompt summary:** Review the supplied Charles Schwab Course Waitlist assessment and translate its acceptance criteria and scope boundaries into an implementation plan.

**AI contribution:** Identified the required enrollment, drop, FIFO promotion, prerequisite, duplicate prevention, invalid-drop, testing, documentation, and AI-use evidence requirements.

**Decision:** Accepted as the task checklist; the supplied assessment remains the source of truth.

**Verification:** Cross-check the checklist against the assessment PDF's acceptance criteria and deliverables before submission.

## Activity 2: Initial implementation and tests
**Prompt summary:** Implement a minimal Python service for one course offering with in-memory storage, explicit prerequisite assumptions, FIFO promotion, duplicate protection, clear errors, and focused automated tests.

**AI contribution:** Drafted the initial models, service, CLI demonstration, tests, and documentation in this repository.

**Decision:** Candidate implementation accepted for review, not accepted blindly.

**Verification required/performed:** Execute `python -m pytest -v`, inspect the implementation against each acceptance criterion, run `python run.py`, and review the concurrency test. Record the actual command output and any changes below before submitting.

## Verification log
- Test command executed: `python -m pytest -v`
- Result in the current working environment: **10 tests passed** (0.09 seconds).
- CLI command executed: `python run.py`
- Result: exited successfully and demonstrated two enrollments, two waitlist entries, and FIFO promotion of L3 after L1 dropped.
- Concurrency check: a 20-thread enrollment test against capacity 3 passed; exactly 3 learners enrolled and 17 were waitlisted.
- Reviewer changes/rejections: This is an AI-generated first implementation. The candidate must review the source and be prepared to explain the locking, FIFO, prerequisite, and error-handling decisions. Any further edits and re-runs must be recorded here before submission.

## Environment note
The tests were run with Python 3.13.5 and pytest 9.0.2 in the assistant's working environment. Re-run the documented commands on the candidate's machine before submission and update this record if results differ.

## Activity 3: Defensive input validation review
**Prompt summary:** Review the constructor for invalid learner definitions that could silently corrupt the learner lookup map.

**AI contribution:** Identified that duplicate learner IDs would be silently overwritten when the input iterable was converted to a dictionary, and that blank IDs were not rejected at construction time.

**Decision:** Accepted a small defensive improvement: validate each learner ID as a non-empty string and reject duplicate IDs before creating the lookup map.

**Files informed:** `src/enrollment.py`, `tests/test_enrollment.py`, and `docs/design-specification.md`.

**Verification status:** Added two focused tests for duplicate and blank learner IDs. These new tests have been committed but must still be run on the candidate's Windows machine. The previously reported 10-test run was successful before this additional change; do not report the expanded suite as passing until re-run.

## Candidate-machine verification (2026-12-19)
- Environment: Windows (win32), Python 3.15.2, pytest 9.2.0.
- Commands executed before the defensive validation change: `py -3.15 -m pytest -v` and `py -3.15 run.py`.
- Test result before the new tests: **10 passed in 0.18 seconds** (also repeated as 10 passed in 0.09 seconds).
- CLI result: successful; L1 and L2 enrolled, L3 and L4 waitlisted, and L3 was promoted after L1 dropped. Final enrolled list: L2/L3; waitlist: L4.
- Evidence: candidate supplied terminal screenshots showing dependency installation, test results, and CLI output. Retain these screenshots with the assessment.

## Integrity note
Do not claim that AI-generated code was independently verified until the commands above have actually been run. Add any further prompts, tool usage, accepted edits, rejected suggestions, and file impacts before sharing this record with the employer.

# AI-Assisted Engineering Use Record

## Purpose
This record describes how AI assistance was used during the bounded course waitlist assessment, what suggestions were accepted, which files were affected, and what verification was performed. It is intended to support transparent review; it does not replace the candidate's responsibility to understand and explain the submitted work.

## Activity 1: Requirement decomposition and design
**Prompt summary:** Review the supplied Course Waitlist assessment and translate its acceptance criteria and scope boundaries into an implementation plan.

**AI contribution:** Helped identify enrollment, drop, FIFO promotion, prerequisite eligibility, duplicate prevention, invalid-drop behavior, test coverage, documentation, and AI-use evidence requirements.

**Decision:** Accepted as a task checklist. The supplied assessment brief remained the source of truth.

## Activity 2: Initial implementation and tests
**Prompt summary:** Implement a minimal Python service for one course offering with in-memory storage, prerequisite checks, FIFO promotion, duplicate protection, clear errors, and focused automated tests.

**AI contribution:** Drafted the initial data models, enrollment service, CLI demonstration, automated tests, and supporting documentation.

**Decision:** The candidate reviewed the generated implementation and used it as the basis for the submitted prototype. AI-generated suggestions were not treated as automatically correct.

## Activity 3: Defensive validation and state encapsulation
**Prompt summary:** Review the service for invalid model data, externally mutable state, and edge cases without expanding beyond the assessment scope.

**AI contribution:** Recommended stricter model validation, copying the initial offering state, private service-owned collections, a lock-protected prerequisite update method, available-seat information in snapshots, and additional edge-case and concurrency tests.

**Decision:** Accepted these bounded changes. The prerequisite update method is an in-memory simulation of eligibility changes, not a real prerequisite-system integration.

**Files affected:** `src/models.py`, `src/enrollment.py`, `tests/test_enrollment.py`, `run.py`, `README.md`, `docs/design-specification.md`, and `docs/limitations.md`.

## Activity 4: Additional concurrency coverage
**Prompt summary:** Improve one area of the implementation evidence by testing concurrent drops and waitlist promotion.

**AI contribution:** Added a test that starts two drop operations concurrently and verifies that two waitlisted learners are promoted, the waitlist is empty, no seats are lost, and capacity is not exceeded.

**Decision:** Accepted the test as an additional concurrency check. It supplements, but does not replace, broader stress testing or production database concurrency controls.

**Files affected:** `tests/test_enrollment.py`.

## Activity 5: Documentation and future roadmap
**Prompt summary:** Document limitations, future performance tuning, and possible future business features without implementing them in the current assessment.

**AI contribution:** Drafted future options covering persistent storage, indexed waitlists, transaction and locking strategy, APIs, observability, load testing, and institution-approved eligibility or reservation policies.

**Decision:** Accepted as a clearly labelled future roadmap only. Age, gender, SC/ST, and other category-based policies are not implemented. Any such policy would require a legitimate institutional requirement, legal/compliance review, privacy safeguards, and transparent allocation rules.

**Files affected:** `docs/limitations.md` and `docs/self-assessment-rubric.md`.

## Verification performed by the candidate
The candidate ran the following commands locally on Windows PowerShell using Python 3.15.2 and pytest 9.2.0:

- `py -3.15 -m pytest -v` — **19 passed**, 0 failed, reported duration **0.17 seconds**.
- `py -3.15 run.py` — completed successfully. The demonstration enrolled L1 and L2, waitlisted L3 and L4, then promoted L3 after L1 dropped; L4 remained waitlisted.

The GitHub Actions workflow named **Python tests** also completed successfully. The latest observed run after the future-roadmap documentation commit was run **#5**, with conclusion **success**.

## Accepted, edited, and excluded suggestions
- **Accepted:** Core service structure, validation, FIFO waitlist promotion, defensive snapshots, process-local locking, focused tests, and supporting documentation.
- **Edited/refined:** Eligibility changes were explicitly described as an in-memory simulation. Ineligible waitlisted learners are skipped and removed at promotion time, and this policy is documented.
- **Accepted as future work only:** Database persistence, API and identity integration, performance tuning, monitoring, and institution-approved reservation/eligibility policies.
- **Excluded from current implementation:** Frontend, course catalog, payments, identity integrations, multi-term registration, deployment, database introduction, and protected-characteristic-based allocation features. These remain outside the bounded assessment scope.

## Candidate responsibility and integrity note
AI assistance was used to draft, review, and improve parts of the code and documentation. The candidate ran the local verification commands and should be prepared to explain the data model, service invariants, FIFO promotion, prerequisite checks, lock usage, error handling, and test scenarios independently. The candidate should verify that this record accurately represents their own understanding and the work they are willing to discuss.

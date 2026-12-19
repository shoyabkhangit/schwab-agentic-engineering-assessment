# Charles Schwab Agentic Engineering Assessment
## Course Waitlist Management

A bounded Python service implementing enrollment, dropping, prerequisite validation, and FIFO waitlist promotion for one course offering.

## Scope
- Enroll a learner if prerequisites are met and capacity remains.
- Add an eligible learner to the waitlist when the course is full.
- Prevent duplicate enrollment and duplicate waitlist entries.
- Drop an enrolled learner and promote the earliest eligible waitlisted learner.
- Skip and remove a waitlisted learner if their prerequisite eligibility is no longer valid at promotion time.
- Return clear errors for unknown learners, invalid requests, and repeated drops.

This is intentionally a small service/CLI prototype with an in-memory store. It does not include a frontend, database, identity integration, payments, course catalog, or deployment.

## Design assumptions
1. Each learner is identified by a stable, non-empty `learner_id`.
2. `prerequisites_met` is the prerequisite decision supplied to the service.
3. A learner who does not meet prerequisites cannot enroll or join the waitlist.
4. Eligibility is checked again at promotion time. If an existing waitlisted learner is now ineligible, they are skipped and removed; the next eligible learner is considered.
5. A learner can be enrolled or waitlisted only once.
6. The service uses a process-local `RLock` to make each operation atomic within this single-process in-memory prototype. A production multi-instance service would require transactional persistence or a distributed coordination strategy.

## Project structure
```text
src/       Domain models and enrollment service
tests/     Focused automated tests
docs/      Design, AI-use, and limitations records
run.py     CLI demonstration
```

## Setup
Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

python -m pip install -r requirements.txt
```

## Run the demonstration
```bash
python run.py
```

## Run tests
```bash
python -m pytest -v
```

## Acceptance-criteria coverage
| Requirement | Test |
|---|---|
| Enrollment with available capacity | `test_enroll_when_capacity_available` |
| Waitlist when full | `test_eligible_learner_waitlists_when_course_full` |
| Duplicate prevention | `test_duplicate_enrollment_is_rejected_without_duplicate_records` |
| FIFO promotion | `test_drop_promotes_earliest_waitlisted_learner_fifo` |
| Prerequisite failure | `test_prerequisite_failure_prevents_enrollment_and_waitlisting` |
| Ineligible candidate skipped | `test_ineligible_waitlisted_candidate_is_skipped_at_promotion` |
| Invalid/repeated drops | `test_invalid_and_repeated_drops_do_not_corrupt_state` |
| Concurrent capacity protection | `test_concurrent_enrollments_never_exceed_capacity` |

## Assessment deliverables
- Runnable source code
- Focused automated tests
- Design specification: [`docs/design-specification.md`](docs/design-specification.md)
- AI use and verification record: [`docs/ai-usage-record.md`](docs/ai-usage-record.md)
- Limitations and follow-up risks: [`docs/limitations.md`](docs/limitations.md)

## Status
This repository is a candidate implementation for the assessment. Run the commands above in the target environment and review the AI-use record before submission. Do not treat the project as verified until the test suite has been executed successfully.

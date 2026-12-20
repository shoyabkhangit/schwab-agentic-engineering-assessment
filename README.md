# Charles Schwab Agentic Engineering Assessment
## Course Waitlist Management

A bounded Python service implementing enrollment, dropping, prerequisite validation, and FIFO waitlist promotion for one course offering.

## Scope
- Enroll an eligible learner if capacity remains.
- Add an eligible learner to the waitlist when the course is full.
- Prevent duplicate enrollment and waitlist entries.
- Drop an enrolled learner and promote the earliest eligible waitlisted learner.
- Re-check prerequisite eligibility at promotion; skip and remove ineligible candidates.
- Reject invalid input and invalid state without silently corrupting the service.
- Protect state transitions with a process-local lock.

This is intentionally a small service/CLI prototype with an in-memory store. It does not include a frontend, database, identity integration, payments, course catalog, or deployment.

## Project structure
```text
src/       Validated domain models and enrollment service
tests/     Automated acceptance and edge-case tests
docs/      Design, AI-use, and limitations records
run.py     Readable CLI demonstration
.github/   Automated test workflow
```

## Setup (Windows PowerShell)
Use the Python launcher if the `python` command is not available:

```powershell
py -3.15 -m pip install -r requirements.txt
py -3.15 -m pytest -v
py -3.15 run.py
```

For another Python version, replace `3.15` with the installed version. Python 3.10+ is recommended.

## Setup (macOS/Linux)
```bash
python3 -m pip install -r requirements.txt
python3 -m pytest -v
python3 run.py
```

## Key design decisions
1. One learner can be enrolled or waitlisted only once.
2. Learners must meet prerequisites to enroll or waitlist.
3. Waitlist promotion follows FIFO order, re-checking eligibility at promotion time.
4. An ineligible waitlisted learner is removed and skipped.
5. A lock protects each state transition within one Python process.
6. The service returns a defensive snapshot including available seats.

## Assessment deliverables
- Runnable source code and focused automated tests
- Design specification: [`docs/design-specification.md`](docs/design-specification.md)
- AI use and verification record: [`docs/ai-usage-record.md`](docs/ai-usage-record.md)
- Limitations and follow-up risks: [`docs/limitations.md`](docs/limitations.md)

Additional planning and review documents:
- Future enhancements and performance roadmap: [`docs/limitations.md`](docs/limitations.md)
- Candidate self-assessment rubric (not an official Schwab score): [`docs/self-assessment-rubric.md`](docs/self-assessment-rubric.md)

The candidate must run the test suite locally and retain the actual output as verification evidence before submission.

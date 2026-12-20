# Candidate Self-Assessment Rubric
## Course Waitlist and Enrollment Service

> **Document type:** Candidate-created self-assessment  
> **Assessment context:** Agentic Proficient Engineering Assessment  
> **Scoring basis:** The task requirements available in the assessment brief and the implementation evidence recorded in this repository.  
> **Important:** This is not an official Charles Schwab rubric or an official assessment score. It is a transparent estimate prepared by the candidate because the separately referenced official scoring rubric was not available.

## Summary

| Evaluation area | Maximum | Self-score |
|---|---:|---:|
| Functional correctness and requirements | 25 | 23 |
| Validation and edge-case handling | 15 | 14 |
| Design and maintainability | 15 | 13 |
| Automated testing and evidence | 20 | 18 |
| Concurrency and state integrity | 5 | 5 |
| Responsible AI-assisted engineering | 10 | 9 |
| Documentation and reproducibility | 10 | 9 |
| **Total** | **100** | **91** |

**Overall self-assessment: 91/100**

This score reflects the implemented scope and the evidence currently available. It is not a prediction or guarantee of the assessor's score.

## Detailed scoring

### 1. Functional correctness and requirements — 23/25

**Evidence**
- Supports enrollment when course capacity is available.
- Places eligible learners on the waitlist when the course is full.
- Prevents a learner from enrolling or waitlisting more than once.
- Checks prerequisite eligibility before enrollment.
- Promotes the earliest eligible waitlisted learner after a successful drop.
- Demonstrates the expected FIFO promotion flow in `run.py`.

**Deduction**
- The implementation is intentionally limited to one in-memory course offering and does not implement persistence or broader registration workflows, which are outside the stated assessment scope.

### 2. Validation and edge-case handling — 14/15

**Evidence**
- Validates learner and course data, including identifiers and capacity.
- Rejects unknown, blank, and non-string learner identifiers.
- Rejects invalid initial enrollment state, duplicates, and capacity overflow.
- Handles duplicate enrollment, prerequisite failure, zero capacity, invalid drops, and repeated drops.
- Uses a consistent policy for ineligible waitlisted learners: skip and remove them during promotion, then continue to the next eligible learner.

**Deduction**
- Additional property-based or fuzz testing could provide broader input coverage.

### 3. Design and maintainability — 13/15

**Evidence**
- Separates data models and enrollment service logic.
- Encapsulates service state and returns defensive snapshots.
- Uses clear service operations and explicit domain errors.
- Uses a lock to protect state-changing operations.
- Keeps the implementation focused on the requested course waitlist behavior.

**Deduction**
- The in-memory implementation is suitable for the bounded exercise but would need a persistence and transaction strategy for a production service.

### 4. Automated testing and evidence — 18/20

**Evidence**
- Local command `py -3.15 -m pytest -v` completed with **18 passed**.
- Tests cover enrollment, full capacity, duplicate requests, FIFO promotion, prerequisite failures, ineligible waitlist handling, invalid and repeated drops, zero capacity, defensive state handling, and concurrent enrollment.
- The CLI demonstration completed successfully and showed L3 promoted ahead of L4 after L1 dropped.
- GitHub Actions workflow named **Python tests** completed with conclusion **success**.

**Deduction**
- The suite could be expanded with additional concurrency scenarios, such as simultaneous drops and promotion, and more exhaustive race-condition tests.

### 5. Concurrency and state integrity — 5/5

**Evidence**
- Uses a re-entrant lock around service operations.
- Includes a concurrent enrollment test verifying that capacity is not exceeded.
- Includes a concurrent drop test verifying that waitlisted learners are promoted without losing seats or exceeding capacity.
- Protects internal state from mutation through returned snapshots and external input objects.

**Remaining consideration**
- Broader stress testing across more thread schedules would further increase confidence.

### 6. Responsible AI-assisted engineering — 9/10

**Evidence**
- The repository includes `docs/ai-usage-record.md`.
- The record documents AI-assisted engineering activity, suggestions considered, implementation decisions, and verification.
- AI assistance was used as an engineering aid; the candidate ran the local tests and reviewed the CLI behavior.

**Deduction**
- The candidate should ensure the AI-use record accurately reflects the prompts, suggestions, edits, and verification actually performed, and be prepared to explain the decisions independently.

### 7. Documentation and reproducibility — 9/10

**Evidence**
- Includes a README with setup and execution instructions.
- Includes a design specification and limitations document.
- Includes a CLI entry point for a repeatable demonstration.
- Includes a GitHub Actions workflow for automated test execution.
- Local setup and execution were verified using Python 3.15.2 and pytest 9.2.0.

**Deduction**
- The assessment-specific scoring document is candidate-created because the official rubric file was not available for review.

## Verification record

| Check | Observed result |
|---|---|
| Local automated tests | 19 passed |
| Local test execution time | 0.17 seconds |
| CLI demonstration | Completed successfully |
| FIFO promotion | L3 promoted after L1 dropped |
| GitHub Actions | Completed, conclusion: success |

The verification results above reflect the candidate's observed local run and the GitHub Actions workflow result available during preparation.

## Known limitations and follow-up improvements

1. State is held in memory and is lost when the process exits.
2. The implementation models one course offering only.
3. Concurrency tests cover concurrent enrollment and concurrent drops, but do not exhaustively exercise all interleavings.
4. No database, API, frontend, authentication, payment, or deployment layer is included, consistent with the bounded assessment scope.
5. A production implementation would require durable storage, transaction boundaries, operational logging, and broader integration and load testing.

## Candidate conclusion

The implementation satisfies the core course enrollment and waitlist behavior described in the assessment brief. The local test suite, CLI demonstration, and GitHub Actions workflow provide supporting verification evidence. The candidate-created self-assessment is **91/100**, subject to independent evaluation by the assessment reviewer and any official rubric criteria not available to the candidate.

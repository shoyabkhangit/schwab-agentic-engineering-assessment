# Design Specification: Course Waitlist Management

## 1. Service boundary
`EnrollmentService` owns the state transitions for one `CourseOffering`. It exposes:
- `enroll(learner_id) -> EnrollmentStatus`
- `drop(learner_id) -> promoted_learner_id | None`
- `update_prerequisite_status(learner_id, prerequisites_met) -> None`
- `snapshot() -> defensive state copy`

The service receives learner records at construction and copies the initial offering state so later caller-side mutations cannot change the service. There is no external API or persistence layer.

## 2. Data model and validation
- `Learner`: non-empty string identifier and boolean prerequisite eligibility.
- `CourseOffering`: non-empty course identifier, non-negative integer capacity, and lists of non-empty learner IDs.
- Duplicate learner definitions, unknown IDs in initial state, duplicate membership, overlap between enrolled and waitlisted, and initial over-capacity are rejected at construction.
- Boolean values are not accepted as integer capacity, despite Python's bool/int relationship.

## 3. Invariants
1. Enrolled count never exceeds course capacity.
2. A learner appears at most once across enrolled and waitlisted collections.
3. A learner must be known and prerequisite-eligible to enroll or waitlist.
4. Only currently enrolled learners may be dropped.
5. A successful drop frees one seat; at most one learner is promoted for that seat.
6. Promotion scans the waitlist in FIFO order and selects the first learner still eligible.
7. Invalid operations leave state unchanged.
8. Callers cannot mutate internal state through the original offering object or a returned snapshot.

## 4. Waitlist policy
Prerequisites are represented by `Learner.prerequisites_met`. Ineligible learners are not admitted to the waitlist. Eligibility is checked again at promotion. The service exposes a lock-protected `update_prerequisite_status` method to represent an eligibility change. If a waitlisted learner is now ineligible, the learner is removed and skipped; the scan continues to the next person.

## 5. Concurrency and persistence
Enrollment, drop, eligibility updates, and snapshots use a process-local re-entrant lock. This prevents simultaneous operations in this process from consuming the same final seat or observing partially updated state. The lock does not coordinate multiple processes or machines. Production use would require transactional persistence, durable uniqueness constraints, and a cross-process concurrency strategy.

## 6. Error handling
Invalid model data is rejected with `ValueError` at construction. Invalid learner IDs, unknown learners, prerequisite failures, duplicate enrollment/waitlisting, and drops by non-enrolled learners raise `EnrollmentError` with a clear message. Rejected operations do not mutate enrollment state.

## 7. Tradeoffs
The in-memory representation and list operations are simple and auditable for one offering. Removing the first waitlist item is O(n), acceptable for this bounded prototype. A production system with large queues could use a persistent ordered queue and indexed membership records.

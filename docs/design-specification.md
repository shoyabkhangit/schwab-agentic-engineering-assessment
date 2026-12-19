# Design Specification: Course Waitlist Management

## 1. Service boundary
`EnrollmentService` owns the state transitions for one `CourseOffering`. It exposes:
- `enroll(learner_id) -> EnrollmentStatus`
- `drop(learner_id) -> promoted_learner_id | None`
- `snapshot() -> defensive state copy`

The service receives a collection of `Learner` records at construction. The prototype has no external API or persistence layer.

## 2. Data model
- `Learner`: stable identifier and a prerequisite eligibility flag.
- `CourseOffering`: course identifier, non-negative capacity, ordered enrolled learner IDs, and ordered waitlist learner IDs.
- `EnrollmentStatus`: `enrolled` or `waitlisted`.

## 3. Invariants
1. Enrolled count never exceeds course capacity.
2. A learner appears at most once across both enrolled and waitlisted collections.
3. A learner must be known and prerequisite-eligible to enroll or waitlist.
4. Only currently enrolled learners may be dropped.
5. A successful drop frees one seat; at most one learner is promoted for that seat.
6. Promotion scans the waitlist in FIFO order and selects the first learner still eligible.
7. Invalid operations leave state unchanged.

## 4. Waitlist policy
Prerequisites are represented by `Learner.prerequisites_met`. Ineligible learners are not admitted to the waitlist. Eligibility is checked again at promotion. If a waitlisted learner becomes ineligible after joining, the learner is removed and skipped; the scan continues to the next person. This policy is deterministic and applied consistently.

## 5. Concurrency and persistence
All state-changing operations and snapshots use a process-local re-entrant lock. This prevents two threads in this process from simultaneously consuming the same final seat or corrupting the in-memory lists. The lock does not coordinate multiple processes or machines. A production implementation should use a transactional database operation, row-level locking or an equivalent compare-and-update strategy, plus durable unique constraints for learner/course membership.

## 6. Error handling
Invalid learner IDs, unknown learners, prerequisite failures, duplicate enrollment/waitlisting, and drops by non-enrolled learners raise `EnrollmentError` with a clear message. Constructor validation rejects invalid initial capacity/state.

## 7. Tradeoffs
The in-memory representation and list operations are simple and auditable for one offering. Waitlist removal from the front is O(n), which is acceptable for a small bounded prototype. A production system with large queues could use a persistent ordered queue and indexed membership records.

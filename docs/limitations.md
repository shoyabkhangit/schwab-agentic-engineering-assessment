# Limitations and Follow-up Risks

1. **In-memory state:** All state is lost when the process exits. Production use requires durable storage.
2. **Single-process locking:** `RLock` protects threads in one process only. Multi-process or distributed deployments need database transactions/locking or another coordination mechanism.
3. **Simplified prerequisites:** A boolean flag stands in for a real prerequisite evaluation service.
4. **One course offering:** The implementation intentionally supports one offering per service instance.
5. **No authentication/authorization:** The prototype assumes trusted callers and does not identify the acting learner.
6. **No persistence-level idempotency:** Duplicate requests are rejected within the current in-memory state, but durable idempotency across restarts requires persistence.
7. **Waitlist policy:** Ineligible waitlisted candidates are skipped and removed when promotion is attempted. A business may instead require retaining them or notifying them; that policy is outside this prototype.
8. **Operational concerns:** Logging, metrics, audit history, API transport, and deployment are not included because they are outside the assessment scope.
9. **Eligibility updates are local:** The new update method is an in-memory simulation, not an integration with an authoritative prerequisite system.

## Future enhancements (not implemented in this assessment)

The following ideas are a forward-looking backlog only. They are **not part of the current implementation or assessment scope** and must not be interpreted as existing features.

### 1. Expanded learner eligibility and access policies
- Add optional learner attributes such as age band or other eligibility data only where there is a documented, legitimate business or regulatory requirement.
- Support policy-driven eligibility rules for age-restricted offerings, with clear minimum/maximum age checks, validation, and appropriate handling of date-of-birth data.
- If an institution is required to implement gender-based access, women-focused seats, or legally mandated category-based reservation (including SC/ST or other applicable categories in India), design these as configurable, institution-approved allocation policies rather than hard-coded assumptions.
- Require legal, compliance, and institutional policy review before introducing any protected-characteristic-based rule. Do not infer a learner's gender, caste, or category. Collect only the minimum information required, restrict access, define retention/deletion rules, and provide transparent eligibility and appeal/override processes.
- Keep general eligibility (such as prerequisites) separate from seat-allocation policies, and document precedence when multiple rules apply.

### 2. Reservation and seat-allocation capabilities
- Support configurable seat pools or quotas when explicitly required by an institution's approved policy.
- Define how unused reserved seats are released, when waitlists merge, and how FIFO ordering works within and across pools.
- Provide clear learner-facing status and reason codes without exposing other learners' sensitive information.
- Add administrative configuration, effective dates, audit history, and controlled policy changes.

### 3. Performance and scalability tuning
- Replace the in-memory lists with a database-backed design using transactions and uniqueness constraints to preserve enrollment invariants.
- Add indexes for offering ID, learner ID, enrollment status, and waitlist sequence.
- Use an indexed queue or ordered waitlist table to avoid repeated O(n) list removal and scanning for large waitlists.
- Measure throughput and latency with realistic load tests before optimizing; establish targets for enrollment, drop, and promotion operations.
- Add pagination for large waitlists and avoid loading the full queue for routine status queries.
- Use connection pooling, query-plan review, and caching only where measurements show a benefit. Keep authoritative seat counts and allocation decisions transactionally consistent.
- For multi-instance deployments, replace the process-local RLock as the coordination mechanism with database transactions/row-level locking or another proven distributed coordination approach. Add retry handling for transient conflicts and idempotency keys for retried requests.

### 4. Operational and integration enhancements
- Add authenticated APIs and role-based authorization for learners, administrators, and support staff.
- Integrate with authoritative identity, course catalog, and prerequisite systems.
- Add structured logs, metrics, tracing, alerts, and an auditable history of enrollment, drop, eligibility, and promotion events.
- Add notification integrations for waitlist position changes, promotion, cancellation, and policy decisions.
- Add administrative reporting and controlled correction workflows.

### 5. Quality, security, and reliability improvements
- Expand automated tests with property-based tests, stress tests, concurrent drop/enrollment scenarios, and integration tests against the selected database.
- Add security and privacy reviews for personal data, access controls, retention, and audit records.
- Add backup/recovery, monitoring, service-level objectives, and deployment automation if the service moves beyond a local prototype.
- Conduct fairness and impact reviews for any allocation policy that affects access to course seats.

## Suggested implementation sequence

1. Confirm institutional requirements and obtain legal/compliance approval for any age, gender, or category-based policy.
2. Define policy semantics, seat pools, precedence, waitlist ordering, and unused-seat release rules.
3. Design persistent data structures and transaction boundaries that enforce capacity and uniqueness.
4. Add API, authorization, audit, and notification layers.
5. Establish performance baselines, run load/concurrency tests, and tune based on measured bottlenecks.
6. Roll out with monitoring, operational procedures, and documented learner communication.

These items are future options, not commitments. Any enhancement should be prioritized only when supported by a real requirement and validated against fairness, privacy, security, and applicable law.

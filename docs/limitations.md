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

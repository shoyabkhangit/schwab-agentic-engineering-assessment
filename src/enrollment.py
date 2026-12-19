"""Thread-safe enrollment, drop, and FIFO waitlist promotion service."""
from __future__ import annotations

from threading import RLock
from typing import Iterable

from .models import CourseOffering, EnrollmentStatus, Learner


class EnrollmentError(ValueError):
    """Raised when an enrollment request is invalid."""


class EnrollmentService:
    """
    Manages one course offering.

    Policy:
    - A learner must satisfy prerequisites before enrolling or waitlisting.
    - A learner can appear at most once across enrolled and waitlisted states.
    - When a seat opens, the service scans the waitlist from the front.
    - Ineligible learners are skipped and removed from the waitlist. This
      service also re-checks eligibility at promotion time.
    - Operations are protected by an in-process re-entrant lock. This is
      appropriate for the in-memory prototype, not a multi-process deployment.
    """

    def __init__(self, offering: CourseOffering, learners: Iterable[Learner]):
        self.offering = offering
        learner_records = list(learners)
        learner_map: dict[str, Learner] = {}
        for learner in learner_records:
            learner_id = learner.learner_id
            if not isinstance(learner_id, str) or not learner_id.strip():
                raise ValueError("Learner IDs must be non-empty strings")
            if learner_id in learner_map:
                raise ValueError(f"Duplicate learner ID: {learner_id}")
            learner_map[learner_id] = learner
        self.learners = learner_map
        self._lock = RLock()
        self._validate_initial_state()

    def _validate_initial_state(self) -> None:
        if len(set(self.offering.enrolled)) != len(self.offering.enrolled):
            raise ValueError("Initial enrolled list contains duplicates")
        if len(set(self.offering.waitlist)) != len(self.offering.waitlist):
            raise ValueError("Initial waitlist contains duplicates")
        if set(self.offering.enrolled) & set(self.offering.waitlist):
            raise ValueError("A learner cannot be both enrolled and waitlisted")
        if len(self.offering.enrolled) > self.offering.capacity:
            raise ValueError("Initial enrollment exceeds course capacity")
        unknown = (set(self.offering.enrolled) | set(self.offering.waitlist)) - set(self.learners)
        if unknown:
            raise ValueError(f"Unknown learner IDs in initial state: {sorted(unknown)}")

    def _learner(self, learner_id: str) -> Learner:
        if not isinstance(learner_id, str) or not learner_id.strip():
            raise EnrollmentError("learner_id must be a non-empty string")
        learner = self.learners.get(learner_id)
        if learner is None:
            raise EnrollmentError(f"Unknown learner: {learner_id}")
        return learner

    def enroll(self, learner_id: str) -> EnrollmentStatus:
        with self._lock:
            learner = self._learner(learner_id)
            if learner_id in self.offering.enrolled:
                raise EnrollmentError(f"Learner {learner_id} is already enrolled")
            if learner_id in self.offering.waitlist:
                raise EnrollmentError(f"Learner {learner_id} is already waitlisted")
            if not learner.prerequisites_met:
                raise EnrollmentError(f"Learner {learner_id} does not meet prerequisites")

            if len(self.offering.enrolled) < self.offering.capacity:
                self.offering.enrolled.append(learner_id)
                return EnrollmentStatus.ENROLLED

            self.offering.waitlist.append(learner_id)
            return EnrollmentStatus.WAITLISTED

    def drop(self, learner_id: str) -> str | None:
        """
        Drop an enrolled learner and promote the earliest eligible waitlisted
        learner. Returns the promoted learner ID, or None if no one is promoted.
        """
        with self._lock:
            self._learner(learner_id)
            if learner_id not in self.offering.enrolled:
                raise EnrollmentError(f"Learner {learner_id} is not currently enrolled")

            self.offering.enrolled.remove(learner_id)
            return self._promote_next_eligible()

    def _promote_next_eligible(self) -> str | None:
        while self.offering.waitlist and len(self.offering.enrolled) < self.offering.capacity:
            candidate_id = self.offering.waitlist.pop(0)
            candidate = self.learners[candidate_id]
            if candidate.prerequisites_met:
                self.offering.enrolled.append(candidate_id)
                return candidate_id
        return None

    def snapshot(self) -> dict[str, object]:
        """Return a defensive copy of the current service state."""
        with self._lock:
            return {
                "course_id": self.offering.course_id,
                "capacity": self.offering.capacity,
                "enrolled": list(self.offering.enrolled),
                "waitlist": list(self.offering.waitlist),
            }

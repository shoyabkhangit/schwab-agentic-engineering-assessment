import threading

import pytest

from src.enrollment import EnrollmentError, EnrollmentService
from src.models import CourseOffering, EnrollmentStatus, Learner


def make_service(capacity=2, learners=None):
    learners = learners or [Learner(f"L{i}") for i in range(1, 8)]
    return EnrollmentService(CourseOffering("COURSE-101", capacity), learners)


def test_constructor_rejects_duplicate_learner_ids():
    learners = [Learner("L1"), Learner("L1")]
    with pytest.raises(ValueError, match="Duplicate learner ID"):
        make_service(learners=learners)


def test_constructor_rejects_blank_learner_ids():
    learners = [Learner(" ")]
    with pytest.raises(ValueError, match="non-empty strings"):
        make_service(learners=learners)


def test_enroll_when_capacity_available():
    service = make_service(capacity=2)
    assert service.enroll("L1") is EnrollmentStatus.ENROLLED
    assert service.snapshot()["enrolled"] == ["L1"]


def test_eligible_learner_waitlists_when_course_full():
    service = make_service(capacity=1)
    service.enroll("L1")
    assert service.enroll("L2") is EnrollmentStatus.WAITLISTED
    assert service.snapshot()["waitlist"] == ["L2"]


def test_duplicate_enrollment_is_rejected_without_duplicate_records():
    service = make_service(capacity=1)
    service.enroll("L1")
    with pytest.raises(EnrollmentError, match="already enrolled"):
        service.enroll("L1")
    service.enroll("L2")
    with pytest.raises(EnrollmentError, match="already waitlisted"):
        service.enroll("L2")
    assert service.snapshot()["enrolled"] == ["L1"]
    assert service.snapshot()["waitlist"] == ["L2"]


def test_drop_promotes_earliest_waitlisted_learner_fifo():
    service = make_service(capacity=1)
    service.enroll("L1")
    service.enroll("L2")
    service.enroll("L3")
    assert service.drop("L1") == "L2"
    assert service.snapshot()["enrolled"] == ["L2"]
    assert service.snapshot()["waitlist"] == ["L3"]


def test_prerequisite_failure_prevents_enrollment_and_waitlisting():
    learners = [Learner("L1"), Learner("L2", prerequisites_met=False)]
    service = make_service(capacity=1, learners=learners)
    service.enroll("L1")
    with pytest.raises(EnrollmentError, match="does not meet prerequisites"):
        service.enroll("L2")
    assert service.snapshot()["waitlist"] == []


def test_ineligible_waitlisted_candidate_is_skipped_at_promotion():
    learners = [Learner("L1"), Learner("L2"), Learner("L3")]
    service = make_service(capacity=1, learners=learners)
    service.enroll("L1")
    service.enroll("L2")
    service.enroll("L3")
    # Simulate eligibility changing after waitlisting.
    service.learners["L2"] = Learner("L2", prerequisites_met=False)
    assert service.drop("L1") == "L3"
    assert service.snapshot()["waitlist"] == []


def test_invalid_and_repeated_drops_do_not_corrupt_state():
    service = make_service(capacity=1)
    service.enroll("L1")
    before = service.snapshot()
    with pytest.raises(EnrollmentError, match="not currently enrolled"):
        service.drop("L2")
    assert service.snapshot() == before
    service.drop("L1")
    after_first_drop = service.snapshot()
    with pytest.raises(EnrollmentError, match="not currently enrolled"):
        service.drop("L1")
    assert service.snapshot() == after_first_drop


def test_unknown_and_blank_learner_ids_are_rejected():
    service = make_service()
    with pytest.raises(EnrollmentError, match="Unknown learner"):
        service.enroll("missing")
    with pytest.raises(EnrollmentError, match="non-empty"):
        service.enroll(" ")


def test_zero_capacity_places_eligible_learner_on_waitlist():
    service = make_service(capacity=0)
    assert service.enroll("L1") is EnrollmentStatus.WAITLISTED
    assert service.snapshot()["enrolled"] == []
    assert service.snapshot()["waitlist"] == ["L1"]


def test_concurrent_enrollments_never_exceed_capacity():
    learners = [Learner(f"L{i}") for i in range(20)]
    service = make_service(capacity=3, learners=learners)
    barrier = threading.Barrier(20)
    errors = []

    def worker(learner_id):
        try:
            barrier.wait()
            service.enroll(learner_id)
        except Exception as exc:  # collected for assertion in main thread
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(f"L{i}",)) for i in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    state = service.snapshot()
    assert not errors
    assert len(state["enrolled"]) == 3
    assert len(state["waitlist"]) == 17
    assert len(set(state["enrolled"] + state["waitlist"])) == 20

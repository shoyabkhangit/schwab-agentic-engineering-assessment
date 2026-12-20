import threading

import pytest

from src.enrollment import EnrollmentError, EnrollmentService
from src.models import CourseOffering, EnrollmentStatus, Learner


def make_service(capacity=2, learners=None, offering=None):
    learners = learners if learners is not None else [Learner(f"L{i}") for i in range(1, 8)]
    offering = offering if offering is not None else CourseOffering("COURSE-101", capacity)
    return EnrollmentService(offering, learners)


def test_constructor_rejects_duplicate_learner_ids():
    with pytest.raises(ValueError, match="Duplicate learner ID"):
        make_service(learners=[Learner("L1"), Learner("L1")])


def test_constructor_rejects_non_learner_records():
    with pytest.raises(ValueError, match="Learner records"):
        make_service(learners=["L1"])


def test_course_rejects_blank_id_and_invalid_capacity():
    with pytest.raises(ValueError, match="course_id"):
        CourseOffering(" ", 2)
    with pytest.raises(ValueError, match="integer"):
        CourseOffering("C1", "two")
    with pytest.raises(ValueError, match="integer"):
        CourseOffering("C1", True)
    with pytest.raises(ValueError, match="zero or greater"):
        CourseOffering("C1", -1)


def test_learner_rejects_invalid_data():
    with pytest.raises(ValueError, match="non-empty"):
        Learner(" ")
    with pytest.raises(ValueError, match="boolean"):
        Learner("L1", "yes")


def test_constructor_rejects_invalid_initial_state():
    learners = [Learner("L1"), Learner("L2")]
    with pytest.raises(ValueError, match="exceeds"):
        make_service(learners=learners, offering=CourseOffering("C1", 1, ["L1", "L2"]))
    with pytest.raises(ValueError, match="both enrolled and waitlisted"):
        make_service(learners=learners, offering=CourseOffering("C1", 2, ["L1"], ["L1"]))
    with pytest.raises(ValueError, match="Unknown learner"):
        make_service(learners=learners, offering=CourseOffering("C1", 2, ["L9"]))


def test_enroll_when_capacity_available_and_snapshot_reports_seats():
    service = make_service(capacity=2)
    assert service.enroll("L1") is EnrollmentStatus.ENROLLED
    state = service.snapshot()
    assert state["enrolled"] == ["L1"]
    assert state["available_seats"] == 1


def test_eligible_learner_waitlists_when_course_full():
    service = make_service(capacity=1)
    service.enroll("L1")
    assert service.enroll("L2") is EnrollmentStatus.WAITLISTED
    assert service.snapshot()["waitlist"] == ["L2"]


def test_duplicate_enrollment_and_waitlisting_are_rejected():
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
    for learner_id in ("L1", "L2", "L3"):
        service.enroll(learner_id)
    assert service.drop("L1") == "L2"
    assert service.snapshot()["enrolled"] == ["L2"]
    assert service.snapshot()["waitlist"] == ["L3"]


def test_prerequisite_failure_prevents_enrollment_and_waitlisting():
    service = make_service(capacity=1, learners=[Learner("L1"), Learner("L2", False)])
    service.enroll("L1")
    with pytest.raises(EnrollmentError, match="does not meet prerequisites"):
        service.enroll("L2")
    assert service.snapshot()["waitlist"] == []


def test_ineligible_waitlisted_candidate_is_skipped_at_promotion():
    service = make_service(capacity=1, learners=[Learner("L1"), Learner("L2"), Learner("L3")])
    for learner_id in ("L1", "L2", "L3"):
        service.enroll(learner_id)
    service.update_prerequisite_status("L2", False)
    assert service.drop("L1") == "L3"
    assert service.snapshot()["waitlist"] == []


def test_eligibility_can_be_restored_before_promotion():
    service = make_service(capacity=1, learners=[Learner("L1"), Learner("L2", False)])
    service.enroll("L1")
    service.update_prerequisite_status("L2", True)
    assert service.enroll("L2") is EnrollmentStatus.WAITLISTED
    assert service.drop("L1") == "L2"


def test_invalid_and_repeated_drops_do_not_corrupt_state():
    service = make_service(capacity=1)
    service.enroll("L1")
    before = service.snapshot()
    with pytest.raises(EnrollmentError, match="not currently enrolled"):
        service.drop("L2")
    assert service.snapshot() == before
    service.drop("L1")
    after = service.snapshot()
    with pytest.raises(EnrollmentError, match="not currently enrolled"):
        service.drop("L1")
    assert service.snapshot() == after


def test_drop_without_waitlist_leaves_seat_available():
    service = make_service(capacity=1)
    service.enroll("L1")
    assert service.drop("L1") is None
    assert service.snapshot()["available_seats"] == 1


def test_unknown_blank_and_non_string_ids_are_rejected():
    service = make_service()
    with pytest.raises(EnrollmentError, match="Unknown learner"):
        service.enroll("missing")
    with pytest.raises(EnrollmentError, match="non-empty"):
        service.enroll(" ")
    with pytest.raises(EnrollmentError, match="non-empty"):
        service.enroll(None)


def test_zero_capacity_places_eligible_learner_on_waitlist():
    service = make_service(capacity=0)
    assert service.enroll("L1") is EnrollmentStatus.WAITLISTED
    assert service.snapshot()["enrolled"] == []
    assert service.snapshot()["waitlist"] == ["L1"]


def test_input_offering_and_snapshot_cannot_mutate_internal_state():
    offering = CourseOffering("C1", 1)
    service = make_service(offering=offering)
    offering.capacity = 99
    service.enroll("L1")
    state = service.snapshot()
    state["enrolled"].append("L2")
    assert service.snapshot()["capacity"] == 1
    assert service.snapshot()["enrolled"] == ["L1"]


def test_concurrent_enrollments_never_exceed_capacity():
    learners = [Learner(f"L{i}") for i in range(20)]
    service = make_service(capacity=3, learners=learners)
    barrier = threading.Barrier(20)
    errors = []

    def worker(learner_id):
        try:
            barrier.wait(timeout=5)
            service.enroll(learner_id)
        except Exception as exc:
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(f"L{i}",)) for i in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=5)

    assert all(not thread.is_alive() for thread in threads)
    state = service.snapshot()
    assert not errors
    assert len(state["enrolled"]) == 3
    assert len(state["waitlist"]) == 17
    assert len(set(state["enrolled"] + state["waitlist"])) == 20


def test_concurrent_drops_promote_waitlisted_learners_without_losing_seats():
    learners = [Learner(f"L{i}") for i in range(1, 5)]
    service = make_service(capacity=2, learners=learners)
    service.enroll("L1")
    service.enroll("L2")
    service.enroll("L3")
    service.enroll("L4")

    barrier = threading.Barrier(2)
    errors = []

    def worker(learner_id):
        try:
            barrier.wait(timeout=5)
            service.drop(learner_id)
        except Exception as exc:
            errors.append(exc)

    threads = [
        threading.Thread(target=worker, args=("L1",)),
        threading.Thread(target=worker, args=("L2",)),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=5)

    assert all(not thread.is_alive() for thread in threads)
    state = service.snapshot()
    assert not errors
    assert set(state["enrolled"]) == {"L3", "L4"}
    assert state["waitlist"] == []
    assert state["available_seats"] == 0

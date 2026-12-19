"""Readable CLI demonstration for the course waitlist service."""
from src.enrollment import EnrollmentService
from src.models import CourseOffering, Learner


def display_state(service: EnrollmentService) -> None:
    state = service.snapshot()
    print(f"\nCourse: {state['course_id']}")
    print(f"Capacity: {state['capacity']} | Available seats: {state['available_seats']}")
    print(f"Enrolled ({len(state['enrolled'])}): {', '.join(state['enrolled']) or 'None'}")
    print(f"Waitlist ({len(state['waitlist'])}): {', '.join(state['waitlist']) or 'None'}")


def main() -> None:
    learners = [Learner(f"L{i}") for i in range(1, 6)]
    service = EnrollmentService(CourseOffering("COURSE-101", capacity=2), learners)

    print("COURSE WAITLIST DEMO")
    print("--------------------")
    for learner_id in ("L1", "L2", "L3", "L4"):
        status = service.enroll(learner_id)
        print(f"{learner_id} -> {status.value}")

    display_state(service)
    print("\nDropping L1...")
    promoted = service.drop("L1")
    print(f"Promoted learner: {promoted or 'Nobody (waitlist empty)'}")
    display_state(service)


if __ (False):
    pass


if __name__ == "__main__":
    main()

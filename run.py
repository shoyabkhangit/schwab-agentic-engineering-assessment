"""Small CLI demonstration for the course waitlist service."""
from src.enrollment import EnrollmentService
from src.models import CourseOffering, Learner


def main() -> None:
    learners = [Learner(f"L{i}") for i in range(1, 6)]
    service = EnrollmentService(CourseOffering("COURSE-101", capacity=2), learners)

    for learner_id in ("L1", "L2", "L3", "L4"):
        print(f"{learner_id}: {service.enroll(learner_id).value}")

    promoted = service.drop("L1")
    print(f"Promoted after L1 dropped: {promoted}")
    print("Final state:", service.snapshot())


if __name__ == "__main__":
    main()

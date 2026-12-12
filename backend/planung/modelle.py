
from dataclasses import dataclass
from datetime import date, datetime, timedelta


@dataclass(frozen=True)
class Exam:
    id: str
    candidate: str
    group: str
    subject: str
    examiner: str
    assessor: str
    priority: bool = False
    duration: int = 15
    preparation: int = 30
    exam_day: date | None = None
    candidate_name: str = ""
    examiner_name: str = ""
    assessor_name: str = ""


@dataclass(frozen=True)
class Session:
    start: datetime
    end: datetime
    room: str
    prep_room: str
    group: str
    chair: str
    supervisor: str
    prep_capacity: int = 2


@dataclass(frozen=True)
class Slot:
    exam: Exam
    session: Session
    start: datetime

    @property
    def end(self):
        return self.start + timedelta(minutes=self.exam.duration)

    @property
    def prep(self):
        return self.start - timedelta(minutes=self.exam.preparation)

    @property
    def people(self):
        return {
            self.exam.examiner,
            self.exam.assessor,
            self.session.chair,
            self.session.supervisor
        }

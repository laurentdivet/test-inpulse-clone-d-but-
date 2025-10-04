from sqlalchemy import Column, Integer, String, DateTime, Enum as SqlEnum
from db import Base
import enum


class RunTypeEnum(enum.Enum):
    nightly = "nightly"
    hourly = "hourly"


class StatusEnum(enum.Enum):
    OK = "OK"
    FAIL = "FAIL"


class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_type = Column(SqlEnum(RunTypeEnum), nullable=False)   # ✅ Enum SQLAlchemy
    status = Column(SqlEnum(StatusEnum), nullable=False)      # ✅ idem
    started_at = Column(DateTime, nullable=False)
    finished_at = Column(DateTime, nullable=False)
    duration_seconds = Column(Integer, nullable=False)
    log_file = Column(String(255))

    def __repr__(self):
        return (
            f"<PipelineRun(id={self.id}, "
            f"run_type={self.run_type.value if self.run_type else None}, "
            f"status={self.status.value if self.status else None}, "
            f"started_at={self.started_at}, "
            f"finished_at={self.finished_at}, "
            f"duration={self.duration_seconds}s, "
            f"log_file={self.log_file})>"
        )

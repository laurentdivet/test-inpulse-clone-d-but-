# models/pipeline_run.py
import sqlalchemy as sa
from sqlalchemy.sql import func
from db import Base

RunType = sa.Enum("nightly", "hourly", name="pipeline_run_type")
RunStatus = sa.Enum("OK", "FAIL", name="pipeline_run_status")

class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    id = sa.Column(sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
                   primary_key=True, autoincrement=True)
    run_type = sa.Column(RunType, nullable=True)
    status = sa.Column(RunStatus, nullable=True)
    created_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())

import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from sqlalchemy.sql import func
from db import Base


class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    id = sa.Column(
        sa.BigInteger().with_variant(mysql.BIGINT(unsigned=True), "mysql"),
        primary_key=True, autoincrement=True
    )
    run_type = sa.Column(sa.Enum("nightly", "hourly", name="run_type"))
    status = sa.Column(sa.Enum("OK", "FAIL", name="run_status"))
    started_at = sa.Column(sa.DateTime, server_default=func.current_timestamp())
    finished_at = sa.Column(sa.DateTime)

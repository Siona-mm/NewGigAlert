from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Boolean, DateTime, String, Text, func, text
from sqlalchemy import ForeignKey
from sqlalchemy import UniqueConstraint
from datetime import datetime


from .db import Base


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    careers_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        unique=True,
    )

    ats_platform: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    board_token: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    robots_allowed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    last_scraped_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    notify_email: Mapped[str] = mapped_column(
        String(254),
        nullable=False,
    )

    job_postings: Mapped[list["JobPosting"]] = relationship(
        back_populates="company",
        cascade="all, delete-orphan",
    )

    scrape_runs: Mapped[list["ScrapeRun"]] = relationship(
        back_populates="company",
        cascade="all, delete-orphan",
    )



class JobPosting(Base):
    __tablename__ = "job_postings"

    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "external_job_id",
            name="uq_job_postings_company_external_id",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id"),
        nullable=False,
    )

    external_job_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    location: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    department: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    last_seen_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    notified: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )

    company: Mapped["Company"] = relationship(
        back_populates="job_postings",
    )


class ScrapeRun(Base):
    __tablename__ = "scrape_runs"

    id: Mapped[int] = mapped_column(primary_key=True)

    company_id: Mapped[int] = mapped_column(
        ForeignKey("companies.id"),
        nullable=False,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    jobs_found: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    new_jobs: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    company: Mapped["Company"] = relationship(
        back_populates="scrape_runs",
    )
from typing import List, Optional
from sqlmodel import SQLModel, Field, Relationship, Column, JSON
from datetime import datetime


class JobBase(SQLModel):
    source: str          # e.g. "greenhouse", "lever", "mock"
    source_id: str       # external id from the board
    title: str
    company: str
    location: Optional[str] = None
    remote: bool = False
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: Optional[str] = None
    url: str
    description_raw: str = ""
    description_clean: str = ""
    posted_at: Optional[datetime] = None
    job_type: Optional[str] = None        # internship / full_time / unknown
    seniority: Optional[str] = None       # intern / entry / mid / senior / unknown
    eligibility: Optional[str] = None     # india_ok / restricted / unknown
    min_experience: Optional[int] = None  # parsed from JD, or None
    status: Optional[str] = None          # new / shortlisted / applied / interview / offer / rejected / ignored


class Job(JobBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    fetched_at: datetime = Field(default_factory=datetime.utcnow)

    match_score: Optional[int] = None
    match_explanation: Optional[List[str]] = Field(sa_column=Column(JSON), default=None)

    activities: List["Activity"] = Relationship(back_populates="job")


class JobRead(JobBase):
    id: int
    fetched_at: datetime

    match_score: Optional[int] = None
    match_explanation: Optional[List[str]] = None
    status: Optional[str] = None

    model_config = {"from_attributes": True}


class ActivityBase(SQLModel):
    job_id: int = Field(foreign_key="job.id")
    old_status: Optional[str] = None
    new_status: str
    changed_at: datetime = Field(default_factory=datetime.utcnow)


class Activity(ActivityBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    job: Optional[Job] = Relationship(back_populates="activities")


class ActivityRead(ActivityBase):
    id: int
    changed_at: datetime

    model_config = {"from_attributes": True}


class ProfileBase(SQLModel):
    full_name: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    remote_preferred: bool = True
    salary_min: Optional[int] = None
    skills: List[str] = Field(sa_column=Column(JSON), default_factory=list)
    target_roles: List[str] = Field(sa_column=Column(JSON), default_factory=list)
    years_experience: int = 0
    resume_text: str = ""


class Profile(ProfileBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ProfileRead(ProfileBase):
    id: int
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProfileUpdate(ProfileBase):
    pass

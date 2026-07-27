"""Pydantic models for the master engineering profile."""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class PersonalInfo(BaseModel):
    full_name: str
    email: str
    phone: str | None = None
    linkedin: str | None = None
    github: str | None = None
    portfolio: str | None = None
    location: str | None = None
    nationality: str | None = None
    visa_status: str | None = None
    availability: str | None = None
    preferred_locations: list[str] = Field(default_factory=list)
    preferred_industries: list[str] = Field(default_factory=list)
    salary_expectation: str | None = None
    work_authorization_notes: str | None = None


class EducationEntry(BaseModel):
    degree: str
    field: str | None = None
    institution: str
    location: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    gpa: str | None = None
    coursework: list[str] = Field(default_factory=list)
    thesis: str | None = None
    awards: list[str] = Field(default_factory=list)


class ExperienceEntry(BaseModel):
    company: str
    role: str
    location: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    is_current: bool = False
    responsibilities: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    metrics: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)


class ProjectEntry(BaseModel):
    title: str
    organization: str | None = None
    location: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    problem: str | None = None
    objectives: list[str] = Field(default_factory=list)
    methods: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)
    results: list[str] = Field(default_factory=list)
    lessons: list[str] = Field(default_factory=list)
    github: str | None = None
    report: str | None = None
    images: list[str] = Field(default_factory=list)
    videos: list[str] = Field(default_factory=list)


class ResearchEntry(BaseModel):
    kind: Literal["publication", "patent", "conference", "poster"]
    citation: str
    url: str | None = None
    year: int | None = None


class Skills(BaseModel):
    programming: list[str] = Field(default_factory=list)
    engineering_software: list[str] = Field(default_factory=list)
    cad: list[str] = Field(default_factory=list)
    simulation: list[str] = Field(default_factory=list)
    manufacturing: list[str] = Field(default_factory=list)
    cloud: list[str] = Field(default_factory=list)
    ai: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
    soft_skills: list[str] = Field(default_factory=list)
    other: list[str] = Field(default_factory=list)


class LeadershipEntry(BaseModel):
    organization: str
    role: str
    start_date: date | None = None
    end_date: date | None = None
    highlights: list[str] = Field(default_factory=list)


class CertificationEntry(BaseModel):
    name: str
    issuer: str | None = None
    issued_on: date | None = None
    score: str | None = None


class CareerPreferences(BaseModel):
    dream_companies: list[str] = Field(default_factory=list)
    preferred_job_titles: list[str] = Field(default_factory=list)
    remote: bool | None = None
    hybrid: bool | None = None
    onsite: bool | None = None
    visa_sponsorship_needed: bool | None = None
    research_roles: bool | None = None
    industry_roles: bool | None = None
    internship: bool | None = None
    full_time: bool | None = None
    target_terms: list[str] = Field(default_factory=list)


class MasterProfile(BaseModel):
    """Single source of truth for the candidate."""

    schema_version: str = "1.0.0"
    personal: PersonalInfo
    education: list[EducationEntry] = Field(default_factory=list)
    experience: list[ExperienceEntry] = Field(default_factory=list)
    projects: list[ProjectEntry] = Field(default_factory=list)
    research: list[ResearchEntry] = Field(default_factory=list)
    skills: Skills = Field(default_factory=Skills)
    leadership: list[LeadershipEntry] = Field(default_factory=list)
    certifications: list[CertificationEntry] = Field(default_factory=list)
    preferences: CareerPreferences = Field(default_factory=CareerPreferences)
    objective: str | None = None
    notes: list[str] = Field(default_factory=list)

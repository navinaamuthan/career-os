"""Jobs package."""

from career_os.jobs.discovery import discover_jobs
from career_os.jobs.models import JobPosting

__all__ = ["JobPosting", "discover_jobs"]

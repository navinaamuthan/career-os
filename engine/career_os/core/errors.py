"""Domain and infrastructure errors."""


class CareerOSError(Exception):
    """Base error for Career OS."""


class ConfigurationError(CareerOSError):
    """Invalid or missing configuration."""


class ProfileError(CareerOSError):
    """Profile load/validation failure."""


class GenerationError(CareerOSError):
    """Resume/cover/report generation failure."""


class JobDiscoveryError(CareerOSError):
    """Job source / scraper failure."""


class FabricationError(CareerOSError):
    """Model attempted to invent facts not present in the profile."""

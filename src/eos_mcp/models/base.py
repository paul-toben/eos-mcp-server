"""Base model classes for Eos show data."""

from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


@dataclass
class EosBaseModel:
    """Base class for all Eos data models."""

    uid: str  # Unique identifier
    number: float  # Eos number (can have decimals like 5.5)
    label: Optional[str] = None  # User-defined label
    last_updated: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        """Convert model to dictionary for serialization."""
        return {
            "uid": self.uid,
            "number": self.number,
            "label": self.label,
            "last_updated": self.last_updated.isoformat() if self.last_updated else None,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "EosBaseModel":
        """Create model from dictionary."""
        if "last_updated" in data and isinstance(data["last_updated"], str):
            data["last_updated"] = datetime.fromisoformat(data["last_updated"])
        return cls(**data)

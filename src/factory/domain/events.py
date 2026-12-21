from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DomainEvent:
    """Event or activity that happened in the domain"""

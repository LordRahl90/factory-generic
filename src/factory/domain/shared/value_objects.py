import re
from dataclasses import dataclass
from decimal import Decimal
from typing import Self

from factory.domain.shared.errors import DomainError

_KEY = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")


@dataclass(frozen=True, slots=True)
class RepositoryKey:
    value: str

    def __post_init__(self) -> None:
        if not _KEY.fullmatch(self.value):
            raise DomainError(f"Invalid repository key ${self.value!r}")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True, slots=True)
class PackageKey:
    value: str

    def __post_init__(self) -> None:
        if not _KEY.fullmatch(str(self.value)):
            raise DomainError(f"Invalid package key ${self.value!r}")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True, slots=True, order=True)
class Usd:
    amount: Decimal

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise DomainError(f"Invalid amount ${self.amount!r}")

    @classmethod
    def of(cls, val: str | int | float) -> Self:
        return cls(Decimal(str(val)).quantize(Decimal("0.0001")))

    def __add__(self, other: Self) -> "Usd":
        return Usd(self.amount + other.amount)

    def __str__(self) -> str:
        return str(f"${self.amount:.2f}")


ZERO = Usd(Decimal("0"))

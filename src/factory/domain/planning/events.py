from dataclasses import dataclass

from factory.domain.events import DomainEvent
from factory.domain.shared import PlanId


@dataclass(frozen=True, slots=True)
class PlanProposed(DomainEvent):
    plan_id: PlanId


@dataclass(frozen=True, slots=True)
class PlanRevised(DomainEvent):
    plan_id: PlanId
    version: int


@dataclass(frozen=True, slots=True)
class PlanApproved(DomainEvent):
    plan_id: PlanId


@dataclass(frozen=True, slots=True)
class PlanRejected(DomainEvent):
    plan_id: PlanId


@dataclass(frozen=True, slots=True)
class PlanCompleted(DomainEvent):
    plan_id: PlanId

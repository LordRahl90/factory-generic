from dataclasses import dataclass, field
from enum import StrEnum
from typing import Self

from factory.domain.events import DomainEvent
from factory.domain.planning.errors import InvalidPlanError
from factory.domain.planning.events import (
    PlanApproved,
    PlanCompleted,
    PlanProposed,
    PlanRejected,
    PlanRevised,
)
from factory.domain.planning.value_objects import Draft
from factory.domain.shared import ZERO, DomainError, PlanId, RepositoryKey, Usd


class PlanStatus(StrEnum):
    PROPOSED = "proposed"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"


@dataclass(eq=False, kw_only=True)
class Plan:
    id: PlanId
    project: str
    request: str
    draft: Draft
    status: PlanStatus = PlanStatus.PROPOSED
    version: int = 1
    feedback: tuple[str, ...] = ()
    planning_cost: Usd = ZERO
    _events: list[DomainEvent] = field(default_factory=list, init=False, repr=False)

    @classmethod
    def propose(
        cls,
        *,
        id: PlanId,
        project: str,
        request: str,
        draft: Draft,
        repos: frozenset[RepositoryKey],
        cost: Usd,
    ) -> Self:
        if problems := draft.problems(repos):
            raise InvalidPlanError(problems)
        plan = cls(
            id=id,
            project=project,
            request=request,
            draft=draft,
            planning_cost=cost,
        )
        plan._events.append(PlanProposed(id))
        return plan

    def revise(
        self,
        draft: Draft,
        feedback: str,
        repos: frozenset[RepositoryKey],
        cost: Usd,
    ) -> None:
        self._require(PlanStatus.PROPOSED, "revise")
        if problems := draft.problems(repos):
            raise InvalidPlanError(problems)
        self.draft = draft
        self.version += 1
        self.feedback = (*self.feedback, feedback)
        self.planning_cost += cost
        self._events.append(PlanRevised(self.id, self.version))

    def approve(self) -> None:
        self._require(PlanStatus.PROPOSED, "approve")
        self.status = PlanStatus.APPROVED
        self._events.append(PlanApproved(self.id))

    def reject(self) -> None:
        self._require(PlanStatus.PROPOSED, "reject")
        self.status = PlanStatus.REJECTED
        self._events.append(PlanRejected(self.id))

    def complete(self) -> None:
        self._require(PlanStatus.APPROVED, "complete")
        self.status = PlanStatus.COMPLETED
        self._events.append(PlanCompleted(self.id))

    def pull_events(self) -> list[DomainEvent]:
        events, self._events = self._events, []
        return events

    def _require(self, status: PlanStatus, action: str) -> None:
        if self.status is not status:
            raise DomainError(f"can't {action} plan {self.id}: it is {self.status}")

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Plan) and other.id == self.id

    def __hash__(self) -> int:
        return hash(self.id)

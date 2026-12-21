import time
from uuid import UUID

import pytest

from factory.domain.planning import (
    Draft,
    InvalidPlanError,
    Plan,
    PlanApproved,
    PlanProposed,
    PlanRevised,
    WorkPackage,
)
from factory.domain.shared import (
    DomainError,
    PackageKey,
    PlanId,
    RepositoryKey,
    Usd,
    new_id,
)

REPOS = frozenset(
    map(
        RepositoryKey,
        ["backend", "web", "mobile", "infra"],
    ),
)


def pkg(key: str, repo: str, *deps: str) -> WorkPackage:
    return WorkPackage(
        key=PackageKey(key),
        repo=RepositoryKey(repo),
        title=key,
        description="",
        touch_points=(),
        acceptance=("works",),
        depends_on=frozenset(map(PackageKey, deps)),
    )


TWO_FA = Draft(
    summary="2FA",
    packages=(pkg("api", "backend"), pkg("web", "web", "api")),
)


def propose(draft: Draft = TWO_FA) -> Plan:
    return Plan.propose(
        id=PlanId(UUID(int=1)),
        project="ledger",
        request="add 2FA",
        draft=draft,
        repos=REPOS,
        cost=Usd.of("0.10"),
    )


def test_the_contract_is_built_first() -> None:
    assert TWO_FA.build_order() == [PackageKey("api"), PackageKey("web")]


@pytest.mark.parametrize(
    ("packages", "problem"),
    [
        ((pkg("a", "payments"),), "unknown repo"),
        ((pkg("a", "web", "ghost"),), "unknown packages"),
        ((pkg("a", "web", "b"), pkg("b", "backend", "a")), "cycle"),
        ((pkg("a", "web"), pkg("a", "backend")), "unique"),
    ],
)
def test_invalid_drafts_never_become_plans(
    packages: tuple[WorkPackage, ...],
    problem: str,
) -> None:
    with pytest.raises(InvalidPlanError, match=problem):
        propose(Draft(summary="x", packages=packages))


def test_lifecycle_records_events() -> None:
    plan = propose()
    plan.revise(TWO_FA, "downloadable recovery codes", REPOS, Usd.of("0.05"))
    plan.approve()
    assert [type(e) for e in plan.pull_events()] == [
        PlanProposed,
        PlanRevised,
        PlanApproved,
    ]
    assert plan.planning_cost == Usd.of("0.15")
    assert plan.pull_events() == []


def test_an_approved_plan_is_closed_to_revision() -> None:
    plan = propose()
    plan.approve()
    with pytest.raises(DomainError, match="can't revise"):
        plan.revise(TWO_FA, "more", REPOS, Usd.of(0))


def test_keys_are_validated_and_typed() -> None:
    with pytest.raises(DomainError):
        RepositoryKey("Ledger API")
    key: object = RepositoryKey("web")
    assert key != PackageKey("web")


def test_new_ids_sort_by_creation_time() -> None:
    first = new_id()
    time.sleep(0.002)
    assert first < new_id()

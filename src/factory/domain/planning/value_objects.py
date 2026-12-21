from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter

from factory.domain.shared import DomainError, PackageKey, RepositoryKey


@dataclass(frozen=True, slots=True)
class Screen:
    name: str
    platform: str
    purpose: str
    flow: tuple[str, ...]
    states: tuple[str, ...]
    mockup_html: str

    def __post_init__(self) -> None:
        if self.platform not in ("web", "mobile"):
            raise DomainError(f"screen {self.name!r}: platform must be web or mobile")


@dataclass(frozen=True, slots=True)
class WorkPackage:
    key: PackageKey
    repo: RepositoryKey
    title: str
    description: str
    touch_points: tuple[str, ...]
    acceptance: tuple[str, ...]
    depends_on: frozenset[PackageKey] = frozenset()
    screens: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.acceptance:
            raise DomainError(
                f"{self.key}: a package needs at least one acceptance criterion",
            )
        if self.key in self.depends_on:
            raise DomainError(f"{self.key}: a package can't depend on itself")


@dataclass(frozen=True, slots=True)
class Draft:
    summary: str
    packages: tuple[WorkPackage, ...]
    screens: tuple[Screen, ...] = ()
    new_repos: frozenset[RepositoryKey] = frozenset()

    def problems(self, repos: frozenset[RepositoryKey]) -> list[str]:
        found: list[str] = []
        keys = [p.key for p in self.packages]
        if not keys:
            found.append("a plan needs at least one package")
        if len(keys) != len(set(keys)):
            found.append("package keys must be unique")
        screen_names = {s.name for s in self.screens}
        for p in self.packages:
            if p.repo not in repos:
                found.append(f"{p.key}: unknown repo {p.repo}")
            if missing := p.depends_on - set(keys):
                found.append(
                    f"{p.key}: depends on unknown packages {sorted(map(str, missing))}",
                )
            if missing_s := set(p.screens) - screen_names:
                found.append(
                    f"{p.key}: uses screens that weren't designed {sorted(missing_s)}",
                )
        if undeclared := self.new_repos - repos:
            found.append(
                f"new repos must be declared in the project first: {sorted(map(str, undeclared))}",
            )
        if not found:
            try:
                self.build_order()
            except CycleError as e:
                found.append(
                    "dependency cycle: " + " → ".join(map(str, e.args[1])),
                )
        return found

    def build_order(self) -> list[PackageKey]:
        graph = {p.key: set(p.depends_on) for p in self.packages}
        return list(TopologicalSorter(graph).static_order())

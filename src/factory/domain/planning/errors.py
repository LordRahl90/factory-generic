from factory.domain.shared import DomainError


class InvalidPlanError(DomainError):
    def __init__(self, problems: list[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = problems

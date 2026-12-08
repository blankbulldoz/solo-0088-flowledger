from dataclasses import dataclass, field
from .registry import Registry


@dataclass
class DomainState:
    registry: Registry = field(default_factory=Registry)
    sampling: dict = field(default_factory=dict)
    expected: int | None = None

    def stage(self):
        return DomainState(self.registry.copy(), self.sampling.copy(), self.expected)


class Sessions:
    def __init__(self):
        self.domains = {}

    def get(self, session, domain):
        return self.domains.setdefault((session, domain), DomainState())

    def commit(self, session, domain, state):
        self.domains[session, domain] = state

    def interrupt(self, session):
        for (key, _), state in self.domains.items():
            if key == session:
                state.expected = None

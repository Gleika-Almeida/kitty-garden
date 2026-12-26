"""Manages the continuous rotation of garden scenarios."""

from game.scenarios.scenario import DEFAULT_SCENARIOS, Scenario


class ScenarioManager:
    """Controls scenario selection and cyclic progression."""

    def __init__(
        self,
        scenarios: tuple[Scenario, ...] = DEFAULT_SCENARIOS
    ) -> None:
        # Garante que a progressão possua ao menos um cenário.
        if not scenarios:
            raise ValueError("At least one scenario is required.")

        self._scenarios = tuple(scenarios)
        self._index = 0

    @property
    def current(self) -> Scenario:
        """Returns the scenario selected for the next round."""
        return self._scenarios[self._index]

    @property
    def current_index(self) -> int:
        """Returns the zero-based scenario index."""
        return self._index

    def advance(self) -> Scenario:
        """Selects the next scenario, wrapping after the last one."""
        # O operador módulo mantém o ciclo contínuo.
        self._index = (self._index + 1) % len(self._scenarios)
        return self.current

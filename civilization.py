"""Civilization entity: population, territory, and resource management."""
from dataclasses import dataclass, field


@dataclass
class Civilization:
    id: int
    name: str
    color: tuple          # RGB
    home: tuple           # (x, y)
    territory: set = field(default_factory=set)
    population: float = 10.0
    food: float = 0.0        # food produced per tick (recomputed each tick)
    production: float = 0.0  # production per tick
    science: float = 0.0     # science per tick
    tech_level: int = 0
    tech_points: float = 0.0
    famine: bool = False
    just_leveled_up: bool = False
    level_up_flash: int = 0
    dead: bool = False

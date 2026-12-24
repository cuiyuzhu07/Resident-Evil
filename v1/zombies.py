"""Zombie types using inheritance (V1, task 3.4)."""


ZOMBIE_TYPES = {}


def register_zombie(cls):
    """Register a zombie class so new types can be added easily."""
    ZOMBIE_TYPES[cls.type_name] = cls
    return cls


class Zombie:
    """Base class for all zombie types."""

    type_name = "standard"
    movement_multiplier = 1.0
    infection_multiplier = 1.0

    def __init__(self):
        self.health = 100

    def move_speed(self, base_speed):
        """Return movement speed for this zombie."""
        return base_speed * self.movement_multiplier

    def infection_probability(self, base_beta):
        """Return infection probability for this zombie."""
        return min(1.0, base_beta * self.infection_multiplier)


@register_zombie
class StandardZombie(Zombie):
    """Normal zombie."""

    type_name = "standard"


@register_zombie
class FastZombie(Zombie):
    """Zombie that moves faster."""

    type_name = "fast"
    movement_multiplier = 1.8


@register_zombie
class MutatedZombie(Zombie):
    """Zombie with a higher infection probability."""

    type_name = "mutated"
    infection_multiplier = 1.5


def create_zombie(zombie_type="standard"):
    """Create a zombie using its registered type."""

    zombie_class = ZOMBIE_TYPES.get(zombie_type)

    if zombie_class is None:
        raise ValueError(f"Unknown zombie type: {zombie_type}")

    return zombie_class()
from v1.zombies import (
    Zombie,
    StandardZombie,
    FastZombie,
    MutatedZombie,
    create_zombie
)

from v1.infection import update_infection


def test_zombie_inheritance():

    standard = create_zombie("standard")
    fast = create_zombie("fast")
    mutated = create_zombie("mutated")

    assert isinstance(standard, Zombie)
    assert isinstance(fast, Zombie)
    assert isinstance(mutated, Zombie)

    assert fast.move_speed(1.0) == 1.8

    assert mutated.infection_probability(0.5) == 0.75


def test_incubation_period():

    people = [
        {"state": "E", "exposed_days": 0}
    ]

    for _ in range(3):
        update_infection(
            people,
            [],
            beta=0.8,
            gamma=0,
            incubation_days=3
        )

    assert people[0]["state"] == "I"
    assert isinstance(people[0]["zombie"], Zombie)


def test_exposed_does_not_infect():

    people = [
        {"state": "E", "exposed_days": 0},
        {"state": "S"}
    ]

    contacts = [(people[0], people[1])]

    update_infection(
        people,
        contacts,
        beta=1.0,
        gamma=0,
        incubation_days=3
    )

    assert people[1]["state"] == "S"
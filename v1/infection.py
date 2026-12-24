# Grid partioning to find nearby people and transmit the disease
# Contact infection
# if a zombie comes closer to human it will catch and bite
# along with transmit the disease
"""Grid partitioning for contact detection, and infection/removal update."""
import random
import math

contact_dis = 8.0
cell_size = contact_dis
def get_cell(x, y, cell_size):
    """Return the (column, row) grid cell containing the point (x, y)."""
    return int(x // cell_size), int(y // cell_size)

def build_grid(people, cell_size):
    """Group people into a dict {cell: [people in that cell]}."""
    grid = {}

    for person in people:
        cell = get_cell(person["x"], person["y"], cell_size)

        if cell not in grid:
            grid[cell] = []

        grid[cell].append(person)

    return grid

def find_contacts(people, cell_size):
    """Return (a, b) pairs of people closer than the contact distance.

    Only the cell of a person and its 8 neighbours are checked.
    """
    grid = build_grid(people, cell_size)
    contacts = []

    for cell, cell_people in grid.items():

        cx, cy = cell

        # Check this cell and all 8 neighbouring cells
        for dx_cell in (-1, 0, 1):
            for dy_cell in (-1, 0, 1):

                neighbour = (cx + dx_cell, cy + dy_cell)

                if neighbour not in grid:
                    continue

                for person in cell_people:
                    for other in grid[neighbour]:

                        if person is other:
                            continue

                        dx = person["x"] - other["x"]
                        dy = person["y"] - other["y"]

                        distance = (dx**2 + dy**2) ** 0.5

                        if distance <= contact_dis:
                            contacts.append((person, other))

    return contacts

from .zombies import create_zombie


def update_infection(
    people,
    contacts,
    beta,
    gamma,
    incubation_days=3,
    zombie_type="standard"
):
    """Update exposed, infected and removed states."""

    to_expose = set()
    to_remove = set()

    # 1. Progress exposed people through the incubation period
    for person in people:

        if person["state"] == "E":

            person["exposed_days"] = (
                person.get("exposed_days", 0) + 1
            )

            if person["exposed_days"] >= incubation_days:
                person["state"] = "I"
                person["zombie"] = create_zombie(zombie_type)

    # 2. Check contacts between infected and susceptible people
    for person, other in contacts:

        if person["state"] == "I" and other["state"] == "S":

            zombie = person.get("zombie") or create_zombie(zombie_type)

            probability = zombie.infection_probability(beta)

            if random.random() < probability:
                to_expose.add(id(other))

        elif person["state"] == "S" and other["state"] == "I":

            zombie = other.get("zombie") or create_zombie(zombie_type)

            probability = zombie.infection_probability(beta)

            if random.random() < probability:
                to_expose.add(id(person))

    # 3. Check removal of infected people
    for person in people:

        if person["state"] == "I":

            if random.random() < gamma:
                to_remove.add(id(person))

    # 4. Apply changes after checking the old states
    for person in people:

        if id(person) in to_expose:
            person["state"] = "E"
            person["exposed_days"] = 0

        if id(person) in to_remove:
            person["state"] = "R"
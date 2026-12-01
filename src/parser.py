
from pathlib import Path

from src.graph import Arc, TriggerRelation, Graph


def parse_instance(file_path: str) -> Graph:
    """
    Reads a Trigger Arc TSP instance.

    Supports:
    - Simplified relations with 3 fields.
    - Official MESS 2024 relations with 7 fields.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Instance file not found: {file_path}"
        )

    with path.open("r", encoding="utf-8") as file:
        lines = [
            line.strip()
            for line in file
            if line.strip()
        ]

    if not lines:
        raise ValueError("The instance file is empty.")

    # Read the header.
    try:
        header = lines[0].split()

        if len(header) != 3:
            raise ValueError

        num_nodes, num_arcs, num_relations = map(
            int, header
        )

    except ValueError:
        raise ValueError("Invalid instance header.")

    if num_nodes <= 0 or num_arcs < 0 or num_relations < 0:
        raise ValueError("Invalid instance dimensions.")

    expected_lines = 1 + num_arcs + num_relations

    if len(lines) != expected_lines:
        raise ValueError(
            f"Expected {expected_lines} lines, "
            f"but found {len(lines)}."
        )

    # Read arc definitions.
    arcs = []

    for i in range(1, 1 + num_arcs):
        try:
            values = lines[i].split()

            if len(values) != 4:
                raise ValueError

            arc_id, tail, head, cost = values

            arcs.append(
                Arc(
                    id=int(arc_id),
                    tail=int(tail),
                    head=int(head),
                    cost=float(cost)
                )
            )

        except ValueError:
            raise ValueError(
                f"Invalid arc data on line {i + 1}."
            )

    # Index arcs by their endpoints.
    arcs_by_endpoints = {}

    for arc in arcs:
        endpoints = (arc.tail, arc.head)

        arcs_by_endpoints.setdefault(
            endpoints, []
        ).append(arc)

    arcs_by_id = {
        arc.id: arc
        for arc in arcs
    }

    # Read trigger-target relationships.
    relations = []

    for i in range(1 + num_arcs, expected_lines):

        line_number = i + 1

        try:
            values = lines[i].split()

            if len(values) == 3:
                # Simplified format:
                # trigger_arc_id target_arc_id new_cost

                trigger_id, target_id, new_cost = values

                relation = TriggerRelation(
                    id=len(relations),
                    trigger_arc_id=int(trigger_id),
                    target_arc_id=int(target_id),
                    new_cost=float(new_cost)
                )

            elif len(values) == 7:
                # Official MESS 2024 format:
                # relation_id trigger_from trigger_to
                # target_arc_id target_from target_to new_cost

                (
                    relation_id,
                    trigger_from,
                    trigger_to,
                    target_id,
                    target_from,
                    target_to,
                    new_cost
                ) = values

                relation_id = int(relation_id)
                trigger_from = int(trigger_from)
                trigger_to = int(trigger_to)
                target_id = int(target_id)
                target_from = int(target_from)
                target_to = int(target_to)
                new_cost = float(new_cost)

                # Find the trigger arc using its endpoints.
                trigger_candidates = arcs_by_endpoints.get(
                    (trigger_from, trigger_to), []
                )

                if not trigger_candidates:
                    raise ValueError(
                        f"No trigger arc found from "
                        f"{trigger_from} to {trigger_to}."
                    )

                if len(trigger_candidates) > 1:
                    raise ValueError(
                        f"Ambiguous trigger arc from "
                        f"{trigger_from} to {trigger_to}: "
                        f"multiple arcs have these endpoints."
                    )

                trigger_id = trigger_candidates[0].id

                # Check that the target arc exists.
                if target_id not in arcs_by_id:
                    raise ValueError(
                        f"Target arc {target_id} does not exist."
                    )

                relation = TriggerRelation(
                    id=relation_id,
                    trigger_arc_id=trigger_id,
                    target_arc_id=target_id,
                    new_cost=new_cost,
                    trigger_from=trigger_from,
                    trigger_to=trigger_to,
                    target_from=target_from,
                    target_to=target_to
                )

            else:
                raise ValueError(
                    "A relation must contain either "
                    "3 or 7 fields."
                )

            relations.append(relation)

        except ValueError as error:
            raise ValueError(
                f"Invalid trigger relation on line "
                f"{line_number}: {error}"
            ) from error

    return Graph(
        num_nodes=num_nodes,
        arcs=arcs,
        relations=relations,
        depot=0
    )


from pathlib import Path

from src.graph import Arc, TriggerRelation, Graph


def parse_instance(file_path: str) -> Graph:
    """
    Reads a Trigger Arc TSP instance.

    Supported relation formats:
    - 3 fields: simplified legacy format.
    - 7 fields: previous transitional format.
    - 8 fields: official MESS 2024 format.

    The file is read line by line to reduce memory usage.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Instance file not found: {file_path}"
        )

    with path.open("r", encoding="utf-8") as file:

        # Iterate over non-empty lines without storing
        # the entire file in memory.
        lines = (
            (line_number, line.strip())
            for line_number, line in enumerate(file, start=1)
            if line.strip()
        )

        consumed_lines = 0

        try:
            header_line_number, header_line = next(lines)
            consumed_lines += 1
        except StopIteration:
            raise ValueError("The instance file is empty.")

        # Read the header.
        try:
            header = header_line.split()

            if len(header) != 3:
                raise ValueError

            num_nodes, num_arcs, num_relations = map(
                int, header
            )

        except ValueError as error:
            raise ValueError("Invalid instance header.") from error

        if num_nodes <= 0 or num_arcs < 0 or num_relations < 0:
            raise ValueError("Invalid instance dimensions.")

        expected_lines = 1 + num_arcs + num_relations

        # Read arcs.
        arcs = []

        for _ in range(num_arcs):

            try:
                line_number, line = next(lines)
                consumed_lines += 1
            except StopIteration:
                raise ValueError(
                    f"Expected {expected_lines} lines, "
                    f"but found {consumed_lines}."
                )

            try:
                values = line.split()

                if len(values) != 4:
                    raise ValueError(
                        "An arc must contain 4 fields."
                    )

                arc_id, tail, head, cost = values

                arcs.append(
                    Arc(
                        id=int(arc_id),
                        tail=int(tail),
                        head=int(head),
                        cost=float(cost)
                    )
                )

            except ValueError as error:
                raise ValueError(
                    f"Invalid arc data on line "
                    f"{line_number}: {error}"
                ) from error

        # Build lookup structures for arc references.
        arcs_by_id = {
            arc.id: arc
            for arc in arcs
        }

        arcs_by_endpoints = {}

        for arc in arcs:
            endpoints = (arc.tail, arc.head)
            arcs_by_endpoints.setdefault(
                endpoints, []
            ).append(arc)

        # Read trigger-target relationships.
        relations = []

        for _ in range(num_relations):

            try:
                line_number, line = next(lines)
                consumed_lines += 1
            except StopIteration:
                raise ValueError(
                    f"Expected {expected_lines} lines, "
                    f"but found {consumed_lines}."
                )

            try:
                values = line.split()

                if len(values) == 3:
                    # Simplified legacy format:
                    # trigger_arc_id target_arc_id new_cost

                    trigger_id, target_id, new_cost = values

                    relation = TriggerRelation(
                        id=len(relations),
                        trigger_arc_id=int(trigger_id),
                        target_arc_id=int(target_id),
                        new_cost=float(new_cost)
                    )

                elif len(values) == 7:
                    # Previous transitional format:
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

                    candidates = arcs_by_endpoints.get(
                        (trigger_from, trigger_to), []
                    )

                    if not candidates:
                        raise ValueError(
                            f"No trigger arc found from "
                            f"{trigger_from} to {trigger_to}."
                        )

                    if len(candidates) > 1:
                        raise ValueError(
                            f"Ambiguous trigger arc from "
                            f"{trigger_from} to {trigger_to}."
                        )

                    trigger_id = candidates[0].id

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

                elif len(values) == 8:
                    # Official MESS 2024 format:
                    # relation_id
                    # trigger_arc_id trigger_from trigger_to
                    # target_arc_id target_from target_to
                    # new_cost

                    (
                        relation_id,
                        trigger_id,
                        trigger_from,
                        trigger_to,
                        target_id,
                        target_from,
                        target_to,
                        new_cost
                    ) = values

                    relation_id = int(relation_id)
                    trigger_id = int(trigger_id)
                    trigger_from = int(trigger_from)
                    trigger_to = int(trigger_to)
                    target_id = int(target_id)
                    target_from = int(target_from)
                    target_to = int(target_to)
                    new_cost = float(new_cost)

                    if trigger_id not in arcs_by_id:
                        raise ValueError(
                            f"Trigger arc {trigger_id} does not exist."
                        )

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
                        "A relation must contain 3, 7, or 8 fields."
                    )

                relations.append(relation)

            except ValueError as error:
                raise ValueError(
                    f"Invalid trigger relation on line "
                    f"{line_number}: {error}"
                ) from error

        # Check whether extra non-empty lines exist.
        extra_line = next(lines, None)

        if extra_line is not None:
            total_lines = consumed_lines + 1

            for _ in lines:
                total_lines += 1

            raise ValueError(
                f"Expected {expected_lines} lines, "
                f"but found {total_lines}."
            )

    return Graph(
        num_nodes=num_nodes,
        arcs=arcs,
        relations=relations,
        depot=0
    )


from dataclasses import dataclass


@dataclass
class Arc:
    """
    Represents a directed arc in the graph.
    """

    id: int
    tail: int
    head: int
    cost: float


@dataclass
class TriggerRelation:
    """
    Represents a trigger-target relationship between two arcs.

    The endpoint fields are optional to preserve compatibility
    with the simplified instance format.
    """

    id: int
    trigger_arc_id: int
    target_arc_id: int
    new_cost: float

    trigger_from: int | None = None
    trigger_to: int | None = None
    target_from: int | None = None
    target_to: int | None = None


@dataclass
class Graph:
    """
    Represents the directed graph for the Trigger Arc TSP problem.
    """

    num_nodes: int
    arcs: list[Arc]
    relations: list[TriggerRelation]
    depot: int = 0

    def __post_init__(self):

        # Check the number of nodes.
        if self.num_nodes <= 0:
            raise ValueError(
                "The graph must have at least one node."
            )

        # Check that the depot is a valid node.
        if not 0 <= self.depot < self.num_nodes:
            raise ValueError(
                "The depot is not a valid node."
            )

        # Check that arc IDs are unique.
        arc_ids = [arc.id for arc in self.arcs]

        if len(arc_ids) != len(set(arc_ids)):
            raise ValueError(
                "Arc IDs must be unique."
            )

        # Create an arc lookup dictionary.
        arcs_by_id = {
            arc.id: arc
            for arc in self.arcs
        }

        # Validate all arcs.
        for arc in self.arcs:

            if not 0 <= arc.tail < self.num_nodes:
                raise ValueError(
                    f"Invalid tail node in arc {arc.id}."
                )

            if not 0 <= arc.head < self.num_nodes:
                raise ValueError(
                    f"Invalid head node in arc {arc.id}."
                )

            if arc.cost < 0:
                raise ValueError(
                    f"Invalid cost in arc {arc.id}."
                )

        # Check that relation IDs are unique.
        relation_ids = [
            relation.id
            for relation in self.relations
        ]

        if len(relation_ids) != len(set(relation_ids)):
            raise ValueError(
                "Relation IDs must be unique."
            )

        # Validate trigger-target relationships.
        for relation in self.relations:

            if relation.trigger_arc_id not in arcs_by_id:
                raise ValueError(
                    f"Trigger arc {relation.trigger_arc_id} "
                    f"does not exist."
                )

            if relation.target_arc_id not in arcs_by_id:
                raise ValueError(
                    f"Target arc {relation.target_arc_id} "
                    f"does not exist."
                )

            if relation.new_cost < 0:
                raise ValueError(
                    f"Invalid new cost in relation {relation.id}."
                )

            # Check whether endpoint information is complete.
            endpoints = [
                relation.trigger_from,
                relation.trigger_to,
                relation.target_from,
                relation.target_to
            ]

            if any(value is not None for value in endpoints):

                if any(value is None for value in endpoints):
                    raise ValueError(
                        f"Incomplete endpoint information "
                        f"in relation {relation.id}."
                    )

                trigger_arc = arcs_by_id[
                    relation.trigger_arc_id
                ]

                target_arc = arcs_by_id[
                    relation.target_arc_id
                ]

                # Verify trigger arc endpoints.
                if (
                    relation.trigger_from != trigger_arc.tail
                    or relation.trigger_to != trigger_arc.head
                ):
                    raise ValueError(
                        f"Trigger arc endpoints do not match "
                        f"arc {relation.trigger_arc_id} "
                        f"in relation {relation.id}."
                    )

                # Verify target arc endpoints.
                if (
                    relation.target_from != target_arc.tail
                    or relation.target_to != target_arc.head
                ):
                    raise ValueError(
                        f"Target arc endpoints do not match "
                        f"arc {relation.target_arc_id} "
                        f"in relation {relation.id}."
                    )


from dataclasses import dataclass, field


@dataclass(slots=True)
class Arc:
    """
    Represents a directed arc in the graph.
    """

    id: int
    tail: int
    head: int
    cost: float


@dataclass(slots=True)
class TriggerRelation:
    """
    Represents a trigger-target relationship between two arcs.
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

    arcs_by_id: dict[int, Arc] = field(
        init=False, repr=False
    )

    outgoing_arcs: list[list[Arc]] = field(
        init=False, repr=False
    )

    relation_heads: dict[int, int] = field(
        init=False, repr=False
    )

    relation_tails: dict[int, int] = field(
        init=False, repr=False
    )

    relation_next: list[int] = field(
        init=False, repr=False
    )

    def __post_init__(self):

        if self.num_nodes <= 0:
            raise ValueError(
                "The graph must have at least one node."
            )

        if not 0 <= self.depot < self.num_nodes:
            raise ValueError(
                "The depot is not a valid node."
            )

        # Build arc lookup and adjacency structures.
        self.arcs_by_id = {}
        self.outgoing_arcs = [
            [] for _ in range(self.num_nodes)
        ]

        for arc in self.arcs:

            if arc.id in self.arcs_by_id:
                raise ValueError(
                    "Arc IDs must be unique."
                )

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

            self.arcs_by_id[arc.id] = arc
            self.outgoing_arcs[arc.tail].append(arc)

        # Initialize compact trigger-relation indexes.
        relation_ids = set()

        self.relation_heads = {}
        self.relation_tails = {}
        self.relation_next = [-1] * len(self.relations)

        for index, relation in enumerate(self.relations):

            if relation.id in relation_ids:
                raise ValueError(
                    "Relation IDs must be unique."
                )

            relation_ids.add(relation.id)

            if relation.trigger_arc_id not in self.arcs_by_id:
                raise ValueError(
                    f"Trigger arc {relation.trigger_arc_id} "
                    f"does not exist."
                )

            if relation.target_arc_id not in self.arcs_by_id:
                raise ValueError(
                    f"Target arc {relation.target_arc_id} "
                    f"does not exist."
                )

            if relation.new_cost < 0:
                raise ValueError(
                    f"Invalid new cost in relation {relation.id}."
                )

            # Check whether endpoint information is complete.
            endpoints = (
                relation.trigger_from,
                relation.trigger_to,
                relation.target_from,
                relation.target_to
            )

            if any(value is not None for value in endpoints):

                if any(value is None for value in endpoints):
                    raise ValueError(
                        f"Incomplete endpoint information "
                        f"in relation {relation.id}."
                    )

                trigger_arc = self.arcs_by_id[
                    relation.trigger_arc_id
                ]

                target_arc = self.arcs_by_id[
                    relation.target_arc_id
                ]

                if (
                    relation.trigger_from != trigger_arc.tail
                    or relation.trigger_to != trigger_arc.head
                ):
                    raise ValueError(
                        f"Trigger arc endpoints do not match "
                        f"arc {relation.trigger_arc_id} "
                        f"in relation {relation.id}."
                    )

                if (
                    relation.target_from != target_arc.tail
                    or relation.target_to != target_arc.head
                ):
                    raise ValueError(
                        f"Target arc endpoints do not match "
                        f"arc {relation.target_arc_id} "
                        f"in relation {relation.id}."
                    )

            # Append the relation while preserving its original order.
            trigger_id = relation.trigger_arc_id

            if trigger_id not in self.relation_heads:
                self.relation_heads[trigger_id] = index
            else:
                previous_tail = self.relation_tails[trigger_id]
                self.relation_next[previous_tail] = index

            self.relation_tails[trigger_id] = index

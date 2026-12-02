
from src.graph import Graph


def evaluate_route_cost(graph: Graph, route: list[int]) -> float:
    """
    Calculates the total cost of a route while considering
    trigger-target relationships.

    A trigger arc can change the cost of a target arc only
    if the target arc has not yet been traversed.

    If multiple relations affect the same target arc,
    the last applicable relation in the original input order
    determines its cost.
    """

    pending_costs = {}
    traversed_arcs = set()
    total_cost = 0.0

    for arc_id in route:

        # Find the current arc using the precomputed index.
        arc = graph.arcs_by_id.get(arc_id)

        if arc is None:
            raise ValueError(
                f"Arc {arc_id} does not exist."
            )

        # Use the updated cost if a trigger changed it.
        current_cost = pending_costs.get(
            arc_id,
            arc.cost
        )

        total_cost += current_cost

        # Mark this arc as already traversed.
        traversed_arcs.add(arc_id)

        # Get the first relation associated with this trigger arc.
        relation_index = graph.relation_heads.get(
            arc_id,
            -1
        )

        # Process relations in their original input order.
        while relation_index != -1:

            relation = graph.relations[relation_index]

            target_id = relation.target_arc_id

            # A relation cannot change an arc that was
            # already traversed.
            if target_id not in traversed_arcs:

                pending_costs[target_id] = relation.new_cost

            # Move to the next relation in the linked structure.
            relation_index = graph.relation_next[
                relation_index
            ]

    return total_cost

"""Route the new joint policy through HMAOS's existing approval coordinator."""
from .agents import coordinate
from .joint_allocation import allocate
from .twin import Action


def joint_policy(requests,caps,budget):
    planned=allocate(requests,caps,budget,'minimax')
    # Indices identify separate requests only; no measured spatial adjacency inferred.
    actions=[Action((i,0),irrigation_mm=value) for i,value in enumerate(planned)]
    approved,audit=coordinate(actions,irrigation_budget_mm=budget)
    values=[a.irrigation_mm for a in approved]
    if any(v>min(c,r)+1e-9 for v,c,r in zip(values,caps,requests)):
        raise ValueError('Coordinator output violates plot permissions')
    audit.update(evidence_status='illustrative_permissions_only',optimizer='known_minimax_water_filling',
                 farm_outcome_validated=False)
    return values,audit

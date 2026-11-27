"""Known minimax water filling under explicit requests/caps, not a crop model."""
import math


def allocate(requests, caps, budget, method="minimax"):
    if len(requests)!=len(caps) or not all(math.isfinite(v) and v>=0 for v in [*requests,*caps,budget]):
        raise ValueError("Matching finite nonnegative requests, caps and budget required")
    allowed=[min(r,c) for r,c in zip(requests,caps)]
    if method=="sequential":
        result=[]
        left=budget
        for need in allowed:
            water=min(need,left)
            result.append(water)
            left-=water
        return result
    if method=="proportional":
        fraction=min(1.,budget/sum(allowed)) if sum(allowed) else 0.
        return [fraction*a for a in allowed]
    if method!="minimax":
        raise ValueError("Unknown allocator")
    if sum(allowed)<=budget:
        return allowed
    # Minimize max_i (request_i - water_i)/request_i subject to common budget.
    # Requests capped below need impose an irreducible lower bound on the objective.
    low=max((1-c/r for r,c in zip(requests,allowed) if r>0),default=0.)
    high=1.
    for _ in range(80):
        level=(low+high)/2
        required=[min(c,max(0.,(1-level)*r)) for r,c in zip(requests,allowed)]
        if sum(required)>budget:low=level
        else:high=level
    result=[min(c,max(0.,(1-high)*r)) for r,c in zip(requests,allowed)]
    remaining=max(0.,budget-sum(result))
    gaps=[c-a for c,a in zip(allowed,result)]
    fill=min(1.,remaining/sum(gaps)) if sum(gaps)>0 else 0.
    return [a+fill*g for a,g in zip(result,gaps)]


def worst_unmet(requests,allocation):
    return max((max(0.,r-a)/r for r,a in zip(requests,allocation) if r>0),default=0.)

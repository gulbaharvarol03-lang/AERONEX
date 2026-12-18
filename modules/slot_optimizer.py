"""Exact assignment of independently verified, prevalidated exclusive slots.
Not an operational scheduler; shared resources must already be reserved.
"""
from itertools import product

def optimize(tasks, options, *, evidence_verified=False):
    if not tasks:
        return {"status":"blocked_no_verified_tasks","assignments":[]}
    if not evidence_verified:
        return {"status":"blocked_unverified_evidence","assignments":[]}
    if len(set(tasks)) != len(tasks):
        raise ValueError("Duplicate tasks")
    from ortools.sat.python import cp_model
    model=cp_model.CpModel()
    choices={}
    for task in tasks:
        for slot in options.get(task, []):
            key=(task,slot)
            if key in choices:
                raise ValueError("Duplicate option")
            choices[key]=model.NewBoolVar(str(key))
        model.Add(sum(v for (t,s),v in choices.items() if t==task)==1)
    for slot in {s for t,s in choices}:
        model.Add(sum(v for (t,s),v in choices.items() if s==slot)<=1)
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=30
    status=solver.Solve(model)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        return {"status":solver.StatusName(status),"assignments":[]}
    return {"status":"feasible_prevalidated_assignment","assignments":[{"task":t,"slot":s} for (t,s),v in choices.items() if solver.Value(v)]}

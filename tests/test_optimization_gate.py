import pandas as pd
from modules.optimization_gate import assess
from modules.slot_optimizer import optimize

def test_no_verified_tasks():
    assert assess(pd.DataFrame())["status"] == "blocked"
    assert optimize([], {}) == {"status":"blocked_no_verified_tasks","assignments":[]}

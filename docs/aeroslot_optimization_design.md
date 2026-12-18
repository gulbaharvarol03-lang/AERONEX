# AeroSlot optimization design (proposed)
Status: design only; no operational validation or solver results.

## Evidence
- FAA 14 CFR 121.367: https://www.faa.gov/sites/faa.gov/files/2022-11/121.367.pdf
- FAA AC 120-17B: https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_120-17B.pdf
- 14 CFR Part 121: https://www.govinfo.gov/content/pkg/CFR-2026-title14-vol3/xhtml/CFR-2026-title14-vol3-part121.html
- Example AD labor estimates: https://www.govinfo.gov/content/pkg/FR-2022-06-03/pdf/2022-11962.pdf
Labor-hours are not elapsed maintenance duration. AD applicability and operator-approved task instructions must be established independently.

## Inputs
Observed BTS intervals are retrospective observations, not future available slots. Prospective schedules, aircraft-specific authorized task requirements, elapsed duration, preparation/release buffers, deadlines, station capability, staff qualifications and capacity, parts availability and verified costs are required. Missing inputs remain unknown, not zero or assumed available. No synthetic research data.

## Formulation
Proposed CP-SAT optional interval variables for task j and candidate slot s, assignment x[j,s] binary, start t[j,s] in integer UTC minutes. Each required task must be assigned exactly once within its authorized deadline or the model reports infeasibility; no automatic deferral. Eligibility requires same aircraft, approved station and task capability, verified parts and personnel. Start >= max(slot start + preparation buffer, task release time, part availability); end = start + verified elapsed duration; end + release buffer <= min(slot end, task deadline). No overlapping tasks on aircraft unless explicitly authorized; cumulative resource constraints for staff and facilities and inventory balance for parts. No airworthiness release decisions.
Objective: lexicographically minimize verified schedule disruption then verified logistics cost, subject to hard safety constraints. If costs absent, omit cost objective and disclose. No invented weights. Historical evaluation must avoid using actual future departure as a prospective feature.

## Validation plan
First reproduce exact repository code on raw data and run CI; draft PR remains unmerged. Then evaluate observed interval coverage and data gaps, source task-specific durations and capacity, and only solve verified instances. Compare with earliest-feasible baseline under identical constraints; report feasibility, unassigned/infeasible cases, runtime and verified objective values. No claimed delay or cost savings without counterfactual evidence.

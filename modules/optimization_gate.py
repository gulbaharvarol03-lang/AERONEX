"""Reject unsupported scheduling requests before any optimization."""
import pandas as pd

REQUIRED = ('task_id','tail','airport','duration_minutes','release_utc','deadline_utc',
            'applicability_evidence','due_evidence','duration_evidence',
            'capacity_evidence','parts_evidence','staff_evidence','schedule_evidence')

def assess(tasks: pd.DataFrame):
    if tasks.empty:
        return {'status':'blocked','reason':'No verified maintenance tasks','count':0}
    missing = sorted(set(REQUIRED)-set(tasks.columns))
    if missing:
        return {'status':'blocked','reason':'Missing fields: '+', '.join(missing),'count':len(tasks)}
    if tasks[list(REQUIRED)].isna().any().any():
        return {'status':'blocked','reason':'Incomplete evidence','count':len(tasks)}
    if tasks.task_id.duplicated().any():
        return {'status':'blocked','reason':'Duplicate task identifiers','count':len(tasks)}
    # Nonempty references are not proof of authenticity. No automatic approval.
    return {'status':'manual_verification_required','reason':'Evidence and resource constraints require independent validation','count':len(tasks)}

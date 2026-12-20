import pandas as pd

def readiness(candidates):
    required={'tail','ad_id','status','optimization_ready'}
    if not required.issubset(candidates.columns):
        raise ValueError('Missing candidate fields')
    if candidates.duplicated(['tail','ad_id']).any():
        raise ValueError('Duplicate candidate')
    # Model screening is not an authorization or a verified task instance.
    out=candidates[['tail','ad_id']].copy()
    out['decision']='blocked_unverified_task'
    out['missing_evidence']='historical_identity;applicability;due_status;elapsed_duration;station_capacity;parts;staff;prospective_schedule'
    return out

if __name__=='__main__':
    import sys
    out=readiness(pd.read_csv(sys.argv[1]))
    out.to_csv(sys.argv[2],index=False)
    print(out.decision.value_counts().to_string())

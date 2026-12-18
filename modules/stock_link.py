import pandas as pd

def link(reports, pairs):
    key='OperatorControlNumber_normalized'
    cols=[key,'available_at_utc','event_date','AircraftMake_normalized','AircraftSerialNumber_normalized','RegistryNNumber_normalized','JASCCode_normalized','PartNumber','ComponentPartNumber']
    d=reports[cols].copy()
    if d[key].isna().any() or d[key].duplicated().any(): raise ValueError('Invalid report identifiers')
    d=d.set_index(key)
    if not set(pairs.report_id).union(pairs.prior_report_id).issubset(d.index): raise ValueError('Unknown report ID')
    rows=[]
    for p in pairs.itertuples(index=False):
        q=d.loc[p.report_id]; h=d.loc[p.prior_report_id]
        identity=cols[3:7]
        if q[identity].isna().any() or h[identity].isna().any() or not q[identity].eq(h[identity]).all(): raise ValueError('Identity mismatch')
        if not (pd.Timestamp(h.available_at_utc)<pd.Timestamp(q.available_at_utc) and pd.Timestamp(h.event_date)<pd.Timestamp(q.event_date)): raise ValueError('Temporal leakage')
        for field in ['PartNumber','ComponentPartNumber']:
            v=h[field]
            if pd.notna(v) and str(v).strip().upper() not in ('','NAN','NONE','N/A','UNKNOWN'):
                rows.append(dict(report_id=p.report_id,prior_report_id=p.prior_report_id,similarity=p.similarity,field=field,part_identifier=str(v).strip(),status='historical_candidate_only'))
    return pd.DataFrame(rows,columns=['report_id','prior_report_id','similarity','field','part_identifier','status'])

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('reports');a.add_argument('pairs');a.add_argument('output');x=a.parse_args()
    p=pd.read_csv(x.pairs,dtype={'report_id':str,'prior_report_id':str});d=pd.read_csv(x.reports,dtype=str,low_memory=False);o=link(d,p);o.to_csv(x.output,index=False);print(len(p),len(o),o.report_id.nunique(),o.field.value_counts().to_dict())

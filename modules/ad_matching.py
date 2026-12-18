"""Retrospective model-family screening only; never assigns maintenance."""
import pandas as pd
import re

def screen(aircraft, directives, as_of='2025-12-01'):
    if aircraft['tail'].duplicated().any():
        raise ValueError('Duplicate aircraft tail')
    rows=[]
    for a in aircraft.to_dict('records'):
        model=str(a['MODEL']).strip().upper()
        # Conservative NG candidate pattern, not type-certificate validation.
        if str(a['MFR']).strip().upper()!='BOEING' or not re.fullmatch(r'737-[6789][A-Z0-9]{2}(?:ER|C)?',model) or model=='737-8200':
            continue
        for d in directives.to_dict('records'):
            if d['ad_id'] not in {'2025-15-01','2025-19-12'}:
                continue
            date=pd.to_datetime(d['effective_date'],errors='coerce')
            if pd.isna(date) or date>pd.Timestamp(as_of):
                continue
            rows.append(dict(tail=a['tail'],model=model,ad_id=d['ad_id'],identity_status=a['identity_status'],status='model_candidate_only',optimization_ready=False))
    return pd.DataFrame(rows).drop_duplicates()

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('aircraft');p.add_argument('directives');p.add_argument('output');a=p.parse_args()
    screen(pd.read_csv(a.aircraft),pd.read_csv(a.directives)).to_csv(a.output,index=False)

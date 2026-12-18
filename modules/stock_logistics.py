"""Rank documented transfer options for one independently verified demand.
No inventory reservation or airworthiness decision is performed.
"""
import pandas as pd
import numpy as np

REQUIRED = ['part_identifier','origin','destination','available_quantity',
            'arrival_utc','inventory_as_of_utc','valid_until_utc','cost',
            'currency','inventory_evidence','transfer_evidence','cost_evidence']

def recommend(options, *, part, destination, quantity, as_of, deadline,
              demand_verified=False, currency=None):
    if not demand_verified:
        return {'status':'blocked_unverified_demand','options':[]}
    if options.empty:
        return {'status':'blocked_no_inventory_transfer_data','options':[]}
    missing=set(REQUIRED)-set(options.columns)
    if missing:
        return {'status':'blocked_missing_fields','missing':sorted(missing),'options':[]}
    now=pd.to_datetime(as_of,utc=True,errors='raise')
    due=pd.to_datetime(deadline,utc=True,errors='raise')
    if not part or not destination or not currency or not np.isfinite(quantity) or quantity<=0 or quantity%1 or pd.isna(now) or pd.isna(due) or due<now:
        raise ValueError('Invalid demand parameters')
    d=options.loc[options.part_identifier.eq(part)&options.destination.eq(destination)&options.currency.eq(currency),REQUIRED].copy()
    for c in ['arrival_utc','inventory_as_of_utc','valid_until_utc']:
        d[c]=pd.to_datetime(d[c],utc=True,errors='coerce')
    for c in ['available_quantity','cost']:
        d[c]=pd.to_numeric(d[c],errors='coerce')
    evidence=['inventory_evidence','transfer_evidence','cost_evidence','origin']
    valid=d[evidence].fillna('').astype(str).apply(lambda s:s.str.strip().ne('')).all(axis=1)
    valid &= np.isfinite(d.available_quantity)&np.isfinite(d.cost)
    valid &= d.available_quantity.ge(quantity)&d.available_quantity.mod(1).eq(0)&d.cost.ge(0)
    valid &= d.inventory_as_of_utc.le(now)&d.valid_until_utc.ge(now)
    valid &= d.arrival_utc.ge(now)&d.arrival_utc.le(due)
    d=d.loc[valid].drop_duplicates().sort_values(['cost','arrival_utc','origin'])
    if d.empty:
        return {'status':'no_documented_feasible_option','options':[]}
    for c in ['arrival_utc','inventory_as_of_utc','valid_until_utc']:
        d[c]=d[c].astype(str)
    return {'status':'candidate_options_require_manual_verification','options':d.to_dict('records')}

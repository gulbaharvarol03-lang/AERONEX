import pandas as pd
import hashlib
from pathlib import Path

def match_inventory(candidates, inventory):
    required={'part_number','qty','condition'}
    if not required.issubset(inventory.columns):
        raise ValueError('Missing inventory columns')
    if 'part_identifier' not in candidates:
        raise ValueError('Missing candidate identifier')
    inv=inventory.copy()
    c=candidates.copy()
    inv['part_number']=inv.part_number.astype('string').str.strip()
    c['part_identifier']=c.part_identifier.astype('string').str.strip()
    inv=inv[inv.part_number.notna() & inv.part_number.ne('')]
    c=c[c.part_identifier.notna() & c.part_identifier.ne('')]
    result=c.merge(inv,left_on='part_identifier',right_on='part_number',how='inner')
    result['inventory_status']='supplier_listed_only'
    result['optimization_ready']=False
    return result

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('candidates'); p.add_argument('inventory'); p.add_argument('output'); a=p.parse_args()
    c=pd.read_csv(a.candidates,dtype=str,keep_default_na=False)
    i=pd.read_csv(a.inventory,dtype=str,keep_default_na=False)
    r=match_inventory(c,i); r.to_csv(a.output,index=False)
    print('inventory_sha256',hashlib.sha256(Path(a.inventory).read_bytes()).hexdigest())
    print('inventory_rows',len(i),'candidate_rows',len(c),'matched_rows',len(r),'optimization_ready',int(r.optimization_ready.sum()))

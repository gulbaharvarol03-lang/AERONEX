import argparse
import pandas as pd

def analyze(paths):
    cols=['OperatorControlNumber','SubmissionDate','AircraftMake','AircraftModel','JASCCode','PartNumber','ComponentPartNumber']
    frames=[]
    for p in paths:
        d=pd.read_csv(p,usecols=cols,dtype=str)
        for c in cols:
            d[c]=d[c].str.strip().replace({'':pd.NA,'nan':pd.NA,'None':pd.NA,'N/A':pd.NA,'UNKNOWN':pd.NA})
        d['year']=pd.to_datetime(d.SubmissionDate,errors='coerce').dt.year
        frames.append(d)
    d=pd.concat(frames,ignore_index=True)
    if d.OperatorControlNumber.isna().any() or d.OperatorControlNumber.duplicated().any() or d.year.isna().any():
        raise ValueError('Missing/duplicate report IDs or invalid submission dates')
    totals=d.groupby('year').size().rename('all_reports')
    out=[]
    for field in ['PartNumber','ComponentPartNumber']:
        g=d.dropna(subset=[field]).groupby(['year','AircraftMake','AircraftModel','JASCCode',field],dropna=False).size().rename('report_count').reset_index().rename(columns={field:'part_identifier'})
        g['field']=field
        g=g.join(totals,on='year')
        g['reports_per_10000']=g.report_count/g.all_reports*10000
        out.append(g)
    return pd.concat(out,ignore_index=True),totals

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('files',nargs='+')
    p.add_argument('--output',required=True)
    a=p.parse_args()
    g,t=analyze(a.files)
    g.to_csv(a.output,index=False)
    print(t.to_string())
    print(g.groupby(['year','field']).report_count.sum().to_string())

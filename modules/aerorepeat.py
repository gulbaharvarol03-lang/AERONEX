"""Retrospective report similarity; not diagnosis or failure prediction."""
import argparse
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

KEYS=['AircraftMake_normalized','AircraftSerialNumber_normalized','RegistryNNumber_normalized','JASCCode_normalized']
COLS=KEYS+['OperatorControlNumber_normalized','Discrepancy','event_date','available_at_utc','recurrence_eligible']


def _read_input(path):
    """Read and validate a real processed SDR upload with user-facing errors."""
    try:
        d = pd.read_csv(path, dtype=str, low_memory=False)
    except pd.errors.EmptyDataError as exc:
        raise ValueError('AeroRepeat girdisi boş: CSV dosyasında başlık veya veri satırı bulunmuyor.') from exc
    missing = [column for column in COLS if column not in d.columns]
    if missing:
        raise ValueError('AeroRepeat için gerekli kolonlar eksik: ' + ', '.join(missing) + '. Lütfen ön işlenmiş FAA SDR CSV dosyasını yükleyin.')
    if d.empty:
        raise ValueError('AeroRepeat girdisi yalnızca başlık içeriyor; analiz için en az bir veri satırı gerekli.')
    return d.loc[:, COLS]


def analyze(path, window_days=365, progress=None):
    def notify(stage, done=0, total=0):
        if progress is not None:
            progress(stage, done, total)
    notify('read')
    d=_read_input(path)
    notify('prepare')
    d=d[d.recurrence_eligible.str.lower().eq('true')].dropna(subset=KEYS+['Discrepancy']).copy()
    d['available']=pd.to_datetime(d.available_at_utc,utc=True,format='mixed')
    d['event']=pd.to_datetime(d.event_date,utc=True)
    d=d.sort_values('available').reset_index(drop=True)
    train=d.available.lt(pd.Timestamp('2024-01-01',tz='UTC'))
    v=TfidfVectorizer(ngram_range=(1,2),min_df=3,max_features=80000,sublinear_tf=True,dtype=np.float32)
    notify('fit')
    v.fit(d.loc[train,'Discrepancy'])
    notify('transform')
    x=v.transform(d.Discrepancy)
    x.sort_indices()
    rows=[]
    groups=d.groupby(KEYS,sort=False)
    total=int(groups.ngroups)
    notify('compare',0,total)
    for count,(_,g) in enumerate(groups,1):
        if count>1 and (count-1)%100==0:
            notify('compare',count-1,total)
        if len(g)<2: continue
        ix=g.index.to_numpy(); a=g.available.to_numpy(dtype='datetime64[ns]').astype('int64'); e=g.event.to_numpy(dtype='datetime64[ns]').astype('int64')
        for lo in range(0,len(ix),128):
            hi=min(lo+128,len(ix))
            sim=(x[ix[lo:hi]] @ x[ix].T).toarray()
            for j in range(lo,hi):
                if train.iloc[ix[j]]: continue
                eligible=np.flatnonzero((a<a[j]) & (e<e[j]) & (e>=e[j]-window_days*86400*10**9))
                if not len(eligible): continue
                scores=sim[j-lo,eligible]; k=int(scores.argmax()); c=ix[eligible[k]]
                rows.append((d.at[ix[j],'OperatorControlNumber_normalized'],d.at[c,'OperatorControlNumber_normalized'],d.at[ix[j],'available'].year,float(scores[k]),len(eligible)))
    notify('compare',total,total)
    return pd.DataFrame(rows,columns=['report_id','prior_report_id','submission_year','similarity','candidate_count'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path');p.add_argument('--output',default='repeat_candidates.csv');a=p.parse_args();r=analyze(a.path);r.to_csv(a.output,index=False);print(r.groupby('submission_year').similarity.agg(['count','median','mean']))

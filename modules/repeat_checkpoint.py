"""Resume real SDR analysis at group boundaries using a local SQLite checkpoint."""
import argparse
import hashlib
import json
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from modules.aerorepeat import KEYS, COLS

def run(path, checkpoint, output, window_days=365):
    if window_days <= 0:
        raise ValueError("window_days must be positive")
    with open(path,"rb") as f:
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    config=json.dumps([digest,window_days,sklearn.__version__,pd.__version__,np.__version__,hashlib.sha256(Path(__file__).read_bytes()).hexdigest()])
    d=pd.read_csv(path,usecols=COLS,dtype=str)
    d=d[d.recurrence_eligible.str.lower().eq("true")].dropna(subset=KEYS+["Discrepancy"]).copy()
    d["available"]=pd.to_datetime(d.available_at_utc,utc=True,format="mixed")
    d["event"]=pd.to_datetime(d.event_date,utc=True)
    d=d.sort_values("available").reset_index(drop=True)
    train=d.available.lt(pd.Timestamp("2024-01-01",tz="UTC"))
    v=TfidfVectorizer(ngram_range=(1,2),min_df=3,max_features=80000,sublinear_tf=True,dtype=np.float32)
    v.fit(d.loc[train,"Discrepancy"])
    x=v.transform(d.Discrepancy)
    x.sort_indices()
    with sqlite3.connect(checkpoint) as db:
        db.execute("CREATE TABLE IF NOT EXISTS metadata (config TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS done (group_key TEXT PRIMARY KEY)")
        db.execute("CREATE TABLE IF NOT EXISTS results (report_id TEXT PRIMARY KEY, prior_report_id TEXT, submission_year INTEGER, similarity REAL, candidate_count INTEGER)")
        old=db.execute("SELECT config FROM metadata").fetchone()
        if old and old[0]!=config:
            raise ValueError("Checkpoint belongs to a different input or configuration")
        if not old:
            db.execute("INSERT INTO metadata VALUES (?)",(config,))
            db.commit()
        done={r[0] for r in db.execute("SELECT group_key FROM done")}
        groups=d.groupby(KEYS,sort=False)
        for n,(key,g) in enumerate(groups):
            token=json.dumps(key)
            if token in done:
                continue
            rows=[]
            ix=g.index.to_numpy()
            a=g.available.to_numpy(dtype="datetime64[ns]").astype("int64")
            e=g.event.to_numpy(dtype="datetime64[ns]").astype("int64")
            if len(ix)>1:
                for j in range(len(ix)):
                    if train.iloc[ix[j]]:
                        continue
                    eligible=np.flatnonzero((a<a[j]) & (e<e[j]) & (e>=e[j]-window_days*86400*10**9))
                    if not len(eligible):
                        continue
                    scores=(x[ix[j]] @ x[ix[eligible]].T).toarray().ravel()
                    k=int(scores.argmax())
                    c=ix[eligible[k]]
                    rows.append((d.at[ix[j],"OperatorControlNumber_normalized"],d.at[c,"OperatorControlNumber_normalized"],int(d.at[ix[j],"available"].year),float(scores[k]),len(eligible)))
            with db:
                db.executemany("INSERT INTO results VALUES (?,?,?,?,?)",rows)
                db.execute("INSERT INTO done VALUES (?)",(token,))
            if n%1000==0:
                print("Groups visited:",n+1,flush=True)
        if db.execute("SELECT COUNT(*) FROM done").fetchone()[0]!=groups.ngroups:
            raise RuntimeError("Incomplete checkpoint")
        result=pd.read_sql_query("SELECT * FROM results ORDER BY report_id",db)
        result.to_csv(output,index=False)
        print(result.groupby("submission_year").similarity.agg(["count","mean","median"]))
        return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("path")
    p.add_argument("--checkpoint",required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    run(a.path,a.checkpoint,a.output)

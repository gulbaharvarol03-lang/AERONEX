"""Compare scores on existing historical pairs, not retrieval accuracy."""
import argparse
import pandas as pd
import numpy as np
from modules.stock_link import link

def compare(reports, pairs, model):
    # Reuse historical identity and time validation before scoring.
    link(reports, pairs)
    if pairs.empty:
        return pairs.assign(semantic_similarity=pd.Series(dtype=float), hybrid_similarity=pd.Series(dtype=float))
    d=reports.set_index("OperatorControlNumber_normalized")
    ids=pd.unique(pd.concat([pairs.report_id,pairs.prior_report_id],ignore_index=True))
    texts=d.loc[ids,"Discrepancy"]
    if texts.isna().any() or texts.str.strip().eq("").any():
        raise ValueError("Missing report text")
    vectors=model.encode(texts.tolist(),normalize_embeddings=True,batch_size=32,show_progress_bar=False)
    lookup=dict(zip(ids,vectors))
    out=pairs.copy()
    out["semantic_similarity"]=[float(np.clip(np.dot(lookup[a],lookup[b]),-1,1)) for a,b in zip(out.report_id,out.prior_report_id)]
    baseline=pd.to_numeric(out.similarity,errors="raise")
    if not baseline.between(0,1.000001).all():
        raise ValueError("Invalid baseline score")
    out["hybrid_similarity"]=0.5*baseline+0.5*out.semantic_similarity.clip(0,1)
    return out

if __name__=="__main__":
    from sentence_transformers import SentenceTransformer
    p=argparse.ArgumentParser()
    p.add_argument("reports")
    p.add_argument("pairs")
    p.add_argument("output")
    a=p.parse_args()
    model=SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2",device="cpu",trust_remote_code=False)
    out=compare(pd.read_csv(a.reports,dtype=str,low_memory=False),pd.read_csv(a.pairs,dtype={"report_id":str,"prior_report_id":str}),model)
    out.to_csv(a.output,index=False)
    print(out[["similarity","semantic_similarity","hybrid_similarity"]].describe())

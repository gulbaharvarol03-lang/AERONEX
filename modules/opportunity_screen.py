"""Descriptive retrospective interval coverage; not maintenance feasibility."""
import pandas as pd

def summarize(intervals, candidates):
    tails = candidates['tail'].dropna().unique()
    columns = [c for c in ('TAIL_NUM', 'Tail_Number') if c in intervals]
    if len(columns) != 1:
        raise ValueError('Expected exactly one aircraft tail column')
    subset = intervals.loc[intervals[columns[0]].isin(tails)].copy()
    minutes = pd.to_numeric(subset['ground_time_min'], errors='raise')
    if minutes.isna().any() or (minutes < 0).any():
        raise ValueError('Invalid interval duration')
    bands = pd.cut(minutes, [-1,30,60,120,240,480,1440,float('inf')])
    return bands.value_counts(sort=False).rename('interval_count').reset_index()

if __name__ == '__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('intervals'); p.add_argument('candidates'); p.add_argument('output'); a=p.parse_args()
    summarize(pd.read_csv(a.intervals),pd.read_csv(a.candidates)).to_csv(a.output,index=False)

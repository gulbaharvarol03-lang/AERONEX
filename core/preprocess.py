import argparse
from pathlib import Path
import hashlib
import json
import pandas as pd

MISSING = {'', 'UNKNOWN', 'UNK', 'N/A', 'NONE'}
IDENTITY = ['AircraftMake', 'AircraftSerialNumber', 'RegistryNNumber']
FIELDS = IDENTITY + ['AircraftModel', 'JASCCode', 'PartNumber', 'ComponentPartNumber', 'OperatorControlNumber']

def prepare(paths):
    frames, sources = [], []
    for path in paths:
        path = Path(path)
        d = pd.read_csv(path, dtype=str, keep_default_na=False, encoding='utf-8-sig', encoding_errors='strict')
        sources.append({'file': path.name, 'rows': len(d), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
        d['source_file'] = path.name
        d['source_row'] = range(2, len(d)+2)
        frames.append(d)
    d = pd.concat(frames, ignore_index=True)
    for col in FIELDS:
        s = d[col].str.strip().str.upper()
        d[col+'_normalized'] = s.mask(s.isin(MISSING))
    event = pd.to_datetime(d.DifficultyDate, format='%m/%d/%Y', errors='coerce')
    submitted = pd.to_datetime(d.SubmissionDate, format='mixed', errors='coerce', utc=True)
    local_day = pd.to_datetime(d.SubmissionDate.str[:10], format='%Y-%m-%d', errors='coerce')
    d['event_date'] = event
    d['available_at_utc'] = submitted
    d['report_lag_days'] = (local_day-event).dt.days
    d['identity_complete'] = d[[c+'_normalized' for c in IDENTITY]].notna().all(axis=1)
    d['duplicate_report_id'] = d.OperatorControlNumber_normalized.notna() & d.OperatorControlNumber_normalized.duplicated(keep=False)
    d['temporal_eligible'] = event.notna() & submitted.notna() & d.report_lag_days.ge(0) & ~d.duplicate_report_id & d.OperatorControlNumber_normalized.notna()
    d['recurrence_eligible'] = d.temporal_eligible & d.identity_complete & d.JASCCode_normalized.notna() & ~d.Discrepancy.str.strip().str.upper().isin(MISSING)
    audit = {'sources': sources, 'rows': len(d), 'identity_complete': int(d.identity_complete.sum()), 'invalid_event_date': int(event.isna().sum()), 'invalid_submission': int(submitted.isna().sum()), 'negative_lag': int(d.report_lag_days.lt(0).sum()), 'duplicate_report_rows': int(d.duplicate_report_id.sum()), 'temporal_eligible': int(d.temporal_eligible.sum()), 'recurrence_eligible': int(d.recurrence_eligible.sum())}
    return d, audit

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('files', nargs='+')
    p.add_argument('--output', default='processed_sdr.csv')
    a = p.parse_args()
    d, audit = prepare(a.files)
    d.to_csv(a.output, index=False)
    Path(a.output+'.audit.json').write_text(json.dumps(audit, indent=2))
    print(json.dumps(audit, indent=2))

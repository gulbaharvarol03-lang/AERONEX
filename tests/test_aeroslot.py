from io import StringIO
from modules.aeroslot import load_flights, compute_turnarounds, summarize_turnarounds

# Exact selected columns from BTS December 2025 ZIP, tail 188NV, 2025-12-01.
# Source: https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_2025_12.zip
def test_observed_bts_turnaround():
    raw = StringIO("""FlightDate,Tail_Number,Origin,Dest,CRSDepTime,DepTime,DepDelay,ArrTime,Cancelled,Diverted,ActualElapsedTime
2025-12-01,188NV,TYS,PIE,630,618.0,-12.0,808.0,0.0,0.0,110.0
2025-12-01,188NV,PIE,TYS,901,900.0,-1.0,1039.0,0.0,0.0,99.0
""")
    zones = StringIO("airport,timezone\nTYS,America/New_York\nPIE,America/New_York\n")
    flights = load_flights(raw, zones)
    pairs = compute_turnarounds(flights)
    assert len(pairs) == 1
    assert pairs.iloc[0].ground_time_min == 52
    assert summarize_turnarounds(pairs)['unique_aircraft'] == 1

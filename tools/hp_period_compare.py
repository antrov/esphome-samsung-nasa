#!/usr/bin/env python3
"""Compare heat-pump efficiency between periods of a long Home Assistant history export.

Reproduces section 5.7 of analizy/2026-12-14-tydzien-1.md: the same weather, water
temperature and compressor speed before the November 2026 compressor failure, during it
and after the repair, compared hour by hour.

HA exports older data as hourly long-term statistics (rows exactly on the full hour,
fractional values) and recent data as raw state changes. Both are turned into one hourly
table: raw values are time-weighted into hourly means, counters into hourly increments.
Hours are then classified:
  * DHW hour: the HA utility meter for DHW (heatpump_energy_total_dhw) grew > 0.02 kWh;
    the hour before and after is dropped as well,
  * phantom booster: 0x8414 grew > 0.5 kWh more than 0x8411 (the booster heater adds
    ~3 kW to the counters although none is fitted, catalog/energy-diagnostics.md),
  * space-heating hour: neither of the above, mean compressor speed >= 15 Hz and the
    heating/cooling utility meter grew > 0.05 kWh.

Usage:
  python3 tools/hp_period_compare.py history.csv
  python3 tools/hp_period_compare.py history.csv --period "przed awarią=2026-10-17..2026-11-07" \
      --period "po naprawie=2026-12-04..2026-12-15"

Periods are local dates (Europe/Warsaw), start inclusive, end exclusive. Needs pandas, numpy.
Hourly means hide on/off cycling inside the hour, so read the ratios (COP, W/Hz, discharge
over 0x4206) between periods, not the absolute values of a single hour.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_sensor_report import LOCAL_TZ, P, load, md_table  # noqa: E402

MEAN = {
    'hz': f'sensor.{P}compressor_current_frequency',           # 0x8238
    'p11': f'sensor.{P}outdoor_unit_inst_power_consumed',      # 0x8411, W, without booster
    'q26': f'sensor.{P}heat_pump_produced_power_last_minute',  # 0x4426, W
    'flow': f'sensor.{P}flow',                                 # 0x42E9, L/min
    'tw2': f'sensor.{P}flow_temperature',                      # 0x4238
    'tw1': f'sensor.{P}flow_return_temperature',               # 0x4236
    'tout': f'sensor.{P}outdoor_temperature',                  # 0x8204
    'dis': f'sensor.{P}compresor_discharge_temperature',       # 0x820A
    'tgt': f'sensor.{P}target_discharge_temperature',          # 0x8223
    'eva_out': f'sensor.{P}eva_flow_temperature',              # 0x4206, refrigerant at the PHE
    'evap': f'sensor.{P}heat_exchanger_outlet_temperature',    # 0x8218, outdoor coil
}
COUNTER = {
    'E': f'sensor.{P}outdoor_cumulative_energy',               # 0x8414, kWh
    'Q': f'sensor.{P}heat_pump_produced_energy_total',         # 0x4427, kWh
    'dhwE': f'sensor.{P}heatpump_energy_total_dhw',            # HA utility meter on 0x8414
    'hcE': f'sensor.{P}heatpump_energy_total_heating_cooling',  # HA utility meter on 0x8414
}
BINARY = {
    'booster': f'binary_sensor.{P}booster_heater',             # 0x4087, raw data only
}
DEFAULT_PERIODS = [
    ('przed awarią', '2026-10-17', '2026-11-07'),
    ('awaria', '2026-11-07', '2026-11-10'),
    ('po naprawie', '2026-12-04', '2026-12-15'),
]
TOUT_BINS = [-12, -6, -3, 0, 3, 6, 12]


def split(s):
    """Hourly statistics (rows on the full hour before the first raw row) and raw rows."""
    s = s.dropna().sort_index()
    if s.empty:
        return s, s
    t = s.index
    off_hour = (t.minute != 0) | (t.second != 0) | (t.microsecond != 0)
    if off_hour.any():
        first_raw = t[off_hour.argmax()]
    else:
        first_raw = t[-1] + pd.Timedelta(seconds=1)
    stat = s[(t < first_raw) & ~off_hour]
    raw = s[t >= first_raw]
    return stat, raw


def hourly_mean(s):
    stat, raw = split(s)
    out = stat
    if len(raw) > 1:
        grid = pd.date_range(raw.index[0].ceil('min'), raw.index[-1].floor('min'), freq='min')
        m = raw.reindex(raw.index.union(grid)).ffill().reindex(grid)
        out = stat.combine_first(m.resample('h').mean())
    return out


def hourly_counter(s):
    """Counter value at the end of each hour (label = hour start), as HA statistics are."""
    s = s[s > 0]
    stat, raw = split(s)
    out = stat
    if len(raw) > 1:
        ends = pd.date_range(raw.index[0].ceil('h'), raw.index[-1].floor('h'), freq='h')
        v = raw.reindex(raw.index.union(ends)).ffill().reindex(ends)
        v.index = v.index - pd.Timedelta(hours=1)
        out = stat.combine_first(v)
    return out


def hourly_binary(s):
    s = s.dropna().sort_index()
    if len(s) < 2:
        return s
    grid = pd.date_range(s.index[0].ceil('min'), s.index[-1].floor('min'), freq='min')
    m = s.reindex(s.index.union(grid)).ffill().reindex(grid)
    return m.resample('h').mean()


def build(D):
    cols = {}
    for k, ent in MEAN.items():
        if ent in D:
            cols[k] = hourly_mean(D[ent].astype(float))
    for k, ent in COUNTER.items():
        if ent in D:
            cols[k] = hourly_counter(D[ent].astype(float))
    for k, ent in BINARY.items():
        if ent in D:
            cols[k] = hourly_binary(D[ent].astype(float))
    missing = [k for k in list(MEAN) + list(COUNTER) if k not in cols]
    if missing:
        sys.exit(f'missing entities: {missing}')
    start = min(s.index.min() for s in cols.values())
    end = max(s.index.max() for s in cols.values())
    idx = pd.date_range(start.floor('h'), end.floor('h'), freq='h')
    H = pd.DataFrame({k: s.reindex(idx) for k, s in cols.items()})
    for k in COUNTER:
        d = H[k].diff()
        H['d' + k] = d.where((d >= 0) & (d < 20))          # counter resets / gaps
    H['p11'] = H['p11'] / 1000.0                            # kW
    H['q26'] = H['q26'] / 1000.0
    H['dhw'] = H['ddhwE'] > 0.02
    H['dhw_near'] = H['dhw'] | H['dhw'].shift(1, fill_value=False) | H['dhw'].shift(-1, fill_value=False)
    phantom = (H['dE'] - H['p11']) > 0.5
    if 'booster' in H:
        phantom |= H['booster'].fillna(0) > 0
    H['phantom'] = phantom
    H['heat'] = (~H['dhw_near'] & ~H['phantom'] & (H['hz'] >= 15) & (H['dhcE'] > 0.05)
                 & H[['dis', 'eva_out', 'p11', 'q26', 'dE', 'dQ']].notna().all(axis=1))
    H['dhw_only'] = H['dhw'] & ~H['phantom'] & (H['hz'] >= 15) & (H['ddhwE'] > 0.3)
    return H


def summary(g):
    return pd.Series({
        'h': len(g),
        'T zewn.': g['tout'].mean(),
        'zasilanie': g['tw2'].mean(),
        'przepływ': g['flow'].mean(),
        'Hz': g['hz'].mean(),
        'COP liczniki': g['dQ'].sum() / g['dE'].sum(),
        'COP 0x4426/0x8411': g['q26'].sum() / g['p11'].sum(),
        'W/Hz': 1000 * g['q26'].sum() / g['hz'].sum(),
        'tłoczenie': g['dis'].mean(),
        'cel − tłocz.': (g['tgt'] - g['dis']).mean(),
        'tłocz. − zasilanie': (g['dis'] - g['tw2']).mean(),
        'tłocz. − 0x4206': (g['dis'] - g['eva_out']).mean(),
        '0x8218 − T zewn.': (g['evap'] - g['tout']).mean(),
    })


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('csv')
    ap.add_argument('--period', action='append', default=[],
                    help='"name=YYYY-MM-DD..YYYY-MM-DD" (local dates, end exclusive); repeatable')
    a = ap.parse_args()
    periods = DEFAULT_PERIODS
    if a.period:
        periods = []
        for p in a.period:
            name, rng = p.split('=', 1)
            s, e = rng.split('..')
            periods.append((name, s, e))

    H = build(load(a.csv))
    L = H.copy()
    L.index = L.index.tz_convert(LOCAL_TZ)
    L['okres'] = None
    for name, s, e in periods:
        m = (L.index >= pd.Timestamp(s, tz=LOCAL_TZ)) & (L.index < pd.Timestamp(e, tz=LOCAL_TZ))
        L.loc[m, 'okres'] = name
    order = [p[0] for p in periods]
    L = L[L['okres'].notna()]

    print(f'Hourly table: {H.index[0]} – {H.index[-1]} UTC, {len(H)} h')
    cov = L.groupby('okres').agg(godzin=('hz', 'size'), z_danymi=('hz', 'count'),
                                 ogrzewanie=('heat', 'sum'), cwu=('dhw_only', 'sum'),
                                 grzałka=('phantom', 'sum')).reindex(order)
    print('\n## Godziny w okresach\n')
    print(md_table(cov, '{:.0f}'))

    heat = L[L['heat']]
    print('\n## Ogrzewanie: cały okres\n')
    t = heat.groupby('okres').apply(summary).reindex(order)
    t['h'] = t['h'].astype(int)
    print(md_table(t.astype(object)))

    print('\n## Ogrzewanie: według temperatury zewnętrznej\n')
    heat = heat.assign(bin=pd.cut(heat['tout'], TOUT_BINS))
    rows = []
    for (b, o), g in heat.groupby(['bin', 'okres'], observed=True):
        if len(g) >= 5:
            r = summary(g)
            r.name = f'{b.left:+.0f}…{b.right:+.0f} °C, {o}'
            rows.append(r)
    t = pd.DataFrame(rows)
    t['h'] = t['h'].astype(int)
    print(md_table(t.astype(object)))

    print('\n## Ogrzewanie: według obrotów sprężarki\n')
    heat = heat.assign(hzbin=pd.cut(heat['hz'], [15, 25, 35, 50, 120]))
    rows = []
    for (b, o), g in heat.groupby(['hzbin', 'okres'], observed=True):
        if len(g) >= 5:
            r = summary(g)
            r.name = f'{b.left:.0f}–{b.right:.0f} Hz, {o}'
            rows.append(r)
    t = pd.DataFrame(rows)
    t['h'] = t['h'].astype(int)
    print(md_table(t.astype(object)))

    print('\n## Ładowanie CWU (godziny z co najmniej 0,3 kWh na CWU)\n')
    d = L[L['dhw_only']]
    if len(d):
        t = d.groupby('okres').apply(summary).reindex(order).dropna(how='all')
        t['h'] = t['h'].astype(int)
        print(md_table(t.astype(object)))

    print('\n## Ogrzewanie: dzień po dniu\n')
    h = L[L['heat']]
    day = h.groupby(h.index.date).apply(summary)
    day = day[day['h'] >= 3]
    day.index = [i.strftime('%d.%m') for i in day.index]
    day['h'] = day['h'].astype(int)
    print(md_table(day[['h', 'T zewn.', 'zasilanie', 'Hz', 'COP liczniki', 'W/Hz',
                        'cel − tłocz.', 'tłocz. − zasilanie', 'tłocz. − 0x4206']].astype(object)))


if __name__ == '__main__':
    main()

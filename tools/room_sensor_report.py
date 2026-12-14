#!/usr/bin/env python3
"""Analyse a Home Assistant history export (CSV) of the room-sensor experiment.

Reproduces the numbers and charts of analizy/2026-12-14-tydzien-1.md:
  * sensor offsets from a period when all room sensors lie together in one box,
  * room temperatures per period (offset-corrected),
  * curve check: 0x427F and 0x428C against FSV 20xx + Heating Curve Shift,
  * compressor starts, DHW cycles, booster heater, daily heat / electricity / COP,
  * space-heating COP in steady running and the discharge temperature against its target,
  * daily heat balance of the building (apparent heat-loss coefficient).

Usage:
  python3 tools/room_sensor_report.py history.csv --out analizy/img --prefix 2026-12-14

The CSV is the "Download data" export of the HA history panel
(columns entity_id,state,last_changed; timestamps in UTC). Entity ids are those of the
owner's installation; change ROOMS / PUMP below if they differ. Needs pandas, numpy and
matplotlib.
"""
import argparse
import sys

import numpy as np
import pandas as pd

LOCAL_TZ = 'Europe/Warsaw'

# Room sensors (HA entity ids). Order = colour order in the charts.
ROOMS = {
    'salon': ('sensor.climate_03_temperature', 'Salon', 'parter'),
    'gabinet': ('sensor.temperature_humidity_sensor_7b1f_temperature', 'Gabinet', 'parter'),
    'kuchnia': ('sensor.climate_02_temperature', 'Kuchnia', 'parter'),
    'lazienka': ('sensor.climate_05_temperature', 'Łazienka (poddasze)', 'poddasze'),
    'pokoj': ('sensor.climate_06_temperature', 'Pokój dziecięcy', 'poddasze'),
    'spizarnia': ('sensor.climate_04_temperature', 'Spiżarnia', 'parter-bez-ogrzewania'),
}
INSIDE = 'sensor.comfoairq_inside_temperature'
P = 'boiler_room_samsung_hvac_'
PUMP = {
    'tout': f'sensor.{P}outdoor_temperature',
    'wl': f'sensor.{P}water_law_target_flow_temperature',
    'flow_t': f'sensor.{P}flow_temperature',
    'mix': f'sensor.{P}mixing_valve_temperature',
    'z2': f'sensor.{P}water_outlet_zone_2',
    'shift': f'number.{P}heating_curve_shift',
    'dhw': f'sensor.{P}dhw_valve',
    'comp': f'binary_sensor.{P}compressor_running',
    'defrost': f'binary_sensor.{P}defrost_status',
    'booster': f'binary_sensor.{P}booster_heater',
    'tank': f'binary_sensor.{P}threeway_valve_on_tank',
    'ww': f'sensor.{P}warm_water',
    'heat': f'sensor.{P}heat_pump_produced_energy_total',
    'el': f'sensor.{P}outdoor_cumulative_energy',
    'pwm': f'sensor.{P}pwm_water_pump_status',
    'lpm': f'sensor.{P}flow',
    'error': f'sensor.{P}error_code',
    # steady-state COP and refrigerant side (catalog/energy-diagnostics.md, outdoor-unit.md)
    'hz': f'sensor.{P}compressor_current_frequency',
    'ret_t': f'sensor.{P}flow_return_temperature',
    'p_comp': f'sensor.{P}outdoor_unit_inst_power_consumed',
    'disch': f'sensor.{P}compresor_discharge_temperature',
    'disch_t': f'sensor.{P}target_discharge_temperature',
    'eva_out': f'sensor.{P}eva_flow_temperature',
}
# Plan v3.1 curves without shift (NASTAWY.md, section 5.1)
WL2 = (33.0, -0.4)      # 0x427F = 33 - 0.4*T + shift
WL1 = (29.7, -0.31)     # 0x428C target = 29.7 - 0.31*T (+ shift, see report)
BOOSTER_KW = 3.0        # what the counters add while the booster is On (catalogue, log 08.11.2026)
ZONE_SHARE = {'parter': 0.555, 'poddasze': 0.445}   # NASTAWY.md, section 4
STEADY_MIN = 8          # minutes of running before a minute counts as steady state

# Validated categorical palette (dataviz reference instance, light mode)
C = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2']
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'


def load(path):
    df = pd.read_csv(path, dtype=str)
    df['t'] = pd.to_datetime(df['last_changed'], utc=True, format='ISO8601')
    out = {}
    for ent, g in df.groupby('entity_id'):
        s = g.set_index('t')['state']
        s = s[~s.index.duplicated(keep='last')].sort_index()
        if ent.startswith(('binary_sensor.', 'switch.')):
            out[ent] = s.map({'on': 1.0, 'off': 0.0})
        else:
            out[ent] = pd.to_numeric(s, errors='coerce')
    return out


def hold(D, ent, idx):
    """State series (HA records changes): last value held, sampled on idx."""
    s = D[ent].astype(float)
    return s.reindex(s.index.union(idx)).ffill().reindex(idx)


def interp(D, ent, idx):
    """Slowly reporting sensors: linear interpolation between reports, no extrapolation."""
    s = D[ent].astype(float).dropna()
    return s.reindex(s.index.union(idx)).interpolate('time', limit_area='inside').reindex(idx)


def counter_rate(D, ent, idx):
    """kW from a cumulative kWh counter, per sample of idx (1-min grid)."""
    s = D[ent].astype(float).dropna()
    s = s[s > 0]
    v = s.reindex(s.index.union(idx)).interpolate('time').reindex(idx)
    step_h = (idx[1] - idx[0]).total_seconds() / 3600
    return v.diff() / step_h


def md_table(df, fmt='{:.2f}'):
    cols = list(df.columns)
    lines = ['| ' + ' | '.join([str(df.index.name or '')] + [str(c) for c in cols]) + ' |',
             '|' + '---|' * (len(cols) + 1)]
    for i, row in df.iterrows():
        cells = [fmt.format(v) if isinstance(v, (float, np.floating)) and pd.notna(v) else
                 ('–' if (isinstance(v, float) and pd.isna(v)) else str(v)) for v in row]
        lines.append('| ' + ' | '.join([str(i)] + cells) + ' |')
    return '\n'.join(lines)


def steady_state(D, idx1):
    """Space-heating COP and discharge temperature in steady running.

    Steady = compressor on for >= STEADY_MIN minutes, and no defrost, DHW or booster in the
    last 30 minutes. Heat from flow x dT (water side), electricity from 0x8411 (compressor
    module only, no booster). Prints a table by compressor frequency, the dT offset with the
    compressor off and the pump on, and how far the discharge temperature stays below its target.
    """
    need = ['comp', 'hz', 'lpm', 'flow_t', 'ret_t', 'p_comp', 'defrost', 'tank', 'booster',
            'tout', 'disch', 'disch_t', 'eva_out']
    if any(PUMP[k] not in D for k in need):
        print('Stan ustalony: brak części encji w eksporcie, pomijam\n')
        return
    g = pd.DataFrame({k: hold(D, PUMP[k], idx1) for k in need})
    on = g.comp.fillna(0) > 0.5
    run = on.groupby((on != on.shift()).cumsum()).cumcount() + 1
    busy = (g.defrost.fillna(0) > 0.5) | (g.tank.fillna(0) > 0.5) | (g.booster.fillna(0) > 0.5)
    busy = busy.astype(float).rolling(30, min_periods=1).max() > 0
    g['dT'] = g.flow_t - g.ret_t
    g['Q'] = 69.77 * g.lpm * g.dT       # W: 4186 J/(kg K) * 1 kg/L / 60 s
    s = g[on & (run >= STEADY_MIN) & ~busy]
    if s.empty:
        print('Stan ustalony: brak minut spełniających warunki\n')
        return
    tab = s.groupby(pd.cut(s.hz, [0, 20, 30, 40, 50, 60, 120]), observed=True).apply(lambda x: pd.Series({
        'min': len(x), 'T zewn.': x.tout.mean(), 'zasilanie': x.flow_t.mean(), 'ΔT': x.dT.mean(),
        'ciepło [W]': x.Q.mean(), 'prąd 0x8411 [W]': x.p_comp.mean(), 'COP': x.Q.sum() / x.p_comp.sum(),
        'W/Hz': (x.Q / x.hz).median(), 'tłoczenie': x.disch.mean(), 'cel tłocz.': x.disch_t.mean(),
        'tłocz. − 0x4206': (x.disch - x.eva_out).median()}))
    tab.index = [f'{int(i.left)}–{int(i.right)} Hz' for i in tab.index]
    tab.index.name = 'sprężarka'
    tab = tab.astype(object)
    tab['min'] = tab['min'].astype(int)
    print(f'Stan ustalony (≥ {STEADY_MIN} min pracy, bez odszraniania/CWU/grzałki w ostatnich 30 min): '
          f'{len(s)} min, COP = {s.Q.sum() / s.p_comp.sum():.2f}; tłoczenie > 15 K poniżej celu przez '
          f'{100 * (s.disch < s.disch_t - 15).mean():.0f} % czasu')
    print(md_table(tab, '{:.1f}'), '\n')
    off = ~on & (run >= 3) & (g.lpm > 5) & ~busy     # from the 3rd minute after a stop
    if off.any():
        print(f'ΔT przy stojącej sprężarce i pracującej pompie: średnio {g.dT[off].mean():+.2f} K '
              f'(p10…p90 {g.dT[off].quantile(.1):+.2f}…{g.dT[off].quantile(.9):+.2f} K, {off.sum()} min)\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('csv')
    ap.add_argument('--out', default='.', help='directory for PNG charts')
    ap.add_argument('--prefix', default='report')
    ap.add_argument('--shift-change', default='2026-12-08T23:36:23Z', help='UTC time of the shift change')
    ap.add_argument('--settle-hours', type=float, default=12.0,
                    help='hours after the shift change excluded from the "after" period')
    ap.add_argument('--box-start', default='2026-12-13T20:19:00Z', help='UTC time sensors went into the box')
    ap.add_argument('--box-settle-hours', type=float, default=3.7)
    args = ap.parse_args()

    D = load(args.csv)
    t_first = min(s.index.min() for s in D.values())
    t_last = max(s.index.max() for s in D.values())
    t_shift = pd.Timestamp(args.shift_change)
    t_box = pd.Timestamp(args.box_start)
    t_b0 = t_shift + pd.Timedelta(hours=args.settle_hours)
    idx5 = pd.date_range(t_first.ceil('5min'), t_last, freq='5min')
    idx1 = pd.date_range(t_first.ceil('1min'), t_last, freq='1min')

    # ---- 1. sensor offsets from the box test --------------------------------------
    w0 = t_box + pd.Timedelta(hours=args.box_settle_hours)
    box = pd.DataFrame({k: interp(D, v[0], idx5) for k, v in ROOMS.items()}).loc[w0:]
    mean6 = box.mean(axis=1)
    offs = (box.sub(mean6, axis=0)).mean().round(2)
    n = len(box)
    thirds = np.array_split(box.index, 3)
    spread = pd.DataFrame({i: box.loc[ix].sub(box.loc[ix].mean(axis=1), axis=0).mean() for i, ix in enumerate(thirds)})
    print(f'## Offsety czujników (pojemnik, {w0.tz_convert(LOCAL_TZ):%d.%m %H:%M} – '
          f'{t_last.tz_convert(LOCAL_TZ):%d.%m %H:%M}, n={n})\n')
    off_tab = pd.DataFrame({'offset [K]': offs, 'zmienność między oknami [K]': (spread.max(axis=1) - spread.min(axis=1)).round(2)})
    off_tab.index.name = 'czujnik'
    print(md_table(off_tab), '\n')

    # ---- 2. rooms per period ----------------------------------------------------------
    R = pd.DataFrame({k: interp(D, v[0], idx5) - offs[k] for k, v in ROOMS.items()})
    R['inside'] = interp(D, INSIDE, idx5)
    R['parter'] = R[['salon', 'gabinet', 'kuchnia']].mean(axis=1)
    R['poddasze'] = R[['lazienka', 'pokoj']].mean(axis=1)
    R['dom'] = ZONE_SHARE['parter'] * R.parter + ZONE_SHARE['poddasze'] * R.poddasze
    R['tout'] = hold(D, PUMP['tout'], idx5)
    periods = {
        'A (przed zmianą)': (t_first + pd.Timedelta(hours=2), t_shift),
        'B (po zmianie, ustalone)': (t_b0, t_box),
    }
    for name, (a, b) in periods.items():
        x = R.loc[a:b]
        st = pd.DataFrame({'średnia': x.mean(), 'p10': x.quantile(.1), 'p90': x.quantile(.9), 'odch. std': x.std()}).round(2)
        st.index.name = f'{name}: {a.tz_convert(LOCAL_TZ):%d.%m %H:%M} – {b.tz_convert(LOCAL_TZ):%d.%m %H:%M}'
        print(md_table(st), '\n')
    B = R.loc[t_b0:t_box]
    half = B.resample('12h').mean()
    slopes = {c: np.polyfit(half.dropna().tout, half.dropna()[c], 1)[0] for c in ['parter', 'poddasze', 'salon', 'gabinet', 'pokoj']}
    print('Nachylenie wobec temp. zewn. (średnie 12 h, okres B) [K/K]:',
          {k: round(v, 3) for k, v in slopes.items()}, '\n')

    # ---- 3. curve check ----------------------------------------------------------------
    Pm = pd.DataFrame({k: hold(D, PUMP[k], idx1) for k in ['tout', 'wl', 'flow_t', 'mix', 'z2', 'shift', 'dhw', 'defrost']})
    quiet = (Pm.dhw.rolling(40, min_periods=1).max() == 0) & (Pm.defrost.fillna(0).rolling(15, min_periods=1).max() == 0)
    h = Pm[quiet].resample('1h').mean().dropna()
    h = h[h.index < t_box]
    X = np.column_stack([np.ones(len(h)), h.tout, h['shift']])
    for y in ['wl', 'mix']:
        c, *_ = np.linalg.lstsq(X, h[y], rcond=None)
        print(f'{y} = {c[0]:.2f} {c[1]:+.3f}*T {c[2]:+.2f}*shift   (rmse {np.std(h[y] - X @ c):.2f} K, n={len(h)} h)')
    h['res_wl1_shift'] = h.mix - (WL1[0] + WL1[1] * h.tout + h['shift'])
    print('Zawór mieszający: odchyłka od WL1 + przesunięcie wg przesunięcia [K]:',
          h.groupby(h['shift'].round(1)).res_wl1_shift.mean().round(2).to_dict(), '\n')

    # ---- 4. compressor, DHW, booster, energy -------------------------------------------
    comp = D[PUMP['comp']].dropna()
    comp = comp[comp.diff() != 0]
    on = comp[comp == 1].index
    off = comp[comp == 0].index
    runs = [(s, off[off > s][0]) for s in on if (off > s).any()]
    runs = pd.DataFrame(runs, columns=['start', 'end'])
    runs['min'] = (runs.end - runs.start).dt.total_seconds() / 60
    runs['dzień'] = runs.start.dt.tz_convert(LOCAL_TZ).dt.date
    H = counter_rate(D, PUMP['heat'], idx1)
    E = counter_rate(D, PUMP['el'], idx1)
    dhw = hold(D, PUMP['dhw'], idx1).fillna(0)
    boo = hold(D, PUMP['booster'], idx1).fillna(0)
    ww = hold(D, PUMP['ww'], idx1)
    en = pd.DataFrame({
        'Q_CO': (H - BOOSTER_KW * boo).where(dhw == 0, 0).clip(lower=0),
        'E_CO': (E - BOOSTER_KW * boo).where(dhw == 0, 0).clip(lower=0),
        'Q_CWU': H.where(dhw == 1, 0), 'E_CWU': E.where(dhw == 1, 0), 'booster_h': boo,
    })
    en.index = en.index.tz_convert(LOCAL_TZ)
    day = en.resample('1D').agg({'Q_CO': 'sum', 'E_CO': 'sum', 'Q_CWU': 'sum', 'E_CWU': 'sum', 'booster_h': 'sum'}) / 60
    day['COP_CO'] = day.Q_CO / day.E_CO
    day['COP_CWU'] = day.Q_CWU / day.E_CWU
    day['starty'] = runs.groupby('dzień').size().reindex(day.index.date).values
    day['cykl [min]'] = runs.groupby('dzień')['min'].median().reindex(day.index.date).values
    Rl = R.copy()
    Rl.index = Rl.index.tz_convert(LOCAL_TZ)
    day['T zewn.'] = Rl.tout.resample('1D').mean()
    day['T dom'] = Rl.loc[:t_box.tz_convert(LOCAL_TZ)].dom.resample('1D').mean()
    day.index = day.index.strftime('%d.%m')
    day.index.name = 'doba'
    print(md_table(day), '\n')
    bmask = boo == 1
    if bmask.any():
        bs = boo[bmask].index
        print(f'Grzałka booster On: {bmask.sum()} min; zasobnik {ww.loc[bs[0]]:.1f} → {ww.loc[bs[-1]]:.1f} °C; '
              f'liczniki w tym czasie: ciepło {H[bmask].mean():.2f} kW, prąd {E[bmask].mean():.2f} kW\n')
    err = D[PUMP['error']].dropna()
    print('Kody błędów:', {f'{t.tz_convert(LOCAL_TZ):%d.%m %H:%M}': v for t, v in err[err.diff() != 0].items()}, '\n')
    steady_state(D, idx1)

    # ---- 5. building heat balance -------------------------------------------------------
    bal = day.loc[[i for i in day.index if i not in (day.index[0], day.index[-1])]].dropna(subset=['T dom'])
    bal = bal.assign(dT=bal['T dom'] - bal['T zewn.'], P=bal.Q_CO / 24)
    A = np.column_stack([bal.dT, np.ones(len(bal))])
    c, *_ = np.linalg.lstsq(A, bal.P, rcond=None)
    s2 = ((bal.P - A @ c) ** 2).sum() / max(len(bal) - 2, 1)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(A.T @ A)))
    h_app = 1000 * bal.Q_CO.sum() / 24 / bal.dT.sum()
    print(f'Bilans dobowy: H pozorne (bez zysków) = {h_app:.0f} W/K; regresja P = H*dT - G: '
          f'H = {1000 * c[0]:.0f} ± {1000 * se[0]:.0f} W/K, G = {-c[1]:.2f} ± {se[1]:.2f} kW (n={len(bal)} dób)\n')

    # ---- charts ---------------------------------------------------------------------------
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates
    except ImportError:
        print('matplotlib not installed: charts skipped', file=sys.stderr)
        return
    plt.rcParams.update({'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK2,
                         'xtick.color': INK2, 'ytick.color': INK2, 'axes.grid': True, 'grid.color': GRID,
                         'grid.linewidth': 0.6, 'axes.spines.top': False, 'axes.spines.right': False,
                         'legend.frameon': False})
    out = f'{args.out}/{args.prefix}'
    loc = R.copy()
    loc.index = loc.index.tz_convert(LOCAL_TZ).tz_localize(None)
    loc = loc.loc[:t_box.tz_convert(LOCAL_TZ).tz_localize(None)]
    water = pd.DataFrame({k: hold(D, PUMP[k], idx5) for k in ['wl', 'z2', 'mix', 'dhw']})
    after_dhw = water.dhw.ffill().fillna(0).rolling(7, min_periods=1).max() == 1   # DHW and 30 min after
    water.loc[after_dhw, ['z2', 'mix']] = np.nan
    water = water.resample('30min').mean()
    water.index = water.index.tz_convert(LOCAL_TZ).tz_localize(None)
    water = water.loc[loc.index[0]:loc.index[-1]]
    ts = t_shift.tz_convert(LOCAL_TZ).tz_localize(None)
    tb0 = t_b0.tz_convert(LOCAL_TZ).tz_localize(None)

    def end_label(ax, x, y, text, color, dy=0.0):
        ax.annotate(text, (x, y), xytext=(4, dy), textcoords='offset points', color=INK, fontsize=8, va='center')
        ax.plot([x], [y], 'o', color=color, ms=3)

    fig, axs = plt.subplots(4, 1, figsize=(11, 10), sharex=True, gridspec_kw={'height_ratios': [3, 3, 3, 2]})
    sm = loc.rolling(12, center=True, min_periods=3).mean()   # 1 h smoothing for readability
    for ax, keys, title in [(axs[0], ['salon', 'gabinet', 'kuchnia'], 'Parter (podłogówka, WL1) – po korekcie offsetów, średnia 1 h'),
                            (axs[1], ['lazienka', 'pokoj'], 'Poddasze (klimakonwektory, WL2) – po korekcie offsetów, średnia 1 h')]:
        for k in keys:
            col = C[list(ROOMS).index(k)]
            ax.plot(sm.index, sm[k], color=col, lw=1.5, label=ROOMS[k][1])
            last = sm[k].dropna()
            end_label(ax, last.index[-1], last.iloc[-1], ROOMS[k][1], col)
        ax.set_title(title, loc='left', fontsize=9, color=INK)
        ax.set_ylabel('°C')
        ax.legend(loc='upper left', ncol=3, fontsize=8)
    for k, col, lab in [('wl', INK2, 'Zadana zasilania 0x427F (WL2 + przesunięcie)'), ('z2', C[6], 'Woda strefy 2 (0x42D9)'),
                        ('mix', C[5], 'Za zaworem mieszającym (0x428C)')]:
        axs[2].plot(water.index, water[k], color=col, lw=1.5 if k != 'wl' else 1.2, ls='-' if k != 'wl' else '--', label=lab)
    axs[2].axhline(30, color=INK2, lw=0.8, ls=':')
    axs[2].annotate('próg wentylatora Vido 30 °C', (water.index[0], 30), xytext=(2, -9), textcoords='offset points', fontsize=8, color=INK2)
    axs[2].set_title('Temperatury wody (bez ładowania CWU), średnia 30 min', loc='left', fontsize=9, color=INK)
    axs[2].set_ylabel('°C')
    axs[2].legend(loc='upper left', ncol=3, fontsize=8)
    axs[3].plot(loc.index, loc.tout.rolling(6, center=True, min_periods=1).mean(), color=C[0], lw=1.5)
    axs[3].set_title('Temperatura zewnętrzna (0x8204), średnia 30 min', loc='left', fontsize=9, color=INK)
    axs[3].set_ylabel('°C')
    for ax in axs:
        ax.axvline(ts, color=INK, lw=0.8)
        ax.axvspan(ts, tb0, color='#f0f0f0', lw=0)
    axs[3].annotate('przesunięcie −1,5 → −2,5\n(szare tło: 12 h przejściowe)', (ts, axs[3].get_ylim()[1]),
                    xytext=(4, -12), textcoords='offset points', fontsize=8, color=INK, va='top')
    axs[3].xaxis.set_major_formatter(mdates.DateFormatter('%d.%m\n%H:%M'))
    fig.tight_layout()
    fig.savefig(f'{out}-przebieg.png', dpi=110)
    plt.close(fig)

    # attic vs zone 2 water
    a2 = pd.DataFrame({'z2': hold(D, PUMP['z2'], idx5), 'dhw': hold(D, PUMP['dhw'], idx5), 'pod': R.poddasze, 'tout': R.tout})
    a2 = a2.loc[t_first:t_box]
    a2.loc[a2.dhw.ffill().fillna(0).rolling(7, min_periods=1).max() == 1, 'z2'] = np.nan
    a2 = a2.resample('2h').mean().dropna()
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.scatter(a2.z2, a2.pod, s=28, color=C[0], edgecolor='white', linewidth=0.8)
    ax.axvline(30, color=INK2, lw=0.8, ls=':')
    ax.annotate('próg wentylatora\nVido 30 °C', (30, a2.pod.max()), xytext=(4, -14), textcoords='offset points', fontsize=8, color=INK2)
    ax.set_xlabel('Woda strefy 2 (0x42D9), średnia 2 h [°C]')
    ax.set_ylabel('Poddasze: średnia łazienki i pokoju [°C]')
    ax.set_title('Poddasze a temperatura wody klimakonwektorów (07–13.12)', loc='left', fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(f'{out}-poddasze-woda.png', dpi=110)
    plt.close(fig)

    # building balance
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.scatter(bal.dT, 1000 * bal.P, s=36, color=C[0], edgecolor='white', linewidth=0.8, zorder=3)
    groups = []   # points closer than ~1 K / 120 W share one label
    for i, r in bal.sort_values('dT').iterrows():
        g = next((g for g in groups if abs(r.dT - g[0]) < 1.0 and abs(1000 * r.P - g[1]) < 120), None)
        if g:
            g[2].append(i)
        else:
            groups.append([r.dT, 1000 * r.P, [i]])
    for x, y, names in groups:
        ax.annotate(', '.join(names), (x, y), xytext=(6, 0), textcoords='offset points', fontsize=8, color=INK, va='center')
    xx = np.linspace(0, 45, 50)
    ax.plot(xx, h_app * xx, color=INK2, lw=1.2, ls='--')
    ax.annotate(f'{h_app:.0f} W/K (bez zysków)', (40, h_app * 40), xytext=(-110, 6), textcoords='offset points', fontsize=8, color=INK2)
    ax.plot(xx, 93 * xx, color=C[1], lw=1.2, ls=':')
    ax.annotate('93 W/K (cieplo.app)', (40, 93 * 40), xytext=(-95, 4), textcoords='offset points', fontsize=8, color=INK)
    ax.set_xlim(0, 45)
    ax.set_ylim(0, 4500)
    ax.set_xlabel('Różnica temperatur dom − zewnątrz, średnia dobowa [K]')
    ax.set_ylabel('Moc grzewcza pompy (bez CWU) [W]')
    ax.set_title('Bilans dobowy budynku, doby 08–13.12', loc='left', fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(f'{out}-bilans.png', dpi=110)
    plt.close(fig)

    # box test
    bx = pd.DataFrame({k: interp(D, v[0], idx5) for k, v in ROOMS.items()}).loc[t_box - pd.Timedelta('1h'):]
    bx.index = bx.index.tz_convert(LOCAL_TZ).tz_localize(None)
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={'width_ratios': [2, 1]})
    for k in ROOMS:
        col = C[list(ROOMS).index(k)] if list(ROOMS).index(k) < 5 else C[6]
        axs[0].plot(bx.index, bx[k], color=col, lw=1.4, label=ROOMS[k][1])
    axs[0].axvline(t_box.tz_convert(LOCAL_TZ).tz_localize(None), color=INK, lw=0.8)
    axs[0].axvspan(w0.tz_convert(LOCAL_TZ).tz_localize(None), bx.index[-1], color='#f0f0f0', lw=0)
    axs[0].set_title('Czujniki w jednym pojemniku (szare tło: okno do offsetów)', loc='left', fontsize=9, color=INK)
    axs[0].set_ylabel('°C (bez korekty)')
    axs[0].legend(ncol=2, fontsize=8, loc='upper right')
    axs[0].xaxis.set_major_formatter(mdates.DateFormatter('%d.%m\n%H:%M'))
    o = offs.sort_values()
    axs[1].barh([ROOMS[k][1] for k in o.index], o.values, color=C[0], height=0.6)
    for y, v in enumerate(o.values):
        axs[1].annotate(f'{v:+.2f}'.replace('.', ','), (v, y), xytext=(3 if v >= 0 else -3, 0), textcoords='offset points',
                        ha='left' if v >= 0 else 'right', va='center', fontsize=8, color=INK)
    axs[1].axvline(0, color=INK2, lw=0.8)
    axs[1].set_xlim(-0.4, 0.35)
    axs[1].set_title('Offset względem średniej 6 czujników [K]', loc='left', fontsize=9, color=INK)
    fig.tight_layout()
    fig.savefig(f'{out}-offsety.png', dpi=110)
    plt.close(fig)
    print(f'charts: {out}-przebieg.png, {out}-poddasze-woda.png, {out}-bilans.png, {out}-offsety.png')


if __name__ == '__main__':
    main()

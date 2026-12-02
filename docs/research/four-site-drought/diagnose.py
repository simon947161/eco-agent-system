"""Reproducible four-site ERA5 dry-down research, using Python's standard library."""
import argparse
import gzip
import hashlib
import json
import math
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from html import escape
from pathlib import Path
from statistics import mean, median
from urllib.parse import urlencode
from urllib.request import urlopen


SITES = {
    'Dinner Plain': (-37.023, 147.241),
    'Batlow': (-35.5199, 148.1472),
    'Tumut': (-35.3002, 148.2251),
    'Wagga Wagga': (-35.1082, 147.3598),
}
FIELDS = {
    'rain': ('precipitation_sum', 'mm'),
    'et0': ('et0_fao_evapotranspiration', 'mm'),
    'soil': ('soil_moisture_0_to_100cm_mean', 'm³/m³'),
    'mslp': ('pressure_msl_mean', 'hPa'),
    'wind': ('wind_speed_10m_mean', 'km/h'),
    'direction': ('wind_direction_10m_dominant', '°'),
    'dewpoint': ('dew_point_2m_mean', '°C'),
    'vpd': ('vapour_pressure_deficit_max', 'kPa'),
    'radiation': ('shortwave_radiation_sum', 'MJ/m²'),
    'tmax': ('temperature_2m_max', '°C'),
}
SOURCE = 'Open-Meteo Historical Weather API / Copernicus ERA5 reanalysis'
URL = 'https://archive-api.open-meteo.com/v1/archive'
BASE_FIRST = date(2016, 1, 1)
BASE_LAST = date(2025, 12, 31)
DAY = timedelta(days=1)
MAX_STALE_DAYS = 14


def dates(first, last):
    return (first + n * DAY for n in range((last - first).days + 1))


def archive(as_of, recent):
    first = as_of - 126 * DAY if recent else BASE_FIRST
    sites = {}
    for name, (lat, lon) in SITES.items():
        query = urlencode(dict(latitude=lat, longitude=lon, models='era5',
                               start_date=first.isoformat(), end_date=(as_of - DAY).isoformat(),
                               timezone='GMT', daily=','.join(name for name, _ in FIELDS.values())))
        uri = f'{URL}?{query}'
        with urlopen(uri, timeout=90) as response:
            raw = response.read(4_000_001)
        if len(raw) > 4_000_000:
            raise ValueError(f'{name}: request exceeded 4 MB cap')
        sites[name] = {'request': uri, 'raw_sha256': hashlib.sha256(raw).hexdigest(),
                       'payload': raw.decode('utf-8')}
    return {'source': SOURCE, 'model': 'era5', 'timezone': 'GMT',
            'as_of': as_of.isoformat(), 'first_date': first.isoformat(), 'recent': recent,
            'retrieved_utc': datetime.now(timezone.utc).isoformat(),
            'sites': sites}


def parse(snapshot):
    if (snapshot['source'], snapshot['model'], snapshot['timezone']) != (SOURCE, 'era5', 'GMT'):
        raise ValueError('Incompatible source, model or calendar')
    if set(snapshot['sites']) != set(SITES):
        raise ValueError('Four-site membership differs from contract')
    result = {}
    for site, source in snapshot['sites'].items():
        raw = source['payload']
        if hashlib.sha256(raw.encode()).hexdigest() != source['raw_sha256']:
            raise ValueError(f'{site}: input hash mismatch')
        payload = json.loads(raw)
        if payload.get('utc_offset_seconds') != 0:
            raise ValueError(f'{site}: daily timestamps are not UTC')
        daily = payload['daily']
        day_list = [date.fromisoformat(d) for d in daily['time']]
        if not day_list or day_list != list(dates(date.fromisoformat(snapshot['first_date']),
                                                   date.fromisoformat(snapshot['as_of']) - DAY)):
            raise ValueError(f'{site}: missing, duplicated or out-of-order calendar labels')
        for field, (key, units) in FIELDS.items():
            if payload['daily_units'].get(key) != units or len(daily[key]) != len(day_list):
                raise ValueError(f'{site}: wrong unit or length for {key}')
            for value in daily[key]:
                if value is None:
                    continue
                if not isinstance(value, (float, int)) or not math.isfinite(value):
                    raise ValueError(f'{site}: invalid numeric value in {key}')
                if ((field in {'rain', 'et0', 'wind', 'vpd', 'radiation'} and value < 0)
                        or (field == 'soil' and not 0 <= value <= 1)
                        or (field == 'direction' and not 0 <= value <= 360)):
                    raise ValueError(f'{site}: value out of range in {key}')
        result[site] = {d: {field: daily[key][i] for field, (key, _) in FIELDS.items()}
                        for i, d in enumerate(day_list)}
    return result


def window(rows, field, end, length, aggregate):
    values = [rows.get(d, {}).get(field) for d in dates(end - (length - 1) * DAY, end)]
    return aggregate(values) if all(value is not None for value in values) else None


def season_day(d):
    return date(2000, d.month, d.day).timetuple().tm_yday


@lru_cache(maxsize=400)
def reference_days(day_of_year):
    # All date endings here have a full 28-day calendar within the reference period.
    result = []
    for d in dates(BASE_FIRST + 27 * DAY, BASE_LAST):
        offset = abs(day_of_year - season_day(d))
        if min(offset, 366 - offset) <= 15:
            result.append(d)
    return tuple(result)


def rank(value, reference):
    values = [sample for sample in reference if sample is not None]
    if value is None or len(values) < 150:
        return None
    return 100 * (sum(sample < value for sample in values)
                  + 0.5 * values.count(value)) / len(values)


def period(rows, field, end, length, aggregate):
    value = window(rows, field, end, length, aggregate)
    baseline = [window(rows, field, day, length, aggregate) for day in reference_days(season_day(end))] if BASE_FIRST in rows else []
    return {'value': value, 'percentile': rank(value, baseline),
            'valid_days': sum(rows.get(day, {}).get(field) is not None for day in dates(end - (length - 1) * DAY, end)),
            'reference_windows': sum(item is not None for item in baseline)}


def shared_cutoff(data, as_of):
    for age in range(1, MAX_STALE_DAYS + 1):
        end = as_of - age * DAY
        if all(window(rows, key, end, length, sum) is not None
               for rows in data.values() for key, length in [('rain', 56), ('et0', 56), ('soil', 14)]):
            return end
    raise ValueError('No common sufficiently complete four-site cutoff in the past 14 days')


def drying_direction(prior, current):
    if prior is None or current is None:
        return '证据不足'
    delta = current - prior
    if delta <= -5:
        return '继续变干' if current <= 20 else '转干'
    if delta >= 5:
        return '低位回升' if current <= 20 else '回湿'
    return '偏干持续' if current <= 20 else '相对平稳'


def low_precip_comparison(rows, cutoff):
    groups = {'light': [], 'other': []}
    # Use disjoint 3-day intervals, requiring little precipitation on all three days.
    for i in range(28):
        end = cutoff - i * 3 * DAY
        p = window(rows, 'rain', end, 3, max)
        wind = window(rows, 'wind', end, 3, mean)
        start_soil = rows.get(end - 3 * DAY, {}).get('soil')
        end_soil = rows.get(end, {}).get('soil')
        if None in (p, wind, start_soil, end_soil) or p >= 1:
            continue
        groups['light' if wind < 10 else 'other'].append(1000 * (end_soil - start_soil))
    return {key: {'n': len(values), 'median_soil_change_mm': median(values) if len(values) >= 3 else None}
            for key, values in groups.items()}


def diagnose_site(rows, cutoff):
    prior = cutoff - 28 * DAY
    soil = period(rows, 'soil', cutoff, 7, mean)
    previous_soil = period(rows, 'soil', cutoff - 7 * DAY, 7, mean)
    rain = period(rows, 'rain', cutoff, 28, sum)
    et0 = period(rows, 'et0', cutoff, 28, sum)
    # D = ET0 - P. Contributions are the exact two terms in Delta D.
    rain_term = window(rows, 'rain', prior, 28, sum) - rain['value']
    demand_term = et0['value'] - window(rows, 'et0', prior, 28, sum)
    recent = [rows[d] for d in dates(cutoff - 27 * DAY, cutoff)]
    paired = [r for r in recent if r['rain'] is not None and r['wind'] is not None]
    low_rain = [r for r in paired if r['rain'] < 1]
    low_wind = [r for r in low_rain if r['wind'] < 10]
    drivers = {key: period(rows, key, cutoff, 7, mean)
               for key in ('mslp', 'wind', 'dewpoint', 'vpd', 'radiation', 'tmax')}
    previous_mslp = window(rows, 'mslp', cutoff - 7 * DAY, 7, mean)
    current_mslp = drivers['mslp']['value']
    sectors = {sector: 0 for sector in ('N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW')}
    for row in low_rain:
        if row['direction'] is not None and row['wind'] >= 10:
            sector = tuple(sectors)[int((row['direction'] + 22.5) // 45) % 8]
            sectors[sector] += 1
    series = []
    for day in dates(cutoff - 83 * DAY, cutoff):
        p = window(rows, 'rain', day, 28, sum)
        e = window(rows, 'et0', day, 28, sum)
        point_soil = period(rows, 'soil', day, 7, mean)
        series.append({'date': day.isoformat(), 'soil_pct': point_soil['percentile'],
                       'soil_storage_mm': 1000 * point_soil['value'] if point_soil['value'] is not None else None,
                       'et0_minus_precip_mm': e - p if p is not None and e is not None else None})
    storage_delta = 1000 * (soil['value'] - previous_soil['value'])
    direction = drying_direction(previous_soil['percentile'], soil['percentile'])
    if BASE_FIRST not in rows:
        direction = '变干' if storage_delta <= -2 else '回湿' if storage_delta >= 2 else '相对平稳'
    return {'direction': direction, 'storage_delta_mm': storage_delta,
            'soil': soil, 'previous_soil': previous_soil, 'precip_28d': rain, 'et0_28d': et0,
            'et0_minus_precip_mm': et0['value'] - rain['value'],
            'deficit_delta_mm': rain_term + demand_term,
            'precip_term_mm': rain_term, 'et0_term_mm': demand_term,
            'paired_days': len(paired), 'low_precip_days': len(low_rain), 'low_precip_low_wind_days': len(low_wind),
            'low_precip_nonlight_wind_sectors': sectors, 'drivers_7d': drivers,
            'mslp_change_hpa': current_mslp - previous_mslp if None not in (current_mslp, previous_mslp) else None,
            'low_precip_comparison': low_precip_comparison(rows, cutoff), 'series': series}


def chart(path, summary, *, field, title, axis):
    width, height, left, right, top, bottom = 850, 430, 85, 800, 54, 331
    values = [p[field] for s in summary.values() for p in s['series'] if p[field] is not None]
    if field == 'soil_pct':
        low, high = 0, 100
    elif field == 'soil_storage_mm':
        low = math.floor(min(values, default=0) / 20) * 20
        high = max(low + 20, math.ceil(max(values, default=0) / 20) * 20)
    else:
        low = min(0, math.floor(min(values, default=0) / 40) * 40)
        high = max(low + 40, math.ceil(max(values, default=0) / 40) * 40)
    y = lambda value: bottom - (value - low) / (high - low) * (bottom - top)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
           f'<title>{escape(title)}</title><rect width="100%" height="100%" fill="#fff"/>',
           f'<g font-family="Arial,sans-serif" font-size="12" fill="#273346"><text x="25" y="25" font-size="18">{escape(title)}</text>',
           f'<text x="25" y="46">{escape(axis)}</text>']
    for step in range(6):
        tick = low + (high - low) * step / 5
        svg.append(f'<path d="M{left} {y(tick):.1f} H{right}" stroke="#d8dfe8"/><text x="{left-9}" y="{y(tick)+4:.1f}" text-anchor="end">{tick:.0f}</text>')
    if field == 'soil_pct':
        svg.append(f'<path d="M{left} {y(20):.1f} H{right}" stroke="#727c89" stroke-dasharray="4 4"/>')
    colours = ('#245a9d', '#008065', '#ad4d17', '#963b77')
    for i, (site, status) in enumerate(summary.items()):
        colour = colours[i]
        segments, pen_down = [], False
        points = status['series']
        for j, point in enumerate(points):
            value = point[field]
            if value is None:
                pen_down = False
                continue
            x = left + j * (right - left) / (len(points) - 1)
            segments.append(f'{"L" if pen_down else "M"}{x:.1f} {y(value):.1f}')
            pen_down = True
        svg.append(f'<path d="{" ".join(segments)}" fill="none" stroke="{colour}" stroke-width="2.2"/>')
        svg.append(f'<text x="{left+i*175}" y="388" fill="{colour}">{escape(site)}</text>')
    for idx in (0, 27, 55, 83):
        x = left + idx * (right - left) / 83
        svg.append(f'<text x="{x:.1f}" y="354" text-anchor="middle">{points[idx]["date"]}</text>')
    attribution = '<text x="25" y="419" font-size="10">Weather data by Open-Meteo (CC BY 4.0) | Modified Copernicus ERA5 reanalysis</text>'
    path.write_text(''.join(svg + [attribution, '</g></svg>']), encoding='utf-8')


def n(value, digits=1):
    return f'{value:.{digits}f}' if value is not None else '缺测'


def signed(value):
    return f'{value:+.1f}'


def report(out, result):
    sites = result['sites']
    recent = result['reference_mode'] == 'recent_only'
    soil_heading = '近7日模型根区水量较前7日变化 mm' if recent else '土壤水分百分位（前7日→近7日）'
    parts = [f'# ClimateOS 四站干旱诊断｜{result["cutoff_utc"]}',
             f'本批使用 Open-Meteo 提供的 Copernicus ERA5 再分析。共同截止为 **{result["cutoff_utc"]}（UTC 日）**，比分析基准日 {result["as_of"]} 早 {result["data_age_days"]} 天。',
             '### 土壤是在变干、回湿、还是维持低位？',
             f'| 点位 | {soil_heading} | 方向 | 近28日降水 / ET₀（mm） | 近28日少雨且微风天数 |',
             '|---|---:|---|---:|---:|']
    for name, s in sites.items():
        soil_change = signed(s['storage_delta_mm']) if recent else f'{n(s["previous_soil"]["percentile"])} → {n(s["soil"]["percentile"])}'
        parts.append(f'| {name} | {soil_change} | {s["direction"]} | '
                     f'{n(s["precip_28d"]["value"])} / {n(s["et0_28d"]["value"])} | {s["low_precip_low_wind_days"]}/{s["paired_days"]} |')
    parts += ['### 28 天水分压力变化可以拆成哪两项？',
              '正值为加重。以下为两个不重叠的 28 天窗口比较。指标为参考蒸散减降水（ET₀−P）。',
              '| 点位 | Δ(ET₀−P) mm | 降水变化项 mm | 蒸散需求变化项 mm | 降水变化项 / ET₀变化项 |',
              '|---|---:|---:|---:|---|']
    for name, s in sites.items():
        p, e = s['precip_term_mm'], s['et0_term_mm']
        label = ('少雨' if p > 0 else '降水增加' if p < 0 else '降水持平') + ' / ' + ('蒸散需求升高' if e > 0 else '蒸散需求降低' if e < 0 else '蒸散需求持平')
        parts.append(f'| {name} | {signed(s["deficit_delta_mm"])} | {signed(p)} | {signed(e)} | {label} |')
    driver_info = '列值为各点位近7日平均，单位见表头。' if recent else '气压变化列之外的值为各点位近7日同季百分位。'
    unit = [' hPa', ' km/h', ' °C', ' kPa', ' MJ/m²/日', ' °C'] if recent else [''] * 6
    labels = ('海平面气压', '平均风', '露点', '最大水汽压亏缺', '太阳辐射', '日最高温')
    headings = ' | '.join(label + suffix for label, suffix in zip(labels, unit))
    parts += ['### 同现线索',
              driver_info + ' 日均风速 <10 km/h 为本试验的弱风定义，日降水 <1 mm 为少雨。详细证据含风向扇区与配对样本数。',
              f'| 点位 | {headings} | 海平面气压较前7天变化 hPa |',
              '|---|---:|---:|---:|---:|---:|---:|---:|']
    for name, s in sites.items():
        ranks = [f'缺 {7 - v["valid_days"]}/7 日' if v['valid_days'] < 7 else
                 n(v['value'], 1) if recent else n(v['percentile'], 0) for v in s['drivers_7d'].values()]
        parts.append('| ' + ' | '.join([name, *ranks, n(s['mslp_change_hpa'])]) + ' |')
    parts += ['### 无明显降水时，弱风组是否仍在失水？',
              '近84天内，取不重叠三天且每天降水 <1 mm 的窗口。分组按三天平均风速。列出模型0–100 cm蓄水变化的中位数（mm）和样本数，低于3个窗口时保留空值。',
              '| 点位 | 弱风组 <10 km/h | 其他组 ≥10 km/h |', '|---|---:|---:|']
    for name, s in sites.items():
        values = [f'{n(group["median_soil_change_mm"])} mm（{group["n"]}段）'
                  if group['median_soil_change_mm'] is not None else f'样本不足（{group["n"]}段）'
                  for group in s['low_precip_comparison'].values()]
        parts.append(f'| {name} | ' + ' | '.join(values) + ' |')
    limits = ('本批只使用近期数据，以 ±2 mm 根区水量变化作方向筛查，无法判断偏离正常季节多少。' if recent else
              '百分位采用 2016–2025 年同季 ±15 天样本，试验以 20 百分位和 5 个百分点作筛查。')
    parts += ['**解读边界**　' + limits + ' 试验结果用于研究，正式干旱分级未验证。各气象量之间可能共同受天气系统控制。弱风分组未控制初始含水量、温度或辐射，也未将相邻时段视为独立实验。加法分解说明指数变化来自哪一项，气压与风的因果效应仍待按事件和独立来源检验。ERA5 的 0–100 cm 土壤水分为模型格点估计，ET₀−P 为天气指标，均与地块实测水量有尺度差异。',
              '![四站土壤水分](soil-water.svg)\n\n![四站28日参考蒸散减降水](weather-deficit.svg)',
              '输入快照、来源和校验值见同目录 `receipt.json` 和 `input.json.gz`。数据归属及规则见上级 `README.md`。',
              'Weather data by [Open-Meteo](https://open-meteo.com/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). '
              f'Contains modified Copernicus Climate Change Service information ({result["as_of"][:4]}). '
              'Neither the European Commission nor ECMWF is responsible for any use of the Copernicus information or data included here.']
    # Keep table rows contiguous; separate only complete Markdown blocks.
    lines = []
    for part in parts:
        if lines and not (part.startswith('|') and lines[-1].startswith('|')):
            lines.append('')
        lines.append(part)
    (out / 'REPORT_ZH.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument('--as-of', type=date.fromisoformat, help='Fetch public data up to the day before this UTC date')
    selection.add_argument('--input', type=Path, help='Replay a frozen input.json.gz without network access')
    parser.add_argument('--recent', action='store_true', help='Fetch only 126 days and omit seasonal percentiles')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.as_of and (args.as_of < date(2026, 2, 26) or args.as_of > datetime.now(timezone.utc).date() + DAY):
        parser.error('as-of must allow 56 post-reference days and cannot point beyond the next UTC calendar date')
    try:
        frozen = (args.input.read_bytes() if args.input else
                  gzip.compress(json.dumps(archive(args.as_of, args.recent), ensure_ascii=False, sort_keys=True).encode(), mtime=0))
        snapshot = json.loads(gzip.decompress(frozen))
        as_of = date.fromisoformat(snapshot['as_of'])
        data = parse(snapshot)
        cutoff = shared_cutoff(data, as_of)
        sites = {site: diagnose_site(data[site], cutoff) for site in SITES}
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.exit(2, f'DATA_NOT_READY: {exc}\n')
    result = {'as_of': as_of.isoformat(), 'cutoff_utc': cutoff.isoformat(), 'source': SOURCE,
              'data_age_days': (as_of - cutoff).days, 'sites': sites,
              'reference_mode': 'recent_only' if snapshot['recent'] else 'seasonal_2016_2025'}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'input.json.gz').write_bytes(frozen)
    (args.output / 'diagnostics.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    soil_field = 'soil_storage_mm' if snapshot['recent'] else 'soil_pct'
    soil_axis = 'ERA5 0–100 cm, trailing 7-day mean water storage (mm)' if snapshot['recent'] else 'ERA5 0–100 cm, seasonal percentile of trailing 7-day mean'
    chart(args.output / 'soil-water.svg', sites, field=soil_field, title='ClimateOS | Four-site soil drying and recovery', axis=soil_axis)
    chart(args.output / 'weather-deficit.svg', sites, field='et0_minus_precip_mm', title='ClimateOS | Four-site weather water pressure', axis='Trailing 28 days, reference ET minus precipitation (mm)')
    report(args.output, result)
    manifest = {'as_of': result['as_of'], 'cutoff_utc': result['cutoff_utc'], 'source': SOURCE,
                'model': 'era5', 'baseline': None if snapshot['recent'] else ['2016-01-01', '2025-12-31'], 'calendar': 'UTC',
                'retrieved_utc': snapshot['retrieved_utc'],
                'sites': {site: {**{k: s[k] for k in ('request', 'raw_sha256')},
                                 'grid': {k: json.loads(s['payload'])[k] for k in ('latitude', 'longitude', 'elevation')}}
                          for site, s in snapshot['sites'].items()},
                'runner_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                'files': {name: hashlib.sha256((args.output / name).read_bytes()).hexdigest()
                          for name in ('input.json.gz', 'diagnostics.json', 'REPORT_ZH.md', 'soil-water.svg', 'weather-deficit.svg')}}
    (args.output / 'receipt.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'REANALYSIS_DIAGNOSTIC_COMPLETE | {cutoff} UTC | {args.output / "REPORT_ZH.md"}')


if __name__ == '__main__':
    main()

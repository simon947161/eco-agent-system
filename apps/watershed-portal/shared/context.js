/* Public daily weather only. Browser: WatershedContext.matchWeather('cooma', ['2025-01-01']).
   Node CommonJS: require('./shared/context.js'). No request on load or local lookup. */
(function (root, build) {
  'use strict';
  const api = build();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) root.WatershedContext = api;
})(typeof window === 'object' ? window : undefined, function () {
  'use strict';

  const COVERAGE = Object.freeze({start: '2025-01-01', end: '2025-01-31'});
  const SOURCE = Object.freeze({
    label: 'Open-Meteo · ECMWF ERA5',
    url: 'https://open-meteo.com/en/docs/historical-weather-api',
    license: 'CC BY 4.0',
    licenseUrl: 'https://creativecommons.org/licenses/by/4.0/',
    termsUrl: 'https://open-meteo.com/en/terms',
    attribution: 'Open-Meteo · Copernicus Climate Change Service / ECMWF ERA5；选取悉尼日界的日值并按日期整理。',
    scale: '0.25° 再分析网格（当地约 23 × 28 公里），保留网格高程，仅代表区域背景。',
    timeZone: 'Australia/Sydney',
    variables: '2 米日均气温（°C）、日累计降水（mm）',
    snapshotDate: '2026-11-29',
  });
  function town(id, label, lat, lon) {
    const query = encodeURIComponent(label + ', NSW, Australia');
    return Object.freeze({id, label, lat, lon, mapUrl: 'https://www.google.com/maps/search/?api=1&query=' + query});
  }
  const TOWNS = Object.freeze({
    cooma: town('cooma', 'Cooma', -36.235, 149.125),
    tumut: town('tumut', 'Tumut', -35.301, 148.224),
  });

  // Retain source values without rounding. The digest refers to the original HTTP body,
  // including the provider's variable generationtime_ms. For re-fetches compare daily values.
  const snapshot = {
  "cooma": {
    "gridLat": -36.25,
    "gridLon": 149.25,
    "archiveUrl": "https://archive-api.open-meteo.com/v1/archive?latitude=-36.235&longitude=149.125&start_date=2025-01-01&end_date=2025-01-31&daily=temperature_2m_mean%2Cprecipitation_sum&timezone=Australia%2FSydney&models=era5&elevation=nan",
    "responseSha256": "9fafbde7677460afca1c1c18068091636321aa69357f1608eb67991b39a29bab",
    "tempC": [19.3, 13.6, 17.0, 21.6, 23.3, 20.0, 12.6, 13.0, 15.4, 16.1, 17.2, 18.1, 19.0, 19.4, 20.0, 12.9, 13.3, 12.9, 14.9, 16.7, 19.8, 18.8, 13.8, 14.7, 16.8, 16.7, 21.9, 23.0, 15.5, 15.6, 16.4],
    "rainMm": [1.3, 0.9, 0.2, 0.0, 2.1, 16.8, 5.4, 0.0, 0.3, 6.8, 3.8, 7.9, 0.9, 7.5, 20.8, 12.9, 0.4, 0.3, 0.3, 0.0, 0.2, 0.0, 3.5, 5.3, 0.0, 0.7, 1.9, 1.4, 0.6, 2.2, 0.0]
  },
  "tumut": {
    "gridLat": -35.25,
    "gridLon": 148.25,
    "archiveUrl": "https://archive-api.open-meteo.com/v1/archive?latitude=-35.301&longitude=148.224&start_date=2025-01-01&end_date=2025-01-31&daily=temperature_2m_mean%2Cprecipitation_sum&timezone=Australia%2FSydney&models=era5&elevation=nan",
    "responseSha256": "00fe06f01c4505840279c589ff50bb22e5fc26dbbd0b223aeae73fbc93b41781",
    "tempC": [23.3, 21.9, 21.8, 24.9, 25.1, 22.4, 19.2, 19.3, 20.4, 21.4, 21.7, 21.7, 22.3, 24.3, 23.8, 19.7, 19.0, 20.5, 21.1, 20.9, 25.0, 24.8, 20.8, 21.2, 21.5, 22.8, 25.9, 27.1, 22.0, 22.2, 22.9],
    "rainMm": [0.0, 0.0, 0.0, 0.0, 0.3, 5.1, 0.4, 0.0, 0.0, 3.1, 3.1, 8.7, 0.2, 3.2, 6.7, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
  }
};

  function isDate(value) {
    if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
    const time = Date.parse(value + 'T00:00:00Z');
    return Number.isFinite(time) && new Date(time).toISOString().slice(0, 10) === value;
  }

  function matchWeather(townId, dates) {
    if (!Array.isArray(dates)) throw new TypeError('dates must be an array of local YYYY-MM-DD strings');
    const place = Object.hasOwn(TOWNS, townId) ? TOWNS[townId] : null;
    const base = place ? snapshot[place.id] : null;
    const unique = [...new Set(dates)].sort();
    const rows = unique.map(date => {
      const row = {date, tempC: null, rainMm: null, matched: false, origin: null};
      if (!base || !isDate(date) || date < COVERAGE.start || date > COVERAGE.end) return row;
      const index = Number(date.slice(8)) - 1;
      return {...row, tempC: base.tempC[index], rainMm: base.rainMm[index], matched: true, origin: 'snapshot'};
    });
    const source = {...SOURCE, archiveUrl: base?.archiveUrl ?? null,
      gridLat: base?.gridLat ?? null, gridLon: base?.gridLon ?? null,
      snapshotSha256: base?.responseSha256 ?? null};
    const matchedCount = rows.filter(row => row.matched).length;
    return {town: place, rows, matchedCount, missingCount: rows.length - matchedCount,
      source, coverage: COVERAGE, status: 'snapshot', requestUrl: null,
      message: place ? '按地点和当地日期匹配离线气象样本；各日期仅计一次。' : '未选择支持的城镇。'};
  }

  async function lookupWeather(townId, dates, {nonCommercial = false, fetcher = globalThis.fetch} = {}) {
    const result = matchWeather(townId, dates);
    function stopped(status, message) { return {...result, status, message}; }
    if (!nonCommercial) return stopped('research-only', '免费历史接口仅用于非商业研究；已显示离线样本。');
    if (!result.town || !result.rows.length || result.rows.some(row => !isDate(row.date))) {
      return stopped('invalid-range', '请选择城镇和有效的当地日期。');
    }
    const start = result.rows[0].date;
    const end = result.rows[result.rows.length - 1].date;
    const spanDays = (Date.parse(end) - Date.parse(start)) / 86400000 + 1;
    if (spanDays > 366) return stopped('invalid-range', '一次最多查询连续 366 天，请缩短日期范围。');
    if (typeof fetcher !== 'function') return stopped('unavailable', '当前环境无法联网，已显示离线样本。');
    const {lat, lon} = result.town;
    const params = new URLSearchParams({
      latitude: lat, longitude: lon, start_date: start, end_date: end, daily: 'temperature_2m_mean,precipitation_sum',
      timezone: SOURCE.timeZone, models: 'era5', elevation: 'nan',
    });
    result.requestUrl = 'https://archive-api.open-meteo.com/v1/archive?' + params;
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 12000);
    try {
      const response = await fetcher(result.requestUrl, {credentials: 'omit', referrerPolicy: 'no-referrer',
        redirect: 'error', signal: controller.signal});
      if (!response.ok) return stopped('offline-fallback', '公开气象服务暂不可用，已保留离线匹配。');
      const body = await response.json();
      const times = body.daily?.time;
      const t = body.daily?.temperature_2m_mean;
      const p = body.daily?.precipitation_sum;
      if (body.timezone !== SOURCE.timeZone || body.daily_units?.temperature_2m_mean !== '°C'
          || body.daily_units?.precipitation_sum !== 'mm' || !Array.isArray(times) || !Array.isArray(t)
          || !Array.isArray(p) || times.length !== t.length || times.length !== p.length
          || times.length > spanDays || new Set(times).size !== times.length
          || times.some(date => !isDate(date) || date < start || date > end)
          || !Number.isFinite(body.latitude) || !Number.isFinite(body.longitude)
          || Math.abs(body.latitude-lat) > 0.5 || Math.abs(body.longitude-lon) > 0.5) {
        return stopped('offline-fallback', '返回资料的地点、日期或单位未通过检查，已保留离线样本。');
      }
      const values = new Map(times.map((date, i) => [date, {tempC: t[i], rainMm: p[i]}]));
      const rows = result.rows.map(row => {
        const value = values.get(row.date);
        if (!value || !Number.isFinite(value.tempC) || !Number.isFinite(value.rainMm) || value.rainMm < 0) return row;
        return {...row, ...value, matched: true, origin: 'archive'};
      });
      const count = rows.filter(row => row.matched).length;
      const fullyOnline = rows.every(row => row.origin === 'archive');
      return {...result, rows, matchedCount: count, missingCount: rows.length - count,
        source: {...result.source, archiveUrl: result.requestUrl, gridLat: body.latitude, gridLon: body.longitude},
        lookupRange: {start, end}, status: fullyOnline ? 'online' : 'partial',
        message: fullyOnline ? '已匹配公开档案中的日值。' : '公开档案中有缺项；已有离线样本的日期保留样本值。'};
    } catch {
      return stopped('offline-fallback', '联网查询失败或超时，已保留离线匹配。');
    } finally {
      clearTimeout(timer);
    }
  }

  return Object.freeze({TOWNS, SOURCE, COVERAGE, matchWeather, lookupWeather});
});

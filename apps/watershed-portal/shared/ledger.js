/* Browser: WatershedLedger. Node (CommonJS): require('./ledger.js').
   estimate(sector, values), parseCSV(text, options), sampleCSV(sector, mode).
   Pure local calculations. No network, filesystem, caching or telemetry. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.WatershedLedger = factory();
})(typeof globalThis === 'object' ? globalThis : this, function () {
  'use strict';

  function field(key, label, labelEn, unit, example, max = null, integer = false) {
    return { key, label, labelEn, unit, min: 0, max, integer, example };
  }
  const shifts = field('shifts', '预计全年班次', 'Planned shifts per year', '班/yr', 220, null, true);
  const price = (unit, n) => field('price', '每单位价格（选填）', 'Unit price (optional)', 'AUD/' + unit, n);
  const sectors = {
    factory: {
      title: '工厂', titleEn: 'Factory', unit: 'kWh',
      fields: [field('perShift', '每班用电', 'Electricity per shift', 'kWh', 180), shifts, price('kWh', 0.28)],
      boundary: '同一车间或生产线的代表班次，含该班次电表覆盖的设备；费用按用量计。',
      boundaryEn: 'Representative shift on one line or workshop meter. Cost covers usage charges.',
      source: { title: 'Australian Government · Energy management systems', url: 'https://www.energy.gov.au/business/energy-management-business/large-energy-users/establish-energy-management-system' }
    },
    farm: {
      title: '农场', titleEn: 'Farm', unit: 'm3',
      fields: [field('perEvent', '每次灌溉用水', 'Water per irrigation event', 'm³', 80), field('events', '预计全年次数', 'Events per year', '次/yr', 40, null, true), price('m³', 0.6)],
      boundary: '同一灌区、同一取水计量点，按一次灌溉的取水量计；作物吸收量需另测。',
      boundaryEn: 'One irrigation block and abstraction meter. Volume covers withdrawals, not crop uptake.',
      source: { title: 'Agriculture Victoria · Irrigation scheduling', url: 'https://agriculture.vic.gov.au/farm-management/water/irrigation/irrigation-factsheets-and-resources/using-readily-available-water-to-help-schedule-irrigation' }
    },
    fishery: {
      title: '渔场', titleEn: 'Fish farm', unit: 'kWh',
      fields: [field('power', '曝气平均输入功率', 'Mean aerator input power', 'kW', 3), field('hours', '运行日内开机时数', 'Hours per operating day', 'h/day', 8, 24), field('days', '全年运行天数', 'Operating days per year', 'd/yr', 200, 366, true)],
      boundary: '同一池塘的一组曝气设备。用运行平均输入功率；若填铭牌功率，结果仅为按额定功率估算。',
      boundaryEn: 'One aeration group at one pond. Use mean electrical input; a nameplate value yields a rated-power estimate.',
      source: { title: 'FAO · Pond water quality and aeration', url: 'https://www.fao.org/fishery/static/FAO_Training/FAO_Training/General/x6709e/x6709e02.htm' }
    },
    forest: {
      title: '林场', titleEn: 'Forestry', unit: 'L',
      fields: [field('perShift', '每班柴油消耗', 'Diesel consumed per shift', 'L', 75), shifts, price('L', 1.9)],
      boundary: '同一机械或固定机组。按班次核算柴油消耗；加油量用于估算时需核对油箱期初期末存量。',
      boundaryEn: 'One machine or fixed fleet. Using refuelling records as consumption requires opening and closing tank inventories.',
      source: { title: 'Forest & Wood Products Australia · Wood production and energy', url: 'https://fwpa.com.au/wp-content/uploads/2023/09/Forests-Plantations-Wood-Products-and-Australias-Carbon-Balance-.pdf' }
    }
  };
  const instructions = 'CSV 使用 UTF-8、逗号和表头 datetime,value,unit，可加 meter 标明匿名设备。日期写 2026-01-15，有时分则加时区，如 2026-01-15T08:00:00+11:00；同一文件用一种时间精度。单位 kWh、m3（或 m³）、L。增量填每个区间的用量，累计填表盘总数。每张表单独计算。相同时间重复值合并，冲突值或错误读数隔离，累计表下降后重新起算。可填预期间隔（分钟）检查长间隔。结果仅覆盖报表有效记录，不自动补缺或年化。文件在本机处理，示例数字仅供练习。';
  const instructionsEn = 'Use UTF-8 comma-separated datetime,value,unit, with an optional anonymous meter ID. Use YYYY-MM-DD or a timestamp with Z or offset; keep one time precision per file. Units: kWh, m3 (or m³), L. Increment values are interval quantities; cumulative values are register readings. Each meter is processed separately. Exact duplicates are collapsed; conflicting or invalid readings are quarantined. A falling register starts a new segment. An optional expected interval in minutes identifies gaps. Totals cover accepted data only, with no imputation or annualisation. Processing is local. Sample figures are illustrative.';
  function fail(zh, en) { throw new Error(zh + ' / ' + en); }
  function config(id) {
    const key = id === 'forestry' ? 'forest' : id;
    if (!Object.hasOwn(sectors, key)) fail('无法识别行业', 'Unknown sector');
    return sectors[key];
  }
  const numeric = /^(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/;
  function nonnegative(value) {
    if (typeof value !== 'number' && typeof value !== 'string') return NaN;
    const token = String(value).trim(), n = Number(token);
    return numeric.test(token) && Number.isFinite(n) && n >= 0 ? n : NaN;
  }
  function estimate(id, values) {
    const sector = config(id);
    const numbers = sector.fields.map(f => {
      const raw = values?.[f.key];
      if (f.key === 'price' && (raw == null || (typeof raw === 'string' && !raw.trim()))) return null;
      const n = nonnegative(raw);
      if (!Number.isFinite(n) || (f.max !== null && n > f.max) || (f.integer && !Number.isSafeInteger(n)))
        fail('请核对' + f.label, 'Check ' + f.labelEn);
      return n;
    });
    const [a, b, c] = numbers, hasPrice = sector.fields[2].key === 'price';
    const quantity = hasPrice ? a * b : a * b * c;
    const costAUD = hasPrice && c !== null ? quantity * c : null;
    if (!Number.isFinite(quantity) || (costAUD !== null && !Number.isFinite(costAUD))) fail('计算超出范围', 'Numeric overflow');
    return { quantity, unit: sector.unit, costAUD, boundary: sector.boundary, boundaryEn: sector.boundaryEn,
      basis: '按计划年估算。费用仅含输入的单位用量价格。', basisEn: 'Annual planning estimate. Costs use the supplied usage tariff only.' };
  }
  function normalizeUnit(u) {
    const units = {kwh: 'kWh', m3: 'm3', 'm³': 'm3', l: 'L'};
    const key = String(u).trim().toLowerCase();
    return Object.hasOwn(units, key) ? units[key] : null;
  }
  function parseTime(value) {
    // Date-only means a calendar label. Never infer the browser's local timezone.
    const match = /^(\d{4})-(\d\d)-(\d\d)(?:T(\d\d):(\d\d)(?::(\d\d)(?:\.(\d{1,3}))?)?(Z|[+-]\d\d:\d\d))?$/i.exec(value);
    if (!match) return null;
    const [year, month, day, hour, minute, second] = match.slice(1,7).map(x => x ? Number(x) : 0);
    const d = new Date(0);
    d.setUTCFullYear(year, month - 1, day);
    if (d.getUTCFullYear() !== year || d.getUTCMonth() !== month-1 || d.getUTCDate() !== day ||
        hour > 23 || minute > 59 || second > 59) return null;
    const zone = match[8];
    if (zone && zone.length !== 1) {
      const zh = Number(zone.slice(1,3)), zm = Number(zone.slice(4));
      if (zh > 14 || zm > 59 || (zh === 14 && zm !== 0)) return null;
    }
    const ms = zone ? Date.parse(value) : d.getTime();
    if (!Number.isFinite(ms)) return null;
    return {ms, kind: zone ? 'instant' : 'date', label: zone ? new Date(ms).toISOString() : value};
  }
  const aliases = {datetime:'datetime', date:'datetime', timestamp:'datetime', '日期':'datetime','时间':'datetime','日期时间':'datetime',value:'value','读数':'value','用量':'value',unit:'unit','单位':'unit',meter:'meter','表号':'meter','设备':'meter'};
  // Single-line numeric data only. Quoted fields support doubled quotes and commas.
  function splitLine(line) {
    const cells = [];
    let pos = 0;
    for (;;) {
      let value = '';
      if (line[pos] === '"') {
        pos++;
        let closed = false;
        while (pos < line.length) {
          const c = line[pos++];
          if (c !== '"') value += c;
          else if (line[pos] === '"') { value += '"'; pos++; }
          else { closed = true; break; }
        }
        if (!closed || (pos < line.length && line[pos] !== ',')) return null;
      } else {
        const end = line.indexOf(',', pos);
        value = line.slice(pos, end < 0 ? line.length : end);
        if (value.includes('"')) return null;
        pos = end < 0 ? line.length : end;
      }
      cells.push(value.trim());
      if (pos === line.length) return cells;
      pos++;
    }
  }
  function parseCSV(text, options = {}) {
    const mode = options.mode || 'increment', cumulative = mode === 'cumulative';
    if (!['increment','cumulative'].includes(mode)) fail('选择增量或累计模式','Choose increment or cumulative');
    const step = options.expectedIntervalMinutes == null || options.expectedIntervalMinutes === '' ? null : nonnegative(options.expectedIntervalMinutes);
    if (step !== null && !(step > 0)) fail('预期间隔必须为正数','Expected interval must be positive');
    if (typeof text !== 'string' || text.length > 5_000_000 || text.includes('\uFFFD')) fail('请选择 5 MB 以内的有效 UTF-8 CSV','Use a valid UTF-8 CSV up to 5 MB');
    const lines = text.replace(/^\uFEFF/, '').split(/\r\n|\r|\n/);
    const rawHeader = splitLine(lines.shift() || '');
    const header = (rawHeader || []).map(c => Object.hasOwn(aliases, c.toLowerCase()) ? aliases[c.toLowerCase()] : null);
    if (header.includes(null) || new Set(header).size !== header.length || !['datetime','unit','value'].every(k=>header.includes(k))) fail('表头应为 datetime,value,unit，可加 meter','Use datetime,value,unit and optional meter');
    const expectedUnit = options.expectedUnit ? normalizeUnit(options.expectedUnit) : null;
    if (options.expectedUnit && !expectedUnit) fail('未知预期单位','Unknown expected unit');
    let unit = expectedUnit, kind, duplicates = 0, resets = 0, gaps = 0;
    const meters = new Map(), issues = [];
    const issue = (row, code, message, messageEn) => issues.push({row,code,message,messageEn});
    lines.forEach((line, index) => {
      if (!line.trim()) return;
      const row = index + 2, cells = splitLine(line);
      if (!cells || cells.length !== header.length) fail('第 '+row+' 行列数或引号有误','Malformed CSV row '+row);
      const r = Object.fromEntries(header.map((k,i)=>[k,cells[i]]));
      const meter = r.meter === undefined ? 'default' : r.meter;
      if (!meter || meter.length > 64 || !/^[\p{L}\p{N}_-][\p{L}\p{N}_ .-]*$/u.test(meter)) fail('第 '+row+' 行表号有误','Use a short anonymous alphanumeric meter ID on row '+row);
      const time = parseTime(r.datetime);
      if (!time) fail('第 '+row+' 行日期或时区有误','Invalid date or missing timezone on row '+row);
      if (kind && time.kind !== kind) fail('请分开导入日期与带时区时间','Separate date labels and timestamps');
      kind = time.kind;
      const thisUnit = normalizeUnit(r.unit);
      if (!thisUnit || (unit && thisUnit !== unit)) fail('第 '+row+' 行单位未知或不一致','Unknown or incompatible unit on row '+row);
      unit = thisUnit;
      const value = nonnegative(r.value), valid = Number.isFinite(value);
      if (!valid) issue(row,'invalid','数值缺失或无效，此点隔离','Missing or invalid quantity quarantined');
      if (!meters.has(meter)) meters.set(meter, new Map());
      const readings = meters.get(meter);
      const existing = readings.get(time.ms);
      if (!existing) readings.set(time.ms, {...time, value, row, valid});
      else if (valid && existing.valid && existing.value === value) {
        duplicates++;
        issue(row,'duplicate','重复读数，仅计一次','Identical duplicate counted once');
      } else {
        existing.valid = false;
        issue(row,'conflict','同表同一时刻读数冲突，此点隔离','Conflicting timestamp quarantined');
      }
    });
    let start, end, records = 0, acceptedIntervals = 0;
    const totalsByMeter = [], days = new Set();
    const dateFormatter = new Intl.DateTimeFormat('en-CA', {timeZone:'Australia/Sydney',year:'numeric',month:'2-digit',day:'2-digit'});
    for (const [meter, entries] of meters) {
      const sorted = Array.from(entries.values()).sort((a,b)=>a.ms-b.ms);
      let previous = null, sum = 0, counted = 0, n = 0, first, last;
      for (const point of sorted) {
        if (!point.valid) { previous = null; continue; }
        first ??= point; last = point; n++;
        if (point.kind === 'date') days.add(point.label);
        else {
          const parts = Object.fromEntries(dateFormatter.formatToParts(point.ms).map(p=>[p.type,p.value]));
          days.add(parts.year+'-'+parts.month+'-'+parts.day);
        }
        const gap = previous && step !== null && point.ms-previous.ms > step*60000;
        if (gap) { gaps++; issue(point.row,'gap','间隔超期，缺口未补','Long interval; gap not imputed'); }
        if (!cumulative) { sum += point.value; counted++; }
        else if (previous) {
          if (point.value < previous.value) { resets++; issue(point.row,'reset','表值下降，从此点重新起算','Register fell; starting new segment'); }
          else if (!gap) { sum += point.value-previous.value; counted++; }
        }
        previous = point;
      }
      if (!Number.isFinite(sum)) fail('读数合计超出范围','Quantity overflow');
      if (first && (!start || first.ms < start.ms)) start = first;
      if (last && (!end || last.ms > end.ms)) end = last;
      if (cumulative && n && !counted) issue(first.row,'no_interval','缺少可求差的相邻读数','No valid adjacent pair');
      records += n; acceptedIntervals += counted;
      totalsByMeter.push({meter,quantity:counted ? sum : null,records:n,acceptedIntervals:counted,start:first?.label ?? null,end:last?.label ?? null});
    }
    if (!records) fail('没有可用读数','No valid readings');
    if (totalsByMeter.length > 1) issue(null,'multiple_meters','多张表分别列出，未加总','Meters reported separately without summation');
    return {unit,dates:Array.from(days).sort(),quantity:totalsByMeter.length === 1 ? totalsByMeter[0].quantity : null,records,acceptedIntervals,start:start.label,end:end.label,issues,duplicates,resets,gaps,observedOnly:true,totalsByMeter};
  }
  function sampleCSV(sector, mode='increment') {
    const spec = config(sector);
    if (!['increment','cumulative'].includes(mode)) fail('未知表计模式','Unknown meter mode');
    const values = mode === 'cumulative' ? [100,118,135] : [18,17,20];
    return 'datetime,value,unit,meter\n' + values.map((v,i)=>['2025-01-0'+(i+1),v,spec.unit,'sample01'].join(',')).join('\n')+'\n';
  }
  return {sectors, estimate, parseCSV, sampleCSV, instructions, instructionsEn};
});

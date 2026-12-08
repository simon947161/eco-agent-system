/* Descriptive, bounded adapter for the existing four-site viewer. No model port. */
(function (root) {
  'use strict';
  const DAY = 86400000;
  const SITES = ['Dinner Plain', 'Batlow', 'Tumut', 'Wagga Wagga'];
  const TYPES = ['observation', 'model', 'reanalysis', 'forecast', 'synthetic', 'metadata-only'];
  const RESPONSES = {
    soilDaily: {label: '0–100 cm 模型日均储水', unit: 'mm', depth: '0-100cm', temporal: 'daily_mean'},
    rain: {label: '日降水', unit: 'mm', depth: null, temporal: 'daily_sum'},
    et0: {label: '参考蒸散 ET₀', unit: 'mm', depth: null, temporal: 'daily_sum'},
    vpd: {label: '日最大 VPD', unit: 'kPa', depth: null, temporal: 'daily_maximum'}
  };
  const DEFAULTS = {response:'soilDaily', lag:7, temperature:20, tolerance:2,
    elevationMin:0, elevationMax:2000, elevationKind:'api_returned', rainfallMin:0,
    rainfallMax:1, season:'SON', grouping:'elevation', site:'all', track:'exploration'};
  function failure(status, reason, more={}) { return {status, reason, science:'PENDING', ...more}; }
  function day(d) { return Date.parse(d+'T00:00:00Z'); }
  function season(d) { return ['DJF','DJF','MAM','MAM','MAM','JJA','JJA','JJA','SON','SON','SON','DJF'][Number(d.slice(5,7))-1]; }
  function summary(rows) {
    const v=rows.map(r=>r.value), dates=[...new Set(rows.map(r=>r.date))].sort();
    const responseDates=[...new Set(rows.map(r=>r.responseDate))].sort();
    const n=v.length, mean=n?v.reduce((a,b)=>a+b,0)/n:null;
    return {n, mean, min:n?Math.min(...v):null, max:n?Math.max(...v):null,
      unique_sites:[...new Set(rows.map(r=>r.site))], unique_dates:dates.length,
      dates, response_dates:responseDates,
      condition_range:n?[dates[0],dates.at(-1)]:null,
      response_range:n?[responseDates[0],responseDates.at(-1)]:null};
  }
  function checkLayer(layer, response) {
    if(!layer || layer.availability!=='available_bytes' || layer.source_type==='metadata-only')
      return failure('DATA_NOT_READY','METADATA_ONLY_OR_UNAVAILABLE');
    if(!TYPES.includes(layer.source_type)) return failure('REJECTED','UNKNOWN_SOURCE_TYPE');
    if(!layer.exploration_eligible || layer.licence.status!=='permitted') return failure('REJECTED','RIGHTS_OR_ADMISSION');
    if(layer.variables.tmax?.unit!=='degC'||layer.variables.rain?.unit!=='mm') return failure('REJECTED','INCOMPATIBLE_CONDITION_UNITS');
    if(layer.variables.tmax?.depth!=='2m above surface'||layer.variables.tmax?.temporal!=='daily_maximum'||layer.variables.rain?.temporal!=='daily_sum') return failure('REJECTED','INCOMPATIBLE_CONDITION_SUPPORT');
    const f=layer.variables[response], expected=RESPONSES[response];
    if(!expected || !f) return failure('REJECTED','UNKNOWN_RESPONSE');
    if(f.unit!==expected.unit) return failure('REJECTED','INCOMPATIBLE_UNITS');
    if(f.depth!==expected.depth) return failure('REJECTED','INCOMPATIBLE_DEPTH');
    if(f.temporal!==expected.temporal || layer.time_support!=='UTC_daily') return failure('REJECTED','INCOMPATIBLE_TIME_SUPPORT');
    if(layer.spatial_support!=='ERA5_selected_grid_cells') return failure('REJECTED','INCOMPATIBLE_SPATIAL_SUPPORT');
    return null;
  }
  function explore(data, layer, query={}) {
    const q={...DEFAULTS,...query}, gate=checkLayer(layer,q.response);
    if(gate) return gate;
    if(q.track!=='exploration') return failure('VALIDATION_BLOCKED','Independent colocated observations, rights, QC, event design and scientific review are not admitted.');
    if(![0,7,30,90].includes(q.lag) || !['site','elevation'].includes(q.grouping) ||
       !['api_returned','measured_site','native_grid'].includes(q.elevationKind) ||
       !['all','DJF','MAM','JJA','SON'].includes(q.season) || !['all',...SITES].includes(q.site))
      return failure('REJECTED','INVALID_QUERY');
    const nums=['temperature','tolerance','elevationMin','elevationMax','rainfallMin','rainfallMax'];
    if(!nums.every(k=>Number.isFinite(q[k])) || q.tolerance<0 || q.tolerance>50 ||
       q.elevationMin>q.elevationMax || q.rainfallMin>q.rainfallMax || q.rainfallMin<0)
      return failure('REJECTED','INVALID_BOUNDS');
    if(!data || !Array.isArray(data.dates) || !data.dates.length || data.dates.length>366 ||
       Object.keys(data.sites).sort().join()!==SITES.slice().sort().join()) return failure('REJECTED','DATA_SHAPE_OR_BUDGET');
    const dates=data.dates;
    if(dates.some((d,i)=>!/^\d{4}-\d{2}-\d{2}$/.test(d) || !Number.isFinite(day(d)) ||
       new Date(day(d)).toISOString().slice(0,10)!==d || (i&&day(d)<=day(dates[i-1]))))
      return failure('REJECTED','INVALID_OR_DUPLICATE_DATE');
    const meta={query:q, source_type:layer.source_type, unit:RESPONSES[q.response].unit,
      depth:RESPONSES[q.response].depth, provenance:layer.provenance,
      coverage:[dates[0],dates.at(-1)], calendar_days:(day(dates.at(-1))-day(dates[0]))/DAY+1,
      tolerance:{temperature_C:q.tolerance,bounds:'inclusive',elevation_m:[q.elevationMin,q.elevationMax],rainfall_mm:[q.rainfallMin,q.rainfallMax]},
      interpretation:'Descriptive association only; row counts are not independent samples.',
      comparison:'Matched vs complement, plus full eligible baseline (baseline includes matched). No pairwise matching or causal control.',
      multiplicity:'One query; four responses and four lags selectable. No ranking, p values, search optimizer or confidence interval. Session attempts are counted.',
      risks:['Serial and spatial autocorrelation','Shared ERA5 forcing and parameterization','Season/site/elevation confounding','Future response is retrospective, not forecast skill']};
    if(q.lag*DAY>day(dates.at(-1))-day(dates[0])) return failure('NOT_IDENTIFIABLE','LAG_BEYOND_COVERAGE',{...meta, groups:[], matched:summary([]), baseline:summary([])});
    if(q.elevationKind!=='api_returned') return failure('NOT_IDENTIFIABLE','REQUESTED_ELEVATION_SUPPORT_UNKNOWN',{...meta, groups:[]});
    const lookup=new Map(dates.map((d,i)=>[d,i])), rows=[], dropped={no_lag_date:0,missing_condition:0,missing_response:0,missing_elevation:0};
    let considered=0;
    for(const name of SITES) {
      if(q.site!=='all'&&q.site!==name) continue;
      const s=data.sites[name];
      if(!['tmax','rain',q.response].every(k=>Array.isArray(s[k])&&s[k].length===dates.length)) return failure('REJECTED','ARRAY_SHAPE');
      for(let i=0;i<dates.length;i++) {
        considered++;
        const rd=new Date(day(dates[i])+q.lag*DAY).toISOString().slice(0,10), j=lookup.get(rd);
        if(j===undefined) {dropped.no_lag_date++;continue;}
        if(!Number.isFinite(s.tmax[i])||!Number.isFinite(s.rain[i])) {dropped.missing_condition++;continue;}
        if(!Number.isFinite(s[q.response][j])) {dropped.missing_response++;continue;}
        const elevation=s.grid?.elevation;
        if(!Number.isFinite(elevation)) {dropped.missing_elevation++;continue;}
        const band=elevation<500?'API elevation <500 m':elevation<1000?'API elevation 500–<1000 m':'API elevation ≥1000 m';
        const matched=Math.abs(s.tmax[i]-q.temperature)<=q.tolerance && elevation>=q.elevationMin && elevation<=q.elevationMax &&
          s.rain[i]>=q.rainfallMin&&s.rain[i]<=q.rainfallMax&&(q.season==='all'||season(dates[i])===q.season);
        rows.push({site:name,date:dates[i],responseDate:rd,value:s[q.response][j],tmax:s.tmax[i],rain:s.rain[i],elevation,matched,
          group:q.grouping==='site'?name:band});
      }
    }
    const matched=summary(rows.filter(r=>r.matched)), baseline=summary(rows), unmatched=summary(rows.filter(r=>!r.matched));
    const groups=[...new Set(rows.map(r=>r.group))].sort().map(group=>{
      const pool=rows.filter(r=>r.group===group), m=summary(pool.filter(r=>r.matched)), u=summary(pool.filter(r=>!r.matched));
      return {group,matched:m,unmatched:u,baseline:summary(pool),difference:m.n&&u.n?m.mean-u.mean:null};
    });
    return {status:matched.n?'DESCRIPTIVE_ONLY':'EMPTY_MATCHES',science:'PENDING',...meta,considered,dropped,
      eligible:rows.length, matched,unmatched,baseline,groups,rows};
  }
  const api={SITES,TYPES,RESPONSES,DEFAULTS,explore,checkLayer,summary};
  if(typeof module!=='undefined'&&module.exports) module.exports=api;
  root.RelationshipExplorer=api;
})(typeof globalThis!=='undefined'?globalThis:this);

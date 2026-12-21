/* Offline schema1 admission. No networking. Fixed manifests are supplied by the build. */
(function(root){
 'use strict';
 const SITES={'Dinner Plain':[-37.023,147.241],Batlow:[-35.5199,148.1472],Tumut:[-35.3002,148.2251],'Wagga Wagga':[-35.1082,147.3598]};
 const SOURCE='Open-Meteo Historical Weather API / Copernicus ERA5 reanalysis';
 const FIELDS={rain:['precipitation_sum',1,'mm'],et0:['et0_fao_evapotranspiration',1,'mm'],soilDaily:['soil_moisture_0_to_100cm_mean',1000,'m³/m³'],tmax:['temperature_2m_max',1,'°C'],vpd:['vapour_pressure_deficit_max',1,'kPa'],wind:['wind_speed_10m_mean',1,'km/h'],mslp:['pressure_msl_mean',1,'hPa'],direction:['wind_direction_10m_dominant',1,'°']};
 const need=(ok,code)=>{if(!ok)throw Error(code);};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const exactKeys=(o,keys)=>o&&same(Object.keys(o).sort(),keys.slice().sort());
 const finiteNull=x=>x===null||(typeof x==='number'&&Number.isFinite(x));
 const date=s=>typeof s==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&Number.isFinite(Date.parse(s+'T00:00:00Z'))&&new Date(s+'T00:00:00Z').toISOString().slice(0,10)===s;
 const timestamp=s=>typeof s==='string'&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|\+00:00)$/.test(s)&&date(s.slice(0,10))&&Number.isFinite(Date.parse(s));
 const bytes=s=>new TextEncoder().encode(s);
 async function hash(data,algorithm='SHA-256'){return Array.from(new Uint8Array(await crypto.subtle.digest(algorithm,data)),x=>x.toString(16).padStart(2,'0')).join('');}
 async function gitBlob(data){const header=bytes('blob '+data.length+'\0'),all=new Uint8Array(header.length+data.length);all.set(header);all.set(data,header.length);return hash(all,'SHA-1');}
 async function gunzip(data){
  const reader=new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip')).getReader();let size=0,chunks=[];
  try{for(;;){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>2_000_000){await reader.cancel();throw Error('DECOMPRESSED_BUDGET');}chunks.push(value);}}finally{reader.releaseLock();}
  const out=new Uint8Array(size);let offset=0;for(const c of chunks){out.set(c,offset);offset+=c.length;}return JSON.parse(new TextDecoder('utf8',{fatal:true}).decode(out));
 }
 function checkSupport(layer){
  need(layer?.source_type==='reanalysis'&&layer.availability==='available_bytes'&&layer.exploration_eligible===true&&layer.validation_eligible===false,'SOURCE_ADMISSION');
  need(layer.licence?.status==='permitted'&&layer.licence.name==='CC BY 4.0'&&layer.licence.url==='https://creativecommons.org/licenses/by/4.0/'&&typeof layer.licence.attribution==='string'&&layer.licence.attribution.length>20,'LICENCE');
  need(layer.time_support==='UTC_daily'&&layer.spatial_support==='ERA5_selected_grid_cells','SUPPORT');
  const required={soilDaily:['mm','0-100cm','daily_mean'],rain:['mm',null,'daily_sum'],et0:['mm',null,'daily_sum'],vpd:['kPa',null,'daily_maximum'],tmax:['degC','2m above surface','daily_maximum'],wind:['km/h','10m above surface','daily_mean'],mslp:['hPa','mean sea level reduction','daily_mean']};
  for(const [k,[unit,depth,temporal]] of Object.entries(required)){const v=layer.variables?.[k];need(v?.unit===unit&&v.depth===depth&&v.temporal===temporal,'VARIABLE_SUPPORT:'+k);}
 }
 async function validateBody(batch,layer){
  checkSupport(layer);need(batch?.schema===1,'SCHEMA');
  for(const k of ['checkedAt','history','weather','archiveStatus','weatherStatus','p1Review'])need(Object.hasOwn(batch,k),'INCOMPLETE_BATCH:'+k);
  need(timestamp(batch.checkedAt),'CHECKED_TIME');const h=batch.history;
  need(h&&date(h.asOf)&&date(h.cutoff)&&h.cutoff<=h.asOf,'HISTORY_TIME');need(h.source===SOURCE,'SOURCE_LABEL');
  need(exactKeys(h.sites,Object.keys(SITES)),'SITE_SET');need(Array.isArray(h.dates)&&h.dates.length===84,'DATE_COUNT');
  need(h.dates.every((d,i)=>date(d)&&(!i||Date.parse(d)-Date.parse(h.dates[i-1])===86400000))&&h.dates.at(-1)===h.cutoff,'CALENDAR');
  for(const [name,coords] of Object.entries(SITES)){
   const s=h.sites[name];need(same(s.coords,coords),'COORDINATES:'+name);
   for(const field of [...Object.keys(FIELDS),'soil','deficit','soilPrior']){const arr=s[field];need(Array.isArray(arr)&&arr.length===(field==='soilPrior'?13:84)&&arr.every(finiteNull),'ARRAY:'+name+':'+field);}
   need(s.grid&&['latitude','longitude','elevation'].every(k=>Number.isFinite(s.grid[k])),'GRID:'+name);
  }
  const ev=h.evidence,r=ev?.receipt;need(r&&typeof ev.inputGzipBase64==='string'&&ev.inputGzipBase64.length<=250000,'EVIDENCE');
  need(r.model==='era5'&&r.source===SOURCE&&r.cutoff_utc===h.cutoff&&r.as_of===h.asOf&&timestamp(r.retrieved_utc),'RECEIPT');
  need(/^[a-f0-9]{64}$/.test(h.receiptSha)&&h.receiptSha===r.files?.['diagnostics.json'],'DIAGNOSTICS_FINGERPRINT');
  need(exactKeys(r.sites,Object.keys(SITES)),'RECEIPT_SITE_SET');
  const compressed=Uint8Array.from(atob(ev.inputGzipBase64),c=>c.charCodeAt(0));need(await hash(compressed)===r.files['input.json.gz'],'GZIP_FINGERPRINT');
  const raw=await gunzip(compressed);need(raw.model==='era5'&&raw.timezone==='GMT'&&raw.source===SOURCE&&raw.as_of===h.asOf,'RAW_SUPPORT');need(exactKeys(raw.sites,Object.keys(SITES)),'RAW_SITE_SET');
  let arrays=0;
  for(const [name,coords] of Object.entries(SITES)){
   const s=h.sites[name],entry=raw.sites[name],rec=r.sites[name];need(typeof entry.payload==='string','RAW_PAYLOAD');
   const digest=await hash(bytes(entry.payload));need(digest===entry.raw_sha256&&digest===rec.raw_sha256,'RAW_FINGERPRINT:'+name);
   need(entry.request===rec.request,'REQUEST_LINEAGE');const u=new URL(entry.request);
   need(u.origin==='https://archive-api.open-meteo.com'&&u.pathname==='/v1/archive'&&u.searchParams.get('models')==='era5'&&u.searchParams.get('timezone')==='GMT'&&Number(u.searchParams.get('latitude'))===coords[0]&&Number(u.searchParams.get('longitude'))===coords[1],'REQUEST_SUPPORT');
   const response=JSON.parse(entry.payload),days=response.daily?.time;
   need(response.timezone==='GMT'&&response.utc_offset_seconds===0,'RAW_TIMEZONE');
   need(['latitude','longitude','elevation'].every(k=>response[k]===s.grid[k]&&rec.grid?.[k]===s.grid[k]),'GRID_LINEAGE');
   need(Array.isArray(days)&&days.length<=366&&days.every((d,i)=>date(d)&&(!i||Date.parse(d)-Date.parse(days[i-1])===86400000)),'RAW_CALENDAR');
   const indices=h.dates.map(d=>days.indexOf(d));need(indices.every(i=>i>=0),'RAW_COVERAGE');
   for(const [field,[key,factor,unit]] of Object.entries(FIELDS)){
    const a=response.daily[key];need(response.daily_units?.[key]===unit,'RAW_UNIT:'+field);need(Array.isArray(a)&&a.length===days.length&&a.every(finiteNull),'RAW_ARRAY:'+field);
    need(indices.every((j,i)=>a[j]===null?s[field][i]===null:typeof s[field][i]==='number'&&Math.abs(a[j]*factor-s[field][i])<=1e-9),'RAW_VIEW_PARITY:'+field);arrays++;
   }
  }
  need(['advanced','no_new_day','unavailable'].includes(batch.archiveStatus)&&['updated','cached','unavailable'].includes(batch.weatherStatus),'STATUS');
  if(batch.weather!==null){need(batch.weather.source==='Open-Meteo Forecast API · model current conditions'&&timestamp(batch.weather.validAt)&&exactKeys(batch.weather.sites,Object.keys(SITES)),'WEATHER_SUPPORT');for(const s of Object.values(batch.weather.sites))for(const k of ['temperature_2m','relative_humidity_2m','wind_speed_10m','pressure_msl'])need(finiteNull(s[k]),'WEATHER_ARRAY');}
  need(batch.p1Review&&/^[a-f0-9]{40}$/.test(batch.p1Review.head)&&timestamp(batch.p1Review.checkedAt)&&['verified','head_changed','evidence_unavailable'].includes(batch.p1Review.status),'P1_REVIEW_SHAPE');
  return {rawArrays:arrays,scientificValidation:'PENDING',rollingFields:'Trusted pinned bytes; not newly recomputed'};
 }
 async function validatePacket(packet,manifest){
  need(packet&&typeof packet.text==='string'&&bytes(packet.text).length<=250000,'PACKET_BUDGET');
  const pin=manifest.snapshots.find(x=>x.commit===packet.commit&&x.blob===packet.blob&&x.sha256===packet.sha256);need(pin,'UNAPPROVED_IDENTITY');
  const b=bytes(packet.text);need(await hash(b)===pin.sha256&&await gitBlob(b)===pin.blob,'CONTENT_FINGERPRINT');
  const batch=JSON.parse(packet.text),proof=await validateBody(batch,manifest.layer);return {batch,identity:{commit:pin.commit,blob:pin.blob,sha256:pin.sha256},proof};
 }
 const API={SITES,SOURCE,FIELDS,need,date,timestamp,hash,gitBlob,bytes,checkSupport,validateBody,validatePacket};root.SafeContract=API;if(typeof module!=='undefined')module.exports=API;
})(globalThis);

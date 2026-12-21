import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';

const require = createRequire(import.meta.url);
const weather = require('../shared/context.js');
const literature = require('../shared/public-research.js');
const storage = require('../feedback/blowering-storage.json');
const capacity = storage.records.find(r => r.quantity === 'published_storage_capacity' && r.unit === 'ML');
const observation = storage.records.find(r => r.quantity === 'observed_storage_approximate' && r.unit === 'GL');

const ORIGIN = 'https://climateos-watershed-launch.minshu.chatgpt.site';
export const RESERVE = 8192 * 3 + 512 * 5; // Micro-USD; audited together with watershed-launch/engine.mjs.
const monthPattern = /^20\d{2}-(?:0[1-9]|1[0-2])$/;
const topics = [
  ['regional-storage','watershed','Blowering 水库公开案例',
    '维持同一服务人口、时段、环境流量约束和供水可靠性目标。',
    `Blowering 公开设计库容 ${capacity.value.toLocaleString('en-US')} ML；${observation.observed_on} 的历史实存约 ${observation.value} GL。用连续枯水年与洪水情景检验目标储量。`,
    '区域蓄水研究还需要哪些连续枯水期入流、需求、损失、供水可靠性与防洪空库容约束？请给出可检验的方法与资料缺项，避免把单日库存当作调度目标。'],
  ['factory','factory','食品加工示例场地','维持同等产品产量、冷藏和洗水温度。',
    '利用冷凝余热预热同期洗水。','哪些资料能帮助核对余热的温度、流量和同期需求？'],
  ['farm','farm','灌溉农田示例场地','维持同等作物产量目标、作物和面积。',
    '按土壤墒情调整灌溉时段。','如何分别记录取水、作物用水和回流水？'],
  ['fishery','fishery','养殖池塘示例场地','维持可比放养密度、温度和溶氧要求。',
    '按夜间溶氧读数调整曝气时段。','需要哪些溶氧与用电记录来比较两个班次？'],
  ['forest','forest','林场集运示例场地','维持同等材积、作业地形和河岸缓冲。',
    '比较两条木材采运路线。','哪些林业研究给出可比材积下的燃油观测和设备条件？']
];
const sha256 = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');

export function plan(month) {
  if (!monthPattern.test(month)) throw Error('Use a month in YYYY-MM format.');
  const [year, m] = month.split('-').map(Number);
  const offset = (year - 2026) * 12 + m - 12; // December 2026 begins with public water planning.
  const [topic,sector,site,service,change,question] = topics[(offset % topics.length + topics.length) % topics.length];
  const id = 'watershed-monthly-' + month;
  const job = {id,language:'zh',mode:'model',site,service,change,question};
  return {month,topic,sector,job,input_sha256:sha256(job)};
}

export function rehearsal(month) {
  const p = plan(month);
  const candidate = p.topic === 'regional-storage' ? null : literature.snapshot(p.sector);
  const sources = candidate ? {primary_record:candidate.candidates[0].doi,metadata_source:candidate.source} :
    {primary_records:storage.records.map(r => ({quantity:r.quantity,value:r.value,unit:r.unit,
      observed_on:r.observed_on??null,publisher:r.publisher,source:r.source,locator:r.locator})),
      historical_volume_ml:observation.value*1000,
      historical_percent_of_published_capacity_approx:Math.round(1000*observation.value*1000/capacity.value)/10};
  const dates = Array.from({length:31}, (_,i) => '2025-01-'+String(i+1).padStart(2,'0'));
  const weatherInputs = ['cooma','tumut'].map(town => {
    const result = weather.matchWeather(town, dates);
    if (result.matchedCount !== dates.length) throw Error('Incomplete fixture: '+town);
    const rainTenths = result.rows.reduce((sum,r) => sum + Math.round(r.rainMm*10),0);
    return {town,days:result.matchedCount,rain_mm:rainTenths/10,source:result.source.archiveUrl,
      source_http_sha256:result.source.snapshotSha256,license:result.source.license};
  });
  return {schema:'climateos.monthly-rehearsal.v1',mode:'offline',...p,network_calls:0,model_calls:0,
    estimated_micro_usd:0,...sources,
    weather_period:'2025-01-01/2025-01-31',weather_inputs:weatherInputs,
    interpretation:'Two historical regional grid-cell precipitation totals. Storage volume additionally needs catchment inflows, storage capacity, water use, environmental constraints, losses and the sequence of dry or wet periods.',
    next_step:'Review a licensed source and a same-service comparison before publishing any conclusion.'};
}

function sameJob(record,job) {
  return record?.id === job.id && record.language === job.language && record.mode === job.mode &&
    record.site?.alias === job.site && record.site?.service === job.service &&
    record.proposal?.change === job.change && record.proposal?.question === job.question;
}
function configuration(env,month) {
  const until = env.WATERSHED_FUNDED_THROUGH || '';
  const raw = env.WATERSHED_MONTHLY_CAP_MICRO_USD || '';
  if (!monthPattern.test(until) || until < month) throw Error('No current monthly funding authorization.');
  const cap=Number(raw);
  if (!/^\d{1,15}$/.test(raw) || !Number.isSafeInteger(cap) || cap < RESERVE)
    throw Error('The approved monthly allowance is below the single-request reservation.');
  if (!env.WATERSHED_SITE_TOKEN?.trim()) throw Error('Configure the private Site credential in the runner secret store.');
}
async function call(path, payload, token, fetcher, allowMissing=false) {
  const url = new URL(path,ORIGIN);
  const headers = {Accept:'application/json','OAI-Sites-Authorization':'Bearer '+token};
  if (payload) headers['Content-Type']='application/json';
  const response = await fetcher(url.href,{method:payload?'POST':'GET',headers,
    body:payload?JSON.stringify(payload):undefined,redirect:'error',signal:AbortSignal.timeout(120_000)});
  if (allowMissing && response.status===404) return null;
  if (!response.ok) throw Error('Private workspace returned HTTP '+response.status+' on '+path+'. Reuse the same job ID.');
  if (!response.headers.get('content-type')?.includes('application/json')) throw Error('Private workspace did not return JSON. Check Site access.');
  return response.json();
}

export async function live(month,{env=process.env,now=new Date(),fetcher=fetch}={}) {
  const p=plan(month), current=now.toISOString().slice(0,7);
  if (month!==current) throw Error('Paid submission requires the current UTC month.');
  configuration(env,month);
  const callSite = (path,body,missing=false) => call(path,body,env.WATERSHED_SITE_TOKEN,fetcher,missing);
  const job=p.job, target='/api/runs/'+job.id;
  const existing=await callSite(target,null,true);
  if (existing && !sameJob(existing,job)) throw Error('Existing monthly receipt has different inputs. Keep it for review.');
  if (!existing) {
    const nextMonth=Date.UTC(now.getUTCFullYear(),now.getUTCMonth()+1,1);
    if (nextMonth-now.getTime()<5*60*1000) throw Error('Too close to the UTC month boundary to open a new job.');
    const checkJob={...job,id:job.id+'-source',mode:'public'};
    const check=await callSite('/api/runs',checkJob);
    if (!sameJob(check,checkJob)) throw Error('Source check returned a different job.');
    if (check.status!=='completed' || check.discovery?.status!=='found' || !check.discovery.candidates?.length)
      return {schema:'climateos.monthly-run.v1',month,job:job.id,status:'source_check_incomplete',public_check:check.status,model_submission:false};
  }
  // The database owns the once-per-ID reservation. Unknown provider outcomes retain the hold.
  // A replay of this endpoint can recover the public follow-up, but cannot pay for the first job twice.
  const result=await callSite('/api/cycles',job);
  if (!sameJob(result.first,job)) throw Error('Research cycle returned a different job.');
  const saved=await callSite(target,null);
  if (!sameJob(saved,job)) throw Error('Persisted research receipt does not match the selected month.');
  const child=result.followup;
  if (child && (child.mode!=='public' || (!['running','retry_available'].includes(child.status) && child.contribution?.parent_id!==job.id)))
    throw Error('Research cycle returned an unexpected follow-up.');
  const finished=saved.status==='completed' && !['running','retry_available'].includes(child?.status);
  return {schema:'climateos.monthly-run.v1',month,topic:p.topic,job:job.id,input_sha256:p.input_sha256,
    status:finished?'awaiting_human_review':'requires_review',first_status:saved.status,
    model_status:saved.model?.status??null,model_name:saved.model?.model??null,
    followup_status:child?.status??null,stop_reason:result.stop_reason??null,
    billing:saved.billing,review_url:ORIGIN+'/research#run='+job.id,
    publication:'private receipt; maintainer selects public feedback separately'};
}

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const args=process.argv.slice(2);
  const executing=args[0]==='--execute';
  if (executing) args.shift();
  const month=args.shift()??new Date().toISOString().slice(0,7);
  try {
    if (args.length) throw Error('Usage: node monthly.mjs [--execute] [YYYY-MM]');
    const receipt=executing?await live(month):rehearsal(month);
    console.log(JSON.stringify(receipt,null,2));
    if (executing && receipt.status!=='awaiting_human_review') process.exitCode=2;
  } catch(e) {
    console.error('Monthly pilot: '+e.message);
    process.exitCode=1;
  }
}

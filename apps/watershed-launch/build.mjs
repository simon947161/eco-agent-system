import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('.', import.meta.url));
const read = (name) => readFile(root + name, 'utf8');
const [engine, cycles, html, provider, jobs, agentHtml] = await Promise.all([
  read('engine.mjs'), read('cycles.mjs'), read('client.html'),
  read('agent-provider.mjs'), read('agent-jobs.mjs'), read('agency.html')
]);
// Each isolated module retains its own helpers. The deployed Worker needs no npm dependencies.
const moduleBody = (source, exports) =>
  '(() => {\n' + source.replace(/^export (?=(?:async )?function |const )/gm, '') +
  '\nreturn {' + exports.join(', ') + '};\n})()';
const entry = [
  'const researchEngine = ' + moduleBody(engine, ['api','cap','limitedJSON']) + ';',
  'const researchCycle = ' + moduleBody(cycles, ['cycleApi']) + ';',
  'const managed = ' + moduleBody(provider, ['createManaged','lookupManaged','inspectManaged','stopManaged']) + ';',
  'const {cap,limitedJSON} = researchEngine;',
  'const jobs = '+moduleBody(jobs.replace(/^import .*;$/gm,''),['agentApi'])+';',
  'const agentHtml = '+JSON.stringify(agentHtml)+';',
  'const documentHtml = ' + JSON.stringify(html) + ';',
  `export default { async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/agent-jobs' || url.pathname.startsWith('/api/agent-jobs/')) {
      const action = jobs.agentApi(request, env);
      if (request.method === 'POST' && ctx) ctx.waitUntil(action.then(() => {}));
      return action;
    }
    if (url.pathname.startsWith('/api/')) return researchCycle.cycleApi(request, env, researchEngine.api);
    if (!['/', '/research', '/research/','/research/agent','/research/agent/'].includes(url.pathname) || !['GET', 'HEAD'].includes(request.method))
      return new Response('Not found', {status:404});
    const headers = {'content-type':'text/html; charset=utf-8','cache-control':'no-store',
      'referrer-policy':'no-referrer','x-content-type-options':'nosniff',
      'content-security-policy':"default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'self'"};
    return new Response(request.method === 'HEAD' ? null : url.pathname.startsWith('/research/agent') ? agentHtml : documentHtml, {headers});
  }};`
].join('\n');
await mkdir(root + 'dist/server', {recursive:true});
await mkdir(root + 'dist/.openai', {recursive:true});
await writeFile(root + 'dist/server/index.js', entry);
// GitHub/local checkouts need no hosted Site identity to build or run.
try {
  await writeFile(root + 'dist/.openai/hosting.json', await read('.openai/hosting.json'));
} catch (error) {
  if (error.code !== 'ENOENT') throw error;
}
console.log('Built the research API and bilingual client.');

import http from 'node:http';
import { DatabaseSync } from 'node:sqlite';
import { mkdirSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import handler from './dist/server/index.js';

const root = fileURLToPath(new URL('.', import.meta.url));
mkdirSync(root + '.local', {recursive:true});
const sqlite = new DatabaseSync(root + '.local/watershed.sqlite');
sqlite.exec('PRAGMA journal_mode=WAL; PRAGMA busy_timeout=5000; BEGIN IMMEDIATE;');
try {
  if (!sqlite.prepare("SELECT name FROM sqlite_master WHERE type='table' AND name='watershed_runs'").get())
    sqlite.exec(readFileSync(root + 'schema.sql', 'utf8'));
  sqlite.exec('COMMIT');
} catch (error) {
  sqlite.exec('ROLLBACK');
  throw error;
}
function statement(sql, args = []) {
  const native = sqlite.prepare(sql);
  return {
    bind: (...values) => statement(sql, values),
    first: async () => native.get(...args) ?? null,
    all: async () => ({results:native.all(...args)}),
    run: async () => ({meta:{changes:native.run(...args).changes}})
  };
}
const preview = process.env.SITES_MANAGED_LINUX_CONTAINER === '1' &&
  process.env.WATERSHED_PREVIEW === '1';
const portArg = process.argv.indexOf('--port');
const port = Number(process.env.PORT || (portArg >= 0 && process.argv[portArg + 1]) || 8767);
const host = preview ? '0.0.0.0' : '127.0.0.1';
const env = {DB:{prepare:statement}};
if (!preview) {
  env.OPENAI_API_KEY = process.env.OPENAI_API_KEY;
  env.CLIMATEOS_BUDGET_MICRO_USD = process.env.CLIMATEOS_BUDGET_MICRO_USD;
}
const server = http.createServer(async (incoming, outgoing) => {
  try {
    const authority = incoming.headers.host;
    if (!preview && !['127.0.0.1:' + port, 'localhost:' + port].includes(authority)) {
      outgoing.writeHead(403).end(); return;
    }
    const forwarded = String(incoming.headers['x-forwarded-proto'] || '').split(',')[0].trim();
    const scheme = preview && forwarded === 'https' ? 'https' : 'http';
    const url = new URL(incoming.url, scheme + '://' + authority);
    const options = {method:incoming.method, headers:incoming.headers};
    if (!['GET','HEAD'].includes(incoming.method)) {
      options.body = incoming;
      options.duplex = 'half';
    }
    const res = await handler.fetch(new Request(url, options), env);
    outgoing.writeHead(res.status, Object.fromEntries(res.headers));
    outgoing.end(Buffer.from(await res.arrayBuffer()));
  } catch {
    outgoing.writeHead(500).end('Request failed');
  }
});
server.listen(port, host, () => console.log('ClimateOS listening on http://' + host + ':' + port));

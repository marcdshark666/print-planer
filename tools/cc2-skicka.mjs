// Skickar G-code till Elegoo Centauri Carbon 2 (HTTP chunk-upload på port 80) och startar utskriften via MQTT.
// Användning: node cc2-skicka.mjs <fil.gcode> [--start] [--slot N] [--namn x.gcode] [--chunk 1048576]
// Utan --start laddas filen bara upp. Åtkomstkod läses ur ../server/.printer.json och skrivs aldrig ut.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import http from 'node:http';
import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url));
const cfg = JSON.parse(fs.readFileSync(path.join(here, '..', 'server', '.printer.json'), 'utf8').replace(/^﻿/, ''));
const args = process.argv.slice(2);
const fil = args.find(a => !a.startsWith('--') && a.endsWith('.gcode'));
const opt = (n, d) => { const i = args.indexOf('--' + n); return i >= 0 ? args[i + 1] : d; };
if (!fil) { console.error('Ange en .gcode-fil'); process.exit(2); }
// Fotregeln (Marc 2026-12-19): fil med for liten fot far aldrig laddas upp.
{ const { spawnSync } = await import('node:child_process');
  const k = spawnSync('python', [path.join(here, 'fotkoll.py'), fil], { encoding: 'utf8', windowsHide: true });
  console.log((k.stdout || '').trim());
  if (k.status !== 0) { console.error('STOPP: fotkollen godkande inte filen, inget uppladdat.', (k.stderr || k.error?.message || '').slice(0, 300)); process.exit(4); } }
const namn = opt('namn', path.basename(fil)); const chunk = +opt('chunk', 1048576); const slot = +opt('slot', 2);
const total = fs.statSync(fil).size;
function md5(f) { return new Promise((res, rej) => { const h = crypto.createHash('md5'); fs.createReadStream(f).on('data', d => h.update(d)).on('end', () => res(h.digest('hex'))).on('error', rej); }); }
function post(headers, body) {
  return new Promise((res, rej) => {
    const r = http.request({ host: cfg.ip, port: 80, path: '/upload', method: 'PUT', headers: { ...headers, 'Content-Length': body.length } }, s => {
      let b = ''; s.on('data', d => b += d); s.on('end', () => res({ code: s.statusCode, body: b }));
    });
    r.on('error', rej); r.setTimeout(60000, () => r.destroy(new Error('timeout'))); r.end(body);
  });
}
const sum = await md5(fil); const uuid = crypto.randomUUID();
console.log('upload', namn, total, 'B md5', sum);
const fd = fs.openSync(fil, 'r');
for (let off = 0; off < total; off += chunk) {
  const len = Math.min(chunk, total - off); const buf = Buffer.alloc(len); fs.readSync(fd, buf, 0, len, off);
  const r = await post({
    'X-File-Name': namn, 'X-File-MD5': sum, 'X-Token': cfg.password, 'Uuid': uuid,
    'Content-Type': 'application/octet-stream', 'Content-Range': `bytes ${off}-${off + len - 1}/${total}`,
  }, buf);
  if (r.code !== 200 || /"error_code"\s*:\s*[1-9]/.test(r.body)) { console.error('chunk fel', off, r.code, r.body.slice(0, 300)); process.exit(1); }
  if (off === 0 || off + len >= total) console.log('chunk', off, r.code, r.body.slice(0, 120));
}
fs.closeSync(fd); console.log('uppladdning klar');
if (args.includes('--start')) {
  const require = createRequire(import.meta.url); let mqtt;
  try { mqtt = require('mqtt'); } catch { console.error('npm-paketet mqtt saknas; använd python-vägen'); process.exit(3); }
}

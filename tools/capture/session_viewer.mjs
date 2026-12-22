// Live view of the REAL Claude Code session transcript (JSONL) for the development recording.
// Read-only, bound to 127.0.0.1. Emails and home paths are redacted. Nothing here is synthesised.
import http from 'node:http'; import fs from 'node:fs';
const FILE = process.argv[2]; const PORT = +(process.argv[3] || 4401);
// Names of unrelated projects to hide: one regular expression in a local, uncommitted file.
const RF = 'recordings/logs/redact.txt', PRIVATE = fs.existsSync(RF) ? new RegExp(fs.readFileSync(RF, 'utf8').trim(), 'gi') : /(?!)/g;
const red = s => String(s).replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, m => m.includes('anthropic.com') ? m : '[redacted]').replace(/C:[\\/]+Users[\\/]+\w+/gi, '~').replace(/\/c\/Users\/\w+/gi, '~').replace(/\$USERPROFILE/g,'~').replace(PRIVATE,'[other session]');
const BOOT = Date.now(); let off = 0, rest = '', events = [], clients = new Set();
const usage = new Map(); let model = '', first = null;
function totals() { const t = { input: 0, cacheWrite: 0, cacheRead: 0, output: 0, calls: usage.size };
  for (const u of usage.values()) { t.input += u.input_tokens || 0; t.cacheWrite += u.cache_creation_input_tokens || 0; t.cacheRead += u.cache_read_input_tokens || 0; t.output += u.output_tokens || 0; } return { ...t, model, first }; }
function push(e) { events.push(e); if (events.length > 400) events.shift(); const d = `data: ${JSON.stringify({ e, t: totals(), b: BOOT })}\n\n`; for (const c of clients) c.write(d); }
function code(name, i) {
  if (name === 'Write') return { title: i.file_path, body: i.content };
  if (name === 'Edit') return { title: 'edit  ' + i.file_path, body: (i.old_string || '').split('\n').map(l => '- ' + l).join('\n') + '\n' + (i.new_string || '').split('\n').map(l => '+ ' + l).join('\n') };
  if (i.command) return { title: i.description || name, body: i.command };
  if (i.file_path) return { title: name, body: i.file_path };
  return null;
}
function line(l) {
  let o; try { o = JSON.parse(l); } catch { return; }
  if (o.isSidechain) return; const m = o.message; if (!m) return; first ??= o.timestamp;
  if (m.role === 'assistant') {
    if (m.usage && m.id) { usage.set(m.id, m.usage); if (m.model && m.model[0] !== '<') model = m.model; }
    for (const c of m.content || []) {
      if (c.type === 'text' && c.text.trim()) push({ k: 'say', body: red(c.text), at: o.timestamp });
      if (c.type === 'tool_use') { const x = code(c.name, c.input || {}); if (x) push({ k: 'code', tool: c.name, title: red(x.title), body: red(x.body || '').slice(0, 60000), at: o.timestamp }); }
    }
  } else if (Array.isArray(m.content)) for (const c of m.content) if (c.type === 'tool_result') {
    const s = typeof c.content === 'string' ? c.content : (c.content || []).filter(q => q.type === 'text').map(q => q.text).join('\n');
    if (s.trim()) push({ k: 'out', body: red(s).slice(0, 1500), at: o.timestamp });
  }
}
function poll() { try { const st = fs.statSync(FILE); if (st.size > off) { const fd = fs.openSync(FILE, 'r'), b = Buffer.alloc(st.size - off); fs.readSync(fd, b, 0, b.length, off); fs.closeSync(fd); off = st.size; const p = (rest + b.toString('utf8')).split('\n'); rest = p.pop(); p.forEach(line); } } catch {} }
poll(); setInterval(poll, 700);
const html = fs.readFileSync(new URL('./session_viewer.html', import.meta.url));
http.createServer((q, r) => {
  if (q.url === '/events') { r.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-cache' }); clients.add(r); q.on('close', () => clients.delete(r)); for (const e of events.slice(-6)) r.write(`data: ${JSON.stringify({ e, t: totals(), b: BOOT })}\n\n`); return; }
  if (q.url === '/totals') { r.writeHead(200, { 'content-type': 'application/json' }); return r.end(JSON.stringify(totals())); }
  r.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); r.end(html);
}).listen(PORT, '127.0.0.1');

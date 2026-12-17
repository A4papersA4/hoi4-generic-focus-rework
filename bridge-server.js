// bridge-server.js
// 用法:
// node bridge-server.js --root="C:\path\to\mod" --bash
// 默认监听 http://127.0.0.1:3210

const http = require('http');
const fs = require('fs');
const path = require('path');
const { exec } = require('child_process');

const args = process.argv.slice(2);
const rootArg = args.find(a => a.startsWith('--root='));
const ROOT = path.resolve(rootArg ? rootArg.slice('--root='.length) : process.cwd());
const ENABLE_BASH = args.includes('--bash');
const PORT = Number((args.find(a => a.startsWith('--port=')) || '--port=3210').slice('--port='.length));

function safePath(rel) {
  const p = path.resolve(ROOT, rel || '.');
  const rootLower = ROOT.toLowerCase();
  const pLower = p.toLowerCase();
  if (pLower !== rootLower && !pLower.startsWith(rootLower + path.sep)) {
    throw new Error('Path outside root');
  }
  return p;
}

function send(res, code, obj) {
  const body = JSON.stringify(obj, null, 2);
  res.writeHead(code, {
    'Content-Type': 'application/json; charset=utf-8',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
  });
  res.end(body);
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let data = '';
    req.on('data', d => data += d);
    req.on('end', () => resolve(data));
    req.on('error', reject);
  });
}

const server = http.createServer(async (req, res) => {
  if (req.method === 'OPTIONS') {
    res.writeHead(204, {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Headers': 'Content-Type',
      'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
    });
    return res.end();
  }

  try {
    const url = new URL(req.url, `http://127.0.0.1:${PORT}`);

    if (req.method === 'GET' && url.pathname === '/health') {
      return send(res, 200, { ok: true, root: ROOT, bash: ENABLE_BASH });
    }

    if (req.method === 'GET' && url.pathname === '/list') {
      const rel = url.searchParams.get('path') || '.';
      const dir = safePath(rel);
      const entries = fs.readdirSync(dir, { withFileTypes: true }).map(e => ({
        name: e.name,
        type: e.isDirectory() ? 'dir' : 'file',
        path: path.relative(ROOT, path.join(dir, e.name)).replace(/\\/g, '/')
      }));
      return send(res, 200, { ok: true, path: rel, entries });
    }

    if (req.method === 'GET' && url.pathname === '/read') {
      const rel = url.searchParams.get('path');
      if (!rel) return send(res, 400, { ok: false, error: 'missing path' });
      const file = safePath(rel);
      const content = fs.readFileSync(file, 'utf8');
      return send(res, 200, { ok: true, path: rel, content });
    }

    if (req.method === 'POST' && url.pathname === '/write') {
      const body = JSON.parse(await readBody(req));
      if (!body.path || typeof body.content !== 'string') {
        return send(res, 400, { ok: false, error: 'need path and content' });
      }
      const file = safePath(body.path);
      fs.mkdirSync(path.dirname(file), { recursive: true });
      fs.writeFileSync(file, body.content, 'utf8');
      return send(res, 200, { ok: true, path: body.path });
    }

    if (req.method === 'POST' && url.pathname === '/exec') {
      if (!ENABLE_BASH) return send(res, 403, { ok: false, error: 'bash disabled; start with --bash' });
      const body = JSON.parse(await readBody(req));
      if (!body.cmd) return send(res, 400, { ok: false, error: 'missing cmd' });
      exec(body.cmd, { cwd: ROOT, timeout: 30000, maxBuffer: 10 * 1024 * 1024 }, (err, stdout, stderr) => {
        send(res, 200, {
          ok: !err,
          code: err && typeof err.code === 'number' ? err.code : (err ? 1 : 0),
          stdout,
          stderr: stderr + (err ? '\n' + err.message : '')
        });
      });
      return;
    }

    return send(res, 404, { ok: false, error: 'not found' });
  } catch (e) {
    return send(res, 500, { ok: false, error: e.message });
  }
});

server.listen(PORT, '127.0.0.1', () => {
  console.log(`bridge-server listening on http://127.0.0.1:${PORT}`);
  console.log(`root = ${ROOT}`);
  console.log(`bash = ${ENABLE_BASH}`);
});
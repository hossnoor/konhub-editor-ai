/* cdn-local.js — answers cdn.jsdelivr.net/npm requests from ~/.konhub-editor-ai/node_modules (offline renders).
   npm/<pkg>@<ver>/<path> → node_modules/<pkg>-<ver>/<path> (pinned copy, e.g. three-0.147.0) or node_modules/<pkg>/<path>.
   "/+esm" → the package's ES module entry; bare `from 'three'` inside served ES modules is rewritten to the same version. */
const fs = require('fs'), path = require('path'), os = require('os');
const ROOTS = [path.join(os.homedir(), '.konhub-editor-ai', 'node_modules'), path.join(__dirname, '..', 'node_modules')];
const TYPES = { '.js': 'application/javascript', '.mjs': 'application/javascript', '.json': 'application/json', '.css': 'text/css', '.woff2': 'font/woff2', '.wasm': 'application/wasm' };
const ESM_ENTRY = { three: 'build/three.module.js', d3: 'dist/d3.min.js', 'topojson-client': 'dist/topojson-client.min.js', gsap: 'dist/gsap.min.js' };
function find1(pkg, ver, rel) {
  for (const r of ROOTS) for (const d of [ver ? `${pkg}-${ver}` : null, pkg]) { if (!d) continue; const f = path.join(r, d, rel); if (fs.existsSync(f) && fs.statSync(f).isFile()) return f; }
  return null;
}
// a "/+esm" URL moves relative imports one folder off: try the path as given, under build/, and with one folder dropped
function find(pkg, ver, rel) {
  const segs = rel.split('/'), cands = [rel, 'build/' + rel];
  for (let i = 0; i < segs.length - 1; i++) cands.push(segs.slice(0, i).concat(segs.slice(i + 1)).join('/'));
  for (const c of cands) { const f = find1(pkg, ver, c); if (f) return f; }
  return null;
}
// the page itself: drop Subresource-Integrity pins (our local copies are byte-different builds of the same version)
module.exports.page = function (url) {
  if (!url.startsWith('file:') || !/\.html?$/i.test(url.split('?')[0])) return null;
  try { const f = decodeURIComponent(new URL(url).pathname); let h = fs.readFileSync(f, 'utf8'); if (!/\sintegrity=/.test(h)) return null;
    h = h.replace(/\s(integrity|crossorigin)=(["'])[^"']*\2/g, ''); return { status: 200, contentType: 'text/html; charset=utf-8', body: h }; } catch (e) { return null; }
};
module.exports.blocked = { status: 200, contentType: 'text/plain', body: '', headers: { 'Access-Control-Allow-Origin': '*' } };
const resolve = function resolve(url) {
  const m = url.match(/^https?:\/\/cdn\.jsdelivr\.net\/npm\/((?:@[^/]+\/)?[^@/]+)(?:@([^/]+))?\/?(.*)$/); if (!m) return null;
  const pkg = m[1], ver = m[2] || null; let rel = m[3] || '', esm = false;
  if (rel === '+esm' || rel === '') { rel = ESM_ENTRY[pkg] || ''; esm = true; } else if (rel.endsWith('/+esm')) { rel = rel.slice(0, -5); esm = true; }
  rel = rel.split('?')[0]; if (!rel) return null;
  const f = find(pkg, ver, rel); if (!f) return null;
  let body = fs.readFileSync(f); const ext = path.extname(f);
  if ((esm || /examples\/jsm\//.test(rel)) && ext === '.js') {
    const base = `https://cdn.jsdelivr.net/npm/${pkg}${ver ? '@' + ver : ''}`;
    body = Buffer.from(body.toString('utf8').replace(/(from\s*|import\s*\(?\s*)(['"])three\2/g, `$1$2${base}/+esm$2`).replace(/(from\s*|import\s*\(?\s*)(['"])three\/addons\/([^'"]+)\2/g, `$1$2${base}/examples/jsm/$3$2`));
  }
  return { status: 200, contentType: TYPES[ext] || 'application/octet-stream', body, headers: { 'Access-Control-Allow-Origin': '*' } };
};

module.exports = Object.assign(resolve, module.exports);

/* Kiểm kê AST xuyên tệp, theo cả callback và tham chiếu hàm.
 * Không tải thư viện: Acorn có sẵn trong Node của khung kiểm.
 * Không suy quyền từ tên API. cua_doc_b2a.json là danh sách đã rà bằng mã máy chủ.
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const parser = {};
vm.runInNewContext(process.binding('natives')['internal/deps/acorn/acorn/dist/acorn'],
  { exports: parser, module: { exports: parser } });
const dir = 'vagabond/public/js/bep';
let src = fs.readdirSync(dir).filter(x => x.endsWith('.js')).sort()
  .map(x => fs.readFileSync(path.join(dir, x), 'utf8')).join('\n');
if (process.env.VGB_B2B3_THEM_API) src = src.replace('async function scrStock() {', "async function scrStock() { api('vagabond.thu_moi.chua_khai');");
if (process.env.VGB_B2B2_THEM_API) src = src.replace('async function scrDonSiWeb() {', "async function scrDonSiWeb() { api('vagabond.thu_moi.chua_khai');");
if (process.env.VGB_B2B_THEM_API) src = src.replace('async function scrKhungDs() {', "async function scrKhungDs() { api('vagabond.thu_moi.chua_khai');");
if (process.env.VGB_B2A_THEM_API) {
  src = src.replace('async function scrQcMeta() {',
    "async function scrQcMeta() { api('vagabond.thu_moi.chua_khai');");
}
const tree = parser.parse(src, { ecmaVersion: 'latest' });
const funcs = new Map(), vals = new Map();
function walk(n, visit) {
  if (!n || typeof n !== 'object') return;
  visit(n);
  for (const [k, v] of Object.entries(n)) {
    if (k === 'start' || k === 'end') continue;
    if (Array.isArray(v)) v.forEach(x => walk(x, visit));
    else if (v && v.type) walk(v, visit);
  }
}
// Hàm cục bộ trùng tên không được ghi đè hàm ở phạm vi app.
for (const n of tree.body[0].expression.callee.body.body) {
  if (n.type === 'FunctionDeclaration') funcs.set(n.id.name, n);
  if (n.type === 'VariableDeclaration') {
    for (const d of n.declarations) {
      if (d.id.type === 'Identifier' && d.init?.type === 'Literal') vals.set(d.id.name, d.init.value);
    }
  }
}
function values(n) {
  if (!n) return [];
  if (n.type === 'Literal') return [n.value];
  if (n.type === 'Identifier' && vals.has(n.name)) return [vals.get(n.name)];
  if (n.type === 'BinaryExpression' && n.operator === '+') {
    return values(n.left).flatMap(a => values(n.right).map(b => a + b));
  }
  if (n.type === 'ConditionalExpression') return [...values(n.consequent), ...values(n.alternate)];
  return [];
}
const roots = process.env.VGB_QUET_ROOTS ? JSON.parse(process.env.VGB_QUET_ROOTS) : ['scrHomNay', 'scrCrmGoi', 'scrCrmNhom', 'scrCrmDongY', 'scrCrmCdDs', 'scrCrmHqDs',
  'scrCrmZalo', 'scrMauZalo', 'scrQcMeta', 'scrGrabLai', 'scrGga', 'scrMonDiKem'];
// Hạ tầng dựng khung không phải màn con. Mở chat là chuyển hẳn sang ô HTK.
const stop = new Set(['frame', 'go', 'render', 'api', 'rawCall', 'qvChan', 'qvLoi', 'vgbManNay',
  'toast', 'busy', 'h', 'confirmSheet', 'sheet', 'back', 'tcVe', 'vgbMo', 'vgbDi', 'vgbCapMan', 'vgbGo', 'scrHoiThoai']);
// B2b.2 khai rõ màn chuyển sang ô khác, vẫn quét helper xuyên tệp.
for (const name of JSON.parse(process.env.VGB_QUET_STOP || '[]')) stop.add(name);
const dynamic = new Set(['crmGanHoSo', 'crmCdGoi', 'ggaLam', 'ggaHoi', 'lgPost']);
const out = {};
for (const root of roots) {
  const seen = new Set(), todo = [root], parents = {}, apis = new Map(), unknown = [], indirect = [];
  function addApi(api, name) {
    if (!apis.has(api)) apis.set(api, []);
    apis.get(api).push(name);
  }
  while (todo.length) {
    const name = todo.pop();
    if (seen.has(name) || stop.has(name) || !funcs.has(name)) continue;
    seen.add(name);
    const fn = funcs.get(name), locals = new Set();
    walk(fn.body, n => {
      if (n.type === 'FunctionDeclaration' && n.id) locals.add(n.id.name);
      if (n.type === 'VariableDeclarator' && n.id.type === 'Identifier') locals.add(n.id.name);
    });
    walk(fn.body, n => {
      if (n.type === 'Identifier' && funcs.has(n.name) && !locals.has(n.name) && !stop.has(n.name)) {
        if (!parents[n.name]) parents[n.name] = name;
        todo.push(n.name);
      }
      // Bao gồm tên cửa truyền qua đối số cho helper, không chỉ lời gọi api().
      if (n.type === 'Literal' && typeof n.value === 'string' && /^vagabond\.[a-z_]+(?:\.[a-z_]+)+$/.test(n.value)) {
        addApi(n.value, name);
      }
      if (n.type !== 'CallExpression' || n.callee.type !== 'Identifier') return;
      if (dynamic.has(n.callee.name)) indirect.push([name, src.slice(n.start, n.end)]);
      if (['ggaLam', 'ggaHoi'].includes(n.callee.name)) {
        for (const suffix of values(n.arguments[1])) addApi(vals.get('GGA_P') + suffix, name);
      }
      if (['lgPost', 'fetch'].includes(n.callee.name)) {
        for (const url of values(n.arguments[0])) {
          if (typeof url === 'string' && url.startsWith('/api/method/')) addApi(url.slice(12), name);
        }
      }
      if (['rawCall', 'fetch'].includes(n.callee.name)) {
        unknown.push([name, src.slice(n.start, n.end)]);
      }
      if (n.callee.name !== 'api') return;
      const methods = values(n.arguments[0]);
      if (!methods.length || src.slice(n.arguments[0].start, n.arguments[0].end).includes('cua.ham')) {
        unknown.push([name, src.slice(n.start, n.end).slice(0, 180)]);
      }
      for (const method of methods) addApi(method, name);
    });
  }
  out[root] = { parents, functions: [...seen].sort(), apis: Object.fromEntries([...apis].sort()), unknown, indirect };
}
console.log(JSON.stringify(out, null, 2));

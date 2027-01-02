/* Chạy THẬT mã trang supplier (templates/cong_ncc.html) trên trình duyệt giả, dùng chung cho các ca. Dữ liệu giả. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const GOC = path.join(__dirname, '..', '..', '..');
const doc = (p) => fs.readFileSync(path.join(GOC, p), 'utf8');
const nghi = async () => { for (let i = 0; i < 12; i++) await new Promise((r) => setImmediate(r)); };
const MA = 'abcdef1234-' + 'a'.repeat(40);

/* kho: các phiên đang nhớ trên máy; tong: trả lời của lần mở cổng. Lượt gọi tong không nằm trong goi, xem ở moTong. */
function trang(traLoi, hash, them) {
  them = Object.assign({ kho: [{ ma: MA, cong: 'abcdef1234', ten: 'A', cong_ty: 'Công ty Mẫu' }], tong: {} }, them || {});
  const js = doc('templates/cong_ncc.html').match(/<script>([\s\S]*)<\/script>/)[1];
  const o = {}, nghe = {}, goi = [], moTong = [], luu = {};
  if (them.kho) luu.vgb_ncc = JSON.stringify(them.kho);
  let khung = '', dong = null;
  const the = (k) => o[k] || (o[k] = { innerHTML: '', textContent: '', focus() {}, click() {}, querySelector: () => null });
  const goc = { set innerHTML(v) { khung = v; Object.keys(o).forEach((k) => delete o[k]); }, get innerHTML() { return khung; }, addEventListener(t, f) { nghe[t] = f; },
    querySelector: (s) => { const m = s.match(/\[(data-[a-z]+)\]/); return m ? (khung.includes(m[1] + '=') ? the(s) : null) : khung.includes('<' + s) ? (dong = { querySelector: () => ({ value: 'a@example.com' }) }) : null; } };
  const hop = { document: { getElementById: () => goc, hidden: false, createElement: () => ({ click() { hop.taiVe = 1; }, remove() {} }), body: { appendChild() {} } }, location: { hash: hash == null ? '#abcdef1234.BB1' : hash }, history: { replaceState(a, b, u) { hop.location.hash = u; } },
    localStorage: { getItem: (k) => { if (them.chanLuu) throw new Error('chặn'); return k in luu ? luu[k] : null; }, setItem(k, v) { if (them.chanLuu) throw new Error('chặn'); luu[k] = v; } },
    fetch: async (u, x) => {
      const ten = u.replace(/^.*\/vagabond\.cong_ncc(_muc)?\./, ''), du = x.body && typeof x.body === 'string' ? JSON.parse(x.body) : x.body;
      if (ten === 'tong') moTong.push(du); else goi.push([ten, x, u]);
      const r = ten === 'tong' && them.tong ? Object.assign({ ok: 1, cong: 'abcdef1234', ten: 'A', cong_ty: 'Công ty Mẫu', email: 'a@example.com', cho: 0, co_ky: 1, lich: null, qua: null }, them.tong) : traLoi(ten, du); return { ok: !r.http, status: r.http || 200, json: async () => ({ message: r }) }; },
    FormData: class { constructor() { this.d = {}; } append(k, v) { this.d[k] = v; } }, setInterval(f) { hop.nhip = f; }, addEventListener(t, f) { nghe[t] = f; }, console };
  hop.window = hop;
  vm.runInNewContext(js, hop);
  const bam = (a, v) => nghe.click({ target: { closest: (s) => s === '[' + a + ']' ? { getAttribute: () => v } : null } });
  const go = (ten, v) => nghe.input({ target: { closest: (s) => s === '[data-o]' ? { getAttribute: () => ten, value: v } : null } });
  const gui = (f) => nghe.submit({ preventDefault() {}, target: { closest: () => ({ getAttribute: () => f }) } });
  return { hop, goi, moTong, luu, bam, go, gui, nghe, get html() { return khung; }, get ds() { return the('[data-ds]').innerHTML; }, get dsMuc() { return the('[data-dsmuc]').innerHTML; }, get dong() { return dong; } };
}

module.exports = { doc, nghi, MA, trang };

/* v1389 (Codex #1479): đang gõ đề xuất tháng mà phản hồi Đã chỉnh về muộn thì ô nhập không bị thay.
 * Chạy THẬT 80-chi-phi-meta.js và khối giữ ô đang gõ của 01-khung-app.js trên DOM giả. In JSON kết quả. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var DG = require('./dom_gia.js'), EG = DG.ElementGia, P = EG.prototype;
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var S = fs.readFileSync(path.join(BEP, '01-khung-app.js'), 'utf8');
var tu = S.indexOf('var VGB_GO = null;'), den = S.indexOf('\nfunction frame(', tu);
if (tu < 0 || den < 0) throw new Error('Không thấy khối giữ ô đang gõ');
/* Phần DOM giả chưa có, như o_go_giu_1048.js. */
function anhEm(lech) { return { configurable: true, get: function () { var c = this.parentNode; return c && c.children[c.children.indexOf(this) + lech] || null; } }; }
Object.defineProperty(P, 'previousSibling', anhEm(-1));
Object.defineProperty(P, 'nextSibling', anhEm(1));
Object.defineProperty(P, 'defaultValue', { configurable: true, get: function () { return this.getAttribute('value') || ''; }, set: function () {} });
var lopCu = Object.getOwnPropertyDescriptor(P, 'classList').get;
Object.defineProperty(P, 'classList', { configurable: true, get: function () {
  var r = lopCu.call(this), ds = (this.getAttribute('class') || '').split(/\s+/).filter(Boolean);
  ds.forEach(function (c, i) { r[i] = c; }); r.length = ds.length; return r;
} });
var nghe = {}, root = new EG('div'), cho = [], bao = [];
var tl = { activeElement: null, addEventListener: function (k, f) { nghe[k] = f; },
  getElementById: function (i) { return root.querySelector('#' + i); }, querySelectorAll: function (s) { return root.querySelectorAll(s); },
  createElement: function (t) { var e = new EG(t); if (t === 'template') Object.defineProperty(e, 'content', { get: function () { return e; } }); return e; } };
var DX = { thang: '2027-01', cac_thang: ['2027-01'], duoc_sua: 1, luc: 'L', noi_dung: 'Giảm mẫu', viec: [{ ma: 'thang:a', tieu_de: 'Giảm mẫu', ly_do: '' }] };
var TH = { tu: '2027-01-01', den: '2027-01-02', luc: '', duoc_danh_dau: 1, goi_y: [{ ma: 'khung:0-6', tieu_de: 'Bớt giờ đêm', ly_do: '', loai: 'ton' }] };
var ctx = { document: tl, vgbDangCho: function () { return false; }, h: String, ngayNgan: String, errMsg: function (e) { return e.message; }, toast: function (m) { bao.push(m); },
  locGon: function () { return ''; }, locKhop: function () { return true; }, cp2HangChip: String, cp2Chip: function () { return ''; }, qvChan: function () { return false; }, qvLoi: function () { return false; },
  api: function (m) { m = m.split('.').pop();
    if (ctx.cham) return new Promise(function (r, x) { cho.push([m, r, x]); });
    return Promise.resolve(m === 'tong_hop' ? TH : DX); } };
vm.createContext(ctx);
vm.runInContext(S.slice(tu, den) + '\n' + fs.readFileSync(path.join(BEP, '80-chi-phi-meta.js'), 'utf8'), ctx);
ctx.frame = function (t, html) { ctx.vgbVeGiuO(root, '<div class="vh"></div><div class="vb" id="vgbBody">' + html + '</div>'); return tl.getElementById('vgbBody'); };
function nghi() { return new Promise(function (r) { setTimeout(r, 5); }); }
function bam(o) { nghe.click({ target: o }); return tl.getElementById('vgbBody').onclick({ target: o }); }
function go(chu) { var o = tl.getElementById('qcgDxChu'); o.value = chu; tl.activeElement = o; nghe.input({ target: o }); o.oninput(); return o; }
async function tra(m, v, hong) { var i = cho.findIndex(function (x) { return x[0] === m; }); if (i < 0) throw new Error('Chưa gọi ' + m); var x = cho.splice(i, 1)[0]; if (hong) x[2](new Error('Mất mạng')); else x[1](v); await nghi(); }
async function moLai() { cho.length = 0; ctx.cham = 0; ctx.QCD.sua = 0; tl.activeElement = null; ctx.QCM.tab = 'gy'; await ctx.qcmScrMoi(); await nghi(); ctx.cham = 1; }
function xem(o) { var n = tl.getElementById('qcgDxChu'); if (n === o && n.oninput) { n.value += ' nữa'; n.oninput(); } return [n === o, n && n.value, ctx.QCD.chu]; }
(async function () {
  var kq = {}, o;
  await moLai(); bam(root.querySelector('[data-qcgdx="dd"]')); bam(root.querySelector('[data-qcgdx="sua"]')); o = go('Đang go');
  await tra('danh_dau', {}); kq.viecThang = xem(o);
  await moLai(); bam(root.querySelector('[data-qcgdd]')); bam(root.querySelector('[data-qcgdx="sua"]')); o = go('Đang go');
  await tra('danh_dau', {}); kq.khungCho = tl.getElementById('qcgDxChu') === o;
  await tra('tong_hop', TH); kq.caMan = xem(o);
  await moLai(); bam(root.querySelector('[data-qcgdd]')); bam(root.querySelector('[data-qcgdx="sua"]')); o = go('Đang go');
  await tra('danh_dau', {}); await tra('tong_hop', null, 1); kq.loi = xem(o).concat(bao.slice(-1));
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { console.error(e); process.exit(1); });

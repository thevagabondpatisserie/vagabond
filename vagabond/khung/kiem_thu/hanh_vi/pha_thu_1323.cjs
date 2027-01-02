/* v1323: thu ngân bấm loạn (anh Việt 01/01/2027: "kiểm phá hủy không kiểm theo happy path").
 * NẠP NGUYÊN app_bep.js, cấu hình giống tiệm đang chạy (sàn bật cả cho quầy, Payoo chỉ bật cho Sales), phép soi là
 * luat_thanh_toan THẬT (bảng trả lời do python tính sẵn). Mỗi lượt là một chuỗi thao tác ngẫu nhiên có hạt giống: đổi nguồn,
 * đổi cách trả, gõ mã, chụp ảnh sai, bấm lưu dồn, mạng trả về ngược thứ tự hoặc lỗi. Ca chỉ hỏi: bill LƯU XUỐNG có đúng không.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --pha-thu <số lượt> <hạt giống đầu> */
'use strict';
const assert = require('assert'), path = require('path'), cp = require('child_process');
const { run, g, tl } = require('./phan_quyen_a_1113.cjs');
const GOC = path.resolve(__dirname, '../../../..');
const SAN = ['GrabFood', 'BeFood', 'GreenSM Food', 'ShopeeFood'];
const MA = ['GF-123', 'gf 689', '689', '3621', '#3621', '76481763', 'XSM-3621', '046327', 'F72162', '249853', 'PL_VAGABOND_260801143012', 'TCVAAAAA', '', '  ', 'khach quen', '123456789012', 'A'.repeat(40), 'GF-', '<b>1</b>'];
const BILL = 'TCVAAAAA';
const PY = `
import json, sys
from vagabond.khung.kiem_thu import nen; nen.gia_lap()
from vagabond import luat_thanh_toan as L, pt_ck, pt_thanh_toan
v = json.load(sys.stdin); SAN = v["san"]
B = [dict({"mau": "", "bat": 0, "quay": 0, "online": 0}, **p) for p in pt_thanh_toan.MAC_DINH]
for p in B:
    if p["ten"] in SAN: p["quay"] = 1
    if p["ten"] == "Thẻ - Payoo": p["quay"], p["online"] = 0, 1
chung = [p["ten"] for p in B if p["quay"] or p["online"]]
N = [{"v": x, "pt": chung, "rieng": 0} for x in ("Tại chỗ", "Mang về")] + [{"v": x, "pt": [x], "rieng": 1} for x in SAN] + [{"v": "Khách sỉ", "pt": ["Chuyển khoản", "Tiền mặt"], "rieng": 1}]
soi = {}; hop = {}
for p in B:
    for m in v["ma"]:
        hop[p["ten"] + "|" + m] = [L.chuan_ma(p["ten"], m), 1 if (L._hop(p, L.chuan_ma(p["ten"], m)) if L.gon_ma(m) and p["mau"] else (not p["bat"] or L.gon_ma(m))) else 0]
        for n in N:
            for a in (0, 1):
                x = L.nghi_nham(p["ten"], m, n["v"], B, N, ma_bill=v["bill"], an_ma=a, pt_ck=pt_ck.DS_CK)
                if x: soi["|".join([p["ten"], m, n["v"], str(a)])] = x
print(json.dumps({"bang": B, "nguon": N, "soi": soi, "hop": hop, "ck": list(pt_ck.DS_CK), "chu": {m: L.chu_cua_ma(m, B) for m in v["ma"]}}))
`;
const T = JSON.parse(cp.execFileSync('python3', ['-B', '-c', PY], { cwd: GOC, input: JSON.stringify({ san: SAN, ma: MA, bill: BILL }), maxBuffer: 1e8 }));
const J = x => JSON.parse(run('JSON.stringify(' + x + ')'));
const nghi = async () => { for (let i = 0; i < 8; i++) await new Promise(r => setImmediate(r)); };
const mon = { M1: 45000, M2: 70000, M3: 65000 };
let biet, rnd, cho, hen, luu, nhat, hoi;
const chon = a => a[Math.floor(rnd() * a.length)];
const CFG = () => ({ quay: [{ ma: 'TCV', quay: 'TCV', ten: 'Quầy mẫu', tai_cho: 'Tại chỗ', mang_ve: 'Mang về', nguon: ['Tại chỗ', 'Mang về'].concat(SAN) }],
  nguon: T.nguon, pt: T.bang.map(p => ({ v: p.ten, bat: p.bat ? 1 : 0, quay: p.quay ? 1 : 0, nhan: 'Mã', vd: '' })), pt_ck: T.ck, pt_quay: [], pt_pancake: [], tien_to: { TCV: 'TCV' }, ma_tien_to: { TCV: 'TCV' } });

/* Máy chủ giả trả lời theo đúng luật thật. */
function may(m, a) {
  const t = m.split('.').pop();
  if (t === 'cau_hinh_ban_hang') return CFG();
  if (t === 'soi_nham') {
    const x = T.soi[[a.pt, a.ma, a.nguon, a.an_ma ? 1 : 0].join('|')]; biet.add([a.pt, a.ma, a.nguon].join('|'));
    return { nhac: x ? [x] : [] };
  }
  if (m === 'frappe.client.get_list') return a && a.doctype === 'Item' ? Object.keys(mon).map(k => ({ name: k, item_name: 'Món ' + k, item_group: 'Bánh', standard_rate: mon[k] })) : [];
  if (t === 'pos_ds_bill') return { bill: [], tam_cu: [] };
  if (t === 'xem_truoc') return { tong_giam: 0, ap: [], them_mon: [] };
  if (t === 'tao_don_tay') {
    const n = T.nguon.find(x => x.v === a.nguon), items = JSON.parse(a.items || '[]');
    if (!items.length) throw new Error('Đơn chưa có món nào.');
    if (items.some(i => !(i.qty > 0))) throw new Error('Số lượng phải lớn hơn 0.');
    const pt = n && n.rieng && n.pt.length === 1 ? n.pt[0] : a.pt;
    if (!n || n.pt.indexOf(pt) < 0) throw new Error('Nguồn không dùng phương thức này.');
    const h = T.hop[pt + '|' + (a.ma_tham_chieu || '')];
    if (h && !h[1]) throw new Error('Mã không đúng dạng.');
    luu.push(Object.assign({}, a, { pt, items, hoi: hoi.slice(-1)[0] }));
    return { name: 'HD-' + luu.length, grand_total: items.reduce((s, i) => s + i.qty * i.rate, 0) + (+a.phi_ship || 0) };
  }
  if (m === 'vagabond.doc_anh_quay.doc') return anh(a.loai);
  return {};
}
const SL = [1, 2, null, 99];
function anh(loai) {
  const app = { loai: 'don_app', san: chon(SAN.concat([''])), ma: '', tong: chon([0, 1, 5]), mon: [], la: [] };
  app.ma = app.san ? { GrabFood: 'GF-' + (100 + Math.floor(rnd() * 800)), BeFood: '76481763', 'GreenSM Food': 'XSM-3621', ShopeeFood: '3621' }[app.san] : '';
  if (rnd() < .3) app.ma = '';
  for (let i = Math.floor(rnd() * 3); i > 0; i--) app.mon.push({ item_code: chon(['M1', 'M2', 'M3', 'KHONG-CO']), qty: chon([1, 2, 99]), gc: chon(['', 'ít đá']), viet: 'món <i>' });
  for (let i = Math.floor(rnd() * 3); i > 0; i--) app.la.push({ ten: 'lạ "\'<b>', qty: chon(SL), gc: '', gan: chon([[], [{ item_code: 'M1', ten: 'Món M1' }]]) });
  const the = { loai: 'bill_the', pt: chon(['', 'Thẻ - Payoo', 'Thẻ - ShinhanBank']), ma: chon(['', '046327', 'F72162']), tien: chon([0, 45000, 1]), hong: rnd() < .2 ? 1 : 0 };
  return rnd() < .15 ? { loai: 'khac' } : (rnd() < .15 ? (loai === 'app' ? the : app) : (loai === 'app' ? app : the));
}

/* Kết một câu trả lời đang treo. Lỗi mạng: máy chủ có thể đã làm xong mà màn không biết, nhưng ở đây coi như chưa tới. */
async function tra(i, hong) {
  const c = cho.splice(i, 1)[0];
  nhat.push((hong ? 'mất mạng ' : 'trả ') + c.t);
  if (hong) c.no(Object.assign(new Error('Mất mạng giả'), { status: 0 }));
  else { try { c.ok(JSON.parse(JSON.stringify(may(c.m, c.a)))); } catch (e) { c.no(e); } }
  await nghi();
}
const thay = s => tl.querySelectorAll(s);
const lop = () => thay('.sh').slice(-1)[0];

async function buoc() {
  if (cho.length && rnd() < .45) return tra(Math.floor(rnd() * cho.length), rnd() < .12);
  if (hen.length && rnd() < .08) { nhat.push('hết giờ chờ soi'); hen.splice(0).forEach(f => f()); return nghi(); }
  if (run('!!loadEl')) { if (cho.length) return tra(Math.floor(rnd() * cho.length), false); nhat.push('KẸT: màn che không tắt'); throw new Error('Màn đang chờ che mãi không tắt'); }
  const s = lop();
  if (s) {
    const nut = s.querySelectorAll('[data-hc],[data-hcx],[data-y],[data-n],[data-hqx],[data-hqok]');
    const o = s.querySelectorAll('#hqIn')[0]; if (o) o.value = chon(['', '0', '-1', '3', 'abc', '1.5']);
    if (!nut.length) { const l = s.querySelectorAll('.shi'); if (l.length && rnd() < .7) { const sl = s.querySelectorAll('.shl')[0]; nhat.push('chọn món trong bảng'); sl.onclick({ target: chon(l) }); return nghi(); } s.remove(); return; }
    const b = chon(nut);
    nhat.push('hộp: ' + (b.textContent || b.innerHTML).replace(/<[^>]*>/g, '').slice(0, 50));
    if (/Không nhầm, giữ/.test(b.innerHTML)) hoi.push('giu');
    if (b.getAttribute('data-y') !== null && /lưu hoá đơn/i.test(s.innerHTML)) hoi.push({ xem: s.innerHTML.replace(/<[^>]*>/g, '') , giu: hoi.includes('giu') || s.innerHTML.includes('⚠ Mã'), biet: new Set(g.bietLuc) });
    b.click(); return nghi();
  }
  const x = rnd();
  const bam = async (q, ten) => { const ds = thay(q); if (!ds.length) return; const o = chon(ds); nhat.push(ten + ' ' + (o.getAttribute('data-nd') || o.getAttribute('data-pt') || o.getAttribute('data-chup') || '')); o.click(); return nghi(); };
  if (x < .16) return bam('[data-nd]', 'nguồn');
  if (x < .34) return bam('[data-pt]', 'cách trả');
  if (x < .56) { const o = thay('#posMtc')[0] || thay('#posMa')[0]; if (!o) return; o.value = chon(MA); nhat.push('gõ mã ' + o.value); if (o.onchange && rnd() < .8) o.onchange(); return nghi(); }
  if (x < .64) return bam('[data-nhamdoi]', 'đổi theo dòng nhắc');
  if (x < .72) return bam('[data-chup]', 'chụp');
  if (x < .78) return bam('[data-anhgan],[data-anhtim],[data-anhbo]', 'món trên ảnh');
  if (x < .82) return bam('[data-cong],[data-bot],[data-x]', 'số lượng');
  if (x < .84) { nhat.push('rời màn rồi quay lại'); run('posDoc();go(scrPosDs)'); await nghi(); run('if(S.stack.length>1)S.stack.pop();go(scrPosQuay,true)'); return nghi(); }
  if (!J('(posDon&&posDon.mon.length)||0')) { run('posDon=posDon||posMoi();posDon.mon.push({item_code:"M1",ten:"Món M1",qty:1,rate:45000,anh:"",nhom:"",tc:[],gc:""});posDon.bill=' + JSON.stringify(BILL)); nhat.push('thêm món'); run('go(scrPosQuay,true)'); return nghi(); }
  await bam('#posLuu', 'LƯU'); if (rnd() < .4 && !run('!!loadEl') && !lop()) await bam('#posLuu', 'LƯU lần hai');
}

/* Điều phải đúng với MỌI bill đã lưu, bất kể bấm thế nào. */
function soat(a) {
  const loi = [], san = SAN.includes(a.nguon), xem = (a.hoi && a.hoi.xem) || '', ma = String(a.ma_tham_chieu || '');
  if (SAN.includes(a.pt) !== san || (san && a.pt !== a.nguon)) loi.push('cách trả ' + a.pt + ' mà nguồn ' + a.nguon);
  const chu = T.chu[ma];
  /* Hai chỗ máy cố ý im: dãy số trơn ở cách trả nhận ghi chú tự do (OnePay, Hàng tặng...), và chưa lần nào hỏi được máy chủ. */
  const mau = (T.bang.find(p => p.ten === a.pt) || {}).mau;
  if (chu && chu !== a.pt && !(/^#?\d+$/.test(ma) && !mau && a.pt !== 'Tiền mặt') && a.hoi && a.hoi.biet.has([a.pt, ma, a.nguon].join('|')) && !(a.hoi && a.hoi.giu)) loi.push('mã của ' + chu + ' lưu vào ' + a.pt + ' mà không hỏi');
  const tong = a.items.reduce((s, i) => s + i.qty * i.rate, 0) + (+a.phi_ship || 0);
  if (!xem) loi.push('lưu mà không qua hộp xác nhận');
  else {
    if (!xem.includes(run('money(' + tong + ')') + ' đ - ' + (san ? a.nguon : a.pt))) loi.push('hộp ghi "' + xem.slice(0, 60) + '" mà lưu ' + tong + ' ' + a.pt);
    if (!xem.includes(a.nguon)) loi.push('hộp không ghi nguồn ' + a.nguon);
  }
  return loi;
}

async function luot(hat, buocs) {
  let s = hat * 2654435761 >>> 0; rnd = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  biet = new Set(); cho = []; hen = []; luu = []; nhat = []; hoi = [];
  thay('.sh,.tst,.ld').forEach(o => o.remove());
  run('busy(false);posDangLuu=false;posDangSoi=false;posNhamNho={};NHAM_NHO={};S.stack=[scrHome,scrPosQuay];posQuay=CFGBH.quay[0];posDon=posMoi();posDon.bill=' + JSON.stringify(BILL) + ';posDon.mon=[{item_code:"M1",ten:"Món M1",qty:1,rate:45000,anh:"",nhom:"",tc:[],gc:""}];');
  const loi = [];
  try {
    run('go(scrPosQuay,true)'); await nghi();
    for (let i = 0; i < buocs; i++) { const n = luu.length; await buoc(); for (const a of luu.slice(n)) { soat(a).forEach(x => loi.push(x)); hoi = []; } if (loi.length) break; }
    for (let i = 0; i < 400 && cho.length; i++) await tra(0, false);
    if (!loi.length && run('!!loadEl') && !cho.length) loi.push('màn che không tắt');
    if (!loi.length && !lop() && J('[posDangLuu,posDangSoi]').some(Boolean)) loi.push('nút Lưu bị khoá mãi');
  } catch (e) { loi.push('app nổ: ' + (e.stack || e).split('\n').slice(0, 3).join(' ')); }
  return { loi: loi.concat(no.splice(0).map(x => 'lỗi ngầm: ' + x)), nhat: nhat.slice(-26), luu: luu.length };
}
const no = [];
process.on('unhandledRejection', e => no.push((e && e.stack || String(e)).split('\n').slice(0, 3).join(' ')));

exports.main = async function () {
  const so = +process.argv[3] || 300, dau = +process.argv[4] || 1;
  g.reply = (m, a) => Promise.resolve(may(m, a));
  g.setTimeout = (f, ms) => { if (ms === 3000) hen.push(f); return 0; }; hen = []; luu = []; hoi = []; biet = new Set();
  run('rawCall=function(m,a){return window.reply(m,a);};S.roles=["System Manager","Sales User"];vdChupAnh=function(cb){busy(true);return cb({});};posAnhChuoi=async function(){return "data:image/jpeg;base64,GIA";};gmbBatDau=function(){};posMaBill=function(){return ' + JSON.stringify(BILL) + ';};posInBill=function(){};');
  g.ghiBiet = () => { g.bietLuc = new Set(biet); }; run('var xnGoc=confirmSheet;confirmSheet=function(a,b,c,d){window.ghiBiet();return xnGoc(a,b,c,d);};');
  rnd = Math.random; await run('cfgBanHang()');
  const CHAM = /soi_nham|tao_don_tay|doc_anh_quay|pos_ds_bill|xem_truoc/;
  g.reply = (m, a) => CHAM.test(m) ? new Promise((ok, no2) => cho.push({ m, a, t: m.split('.').pop(), ok, no: no2 })) : Promise.resolve().then(() => JSON.parse(JSON.stringify(may(m, a || {}))));
  const gom = {}; let tongLuu = 0, hong = 0;
  for (let h = dau; h < dau + so; h++) {
    const r = await luot(h, 60); tongLuu += r.luu;
    if (r.loi.length) { hong++; const k = r.loi[0].replace(/\d[\d.]*/g, '#').slice(0, 90); (gom[k] = gom[k] || { lan: 0, hat: h, loi: r.loi, nhat: r.nhat }).lan++; }
  }
  const ds = Object.values(gom).sort((a, b) => b.lan - a.lan);
  ds.slice(0, 12).forEach(x => console.log('\nLỖI x' + x.lan + ' (hạt ' + x.hat + '): ' + x.loi.join(' ; ') + '\n  ' + x.nhat.join(' > ')));
  console.log('pha-thu: ' + so + ' lượt, ' + tongLuu + ' bill lưu, ' + hong + ' lượt hỏng');
  assert(tongLuu > so / 4, 'giả lập phải lưu được nhiều bill, có ' + tongLuu);
  assert.strictEqual(hong, 0);
};

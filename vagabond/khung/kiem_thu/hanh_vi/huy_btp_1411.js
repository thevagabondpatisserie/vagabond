/* v1423: Xuất huỷ bán thành phẩm không tồn, phiếu soạn từ giấy bếp, khối Chi phí huỷ. Nạp nguyên app, máy chủ giả, dữ liệu giả. */
'use strict';
const { appMoi, nghi } = require('./kho_nhan_chuyen_838.js');
const K = 'Pastry - Nguyên liệu - TV', LAB = 'Kho Lab - TV';
let hong = 0;
function la(ten, duoc, mong) { const a = JSON.stringify(duoc), b = JSON.stringify(mong); if (a !== b) { hong++; console.log('HONG ' + ten + '\n  duoc ' + a + '\n  mong ' + b); } }
const cho = async n => { for (let i = 0; i < (n || 8); i++) await nghi(); };
function may(o) {
  const s = { goi: [] };
  s.goiHam = function (m, a) {
    s.goi.push({ m: m.replace('vagabond.', ''), a: JSON.parse(JSON.stringify(a || {})) });
    const d = { 'xuat_kho.khoi_dong': { kho: [{ name: K, warehouse_name: 'Pastry' }, { name: LAB, warehouse_name: 'Lab' }], ly_do: ['Khác', 'Nhiễm tạp chất, lỗi máy'] }, 'xuat_kho.ds_phieu': [],
      'xuat_kho.luu_xuat_huy': { ok: 1, name: 'PXD-GIA-1' }, 'xuat_kho.chi_tiet': { name: 'PXD-GIA-1', docstatus: 1, loai: 'Material Issue', kho_xuat: K, dong: [] } };
    const v = Object.assign(d, o || {})[m.replace('vagabond.', '')];
    return Promise.resolve(typeof v === 'function' ? v(a) : v === undefined ? [] : v);
  };
  s.cua = ten => s.goi.filter(x => x.m === ten).map(x => x.a);
  return s;
}
const GIAY = { ten: 'GH-1', ngay: '2027-01-02', bep: 'Pastry', kho: K, ly_do: 'Nhiễm tạp chất, lỗi máy', nguoi: 'Người Giả', so_anh: 1, dong: [
  { ma: 'BTP-1', ten: 'Cốt giả', dvt: 'Gram', sl: 2000, ton: 0, giay: 'Cốt giả 2000 g', nhac: [] },
  { ma: '', ten: '', dvt: '', sl: null, ton: 0, giay: 'almond gia 1972 g', nhac: ['Chưa rõ món nào: chọn lại'] }] };
const XEM = { tach: [{ ma: 'BTP-1', ten: 'Cốt giả', dvt: 'Gram', sl: 2000, so_nl: 3, kho_tru: [K], lenh: ['LSX-GIA'], kho_khac: [] }], chua: [], lan_dem: [], so_dong: 3 };
const BAY = 'window.__b=[];toast=baoTin=function(t){window.__b.push(t);};window.__h=[];confirmSheet=function(t,m,o,d){window.__h.push([t,m,o]);return Promise.resolve(true);};';
const cuoi = a => a.chay('window.__b[window.__b.length-1]');

(async function () {
  /* 1. Danh sách: có giấy chờ thì mở tab Từ giấy; giấy gửi trùng được nhắc; giấy máy chưa đọc được vẫn hiện. */
  let s = may({ 'giay_huy.cho': { ds: [{ ten: 'GH-1', ngay: '2027-01-02', kho: K, ly_do: '', bep: 'Pastry', nguoi: '', mon: ['Cốt giả', 'Kem giả', 'Bánh'], can_xem: 1, lap: 1, phieu_cu: '' }], hong: [{ ten: 'GH-9', luc: '2027-01-02 10:00:00', loi: '', so_anh: 1 }] }, 'giay_huy.mo': GIAY, 'xuat_kho.xem_xuat_huy': XEM });
  let a = appMoi(s);
  a.chay('scrXkHuyList()'); await cho();
  la('tab', a.chay('XK.tabH'), 'giay');
  la('nhắc trùng, giấy hỏng, thiếu lý do', ['Có thể gửi trùng', 'Giấy máy chưa đọc được', 'chưa rõ lý do', 'và 1 món'].map(t => a.chu().indexOf(t) >= 0), [true, true, true, true]);
  /* 2. Mở giấy: điền sẵn kho, lý do, hàng; dòng chưa rõ món thì không lưu được. */
  a.chay(BAY); a.chay('xkMoGiay("GH-1")'); await cho();
  la('điền sẵn', [a.chay('XK.kho'), a.chay('XK.lyDo'), a.chay('XK.gio.length'), /Chưa có trong kho, tách ra nguyên liệu/.test(a.chu()), /Giấy ghi: almond gia/.test(a.chu())], [K, GIAY.ly_do, 2, true, true]);
  const o = () => a.chay('document.querySelector("#vxKho").value=XK.kho;document.querySelector("#vxLy").value=XK.lyDo;');
  o(); await a.bam('#vxLuu'); await cho();
  la('còn dòng chưa rõ món', [/chưa rõ món/.test(cuoi(a)), s.cua('xuat_kho.luu_xuat_huy').length], [true, 0]);
  /* 3. Chọn món cho dòng đó: thay đúng dòng, giữ số trống để người điền, tìm sẵn theo chữ trên giấy, có hỏi bán thành phẩm. */
  a.chay('XK.chonLai(1)'); await cho();
  la('tìm theo chữ trên giấy', s.cua('xuat_kho.tim_hang').map(x => [x.tu_khoa, x.btp, x.kho]), [['almond gia', 1, K]]);
  a.chay('XK.gio[1]={ma:"BTP-2",ten:"Hạnh nhân giả",dvt:"Gram",ct:1,sl:null,nhac:[]};'); a.chay('scrXkHuyNew()'); await cho();
  o(); await a.bam('#vxLuu'); await cho();
  la('thiếu số lượng', [/Điền số lượng của Hạnh nhân giả/.test(cuoi(a)), s.cua('xuat_kho.luu_xuat_huy').length], [true, 0]);
  /* 4. Đổi kho: hàng từ giấy giữ nguyên. Lưu: hỏi có câu tách và lệnh mở, gửi kèm giấy, không đòi ảnh. */
  a.chay('XK.gio[1].sl=1972;var k=document.querySelector("#vxKho");k.value=' + JSON.stringify(LAB) + ';k.onchange();'); await cho();
  la('đổi kho giữ hàng', [a.chay('XK.gio.length'), a.chay('XK.gio[0].ton')], [2, null]);
  o(); await a.bam('#vxLuu'); await cho();
  const hoi = a.chay('window.__h[0][1]');
  la('câu hỏi', [/trừ 3 nguyên liệu theo công thức/.test(hoi), /LSX-GIA/.test(hoi)], [true, true]);
  la('gửi', s.cua('xuat_kho.luu_xuat_huy').map(x => [x.kho, x.giay, JSON.parse(x.dong), 'luc_lam' in x]), [[LAB, 'GH-1', [{ ma: 'BTP-1', sl: 2000 }, { ma: 'BTP-2', sl: 1972 }], false]]);
  la('xong thì rời giấy', [a.chay('XK.giay'), a.chay('XK.tabH')], [null, 'giay']);

  /* 5. Kho vừa kiểm kê: hỏi lúc làm mẻ, gửi đúng mốc đã chọn. Không còn gì để trừ thì đổi câu hỏi, không mở phiếu kho. */
  s = may({ 'xuat_kho.xem_xuat_huy': x => x.luc_lam ? { tach: XEM.tach, chua: [{ ten: 'Bột giả', sl: 5, dvt: 'Gram', ly_do: 'dem' }], lan_dem: [{ luc: 'L1', nhan: 'sau' }], so_dong: 0 } : Object.assign({}, XEM, { lan_dem: [{ luc: 'L1', nhan: 'sau' }] }), 'xuat_kho.luu_xuat_huy': { ok: 1, name: '' } });
  a = appMoi(s); a.chay(BAY + 'window.__c="L1";hoiChon=function(){return Promise.resolve(window.__c);};');
  a.chay('XK.kho=' + JSON.stringify(K) + ';XK.lyDo="Khác";XK.anh="/files/gia.jpg";XK.giay=null;XK.gio=[{ma:"BTP-1",ten:"Cốt giả",dvt:"Gram",ct:1,sl:5}];scrXkHuyNew()'); await cho();
  a.chay('window.__c=null'); o(); await a.bam('#vxLuu'); await cho();
  la('không chọn thì không gửi', [s.cua('xuat_kho.luu_xuat_huy').length, a.chay('window.__h.length')], [0, 0]);
  a.chay('window.__c="L1"'); o(); await a.bam('#vxLuu'); await cho();
  la('gửi mốc đã chọn', s.cua('xuat_kho.luu_xuat_huy').map(x => x.luc_lam), ['L1']);
  la('hỏi ghi nhận', [a.chay('window.__h[0][0]'), /đã nằm trong lần kiểm kê: Bột giả 5 Gram/.test(a.chay('window.__h[0][1]')), /tồn kho giữ nguyên/.test(cuoi(a)), s.cua('xuat_kho.chi_tiet').length], ['Ghi nhận huỷ, kho không trừ nữa?', true, true, 0]);

  /* 5a. Món còn đủ tồn nhưng vừa đếm thiếu: hỏi lúc BỎ hàng, không hỏi lúc làm mẻ. */
  s = may({ 'xuat_kho.xem_xuat_huy': x => ({ tach: [], chua: x.luc_lam ? [{ ten: 'Cốt giả', sl: 5, dvt: 'Gram', ly_do: 'dem' }] : [], lan_dem: [{ luc: 'L1', nhan: 'Bỏ trước' }], bo: 1, so_dong: x.luc_lam ? 0 : 1 }), 'xuat_kho.luu_xuat_huy': { ok: 1, name: '' } });
  a = appMoi(s); a.chay(BAY + 'window.__t=[];hoiChon=function(t,c){window.__t.push(t+"|"+c);return Promise.resolve("L1");};');
  a.chay('XK.kho=' + JSON.stringify(K) + ';XK.lyDo="Khác";XK.anh="/files/gia.jpg";XK.giay=null;XK.gio=[{ma:"BTP-1",ten:"Cốt giả",dvt:"Gram",sl:5}];scrXkHuyNew()'); await cho();
  o(); await a.bam('#vxLuu'); await cho();
  la('hỏi lúc bỏ, gửi mốc', [/^Hàng này bỏ lúc nào\?.*đếm thiếu món này/.test(a.chay('window.__t[0]')), s.cua('xuat_kho.luu_xuat_huy').map(x => x.luc_lam)], [true, ['L1']]);

  /* 5b. Rớt mạng sau khi máy chủ đã ghi, kho lại có thêm hàng: bấm lại gửi đúng nội dung cũ kể cả mốc đã chọn, cùng mã, không hỏi lại. */
  let lan = 0;
  const loi = st => Object.assign(new Error(st ? 'Số lượng xuất vượt quá tồn kho' : 'Mạng rớt'), st ? { status: st } : {});
  s = may({ 'xuat_kho.xem_xuat_huy': () => lan ? { tach: [], chua: [], lan_dem: [], so_dong: 1 } : Object.assign({}, XEM, { lan_dem: [{ luc: 'L1', nhan: 'sau' }] }),
    'xuat_kho.luu_xuat_huy': () => lan++ ? { ok: 1, name: '', da_co: 1 } : Promise.reject(loi(0)) });
  a = appMoi(s); a.chay(BAY + 'hoiChon=function(){return Promise.resolve("L1");};');
  const dien = sl => a.chay('XK.kho=' + JSON.stringify(K) + ';XK.lyDo="Khác";XK.ghiChu="";XK.anh="/files/gia.jpg";XK.giay=null;XK.gio=[{ma:"BTP-1",ten:"Cốt giả",dvt:"Gram",ct:1,sl:' + sl + '}];scrXkHuyNew()');
  dien(5); await cho(); o(); await a.bam('#vxLuu'); await cho();
  const truoc = s.cua('xuat_kho.xem_xuat_huy').length;
  await a.bam('#vxLuu'); await cho();
  const gs = s.cua('xuat_kho.luu_xuat_huy');
  la('bấm lại gửi y nguyên', [gs.length, gs[1].luc_lam, JSON.stringify(gs[0]) === JSON.stringify(gs[1]), !!gs[0].ma_gui], [2, 'L1', true, true]);
  la('không xem trước, không hỏi lại', [s.cua('xuat_kho.xem_xuat_huy').length - truoc, a.chay('window.__h.length'), /Đã ghi nhận/.test(cuoi(a))], [0, 1, true]);
  dien(5); await cho(); o(); await a.bam('#vxLuu'); await cho();
  la('xong rồi thì lần sau là phiếu mới', [s.cua('xuat_kho.xem_xuat_huy').length > truoc, s.cua('xuat_kho.luu_xuat_huy')[2].ma_gui !== gs[0].ma_gui], [true, true]);
  /* 5c. Rớt mạng rồi đổi số: vẫn xem trước, tồn không còn đủ thì nhắc lần trước có thể đã ghi. */
  let hai = 0;
  s = may({ 'xuat_kho.xem_xuat_huy': () => hai ? Promise.reject(loi(417)) : XEM, 'xuat_kho.luu_xuat_huy': () => { hai++; return Promise.reject(loi(0)); } });
  a = appMoi(s); a.chay(BAY); dien(5); await cho(); o(); await a.bam('#vxLuu'); await cho();
  a.chay('XK.gio[0].sl=6'); await a.bam('#vxLuu'); await cho();
  la('nhắc lần trước', [s.cua('xuat_kho.luu_xuat_huy').length, /có thể đã ghi xong/.test(cuoi(a))], [1, true]);

  /* 6. Điều chuyển dùng chung màn chọn hàng: không được thấy bán thành phẩm không tồn. */
  a.chay('scrXkChonHang(' + JSON.stringify(K) + ', null)'); await cho();
  la('điều chuyển không hỏi BTP', s.cua('xuat_kho.tim_hang').pop().btp, 0);

  /* 7. Khối Chi phí huỷ. */
  const html = a.chay('tcKhoiHuy({tong:1600,so_phieu:2,theo_bep:[{ten:"Bếp Pastry",tien:1100},{ten:"Lab",tien:500}],theo_mon:[{ma:"C",ten:"Cốt giả",sl:1500,dvt:"Gram",tien:1100,anh:""}],theo_ly_do:[{ten:"Khác",tien:1600}],da_dem:40,kho_thieu:0,chua_mon:[{ten:"Cốt giả",tien:40}]})');
  la('khối', ['1.600', '2 phiếu', 'Lab', '1.500', 'Chưa nằm trong số trên: 40', 'undefined', 'NaN'].map(t => html.indexOf(t) >= 0), [true, true, true, true, true, false, false]);
  la('tháng trống', /chưa có phiếu xuất huỷ/.test(a.chay('tcKhoiHuy({tong:0,so_phieu:0,da_dem:0,kho_thieu:0})')), true);
  process.exit(hong ? 1 : 0);
})().catch(e => { console.error(e && e.stack || e); process.exit(1); });

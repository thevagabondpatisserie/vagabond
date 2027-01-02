/* v1323: nút Chụp ở màn Tính tiền. NẠP NGUYÊN app_bep.js, bấm đúng nút thu ngân bấm. Chỉ máy ảnh và máy chủ là giả, mã bịa.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --chup-quay */
'use strict';
const assert = require('assert');
const { run, g, tl } = require('./phan_quyen_a_1113.cjs');
const cho = async () => { for (let i = 0; i < 16; i++) await new Promise(r => setImmediate(r)); };
const mot = s => { const o = tl.querySelectorAll(s); assert.strictEqual(o.length, 1, 'mong đúng một ' + s + ', có ' + o.length); return o[0]; };
const bam = async o => { (typeof o === 'string' ? mot(o) : o).click(); await cho(); };
const than = () => tl.getElementById('vgbBody').innerHTML;
const eq = assert.deepStrictEqual;
const J = x => JSON.parse(run('JSON.stringify(' + x + ')'));
const mon = { M1: ['Croissant mẫu Mini', 'Bánh nướng', 40000], M2: ['Croissant mẫu Full', 'Bánh nướng', 70000], M3: ['Trà mẫu', 'Trà', 65000], M4: ['Món chưa giá', 'Trà', 0] };
const PT = ['Tiền mặt', 'Thẻ - Payoo', 'Thẻ - ShinhanBank'];
let goi = [], kq = null, cham = null;
g.reply = async (m, a) => {
  const t = m.split('.').pop(); goi.push([m, a || {}]);
  if (m === 'vagabond.doc_anh_quay.doc') { if (cham) await cham; if (kq instanceof Error) throw kq; return JSON.parse(JSON.stringify(kq)); }
  if (t === 'cau_hinh_ban_hang') return { quay: [{ ma: 'TCV', quay: 'TCV', ten: 'Quầy mẫu', tai_cho: 'Tại chỗ', mang_ve: 'Mang về', nguon: ['Tại chỗ', 'Mang về', 'GrabFood'], gia_rieng: { M1: 45000 } }, { ma: 'KS', quay: 'KS', ten: 'Quầy không app', tai_cho: 'Tại chỗ', mang_ve: 'Mang về', nguon: [] }],
    nguon: [{ v: 'Tại chỗ', pt: PT }, { v: 'Mang về', pt: PT }, { v: 'GrabFood', pt: ['GrabFood'] }, { v: 'BeFood', pt: ['BeFood'] }],
    pt: PT.concat(['GrabFood', 'BeFood']).map(v => ({ v, ten: v, nhan: v === 'Tiền mặt' ? '' : 'Mã', bat: v === 'Tiền mặt' ? 0 : 1 })), pt_quay: PT, pt_pancake: PT, pt_ck: ['Chuyển khoản'], tien_to: { TCV: 'TCV' } };
  if (t === 'tao_don_tay') return { name: 'HD-MAU-1', grand_total: 1 };
  if (m === 'frappe.client.get_list') return a && a.doctype === 'Item' ? Object.keys(mon).map(k => ({ name: k, item_name: mon[k][0], item_group: mon[k][1], standard_rate: mon[k][2] })) : [];
  if (t === 'pos_ds_bill') return { bill: [], tam_cu: [] };
  if (t === 'soi_nham') return { nhac: [] };
  if (t === 'xem_truoc') return { tong_giam: 0, ap: [], them_mon: [] };
  return {};
};
const gui = () => goi.filter(x => x[0].endsWith('.tao_don_tay')).slice(-1)[0];
const DON = o => Object.assign({ loai: 'don_app', san: 'GrabFood', ma: 'GF-689', tong: 0, mon: [], la: [] }, o);
const dong = (item_code, qty, gc) => ({ item_code, qty, gc: gc || '', viet: 'tên app ' + item_code });
async function moi(js) { goi = []; cham = null; run('window.tin=[];window.bao=[];window.hoi=[];posDon=posMoi();' + (js || '')); await run('go(scrPosQuay,true)'); await cho(); }

exports.main = async function () {
  run('rawCall=function(m,a){return window.reply(m,a);};S.roles=["System Manager","Sales User"];confirmSheet=async function(t,c){window.hoi.push(c);return true;};toast=function(x){window.tin.push(x);};baoTin=function(x,t){window.bao.push(x);};vdChupAnh=function(cb){busy(true);return cb({});};posAnhChuoi=async function(){return "data:image/jpeg;base64,GIA";};');
  await run('cfgBanHang()'); run('posQuay=CFGBH.quay[0];');

  /* 1. Đơn app: nguồn, mã, món vào giỏ, giá theo điểm bán chứ không theo ảnh. Chưa lưu. */
  await moi(); kq = DON({ tong: 4, mon: [dong('M1', 2), dong('M3', 1, 'ít đường')], la: [{ ten: 'Croissant <b>', qty: 1, gc: '', gan: [{ item_code: 'M1', ten: mon.M1[0] }, { item_code: 'M2', ten: mon.M2[0] }] }] });
  await bam('[data-chup="app"]');
  eq(goi.filter(x => x[0] === 'vagabond.doc_anh_quay.doc').map(x => ({ anh: x[1].anh, loai: x[1].loai })), [{ anh: 'data:image/jpeg;base64,GIA', loai: 'app' }]);
  eq(J('[posDon.che_do,posDon.pt,posDon.ma]'), ['GrabFood', 'GrabFood', 'GF-689']);
  eq(J('posDon.mon.map(function(m){return [m.item_code,m.qty,m.rate,m.gc];})'), [['M1', 2, 45000, ''], ['M3', 1, 65000, 'ít đường']]);
  assert(than().includes('Trên đơn: tên app M1') && than().includes('Còn 1 món trên ảnh chưa chọn') && than().includes('Croissant &lt;b&gt;'), 'hiện để so, chữ từ ảnh không thành mã trang');
  eq(gui(), undefined, 'chưa tự lưu');

  /* 2. Còn dòng chưa chọn mà bấm lưu: hộp xác nhận nhắc, vẫn lưu được. */
  await bam('#posLuu'); assert(run('window.hoi[0]').includes('Còn 1 món trên ảnh chưa chọn'), 'nhắc trong hộp xác nhận'); eq(gui()[1].ma_don, 'GF-689');

  /* 3. Bấm món gợi ý; đủ số thì hết nhắc; bớt một món thì nhắc lệch số. */
  await moi(); await bam('[data-chup="app"]'); await bam('[data-anhgan="0-1"]');
  eq(J('posDon.mon.map(function(m){return [m.item_code,m.qty];})'), [['M1', 2], ['M3', 1], ['M2', 1]]);
  assert(!/chưa chọn|bill đang có/.test(than()), 'đủ món thì hết nhắc');
  await bam('[data-bot="0"]'); assert(than().includes('Đơn trên ảnh ghi 4 món, bill đang có 3'), 'lệch số thì nhắc');

  /* 4. Tìm món khác trong bảng Chọn món đang có; bỏ dòng. */
  kq = DON({ la: [{ ten: 'Món lạ', qty: 2, gc: 'gói riêng', gan: [] }, { ten: 'Quà kèm', qty: 1, gc: '', gan: [] }] });
  await moi(); await bam('[data-chup="app"]'); await bam('[data-anhtim="0"]');
  const l = tl.body.querySelector('.shl'); l.onclick({ target: l.querySelectorAll('.shi').filter(o => o.innerHTML.includes('Trà mẫu'))[0] }); await cho();
  eq([J('posDon.mon.map(function(m){return [m.item_code,m.qty,m.gc];})'), tl.querySelectorAll('.sh').length], [[['M3', 2, 'gói riêng']], 0], 'chọn xong bảng đóng');
  await bam('[data-anhbo="0"]'); eq(J('posDon.anhApp.la'), []);

  /* 4b. Codex PR 1375: ảnh không đọc được số lượng thì hỏi số, không tự để 1. Đóng hộp, để trống hay gõ 0 thì dòng còn nguyên. */
  kq = DON({ mon: [dong('M1', 1)], la: [{ ten: 'Trà <i>', qty: null, gc: '', gan: [{ item_code: 'M3', ten: mon.M3[0] }] }] });
  await moi(); await bam('[data-chup="app"]');
  for (const go of [null, '', '0']) {
    await bam('[data-anhgan="0-0"]'); assert(mot('.sh').innerHTML.includes('Trà &lt;i&gt;'), 'chữ từ ảnh không thành mã trang');
    if (go === null) await bam('[data-hqx]'); else { mot('#hqIn').value = go; await bam('[data-hqok]'); }
    eq(J('[posDon.mon.length,posDon.anhApp.la.length]'), [1, 1], 'chưa có số thì chưa thêm'); assert(than().includes('Còn 1 món trên ảnh chưa chọn'));
  }
  await bam('[data-anhgan="0-0"]'); mot('#hqIn').value = '3'; await bam('[data-hqok]');
  eq(J('[posDon.mon[1].item_code,posDon.mon[1].qty,posDon.anhApp.la.length]'), ['M3', 3, 0]);
  await moi(); await bam('[data-chup="app"]'); await bam('[data-anhtim="0"]');
  const l2 = tl.body.querySelector('.shl'); l2.onclick({ target: l2.querySelectorAll('.shi').filter(o => o.innerHTML.includes('Trà mẫu'))[0] }); await cho();
  mot('#hqIn').value = '2'; await bam('[data-hqok]'); eq([J('posDon.mon[1].qty'), tl.querySelectorAll('.sh').length], [2, 0], 'chọn trong bảng cũng hỏi số');
  await moi(); await bam('[data-chup="app"]'); await bam('[data-anhgan="0-0"]'); run('posDon=posMoi();'); mot('#hqIn').value = '3'; await bam('[data-hqok]');
  eq(J('posDon.mon'), [], 'đã sang bill khác thì không thêm');

  /* 4c. Chưa rõ app nên bill còn ở Tại chỗ: hộp thu tiền vẫn nhắc món chưa chọn. */
  kq = DON({ san: '', ma: '', mon: [dong('M1', 1)], la: [{ ten: 'Món lạ', qty: 1, gc: '', gan: [] }] });
  await moi('posDon.pt="Tiền mặt";'); await bam('[data-chup="app"]'); await bam('#posLuu'); assert(run('window.hoi[0]').includes('Còn 1 món trên ảnh chưa chọn'));

  /* 5. Món chưa có giá không vào giỏ. */
  kq = DON({ mon: [dong('M4', 1), dong('KHONG-CO', 1)] }); await moi(); await bam('[data-chup="app"]');
  eq([J('posDon.mon'), J('posDon.anhApp.la.length')], [[], 2]); assert(than().includes('chưa có giá bán'));

  /* 6. Giỏ đang có món: đóng hộp thì giữ nguyên; thêm thì cộng; thay thì bỏ món cũ. */
  const CO = 'posDon.mon=[{item_code:"M1",ten:"Croissant mẫu Mini",qty:1,rate:45000,anh:"",nhom:"",tc:[],gc:""}];posDon.combo=[{ma:"CB",so_bo:1}];';
  kq = DON({ mon: [dong('M1', 2)] });
  await moi(CO); await bam('[data-chup="app"]'); await bam('[data-hcx]'); eq(J('[posDon.che_do,posDon.mon[0].qty]'), ['Tại chỗ', 1], 'đóng hộp: không đổi gì');
  await bam('[data-chup="app"]'); await bam('[data-hc="them"]'); eq(J('[posDon.mon.length,posDon.mon[0].qty]'), [1, 3]);
  await moi(CO); await bam('[data-chup="app"]'); await bam('[data-hc="thay"]'); eq(J('[posDon.mon.length,posDon.mon[0].qty,posDon.combo]'), [1, 2, []]);

  /* 7. App điểm này không bán, hoặc chưa rõ app: giữ nguồn đang chọn, nhắc chọn lại. */
  kq = DON({ san: 'BeFood', ma: '76481763', mon: [dong('M1', 1)] }); await moi(); await bam('[data-chup="app"]');
  eq(J('[posDon.che_do,posDon.ma]'), ['Tại chỗ', '']); assert(than().includes('không có nguồn BeFood'));
  kq = DON({ san: '', ma: '', mon: [dong('M1', 1)] }); await moi(); await bam('[data-chup="app"]'); assert(than().includes('Chưa rõ đơn của app nào'));

  kq = DON({ ma: '', mon: [dong('M1', 1)] }); await moi('posDon.ma="MA-CU";'); await bam('[data-chup="app"]');
  eq(J('[posDon.che_do,posDon.ma]'), ['GrabFood', ''], 'đổi app mà chưa đọc được mã thì không giữ mã cũ'); assert(than().includes('Chưa đọc được mã đơn'));

  /* 7b. Codex PR 1375: chụp đơn khác cùng app rồi Thay hết mà ảnh không đọc được mã thì bỏ mã cũ; ảnh thứ hai là đơn khác thì nhắc. */
  const hai = async (r2, k) => { kq = DON({ mon: [dong('M1', 1)] }); await moi(); await bam('[data-chup="app"]'); kq = DON(Object.assign({ mon: [dong('M3', 1)] }, r2)); await bam('[data-chup="app"]'); await bam('[data-hc="' + k + '"]'); return J('[posDon.che_do,posDon.ma,posDon.mon.length]'); };
  eq(await hai({ ma: '' }, 'thay'), ['GrabFood', '', 1], 'thay đơn: không giữ mã đơn trước'); assert(than().includes('Chưa đọc được mã đơn'));
  eq(await hai({ ma: 'GF-111' }, 'thay'), ['GrabFood', 'GF-111', 1]);
  eq(await hai({ san: '', ma: '' }, 'thay'), ['GrabFood', '', 1], 'không rõ app cũng bỏ mã cũ');
  eq(await hai({ ma: '' }, 'them'), ['GrabFood', 'GF-689', 2], 'ảnh thứ hai của đơn dài: giữ mã'); assert(!than().includes('gộp nhầm'));
  eq(await hai({ ma: 'GF-111' }, 'them'), ['GrabFood', 'GF-689', 2]); assert(than().includes('là đơn GrabFood GF-111, khác đơn đang nhập GrabFood GF-689'));
  eq(await hai({ san: 'BeFood', ma: '76481763' }, 'them'), ['GrabFood', 'GF-689', 2]); assert(than().includes('gộp nhầm hai đơn'));

  /* 8. Bill thẻ: điền mã, chuyển đúng máy, so tiền; bill huỷ, chưa rõ mã, ảnh sai loại, lỗi mạng thì không điền. */
  const THE = 'posDon.pt="Thẻ - Payoo";posDon.mon=[{item_code:"M1",ten:"Croissant",qty:1,rate:45000,anh:"",nhom:"",tc:[],gc:""}];';
  kq = { loai: 'bill_the', pt: 'Thẻ - ShinhanBank', ma: '046327', tien: 45000, hong: 0 };
  await moi('posDon.pt="Tiền mặt";'); eq(tl.querySelectorAll('[data-chup="the"]').length, 0, 'tiền mặt thì không có nút chụp bill thẻ');
  await moi(THE); await bam('[data-chup="the"]');
  eq([J('[posDon.pt,posDon.mtc]'), mot('#posMtc').value], [['Thẻ - ShinhanBank', '046327'], '046327']); assert(than().includes('số tiền đã khớp'));
  await bam('#posLuu'); eq([gui()[1].pt, gui()[1].ma_tham_chieu], ['Thẻ - ShinhanBank', '046327']);
  kq.tien = 54000; await moi(THE); await bam('[data-chup="the"]'); assert(than().includes('Bill cà thẻ ghi 54.000 đ, phải thu 45.000 đ'));
  await bam('#posLuu'); assert(run('window.hoi[0]').includes('Bill cà thẻ ghi 54.000 đ'));
  for (const x of [{ loai: 'bill_the', ma: '', hong: 0 }, { loai: 'bill_the', ma: '111111', hong: 1 }]) {
    kq = { loai: 'bill_the', pt: '', ma: '046327', tien: 0, hong: 0 }; await moi(THE); await bam('[data-chup="the"]'); kq = x; await bam('[data-chup="the"]');
    eq([J('posDon.mtc'), mot('#posMtc').value], ['', ''], 'chụp lại không dùng được thì bỏ mã ảnh trước');
  }
  for (const [x, chu] of [[{ loai: 'bill_the', ma: '046327', hong: 1 }, 'huỷ'], [{ loai: 'bill_the', ma: '', hong: 0 }, 'Chưa đọc rõ mã'], [DON({}), 'Chụp đơn app'], [{ loai: 'khac' }, 'không thấy bill cà thẻ'], [new Error('Phần đọc ảnh đang bận'), 'đang bận']]) {
    kq = x; await moi(THE); await bam('[data-chup="the"]');
    eq(J('[posDon.mtc,posDon.pt]'), ['', 'Thẻ - Payoo'], chu); assert(run('window.bao.join(" ")').includes(chu), chu);
  }

  /* 8b. Thấy trên site 31/12/2026: nguồn Tại chỗ dùng chung với Sales nên quầy hiện cả Payoo đã tắt. */
  const nut = () => tl.querySelectorAll('[data-pt]').map(o => o.getAttribute('data-pt'));
  const TAT = 'CFGBH.pt.forEach(function(p){p.quay=p.v==="Thẻ - Payoo"?0:1;});';
  await moi(TAT); eq(nut(), ['Tiền mặt', 'Thẻ - ShinhanBank'], 'quầy không bày cách đã tắt');
  await moi(THE); assert(nut().includes('Thẻ - Payoo') && J('posDon.pt') === 'Thẻ - Payoo', 'bill đang mang Payoo thì giữ nguyên');
  kq = { loai: 'bill_the', pt: 'Thẻ - Payoo', ma: '046327', tien: 45000, hong: 0 };
  await moi(THE.replace('Payoo', 'ShinhanBank')); await bam('[data-chup="the"]');
  eq(J('posDon.pt'), 'Thẻ - ShinhanBank'); assert(than().includes('Bill này của máy Payoo, đang chọn Thẻ - ShinhanBank'), 'bill của máy khác thì nhắc');
  run('CFGBH.nguon.push({v:"Nguồn riêng",rieng:1,pt:["Tiền mặt","Thẻ - Payoo"]});'); eq(J('ptTaiQuay("Nguồn riêng").length'), 2, 'nguồn có danh sách riêng thì không lọc');
  run('posQuay={ma:"SALES",quay:"",ten:"Sales",nguon:["Tại chỗ","Mang về"]};'); eq(J('(posDon=posMoi(),posDon.che_do="Tại chỗ",posDsPt().map(function(p){return p.v;}))'), PT, 'Sales Online vẫn có Payoo');
  run('posQuay=CFGBH.quay[0];CFGBH.pt.forEach(function(p){delete p.quay;});'); eq(J('ptTaiQuay("Tại chỗ").length'), 3, 'cấu hình cũ còn nhớ trên máy: như trước');

  /* 9. Ảnh đọc xong mà đã sang bill khác thì bỏ, không điền nhầm bill. */
  let xong; kq = { loai: 'bill_the', pt: '', ma: '046327', tien: 0, hong: 0 }; await moi(THE);
  cham = new Promise(r => { xong = r; }); await bam('[data-chup="the"]');
  run('posDon=posMoi();' + THE); xong(); await cho(); eq(J('posDon.mtc'), ''); assert(run('window.tin.join(" ")').includes('không điền kết quả'));

  /* 10. Điểm không bán app thì không có nút chụp đơn app. */
  run('posQuay=CFGBH.quay[1];'); await moi(); eq(tl.querySelectorAll('[data-chup="app"]').length, 0);
  console.log('chup-quay: đạt');
};

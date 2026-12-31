/* v1307: nhắc khi chọn nhầm phương thức, nguồn đơn. NẠP NGUYÊN app_bep.js, bấm đúng nút người dùng bấm ở màn Tính tiền,
 * màn hoá đơn quầy, chi tiết đơn Sales, đơn nhập tay, chia nhiều cách trả, số dư trả trước. Chỉ máy chủ là giả, mã bịa.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --nham-pt */
'use strict';
const assert = require('assert');
const { run, g, tl } = require('./phan_quyen_a_1113.cjs');
const cho = async () => { for (let i = 0; i < 14; i++) await new Promise(r => setImmediate(r)); };
const mot = s => { const o = tl.querySelectorAll(s); assert.strictEqual(o.length, 1, 'mong đúng một ' + s + ', có ' + o.length); return o[0]; };
const bam = async o => { (typeof o === 'string' ? mot(o) : o).click(); await cho(); };
const than = () => tl.getElementById('vgbBody').innerHTML;
const eq = assert.deepStrictEqual;
let goi = [], nhac = [], cham = null, bill = null;
const PT = ['Tiền mặt', 'Chuyển khoản', 'Thẻ - Payoo', 'Thẻ - ShinhanBank'];
const doc = { doctype: 'Sales Invoice', name: 'HD-MAU-1', docstatus: 0, vgb_tam_tinh: 0, vgb_quay: 'TCV', custom_nguon: 'Tại chỗ', custom_pancake_display_id: 'TCVQ4PFX', vgb_pt_thanh_toan: 'Tiền mặt', vgb_ma_tham_chieu: '',
  creation: '2026-12-31 09:00:00', posting_date: '2026-12-31', discount_amount: 0, grand_total: 65000, net_total: 65000, customer: 'Khách lẻ', items: [{ name: 'd1', item_code: 'NUTR90002', item_name: 'Trà sữa mẫu', item_group: 'Trà', qty: 1, rate: 65000, amount: 65000, description: 'Trà sữa mẫu' }] };
g.reply = async (m, a) => {
  const t = m.split('.').pop(); goi.push([t, a || {}]);
  if (t === 'soi_nham') { if (cham) await cham; if (nhac instanceof Error) throw nhac; return { nhac: a.chi_ma ? nhac.filter(x => x.loai !== 'tien_da_ve') : nhac }; }
  if (t === 'cau_hinh_ban_hang') return { quay: [{ ma: 'TCV', quay: 'TCV', ten: 'Quầy mẫu', tai_cho: 'Tại chỗ', mang_ve: 'Mang về', nguon: ['Tại chỗ', 'Mang về', 'GrabFood', 'BeFood'] }],
    nguon: [{ v: 'Tại chỗ', pt: PT }, { v: 'Mang về', pt: PT }, { v: 'GrabFood', pt: ['GrabFood'], diem_ds: ['TCV', 'NVT'] }, { v: 'BeFood', pt: ['BeFood'], diem_ds: ['TCV', 'NVT'] }],
    pt: PT.concat(['GrabFood', 'BeFood', 'Số dư trả trước']).map(v => ({ v, ten: v, nhan: /Thẻ|Food/.test(v) ? 'Mã' : '', bat: /Thẻ|Food/.test(v) ? 1 : 0 })), pt_quay: PT, pt_pancake: PT, pt_ck: ['Chuyển khoản'], tien_to: { TCV: 'TCV' } };
  if (t === 'tao_don_tay') return { name: 'HD-MAU-1', grand_total: 65000 };
  if (m === 'frappe.client.get') return JSON.parse(JSON.stringify(bill));
  if (m === 'frappe.client.get_list') return [];
  if (t === 'pos_ds_bill') return { bill: [], tam_cu: [] };
  if (t === 'xem_truoc') return { tong_giam: 0, ap: [], them_mon: [] };
  if (t === 'so_du') return { kha_dung_tam: 40000, kha_dung: 40000, phieu: [] };
  return {};
};
const dem = t => goi.filter(x => x[0] === t).length;
const cuoi = t => goi.filter(x => x[0] === t).slice(-1)[0][1];
const hop = () => tl.querySelectorAll('[data-hc]').map(o => o.getAttribute('data-hc'));
const chon = k => bam('[data-hc="' + k + '"]');
const GRAB = { loai: 'ma_khac', cau: 'Mã GF-689 là mã của GrabFood, nhưng đang chọn Thẻ - Payoo.', doi: [{ pt: 'GrabFood', nguon: 'GrabFood' }] };
const CK = { loai: 'tien_da_ve', cau: 'Ngân hàng đã nhận 65.000 đ ghi đúng mã bill TCVQ4PFX, nhưng đang chọn Tiền mặt.', doi: [{ pt: 'Chuyển khoản', nguon: '' }] };
const THE = { loai: 'the_doi_sang', cau: 'Đang chọn Chuyển khoản nhưng đã nhập mã 249853, giống mã trên bill cà thẻ.', doi: [{ pt: 'Thẻ - Payoo', nguon: '' }] };

async function pos(pt, mtc) {
  goi = []; run('posDon=posMoi();posDon.pt=' + JSON.stringify(pt) + ';posDon.bill="TCVQ4PFX";posDon.mtc=' + JSON.stringify(mtc || '') + ';posDon.mon=[{item_code:"NUTR90002",ten:"Trà sữa mẫu",qty:1,rate:65000,anh:"",nhom:"Trà",tc:[],gc:""}];');
  await run('go(scrPosQuay,true)'); await cho();
}

exports.main = async function () {
  run('rawCall=function(m,a){return window.reply(m,a);};S.roles=["System Manager","Sales User"];window.hoi=[];confirmSheet=async function(t,c){window.hoi.push(t);return true;};xacNhan=async function(t){window.hoi.push(t);return true;};window.tin=[];toast=function(x){window.tin.push(x);};');
  await run('cfgBanHang()'); run('posQuay=CFGBH.quay[0];');

  /* 1. Không có gì đáng ngờ: lưu thẳng, không hỏi thêm. */
  nhac = []; await pos('Thẻ - Payoo', '249853'); await bam('#posLuu');
  eq([hop().length, dem('tao_don_tay')], [0, 1], 'bill đúng thì không hỏi');
  const a1 = goi.filter(x => x[0] === 'soi_nham').slice(-1)[0][1];
  eq([a1.pt, a1.ma, a1.nguon, a1.bill, a1.an_ma], ['Thẻ - Payoo', '249853', 'Tại chỗ', 'TCVQ4PFX', 0], 'gửi đúng thứ đang chọn');

  /* 2. Dòng nhắc dưới ô mã, bấm nút đổi: sang đơn GrabFood, mã đi theo. */
  nhac = [GRAB]; await pos('Thẻ - Payoo', ''); eq(mot('#posNham').innerHTML, '', 'chưa gõ mã thì không nhắc');
  mot('#posMtc').value = 'GF-689'; mot('#posMtc').onchange(); await cho();
  assert(mot('#posNham').innerHTML.includes('GrabFood'), 'nhắc ngay dưới ô');
  nhac = []; await bam('[data-nhamdoi="0"]');
  eq(JSON.parse(run('JSON.stringify([posDon.che_do,posDon.pt,posDon.ma,posDon.mtc])')), ['GrabFood', 'GrabFood', 'GF-689', ''], 'đổi nguồn, mã theo sang ô Mã đơn');
  eq(dem('tao_don_tay'), 0, 'đổi xong chưa tự lưu');
  await bam('#posLuu'); eq([cuoi('tao_don_tay').nguon, cuoi('tao_don_tay').pt], ['GrabFood', 'GrabFood']);

  /* 3. Hộp hỏi trước khi lưu: kiểm lại, đóng hộp thì không lưu; giữ nguyên thì lưu; đổi thì đổi rồi chờ bấm lại. */
  nhac = [CK]; await pos('Tiền mặt'); run('window.hoi=[]');
  await bam('#posLuu'); eq(hop(), ['d0', 'sua', 'giu'], 'ba lựa chọn');
  await chon('sua'); eq([dem('tao_don_tay'), run('window.hoi.length')], [0, 0], 'kiểm lại: chưa lưu, chưa hỏi thu tiền');
  await bam('#posLuu'); await bam('[data-hcx]'); eq(dem('tao_don_tay'), 0, 'đóng hộp: chưa lưu');
  await bam('#posLuu'); await chon('giu'); eq([dem('tao_don_tay'), cuoi('tao_don_tay').pt], [1, 'Tiền mặt'], 'giữ nguyên thì lưu, máy không chặn');
  await pos('Tiền mặt'); await bam('#posLuu'); await chon('d0');
  eq([dem('tao_don_tay'), run('posDon.pt')], [0, 'Chuyển khoản'], 'đổi giúp, chưa tự lưu');

  /* 4. Mã thẻ còn sót khi đã đổi sang Chuyển khoản: báo máy chủ ô mã đang ẩn, giữ thì gửi mã bill chứ không gửi mã thẻ. */
  nhac = [THE]; await pos('Chuyển khoản', '249853'); await bam('#posLuu');
  eq([cuoi('soi_nham').ma, cuoi('soi_nham').an_ma], ['249853', 1]);
  await chon('giu'); eq(cuoi('tao_don_tay').ma_tham_chieu, 'TCVQ4PFX', 'không gửi mã thẻ làm mã chuyển khoản');

  /* 5. Nguồn không bán ở điểm này thì không mời đổi. Máy chủ lỗi thì cho lưu. Bấm hai lần chỉ một hộp. */
  nhac = [Object.assign({}, GRAB, { doi: [{ pt: 'ShopeeFood', nguon: 'ShopeeFood' }] })]; await pos('Thẻ - Payoo', '3621'); await bam('#posLuu'); eq(hop(), ['sua', 'giu']); await chon('sua');
  nhac = new Error('mất mạng giả'); await pos('Thẻ - Payoo', '249853'); await bam('#posLuu'); eq([hop().length, dem('tao_don_tay')], [0, 1], 'lỗi thì cho qua');
  nhac = [CK]; await pos('Tiền mặt'); let tha; cham = new Promise(r => { tha = r; });
  await bam('#posLuu'); await bam('#posLuu'); tha(); cham = null; await cho(); eq(hop().length, 3, 'một hộp'); await chon('sua');

  /* 6. Câu trả lời muộn không đè lên cách trả mới chọn. */
  nhac = [GRAB]; await pos('Thẻ - Payoo', ''); cham = new Promise(r => { tha = r; });
  mot('#posMtc').value = 'GF-700'; mot('#posMtc').onchange(); run('posDon.pt="Tiền mặt"'); tha(); cham = null; await cho();
  eq(mot('#posNham').innerHTML, '', 'nhắc của cách trả cũ không hiện');

  /* 7. Hoá đơn quầy đã lưu: Lưu phương thức và nút chốt đều hỏi; đổi bằng chính nút trên màn; đổi nguồn thì chỉ hướng dẫn. */
  const mo = async (tam, pt) => { bill = Object.assign({}, doc, { vgb_tam_tinh: tam, vgb_pt_thanh_toan: pt }); goi = []; await run('go(function(){return scrPosBill("HD-MAU-1");})'); await cho(); };
  const luu = () => dem('pos_chot') + dem('pos_luu_don');
  nhac = [CK]; await mo(1, 'Tiền mặt');
  const hoi = async s => { await bam(s); eq(hop(), ['d0', 'sua', 'giu'], s); eq([cuoi('soi_nham').name, cuoi('soi_nham').pt], ['HD-MAU-1', 'Tiền mặt']); await chon('sua'); eq(luu(), 0, s + ' chưa lưu'); };
  await hoi('#pbChot');
  await mo(0, ''); await bam(tl.querySelectorAll('.ptc').filter(o => o.getAttribute('data-pt') === 'Tiền mặt')[0]); await hoi('#pbLuuPt');
  await bam('#pbLuuPt'); await chon('d0'); eq(luu(), 0, 'đổi giúp, chưa tự lưu');
  nhac = [GRAB]; await bam('#pbLuuPt'); eq(cuoi('soi_nham').pt, 'Chuyển khoản', 'đã đổi trên màn');
  eq(hop(), ['sua', 'giu'], 'bill đã lưu không đổi được nguồn'); assert(tl.body.innerHTML.includes('không đổi được nguồn đơn')); await chon('giu');
  eq([luu(), cuoi('pos_chot').pt], [1, 'Chuyển khoản'], 'giữ thì lưu');
  nhac = [CK]; await mo(0, 'Tiền mặt'); await bam('#pbLuuDon'); eq(hop(), ['sua', 'giu'], 'màn không có nút chọn phương thức thì chỉ nhắc'); await chon('sua'); eq(luu(), 0);
  nhac = [CK]; goi = []; await run('go(function(){return scrPosBill("HD-MAU-1");})'); await cho();
  await bam('#pbSua'); await bam('#pbLuuSua'); eq(hop().length, 3, 'Lưu thay đổi cũng hỏi'); await chon('sua'); eq(dem('pos_sua_don'), 0);
  await bam('#pbLuuSua'); await chon('giu'); eq(dem('pos_sua_don'), 1);

  /* 8. Chi tiết đơn Sales: Lưu thông tin và Ghi sổ. */
  goi = []; run('window.hoi=[]'); await run('go(function(){return scrDsView("HD-MAU-1",1);})'); await cho();
  for (const s of ['#xhdLuu', '#dsvChot']) { await bam(s); eq(hop().length, 3, s); await chon('sua'); eq([dem('luu_thanh_toan'), dem('chot_mot_don')], [0, 0], s); }
  await bam('#xhdLuu'); await chon('d0'); eq(dem('luu_thanh_toan'), 0);
  await bam('#xhdLuu'); await chon('giu'); eq([dem('luu_thanh_toan'), cuoi('luu_thanh_toan').pt], [1, 'Chuyển khoản']);

  /* 9. Đơn nhập tay: nguồn GrabFood, ô Số đơn là mã; đổi sang BeFood thì mã giữ nguyên. */
  goi = []; nhac = [{ loai: 'ma_khac', cau: 'Mã 76481763 là mã của BeFood, nhưng đang chọn GrabFood.', doi: [{ pt: 'BeFood', nguon: 'BeFood' }] }];
  run('dsNgay="2026-12-31";dsTay={nguon:"GrabFood",bill:"TCVAAAAA",ma:"76481763",ten:"",sdt:"",giam:"",ship:"",pt:"",mtc:"",quay:"TCV",mon:[{item_code:"NUTR90002",ten:"Trà sữa mẫu",qty:1,rate:65000}]};');
  await run('go(scrDsNhapTay)'); await cho(); await bam('#dstLuu');
  eq([cuoi('soi_nham').pt, cuoi('soi_nham').ma, cuoi('soi_nham').ngay], ['GrabFood', '76481763', '2026-12-31']);
  await chon('d0'); eq(JSON.parse(run('JSON.stringify([dsTay.nguon,dsTay.pt,dsTay.ma,dsTay.quay])')), ['BeFood', 'BeFood', '76481763', 'TCV']); eq(dem('tao_don_tay'), 0);
  nhac = []; await bam('#dstLuu'); eq([dem('tao_don_tay'), cuoi('tao_don_tay').nguon], [1, 'BeFood']);

  /* 10. Chia nhiều cách trả: gửi các dòng chưa lưu, không đổi giúp. */
  goi = []; nhac = [Object.assign({}, CK, { doi: [] })];
  run('ttnState={si:"HD-MAU-1",tong_don:65000,pt:["Tiền mặt","Thẻ - Payoo"],x:{dong:[{pt:"Tiền mặt",so_tien:40000},{pt:"Thẻ - Payoo",so_tien:25000}]}};ttnSheet();');
  await bam('[data-ttnluu]'); eq(hop(), ['sua', 'giu']); eq(JSON.parse(cuoi('soi_nham').dong).length, 2); await chon('sua'); eq(dem('luu'), 0);
  await bam('[data-ttnluu]'); await chon('giu'); eq(dem('luu'), 1);

  /* 11. Số dư trả trước, phần còn lại trả cách khác. */
  goi = []; nhac = [CK]; run('sdtDon={};sdtDon["ktHD-MAU-1"]={khach:{ma:"KH-MAU",ten:"Khách mẫu"},ptCon:"Tiền mặt",mtc:""};document.getElementById("vgbBody").innerHTML=\'<div id="ktSoDu"></div>\';');
  await run('sdtKhoiDon("kt",{name:"HD-MAU-1",grand_total:65000,customer:"KH-MAU"},["Tiền mặt","Chuyển khoản"],null)'); await cho();
  await bam('[data-sdtluu]'); eq(JSON.parse(cuoi('soi_nham').dong), [{ pt: 'Số dư trả trước', so_tien: 40000 }, { pt: 'Tiền mặt', so_tien: 25000 }]);
  await chon('d0'); eq([run('sdtDon["ktHD-MAU-1"].ptCon'), dem('ap_dung')], ['Chuyển khoản', 0]);
  await bam('[data-sdtluu]'); await chon('giu'); eq([dem('ap_dung'), cuoi('ap_dung').pt_con_lai], [1, 'Chuyển khoản']);

  /* 12. Không chọn sẵn cách trả. Bấm Thu tiền thì hỏi; đóng hộp thì không lưu; tiền mặt đi tiếp luôn; cách khác về màn. */
  nhac = []; goi = []; eq(run('posMoi().pt'), '', 'bill mới chưa chọn'); await pos(''); eq(tl.querySelectorAll('#posPt [aria-pressed="true"]').length, 0, 'không nút nào sáng');
  await bam('#posLuu'); eq(hop(), PT, 'hỏi khách trả bằng gì'); await bam('[data-hcx]'); eq([dem('tao_don_tay'), run('posDon.pt')], [0, '']);
  await bam('#posLuu'); await chon('Tiền mặt'); eq([dem('tao_don_tay'), cuoi('tao_don_tay').pt], [1, 'Tiền mặt'], 'một chạm là lưu');
  const sn = cuoi('soi_nham'); eq([sn.tien, sn.quay, JSON.parse(sn.mon)], [65000, 'TCV', [{ item_code: 'NUTR90002', qty: 1 }]], 'gửi giỏ để dò bill đang chờ');
  await pos(''); await bam('#posLuu'); await chon('Thẻ - Payoo'); eq([dem('tao_don_tay'), run('posDon.pt')], [0, 'Thẻ - Payoo'], 'thẻ còn phải gõ mã'); mot('#posMtc');
  await pos(''); await bam('#posLuu'); await chon('Chuyển khoản'); eq([dem('tao_don_tay'), run('posDon.pt')], [0, 'Chuyển khoản'], 'chuyển khoản phải hiện QR trước');
  await pos(''); run('posDon.mon[0].rate=65000;posDon.giam="65000"'); await run('go(scrPosQuay,true)'); await cho(); await bam('#posLuu'); eq([hop().length, cuoi('tao_don_tay').pt], [0, 'Tiền mặt'], 'bill 0 đồng không hỏi');
  await pos('GrabFood'); eq(run('posDon.pt'), '', 'cách trả của sàn không dính sang bill tại chỗ');

  const giuPt = run('JSON.stringify(CFGBH.nguon[0].pt)'); run('CFGBH.nguon[0].pt=CFGBH.nguon[0].pt.slice(1)');
  await pos('Tiền mặt'); eq(run('posDon.pt'), '', 'Tiền mặt bị tắt thì bỏ chọn'); await bam('#posLuu'); eq(hop(), PT.slice(1), 'chỉ hỏi cách đang bật'); await bam('[data-hcx]'); run('CFGBH.nguon[0].pt=' + giuPt);

  /* 13. Trùng bill: câu hỏi và nút nói về trùng, không nói về nhầm cách trả. */
  nhac = [{ loai: 'bill_cho', cau: 'Đang có bill tạm tính TCVBBBBB.', doi: [] }]; await pos('Tiền mặt'); await bam('#posLuu');
  assert(tl.body.innerHTML.includes('Có lưu trùng không?') && tl.body.innerHTML.includes('Không trùng, lưu tiếp')); await chon('sua'); eq(dem('tao_don_tay'), 0);
  await bam('#posLuu'); await chon('giu'); eq(dem('tao_don_tay'), 1, 'không chặn');

  /* 14. Nhập đơn tay: chưa chọn nguồn thì mở bảng chọn, chưa lưu. */
  nhac = []; goi = []; run('dsTay=null'); await run('go(scrDsNhapTay)'); await cho(); eq(run('dsTay.nguon'), ''); assert(than().includes('Chưa chọn, bấm để chọn') && !than().includes('Đơn  chỉ'));
  run('dsTay.mon=[{item_code:"NUTR90002",ten:"Trà sữa mẫu",qty:1,rate:65000}]'); await bam('#dstLuu'); eq(dem('tao_don_tay'), 0); assert(tl.body.innerHTML.includes('ShopeeFood') || tl.querySelectorAll('.shi').length >= 4, 'mở bảng nguồn');

  /* 15. Máy chủ treo: quá hạn chờ thì cho qua, khách đang đứng chờ. */
  g.setTimeout = setTimeout; run('NHAM_CHO=30'); nhac = [CK]; await pos('Tiền mặt'); cham = new Promise(() => {}); await bam('#posLuu'); await new Promise(r => setTimeout(r, 80)); await cho();
  eq([hop().length, dem('tao_don_tay')], [0, 1], 'treo thì cho lưu');
  console.log('nham_pt: đạt');
};
if (require.main === module) exports.main().then(() => process.exit(process.exitCode || 0)).catch(e => { console.error(e); process.exit(1); });

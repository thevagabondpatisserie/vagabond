/* v1372: cửa màn Tính tiền. NẠP NGUYÊN app_bep.js; chỉ máy chủ và đồng hồ là giả, mã bịa.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --cua-tinh-tien */
'use strict';
const assert = require('assert');
const { run, g, tl } = require('./phan_quyen_a_1113.cjs');
const eq = assert.deepStrictEqual, sao = x => JSON.parse(JSON.stringify(x));
let nhip = [];
g.setInterval = (f, ms) => { nhip.push({ f, ms }); return nhip.length; };
const nghi = async () => { for (let i = 0; i < 30; i++) await new Promise(r => setImmediate(r)); };
const than = () => { const o = tl.getElementById('vgbBody'); return o ? o.innerHTML : ''; };
const DUOC = { duoc: 1, xem: 1, het_ca: 0, cau: '' };
let tl_cua = DUOC, loi = false, goi = [], ra = 0;
const TCV = { ma: 'TCV', ten: 'Quầy mẫu', ten_ngan: 'Quầy mẫu', quay: 'TCV', co_quay: 1, che_do: [], nguon: [] };
const SALES = { ma: 'SALES', ten: 'Bán online mẫu', ten_ngan: 'Online', quay: '', co_quay: 0, che_do: [], nguon: [] };
g.reply = async (ten, a) => {
  const t = ten.split('.').pop(); goi.push(t);
  if (t === 'hoi') { if (loi) throw new Error('mất mạng'); return sao(tl_cua); }
  return {};
};
const soHoi = () => goi.filter(x => x === 'hoi').length;
const dat = (cau, tinhTien) => { tl_cua = cau; goi = []; g.cfg = { diem: [TCV, SALES], quay: [TCV], nguon: [], pt: [], diem_cua_toi: [], tinh_tien: tinhTien };
  run('CFGBH=window.cfg;CFGBH_LUC=Date.now();CFGBH_HAN=1e12;posCua=null;posDon=null;posCuaDangRa=false;posQuay=null;'); };
const vao = async man => { run('posQuay=window.cfg.diem[0];'); await run('go(' + man + ',true)'); await nghi(); };

exports.main = async function () {
  g.fetch = async u => { if (/logout/.test(u)) { ra++; return { json: async () => ({}) }; } throw Error('Ca không gọi mạng: ' + u); };
  run('rawCall=function(m,a){return window.reply(m,a);};S.roles=["Sales User"];window.tin=[];toast=function(x){window.tin.push(x);};');

  /* 1. Chọn điểm: Sales chỉ thấy điểm không có quầy; thu ngân và máy chủ bản cũ thấy đủ. */
  const thay = t => sao(run('posDiemDuocVao(window.cfg.diem,' + t + ').map(function(q){return q.ma;})'));
  dat(DUOC, 0); eq([thay('0'), thay('1'), thay('undefined')], [['SALES'], ['TCV', 'SALES'], ['TCV', 'SALES']]);
  await run('go(scrPosChonQuay,true)'); await nghi();
  assert(than().includes('Bán online mẫu') && !than().includes('Quầy mẫu'), 'Sales không thấy quầy');

  /* 2. Vào thẳng quầy khi không có quyền: thấy câu từ chối, không có giỏ. Kế toán mở được Hoá đơn. */
  dat({ duoc: 0, xem: 0, het_ca: 0, cau: 'Chỉ thu ngân và quản lý' }, 0);
  await vao('scrPosQuay'); assert(than().includes('data-poscua') && than().includes('Chỉ thu ngân')); eq(run('posDon'), null);
  await vao('scrPosDs'); assert(than().includes('data-poscua'), 'Sales không xem hoá đơn quầy');
  eq(tl.getElementById('posCuaRa'), null, 'không phải hết ca thì không mời đăng xuất');
  const xem = async cx => { const r = await run('posQuaCua(' + cx + ',vgbManNay())'); return r; };
  dat({ duoc: 0, xem: 1, het_ca: 0, cau: 'Chỉ thu ngân' }, 0); run('posQuay=window.cfg.diem[0];');
  eq([await xem('true'), await xem('false')], [true, false], 'kế toán chỉ xem');

  /* 3. Thu ngân: hỏi một lần cho nhiều lượt bấm món. Mất mạng thì vẫn bán. */
  dat(DUOC, 1); run('posQuay=window.cfg.diem[0];');
  eq([await xem('false'), await xem('false'), await xem('false'), soHoi()], [true, true, true, 1]);
  dat(DUOC, 1); run('posQuay=window.cfg.diem[0];'); loi = true; eq(await xem('false'), true); loi = false;
  dat({}, 1); run('posQuay=window.cfg.diem[0];'); eq(await xem('false'), true, 'câu lạ thì vẫn bán');

  /* 4. Nhịp nửa phút: còn trong ca thì yên; Ra ca thì cất giỏ, đăng xuất đúng một lần; đang ở màn khác thì không đụng. */
  eq(nhip.filter(x => x.ms === 30000).length, 1, 'một nhịp dù vẽ lại nhiều lần');
  const tich = async () => { await nhip.filter(x => x.ms === 30000)[0].f(); await nghi(); };
  run('S.stack=[scrPosQuay];posDon=posMoi();posDon.bill="TCVMAU1";posDon.mon=[{item_code:"A",ten:"Bánh mẫu",qty:2,rate:50000}];');
  await tich(); eq(ra, 0);
  tl_cua = { duoc: 0, xem: 0, het_ca: 1, cau: 'Bạn đã chấm Ra ca' };
  run('S.stack=[scrPosQuay,function(){}];'); await tich(); eq(ra, 0, 'đang ở màn khác');
  run('S.stack=[scrPosQuay];'); await tich(); await tich(); eq(ra, 1, 'đăng xuất đúng một lần');
  const cat = JSON.parse(g.localStorage.getItem('vgb_pos_giu'));
  eq([cat.quay, cat.don.bill, cat.don.mon.length], ['TCV', 'TCVMAU1', 1]);

  /* 5. Người ca sau: quầy khác không lấy giỏ, đúng quầy thì lấy một lần, quá 12 giờ thì bỏ. */
  dat(DUOC, 1); run('posQuay=window.cfg.diem[1];'); eq(run('posGioTra()'), null); assert(g.localStorage.getItem('vgb_pos_giu'));
  run('posQuay=window.cfg.diem[0];'); eq(sao(run('posGioTra()')).mon[0].qty, 2); eq(run('posGioTra()'), null);
  const o = { quay: 'TCV', luc: 1000, don: { mon: [1] } }; g.o = o;
  eq([run('!!posGioLay(window.o,"TCV",1000+POS_GIU_HAN-1)'), run('!!posGioLay(window.o,"TCV",1000+POS_GIU_HAN)'), run('!!posGioLay(window.o,"TCV",500)')], [true, false, false]);

  /* 6. Mở lại màn bằng phiên đã hết ca: có nút đăng xuất để đổi người. */
  dat({ duoc: 0, xem: 0, het_ca: 1, cau: 'Bạn đã chấm Ra ca' }, 1);
  await vao('scrPosQuay'); assert(than().includes('posCuaRa'), 'có nút đổi người');
  tl.getElementById('posCuaRa').onclick(); await nghi(); eq(ra, 2);
  /* 7. Câu hỏi quyền về muộn khi đã sang màn khác: không vẽ đè, dù bị từ chối, được vào hay mất mạng; cả hai màn. */
  const cu = g.reply; let tha = null;
  g.reply = async (ten, a) => { if (ten.split('.').pop() === 'hoi') { await new Promise(r => { tha = r; }); if (loi) throw new Error('mất mạng'); return sao(tl_cua); } return cu(ten, a); };
  run('window.manKhac=function(){frame("Tài khoản",\'<div data-khac="1">Tài khoản mẫu</div>\');};');
  for (const man of ['scrPosQuay', 'scrPosDs']) for (const cau of ['chặn', 'được', 'mất mạng']) {
    dat(cau === 'được' ? DUOC : { duoc: 0, xem: 0, het_ca: 0, cau: 'Chỉ thu ngân' }, 1); loi = cau === 'mất mạng'; tha = null;
    await vao(man); assert(tha, man + ': đang chờ máy chủ');
    run('go(window.manKhac)'); tha(); await nghi();
    assert(than().includes('data-khac') && !than().includes('data-poscua'), man + ', ' + cau + ': lời đáp muộn không đè màn đang mở');
    eq(goi.filter(x => x === 'pos_ds_bill').length, 0, man + ': màn đã rời thì dừng hẳn');
    run('back()'); await nghi(); if (tha) tha(); await nghi();
  }
  loi = false; g.reply = cu;
  console.log('cua_tinh_tien_1369: dat');
};

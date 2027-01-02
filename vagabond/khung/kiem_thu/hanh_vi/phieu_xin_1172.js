/* v1172: màn yêu cầu điều chuyển. Nạp nguyên app, mở đúng màn, bấm đúng nút, đọc tham số gửi
 * máy chủ giả. Dữ liệu giả. In JSON; ca Python (kiem_thu/thu_phieu_xin_1172.py) chốt. */
'use strict';
const { appMoi, nghi } = require('./kho_nhan_chuyen_838.js');
const KX = 'Kho tổng - GIA', KL = 'Kho Lab - GIA', KN = 'Kho Bếp - GIA';
const cho = async n => { for (let i = 0; i < (n || 5); i++) await nghi(); };

/* Phiếu xin 3 món: A giao 5 trên 20 (kho xuất hết, Lab có 9), B chưa giao và nghi nhầm đơn vị, C đủ. */
const TT = () => ({ name: 'YC-GIA', tt: 'Partially Received', kho_xuat: KX, kho_nhan: KN,
  dong: [
    { ten: 'R1', ma: 'A', ten_mon: 'Món A', dvt: 'Cái', dvt_xin: 'Thùng', sl_xin: 2, xin: 20, da_giao: 5, con: 15, bo: 0, ly_do: '', ton: 0, khac: [{ kho: KL, ton: 9 }], nghi: 0 },
    { ten: 'R2', ma: 'B', ten_mon: 'Món B', dvt: 'Cái', dvt_xin: 'Thùng', sl_xin: 300, xin: 300000, da_giao: 0, con: 300000, bo: 0, ly_do: '', ton: 40, khac: [], nghi: 1 },
    { ten: 'R3', ma: 'C', ten_mon: 'Món C', dvt: 'Cái', dvt_xin: 'Cái', sl_xin: 4, xin: 4, da_giao: 4, con: 0, bo: 0, ly_do: '', ton: 0, khac: [], nghi: 0 }],
  chuyen: [{ name: 'PDC-GIA-1', ngay: '2026-12-28', nhap: 0, nhan: 'Đã nhận đủ', tra: '' }, { name: 'PDC-GIA-2', ngay: '2026-12-28', nhap: 1, nhan: '', tra: '' }],
  tiep: ['YC-GIA-2'], thu_lai: 1, khong_giao: 1, xin_kho_khac: 1 });

function may(doi, hong) {
  const s = { goi: [] };
  s.goiHam = function (m, a) {
    s.goi.push({ m, a: JSON.parse(JSON.stringify(a || {})) });
    if (m === 'frappe.client.get') return Promise.resolve({ doctype: a.doctype, name: a.name, docstatus: 1, material_request_type: 'Material Transfer', status: 'Partially Received',
      set_from_warehouse: KX, set_warehouse: KN, items: TT().dong.map(x => ({ name: x.ten, item_code: x.ma, item_name: x.ten_mon, qty: x.sl_xin, uom: x.dvt_xin, conversion_factor: x.xin / x.sl_xin, stock_qty: x.xin })) });
    if (m === 'frappe.client.get_list') return Promise.resolve([]);
    if (m === 'vagabond.phieu_xin.tinh_trang') return hong ? Promise.reject(new Error('mất mạng')) : Promise.resolve(Object.assign(TT(), doi || {}));
    if (m === 'vagabond.phieu_xin.xin_kho_khac') return Promise.resolve({ ok: 1, name: 'YC-GIA-3' });
    if (/^vagabond\.phieu_xin\.(thu_lai|khong_giao)$/.test(m)) return Promise.resolve({ ok: 1 });
    if (m === 'vagabond.phieu_xin.dang_cho') return Promise.resolve({ cho: { A: [{ phieu: 'YC-CU', con: 6, dvt: 'Cái', lap: '2026-12-27', kho_xuat: KX, cung_kho: 1, nguoi: 'Người Giả' }] }, moc: { B: 50 } });
    if (m === 'vagabond.xuat_kho.khoi_dong') return Promise.resolve({ kho: [KX, KN, KL].map(k => ({ name: k, warehouse_name: k })) });
    if (m === 'vagabond.xuat_kho.yeu_cau_cho_chuyen') return Promise.resolve(Array.from({ length: 11 }, (_x, i) => ({ name: 'YC-' + i, set_warehouse: KN, schedule_date: '2026-12-28', so_mon: 2, mot_phan: i === 0 ? 1 : 0 })));
    return Promise.resolve({ dong: [], items: [], mon: {} });
  };
  s.cuoi = m => { for (let i = s.goi.length - 1; i >= 0; i--) if (s.goi[i].m === m) return s.goi[i].a; return null; };
  s.dem = m => s.goi.filter(x => x.m === m).length;
  return s;
}
async function mo(doi, hong) {
  const s = may(doi, hong), a = appMoi(s);
  a.chay('scrMRView("YC-GIA", { key: "Material Transfer" })'); await cho();
  return { s, a, co: q => !!a.tim(q) };
}

(async function () {
  const ra = {};
  let x = await mo();
  const chu = x.a.chu();
  ra.man = { chu: ['Còn thiếu', 'Đã giao', 'Chờ giao', 'Kho xuất đã hết', 'PDC-GIA-1', 'Đang soạn', 'YC-GIA-2', 'Số xin lớn bất thường: 300 Thùng'].filter(c => chu.indexOf(c) < 0),
    nut: ['#vSoan', '#dcKhac', '#dcKhong', '#dcThu'].filter(q => !x.co(q)), nut_cu: chu.indexOf('Đã nhận hàng') >= 0 };
  await x.a.bam('#dcThu'); await cho();
  ra.thu = x.s.cuoi('vagabond.phieu_xin.thu_lai');
  ra.doc_lai = x.s.dem('vagabond.phieu_xin.tinh_trang');
  /* Không ghi lý do thì không gửi. */
  x = await mo();
  x.a.chay('promptSheet = function () { return Promise.resolve(""); }'); await x.a.bam('#dcKhong'); await cho();
  ra.khong_trong = x.s.dem('vagabond.phieu_xin.khong_giao');
  x.a.chay('promptSheet = function () { return Promise.resolve("hết hàng"); }'); await x.a.bam('#dcKhong'); await cho();
  ra.khong = x.s.cuoi('vagabond.phieu_xin.khong_giao');
  /* Chỉ hỏi kho đang có hàng, chỉ xin phần kho đó có. */
  x = await mo();
  x.a.chay('hoiChon = function (t, m, ds) { window.__ds = ds; return Promise.resolve(ds[0].k); }'); await x.a.bam('#dcKhac'); await cho();
  ra.lua_chon = JSON.parse(JSON.stringify(x.a.chay('window.__ds.map(function (c) { return [c.k, c.mo_ta]; })')));
  ra.khac = x.s.cuoi('vagabond.phieu_xin.xin_kho_khac');
  /* Người chỉ xem: không nút nào. Hết món chờ: không còn Soạn hàng. Đọc lỗi: báo, không giả là đủ. */
  x = await mo({ thu_lai: 0, khong_giao: 0, xin_kho_khac: 0 });
  ra.nguoi_xem = ['#dcKhac', '#dcKhong', '#dcThu'].filter(x.co);
  x = await mo({ dong: TT().dong.slice(2), thu_lai: 0, khong_giao: 0, xin_kho_khac: 0 });
  ra.du = x.co('#vSoan');
  x = await mo(null, 1);
  ra.loi = [x.co('#vSoan'), x.a.chu().indexOf('mở lại phiếu') >= 0];
  /* Màn soạn: số điền theo máy chủ, món nghi nhầm hay hết hàng để 0. */
  const t = appMoi(may());
  ra.so_soan = JSON.parse(JSON.stringify(t.chay('[ckSoSoan({ sl: 15, ton: 9, nen_giao: 9 }), ckSoSoan({ sl: 15, ton: 90, nen_giao: 15 }), ckSoSoan({ sl: 300000, ton: 90, nen_giao: 90, nghi: 1 }), ckSoSoan({ sl: 5, ton: 0, nen_giao: 0 })]')));
  /* Phiếu xin mới: nhắc món đang chờ và số xin nhầm đơn vị; bỏ món đã xin thì món khác còn nguyên. */
  const s2 = may(), b = appMoi(s2);
  b.chay('S.draft = { type: "Material Transfer", T: typeOf("Material Transfer"), set_from_warehouse: "' + KX + '", set_warehouse: "' + KN + '", photos: [], note: "", schedule_date: "2026-12-29", items: [' +
    '{ item_code: "A", item_name: "Món A", qty: 3, uom: "Cái", stock_uom: "Cái", cf: 1, uoms: [{ uom: "Cái", cf: 1 }], mua: null },' +
    '{ item_code: "B", item_name: "Món B", qty: 300, uom: "Thùng", stock_uom: "Cái", cf: 1000, uoms: [{ uom: "Cái", cf: 1 }, { uom: "Thùng", cf: 1000 }], mua: null }] }; scrStep3();');
  await cho();
  /* innerHTML của DOM giả giữ chuỗi vẽ lần đầu: khối điền sau đọc từ chính ô đó. */
  const o2 = q => String((b.tim(q) || {}).innerHTML || ''), cho2 = o2('[data-dcxo="0"]'), dv2 = o2('[data-dvm="1"]');
  ra.nhac = [cho2.indexOf('Kho này đã xin món này, đang chờ giao') >= 0, cho2.indexOf('YC-CU') >= 0, dv2.indexOf('đang xin 300 Thùng') >= 0, s2.cuoi('vagabond.phieu_xin.dang_cho').kho_nhan === KN];
  await b.bam('[data-dvmkho="1"]'); await cho();
  ra.doi_dvt = JSON.parse(JSON.stringify(b.chay('[S.draft.items[1].uom, S.draft.items[1].qty, S.draft.items[1].cf]')));
  b.chay('hoiChon = function () { return Promise.resolve("bo"); }');
  b.chay('dcxHoi(S.draft).then(function (v) { window.__v = v; })'); await cho();
  ra.bo = JSON.parse(JSON.stringify(b.chay('[window.__v, S.draft.items.map(function (i) { return i.item_code; })]')));
  /* Màn lập phiếu chuyển: 11 phiếu chờ thì 4 thẻ và bảng chọn có ô tìm đủ 11 phiếu. */
  const s3 = may(), m = appMoi(s3);
  m.chay('ckPhieuMoi("' + KX + '", "' + KN + '", ""); scrXkCkNew()'); await cho();
  const dem = () => m.g.document.body.querySelectorAll('[data-ckyc]').length;
  const truoc = dem(); await m.bam('[data-ckyctim]'); await cho();
  const muc = [].slice.call(m.g.document.querySelectorAll('[data-hc]'));
  const tim = [truoc, muc.length, !!m.g.document.querySelector('#hcTim')];
  m.g.document.querySelectorAll('.x').forEach(function (n) { n.click(); }); await cho();
  m.chay('hoiChon = function (t, mo, ds) { return Promise.resolve(ds[10].k); }'); await m.bam('[data-ckyctim]'); await cho();
  ra.tim = tim.concat([(s3.cuoi('vagabond.xuat_kho.dong_cua_yeu_cau') || {}).name, dem(),
    [].slice.call(m.g.document.body.querySelectorAll('[data-ckyc]')).filter(n => n.getAttribute('aria-pressed') === 'true').map(n => n.getAttribute('data-ckyc'))]);
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });

/* v1186: màn Xuất huỷ, phiếu lưu xong là trừ kho ngay. Nạp nguyên app, máy chủ giả, dữ liệu giả. */
'use strict';
const { appMoi, nghi } = require('./kho_nhan_chuyen_838.js');
const K = 'Kho Giả - GIA';
const cho = async n => { for (let i = 0; i < (n || 6); i++) await nghi(); };
function may(nhap) {
  const s = { goi: [] };
  s.goiHam = function (m, a) {
    s.goi.push({ m, a: JSON.parse(JSON.stringify(a || {})) });
    if (m === 'vagabond.xuat_kho.khoi_dong') return Promise.resolve({ kho: [{ name: K, warehouse_name: K }], ly_do: ['Khác'], duoc_duyet: 0 });
    if (m === 'vagabond.xuat_kho.ds_phieu') return Promise.resolve([{ name: 'P1', docstatus: 1 }].concat(nhap ? [{ name: 'P0', docstatus: 0 }] : []));
    if (m === 'vagabond.xuat_kho.luu_xuat_huy') return Promise.resolve({ ok: 1, name: 'PXD-GIA-1', trang_thai: 'Đã ghi sổ' });
    if (m === 'vagabond.xuat_kho.chi_tiet') return Promise.resolve({ name: 'PXD-GIA-1', docstatus: 1, trang_thai: 'Đã ghi sổ', loai: 'Material Issue', kho_xuat: K, dong: [] });
    return Promise.resolve([]);
  };
  return s;
}
(async function () {
  const ra = {};
  let s = may(0), a = appMoi(s);
  a.chay('scrXkHuyList()'); await cho(); ra.tab_khong_cho = a.chay('XK.tabH');
  s = may(1); a = appMoi(s);
  a.chay('scrXkHuyList()'); await cho(); ra.tab_con_cho = a.chay('XK.tabH');
  a.chay('XK.kho=' + JSON.stringify(K) + ';XK.lyDo="Khác";XK.anh="/files/gia.jpg";XK.ghiChu="";XK.gio=[{ma:"A",ten:"Món A",dvt:"Cái",ton:5,sl:2}];window.__b=[];toast=function(t){window.__b.push(t);};');
  a.chay('scrXkHuyNew()'); await cho();
  ra.nut = a.tim('#vxLuu').textContent;
  ra.chu_cu = /quản lý ghi sổ|bấm Ghi sổ/.test(a.chu());
  a.chay('document.querySelector("#vxKho").value=XK.kho;document.querySelector("#vxLy").value="Khác";');
  a.chay('window.__h=[];confirmSheet=function(t,m,o,d){window.__h.push([t,m,o,!!d]);return Promise.resolve(window.__h.length>1);}');
  const dem = () => s.goi.filter(x => x.m === 'vagabond.xuat_kho.luu_xuat_huy').length;
  await a.bam('#vxLuu'); await cho();
  ra.khong_dong_y = [dem(), !a.tim('#vxLuu').disabled, a.chay('XK.gio.length')];
  await a.bam('#vxLuu'); await cho();
  ra.hoi = JSON.parse(JSON.stringify(a.chay('window.__h[1]')));
  const g = s.goi.filter(x => x.m === 'vagabond.xuat_kho.luu_xuat_huy');
  ra.gui = g[0] && g[0].a; ra.lan = g.length; ra.bao = a.chay('window.__b[window.__b.length-1]'); ra.tab_sau = a.chay('XK.tabH');
  console.log(JSON.stringify(ra));
})().catch(e => { console.error(e && e.stack || e); process.exit(1); });

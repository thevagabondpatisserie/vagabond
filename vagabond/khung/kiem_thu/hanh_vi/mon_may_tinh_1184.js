/* v1184: món máy tính cho bếp nằm sẵn ở màn Lập phiếu điều chuyển. Nạp nguyên app, mở đúng màn, bấm
 * đúng nút, đọc tham số gửi máy chủ giả. Dữ liệu giả. In JSON; ca Python thu_mon_may_tinh_1184.py chốt. */
'use strict';
const { appMoi, nghi } = require('./kho_nhan_chuyen_838.js');
const KX = 'Kho tổng - GIA', B1 = 'Bếp 1 - GIA', B2 = 'Bếp 2 - GIA';
const cho = async n => { for (let i = 0; i < (n || 6); i++) await nghi(); };
const BOT = { ma: 'BOT', ten: 'Bột Giả', dvt: 'Gram', sl: 690, sl_dien: 1000, ton: 5000, nghi: 0, anh: '' };
const RUOU = { ma: 'RUOU', ten: 'Rượu Giả', dvt: 'Mililit', sl: 300, ton: 200, nghi: 0, anh: '' };
const SUA = { ma: 'SUA', ten: 'Sữa Giả', dvt: 'Gram', sl: 40, ton: 90, nghi: 0, anh: '' };

function may(o) {
  o = o || {};
  const s = { goi: [], MT: { [B1]: { dong: [BOT, RUOU], het: ['Vani Giả'] }, [B2]: { dong: [SUA], het: [] } }, giu: null };
  s.goiHam = function (m, a) {
    s.goi.push({ m, a: JSON.parse(JSON.stringify(a || {})) });
    if (m === 'vagabond.xuat_kho.khoi_dong') return Promise.resolve({ kho: [KX, B1, B2].map(k => ({ name: k, warehouse_name: k })) });
    if (m === 'vagabond.chuyen_nhanh.goi_y') return Promise.resolve({ yc_hom_nay: 0, yc_mai: 0, hay_chuyen: 0 });
    if (m === 'vagabond.xuat_kho.yeu_cau_cho_chuyen') return Promise.resolve([{ name: 'YC-MAY', set_warehouse: B1, schedule_date: '2026-12-29', so_mon: 2, mot_phan: 0, may: 1 },
      { name: 'YC-TAY', set_warehouse: B1, schedule_date: '2026-12-29', so_mon: 1, mot_phan: 0, may: 0 }]);
    if (m === 'vagabond.chuyen_nhanh.mon_may_tinh') {
      if (o.hong) return Promise.reject(new Error('mất mạng'));
      const kq = JSON.parse(JSON.stringify(s.MT[a.kho_nhan] || { dong: [], het: [] }));
      if (o.cham) return new Promise(r => { s.giu = () => r(kq); });
      return Promise.resolve(kq);
    }
    if (m === 'vagabond.xuat_kho.dong_cua_yeu_cau') return Promise.resolve({ dong: [BOT] });
    if (m === 'vagabond.xuat_kho.luu_dieu_chuyen') return Promise.resolve({ name: 'PDC-GIA-1', noi: ['YC-MAY'] });
    return Promise.resolve({ dong: [], items: [] });
  };
  s.cuoi = m => { for (let i = s.goi.length - 1; i >= 0; i--) if (s.goi[i].m === m) return s.goi[i].a; return null; };
  return s;
}
const gio = a => JSON.parse(JSON.stringify(a.chay('XK.gio.map(function (d) { return [d.ma, d.sl]; })')));
async function mo(o, ls) {
  const s = may(o), a = appMoi(s, ls || { vgbKhoXuat: KX, vgbKhoNhanCk: B1 });
  a.chay('ckPhieuMoi(null, "", ""); go(scrXkCkNew)'); await cho();
  return { s, a };
}

(async function () {
  const ra = {};
  let { s, a } = await mo();
  ra.san = gio(a);
  const chu = ['#ckdnO', '#ckgioO'].map(q => String(a.tim(q).innerHTML)).join(' ');
  ra.chu = ['Đã điền sẵn 2 món', 'Bếp còn thiếu 690', 'đã hết 1 món', 'Vani Giả', '2 món hệ thống điền sẵn'].filter(c => chu.indexOf(c) < 0);
  ra.the = ['YC-MAY', 'YC-TAY'].map(t => !!a.tim('[data-ckyc="' + t + '"]'));
  ra.nhap = a.chay('sdDangDo()');
  await a.bam('[data-xkm="0"]'); await a.bam('[data-xbo="1"]');
  await a.bam('#vxLuu'); await cho();
  const l = s.cuoi('vagabond.xuat_kho.luu_dieu_chuyen');
  ra.gui = [l.kho_xuat, l.kho_nhan, l.yeu_cau, JSON.parse(l.dong)];
  /* Phiếu kế tiếp: món còn chờ lại nằm sẵn. */
  s.MT[B1] = { dong: [RUOU], het: [] };
  a.chay('ckPhieuMoi(null, "", ""); go(scrXkCkNew)'); await cho();
  ra.ke_tiep = gio(a);
  /* Đổi bếp: món của bếp cũ đi theo bếp cũ, món tự thêm ở lại nên không tự điền đè, có nút. */
  ({ s, a } = await mo());
  a.chay('XK.gio.push({ ma: "TAY", ten: "Món tự thêm", dvt: "Cái", ton: 9, sl: 3 })');
  a.chay('xktSheetTim = function (t, ds, c, f) { f({ value: "' + B2 + '" }); }'); await a.bam('#cknhan'); await cho();
  ra.doi_bep = gio(a); await a.bam('#ckmaylay'); ra.lay = gio(a);
  ({ s, a } = await mo());
  a.chay('xktSheetTim = function (t, ds, c, f) { f({ value: "' + B2 + '" }); }'); await a.bam('#cknhan'); await cho();
  ra.doi_bep_trong = gio(a);
  /* Bỏ các món này: phiếu sau trong ngày không tự điền, bấm nút thì lấy lại; bếp kia không bị ảnh hưởng. */
  ({ s, a } = await mo());
  await a.bam('#ckmaybo'); ra.bo = gio(a);
  a.chay('ckPhieuMoi(null, "", ""); go(scrXkCkNew)'); await cho(); ra.bo_phieu_sau = gio(a);
  await a.bam('#ckmaylay'); ra.lay_lai = gio(a).length;
  /* Bỏ từng món rồi đi chọn hàng quay lại: không tự điền lại. */
  ({ s, a } = await mo());
  await a.bam('[data-xbo="1"]'); await a.bam('[data-xbo="0"]'); a.chay('scrXkCkNew()'); await cho(); ra.quay_lai = gio(a);
  /* Mở từ nút Soạn hàng của phiếu: theo phiếu đó, số nguyên gói. */
  s = may(); a = appMoi(s); a.chay('ckPhieuMoi("' + KX + '", "' + B1 + '", "YC-MAY"); go(scrXkCkNew)'); await cho(8);
  ra.soan = gio(a);
  /* Trả lời muộn khi đã sang màn khác: giỏ của Xuất huỷ không dính. */
  s = may({ cham: 1 }); a = appMoi(s, { vgbKhoXuat: KX, vgbKhoNhanCk: B1 });
  a.chay('ckPhieuMoi(null, "", ""); go(scrXkCkNew)'); await cho();
  a.chay('XK.gio = []; go(scrXkHuyNew)'); await cho(); s.giu(); await cho();
  ra.muon = [gio(a), !!a.tim('#ckgioO')];
  ({ s, a } = await mo({ hong: 1 })); ra.hong = [gio(a), !!a.tim('#vxThem'), !!a.tim('[data-ckyc="YC-MAY"]')];
  ra.lam_moi = JSON.parse(JSON.stringify(a.chay('ckLamMoiMay([{ma:"BOT",sl:1000,slMay:1000,may:1},{ma:"SUA",sl:7,slMay:40,may:1},{ma:"CU",sl:5,slMay:5,may:1},{ma:"GO",sl:6,slMay:5,may:1},{ma:"TAY",sl:3}],' +
    '[{ma:"BOT",sl:200,ton:900},{ma:"SUA",sl:50,ton:90}]).map(function (d) { return [d.ma, d.sl, d.may || 0]; })')));
  ra.sua_giu = JSON.parse(JSON.stringify(a.chay('(function () { var g = [{ma:"BOT",sl:700,slMay:1000,may:1}], r = []; [700, 500, 900].forEach(function (n) { g = ckLamMoiMay(g, [{ma:"BOT",sl:n,ton:5000}]); r.push(g[0].sl); }); return r; })()')));
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { process.stderr.write(String(e && e.stack || e)); process.exit(1); });

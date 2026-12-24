/* v1032 (ảnh anh Việt 24/12/2026): vòng viền ô tìm nằm đúng trên khung bo tròn, và ô tìm trên màn
 * Trợ lý trả lời khách. Dữ liệu bịa, dùng lại của kịch bản 964 (Pancake).
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1032_tim_cai_dat.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh1032
 */
'use strict';
var goc = require('./kich_ban_964_pancake.cjs').filter(function (m) { return m.ten === 'ket-noi-pancake'; })[0];
var hop = require('./kich_ban_729_hop_thu.cjs').filter(function (m) { return m.ten === 'hop-thu'; })[0];
/* Thêm mục Form đặt bánh gửi khách (dữ liệu bịa) vào bản cài đặt của kịch bản gốc. */
var DU = JSON.parse(JSON.stringify(goc.du_lieu));
DU['vagabond.hop_thu_khach.cai_dat'].message.form_khach = { tieu_de: 'Đặt bánh mẫu', loi_dan: '', han_gio: 24, o: {},
  han_ds: [{ gio: 12, ten: '12 giờ' }, { gio: 24, ten: '24 giờ' }, { gio: 72, ten: '3 ngày' }], o_ds: [{ ma: 'nguoi_nhan', ten: 'Người nhận', giai_thich: 'Tên và số người nhận bánh' }] };
goc = Object.assign({}, goc, { du_lieu: DU });
async function mo(t, chu) {
  await goc.mo(t);
  await t.fill('[data-cdtim]', chu);
  await t.waitForTimeout(300);
}
function thay(t) {
  return t.evaluate(function () {
    function hien(n) { return n.getBoundingClientRect().height > 0; }
    var than = document.querySelector('[data-cdthan]');
    return {
      muc: Array.prototype.filter.call(than.querySelectorAll('.sec'), hien).map(function (n) { return n.textContent; }),
      dong: Array.prototype.filter.call(than.querySelectorAll('.hk-g .g > b'), hien).map(function (n) { return n.textContent; }),
      luu: !!than.querySelector('[data-luukn]') && hien(than.querySelector('[data-luukn]')),
      rong: hien(document.querySelector('[data-cdrong]')), ig: than.querySelectorAll('[data-kn=ig_gui]').length
    };
  });
}
module.exports = [
  Object.assign({}, hop, { ten: 'o-tim-chat', mo: async function (t) { await hop.mo(t); await t.click('.hk-tim input'); } }),
  Object.assign({}, goc, { ten: 'cai-dat-dau', kiem: undefined, mo: async function (t) { await goc.mo(t); await t.evaluate(function () { document.querySelector('#hkCd').closest('.vb').scrollTop = 0; }); } }),
  Object.assign({}, goc, { ten: 'cai-dat-instagram', mo: function (t) { return mo(t, 'instagram'); }, kiem: async function (t) {
    var r = await thay(t), loi = [];
    if (r.dong.indexOf('Instagram') < 0 || r.dong.indexOf('Zalo') >= 0) loi.push('tìm instagram ra: ' + r.dong.join(', '));
    if (!r.luu) loi.push('mất nút Lưu kết nối khi đang lọc');
    /* Gạt công tắc Nhận của Instagram: màn vẽ lại, chữ tìm và kết quả lọc phải giữ, Lưu cài đặt vẫn đọc đủ ô. */
    await t.evaluate(function () {
      var b = Array.prototype.filter.call(document.querySelectorAll('[data-kn]'), function (x) { return x.getAttribute('aria-label') === 'Trả lời Instagram từ hệ thống'; })[0];
      window.__truoc = b.getAttribute('aria-checked'); b.click();
    });
    var s = await t.evaluate(function () {
      var b = Array.prototype.filter.call(document.querySelectorAll('[data-kn]'), function (x) { return x.getAttribute('aria-label') === 'Trả lời Instagram từ hệ thống'; })[0];
      return { doi: b.getAttribute('aria-checked') !== window.__truoc, tim: document.querySelector('[data-cdtim]').value, soTay: !!document.querySelector('[data-o=so_tay]') };
    });
    var r2 = await thay(t);
    if (!s.doi || s.tim !== 'instagram' || !s.soTay || JSON.stringify(r2.dong) !== JSON.stringify(r.dong)) loi.push('gạt công tắc xong mất kết quả tìm: ' + JSON.stringify([s, r2.dong]));
    return loi;
  } }),
  Object.assign({}, goc, { ten: 'cai-dat-gio', mo: function (t) { return mo(t, 'gio lam viec'); }, kiem: async function (t) {
    var r = await thay(t); return r.muc.indexOf('Giờ trợ lý làm việc') >= 0 && r.muc.indexOf('Kết nối kênh') < 0 ? [] : ['gõ không dấu ra mục: ' + r.muc.join(', ')];
  } }),
  /* Codex #1007: hạn link nằm trong nút chip, tên mục sổ tay nằm trong ô gõ. Cả hai phải tìm ra. */
  Object.assign({}, goc, { ten: 'cai-dat-han-link', mo: function (t) { return mo(t, '3 ngày'); }, kiem: async function (t) {
    var r = await thay(t), loi = [];
    if (!(await t.evaluate(function () { var c = document.querySelector('[data-fkhan]'); return !!c && c.getBoundingClientRect().height > 0; }))) loi.push('gõ 3 ngày không ra hạn link form: ' + r.muc.join(', '));
    var ten = await t.evaluate(function () {
      var i = document.querySelector('[data-o=gio_den]'), f = document.querySelector('[data-fk=tieu_de]');
      f.value = 'Phiếu bánh mẫu xyz'; var o = document.querySelector('[data-cdtim]'); o.value = 'mau xyz'; o.oninput();
      return f.getBoundingClientRect().height > 0 && i.getBoundingClientRect().height === 0;
    });
    if (!ten) loi.push('chữ trong ô gõ không tìm ra');
    return loi;
  } }),
  Object.assign({}, goc, { ten: 'cai-dat-rong', mo: function (t) { return mo(t, 'khongcogi'); }, kiem: async function (t) {
    var r = await thay(t), loi = r.rong && !r.muc.length ? [] : ['không khớp mà không báo'];
    return loi;
  } })
];

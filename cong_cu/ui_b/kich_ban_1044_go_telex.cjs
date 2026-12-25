/* v1044 (anh Việt 25/12/2026): gõ telex ở ô tìm thì chữ w thành ư rồi gõ tiếp không được, bàn phím giật.
 * Gõ từng chữ bằng bàn phím của trình duyệt trong lúc máy chủ giả trả lời CHẬM, đo trên đúng app_bep.js:
 * ô đang gõ phải là một ô duy nhất từ đầu tới cuối, không mất con trỏ lần nào, đủ chữ, sửa giữa chữ được.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1044_go_telex.cjs --che-do bat --khung 390x844 --ra /tmp/anh1044
 *
 * Chromium không có bộ gõ telex của iPhone: phép đo canh nguyên nhân (ô bị thay), không thay việc thử trên máy thật.
 */
'use strict';

async function moMan(t, tu, tieuDe) {
  await t.fill('.vgbtim', tu);
  await t.waitForSelector('#vgbKQ .hub');
  var ok = await t.evaluate(function (td) {
    var o = Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf(td) >= 0; })[0];
    if (o) o.click();
    return !!o;
  }, tieuDe);
  if (!ok) throw new Error('Ô tìm không ra "' + tieuDe + '"');
  await t.waitForSelector('#vgbBack');
}

/* Máy chủ trả lời sau `ms`, như mạng ở tiệm. */
async function lamCham(t, ms) {
  await t.evaluate(function (ms) {
    var f = window.fetch;
    window.fetch = function () { var a = arguments; return new Promise(function (xong) { setTimeout(xong, ms); }).then(function () { return f.apply(window, a); }); };
  }, ms);
}

function kiemO(chon) {
  return async function (t) {
    await lamCham(t, 300);
    await t.click(chon);
    await t.evaluate(function (c) {
      var o = window.__oGo = document.querySelector(c);
      window.__matTro = 0;
      o.addEventListener('blur', function () { window.__matTro++; });
    }, chon);
    var doc = function () {
      return t.evaluate(function (c) {
        var o = document.querySelector(c);
        return { cung: !!o && o === window.__oGo, chu: o ? o.value : null, tro: document.activeElement === o ? o.selectionStart : -1, mat: window.__matTro };
      }, chon);
    };
    var loi = [];
    /* 140 ms một chữ: có nhịp vẽ lại rơi đúng lúc đang gõ. */
    await t.keyboard.type('whipping cream', { delay: 140 });
    await t.waitForTimeout(1200);
    var a = await doc();
    if (!a.cung) loi.push('ô đang gõ bị thay bằng ô khác');
    if (a.mat) loi.push('mất con trỏ ' + a.mat + ' lần trong lúc gõ');
    if (a.chu !== 'whipping cream') loi.push('gõ "whipping cream" mà ô còn "' + a.chu + '"');
    await t.evaluate(function (c) { var o = document.querySelector(c); o.focus(); o.setSelectionRange(2, 2); }, chon);
    await t.keyboard.type('z');
    await t.waitForTimeout(1200);
    var b = await doc();
    if (b.chu !== 'whzipping cream' || b.tro !== 3) loi.push('sửa giữa chữ: ô "' + b.chu + '", con trỏ ở ' + b.tro + ' (phải là 3)');
    return loi;
  };
}

var HANG = [];
for (var i = 0; i < 60; i++) HANG.push({ name: 'NVLTHU' + i, item_name: (i % 2 ? 'Whipping cream thử ' : 'Bột mì thử ') + i, item_group: 'Nguyên liệu thử', stock_uom: 'g', image: '' });
var DS = {
  Warehouse: [{ name: 'Kho Thử A - TV' }],
  Department: [{ name: 'Bếp thử - TV' }],
  Item: HANG
};

module.exports = [
  { ten: 'v1044-chon-hang-hoa', cho: '.gwrap',
    du_lieu: { 'frappe.client.get_list': function (t) { return { message: DS[t && t.doctype] || [] }; }, 'vagabond.tim_kiem.tim': function (t) { return { message: DS[t && t.doctype] || [] }; } },
    mo: async function (t) {
      await moMan(t, 'yêu cầu mua', 'Yêu cầu mua hàng');
      await t.waitForSelector('#vgbFab, #t1next');
      if (await t.$('#vgbFab')) await t.click('#vgbFab');
      await t.waitForSelector('#t1next');
      for (var a of ['to', 'dept']) {
        await t.click('[data-a="' + a + '"]');
        await t.click('.sh .shi');
        await t.waitForTimeout(200);
      }
      await t.click('#t1next');
      await t.waitForSelector('#pq');
    }, kiem: kiemO('#pq') },
  { ten: 'v1044-khach-hang', cho: '.gwrap', du_lieu: { 'vagabond.khach_hang.ds_khach': { message: { khach: [], dem: {}, tong: 0, ds: [] } }, 'vagabond.khach_hang.ds_hang': { message: [] } },
    mo: async function (t) { await moMan(t, 'tra cứu khách', 'Tra cứu khách hàng'); await t.waitForSelector('#khO'); }, kiem: kiemO('#khO') },
  { ten: 'v1044-van-don', cho: '.gwrap',
    du_lieu: { 'vagabond.van_don.danh_sach': { message: [] }, 'vagabond.van_don.bo_loc': { message: {} }, 'vagabond.van_don.ds_shipper': { message: [] }, 'vagabond.van_don.ds_diem_pickup': { message: [] } },
    mo: async function (t) { await moMan(t, 'vận đơn', 'Vận đơn'); await t.waitForSelector('#vdQ'); }, kiem: kiemO('#vdQ') }
];

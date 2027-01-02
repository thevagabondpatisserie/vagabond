/* Màn Tính tiền hai cột: lưới ô ảnh bên trái, giỏ hàng bên phải (máy tính, iPad ngang); điện thoại giữ bố cục dọc.
 * ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa. Muốn ảnh và tên món thật thì đặt VGB_MON_THU (tệp json) và VGB_ANH_THU.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1283_pos_o_anh.cjs --che-do bat --khung 1440x900 --ra /tmp/anh1283
 */
'use strict';
var fs = require('fs');
function m(ma, ten, nhom, gia) { return { name: ma, item_name: ten, item_group: nhom, standard_rate: gia, image: '' }; }
var MON = process.env.VGB_MON_THU ? JSON.parse(fs.readFileSync(process.env.VGB_MON_THU, 'utf8')) : [
  m('TPM-90001', 'Cà phê mẫu Đá, Đá/Iced', 'Cà phê', 75000), m('TPM-90002', 'Cà phê mẫu, Nóng/Hot', 'Cà phê', 70000), m('TPM-90003', 'Cà phê ủ lạnh mẫu, Đá/Iced', 'Cà phê', 95000),
  m('TPM-90004', 'Trà mẫu tên rất dài để thử xuống ba dòng trong ô, Đá / Iced', 'Trà', 95000), m('TPM-90005', 'Bánh mẫu dâu', 'Bánh lạnh', 150000), m('TPM-90006', 'Bánh mẫu chưa có giá', 'Bánh lạnh', 0)];
function pt(v, lg) { return { v: v, ten: v, lg: lg || '' }; }
var TAI = ['Tiền mặt', 'Chuyển khoản', 'Thẻ - Payoo', 'Thẻ - ShinhanBank', 'OnePay', 'Công nợ', 'Hàng tặng', 'Số dư trả trước'];
var CFG = { message: { quay: [{ ma: 'TCV', quay: 'TCV', ten: 'Trần Cao Vân', ten_ngan: 'TCV', tai_cho: 'Tại chỗ', mang_ve: 'Mang về', nguon: ['GrabFood', 'GreenSM Food', 'BeFood', 'ShopeeFood'],
    nhom_ban: [{ khu: 'B', ban: ['B1', 'B2', 'B3', 'B4', 'B5', 'B6'] }, { khu: 'C', ban: ['C1', 'C2', 'C3', 'C4'] }] }],
  nguon: [{ v: 'Tại chỗ', pt: TAI }, { v: 'Mang về', pt: TAI }, { v: 'GrabFood', lg: '/files/pt-grab.png', pt: ['GrabFood'] }, { v: 'GreenSM Food', lg: '/files/pt-greensm.png', pt: ['GreenSM Food'] }, { v: 'BeFood', lg: '/files/pt-befood.png', pt: ['BeFood'] }, { v: 'ShopeeFood', lg: '/files/pt-shopee4.png', pt: ['ShopeeFood'] }],
  pt: [pt('Tiền mặt', '/files/pt-tienmat.png'), pt('Chuyển khoản', '/files/pt-mb.png'), pt('Thẻ - Payoo', '/files/pt-payoo5.png'), pt('Thẻ - ShinhanBank', '/files/pt-shinhan5.png'), pt('OnePay', '/files/pt-onepay.png'), pt('Công nợ'), pt('Hàng tặng'), pt('Số dư trả trước'), pt('GrabFood', '/files/pt-grab.png')],
  thu_tu_nhom: ['Cà phê', 'Matcha', 'Trà', 'Cacao', 'Bánh nướng', 'Bánh lạnh', 'Bánh khô', 'Ice Cream - Kem'], tien_to: { TCV: 'TCV' }, pt_ck: ['Chuyển khoản'],
  qr_quay: { bin: '970422', bank: 'MB', stk: '0000000000', ten: 'TIEM BANH MAU' } } };
var CON = {}; MON.forEach(function (x, i) { if (/^Bánh (nướng|lạnh)/.test(x.item_group)) CON[x.name] = [6, 0, 12, 3][i % 4]; });
var BILL = { message: { bill: [], tam_cu: [] } };
var RONG = function (t) { return t.evaluate(function () { return innerWidth >= 1000; }); };
async function them(t, ma, k) {
  if (!(await RONG(t))) return;
  await t.evaluate(function (a) {
    var o = Array.prototype.filter.call(document.querySelectorAll('.posx-o'), function (x) { return x.querySelector('.posx-ten').textContent === a[0]; })[0];
    if (!o) throw new Error('không thấy ô ' + a[0]);
    (a[1] ? o.querySelector('[data-k="' + a[1] + '"]') : o).click();
  }, [ma, k || '']);
  await t.waitForTimeout(250);
}
function goc(i) { return MON[i].item_name.replace(/,\s*(Đá|Nóng)\s*\/.*$/, '').replace(/ (Đá|Nóng)$/, ''); }
function man(ten, viec, dsBill) {
  return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.ca_quay.tinh_trang': { message: { dang_mo: null } }, 'vagabond.ban_hang.cau_hinh_ban_hang': CFG, 'vagabond.ban_hang.pos_ds_bill': dsBill || BILL,
    'vagabond.kiem_kho.con_lai': { message: CON }, 'vagabond.khuyen_mai.ds_combo': { message: { combo: [] } }, 'vagabond.anh_nho.ds': { message: {} },
    'vagabond.cong_no.tim_khach': { message: { khach: [{ name: 'KH-MAU-1', customer_name: 'Khách mẫu', mobile_no: '0900000001' }] } },
    'vagabond.khuyen_mai.xem_truoc': function () { var g = MON[0].standard_rate; return { message: { ap: [{ ma: 'CT-MAU', ten: 'Quà mẫu', voucher: 'QUA-MAU', giam: g }], tong_giam: g, giam: g } }; },
    'vagabond.qua_qr.qua_cho_quay': { message: { ma: 'QUA-MAU', ten: 'Quà mẫu', mon: [{ item_code: MON[0].name, qty: 1, rate: MON[0].standard_rate }] } },
    'frappe.client.get_list': function (than) { return than.doctype === 'Item' ? { message: MON } : { message: [] }; } },
  mo: async function (t) {
    await t.click('.gt[data-nhom="TN"]'); await t.waitForSelector('[data-go="POS"]'); await t.click('[data-go="POS"]'); await t.waitForTimeout(500);
    if (!(await t.$('#posLuu'))) await t.click('text=Trần Cao Vân');
    await t.waitForSelector('#posLuu', { timeout: 8000 }); await t.waitForTimeout(500);
    if (viec) await viec(t);
    await t.waitForTimeout(900);
  }, kiem: async function (t) {
    return t.evaluate(function () {
      var loi = [], phai = document.querySelector('.posx-phai');
      if (document.documentElement.scrollWidth > innerWidth) loi.push('tràn ngang');
      if (innerWidth >= 1000 && !phai) loi.push('máy rộng mà không ra hai cột');
      if (innerWidth < 1000 && phai) loi.push('máy hẹp lại ra hai cột');
      if (phai) {
        var r = document.getElementById('posLuu').getBoundingClientRect();
        if (r.bottom > innerHeight) loi.push('nút Thu tiền nằm ngoài màn');
        document.querySelectorAll('.posx button').forEach(function (o) { var k = o.getBoundingClientRect(); if (k.height && k.height < 43.5) loi.push((o.id || o.textContent.slice(0, 20)) + ' cao ' + k.height); });
        document.querySelectorAll('.posx *').forEach(function (o) { if (!o.children.length && o.textContent.trim() && o.getBoundingClientRect().height && parseFloat(getComputedStyle(o).fontSize) < 13) loi.push('chữ nhỏ ' + getComputedStyle(o).fontSize + ': ' + o.textContent.slice(0, 24)); });
        document.querySelectorAll('.posx-nh,.posx-gia').forEach(function (o) { if (o.scrollWidth > o.clientWidth + 1) loi.push('chữ tràn ô: ' + o.textContent.slice(0, 24)); });
      }
      return loi;
    });
  } };
}
async function gio(t) {
  await them(t, goc(0), 'da'); await them(t, goc(0), 'da'); await them(t, goc(0), 'nong');
  await them(t, goc(MON.length - 2), ''); 
}
function nhom(n) { return async function (t) { if (await RONG(t)) { await t.click('.posx-n[data-nh="' + n + '"]'); await t.waitForTimeout(300); } }; }
/* v1372: cửa màn Tính tiền. cau: câu máy chủ trả; hết ca thì có nút đổi người. */
function cua(ten, tra) {
  var x = man(ten);
  x.du_lieu['vagabond.cua_tinh_tien.hoi'] = { message: tra };
  x.mo = async function (t) {
    await t.click('.gt[data-nhom="TN"]'); await t.waitForSelector('[data-go="POS"]'); await t.click('[data-go="POS"]'); await t.waitForTimeout(500);
    if (!(await t.$('[data-poscua]'))) await t.click('text=Trần Cao Vân');
    await t.waitForSelector('[data-poscua]', { timeout: 8000 }); await t.waitForTimeout(300);
  };
  x.kiem = async function (t) {
    return t.evaluate(function () {
      var loi = [], n = document.getElementById('posCuaRa');
      if (document.documentElement.scrollWidth > innerWidth) loi.push('tràn ngang');
      if (document.getElementById('posLuu')) loi.push('còn nút thu tiền');
      if (n && n.getBoundingClientRect().height < 44) loi.push('nút đổi người thấp hơn 44');
      return loi;
    });
  };
  return x;
}
module.exports = [
  cua('1369-1-het-ca', { duoc: 0, xem: 0, het_ca: 1, cau: 'Bạn đã chấm Ra ca nên lượt đăng nhập này hết quyền tính tiền. Người đứng quầy đăng nhập bằng tài khoản của mình.' }),
  cua('1369-2-khong-quyen', { duoc: 0, xem: 0, het_ca: 0, cau: 'Chỉ thu ngân và quản lý cửa hàng được tính tiền ở quầy. Ca không có thu ngân thì báo quản lý cửa hàng đứng quầy.' }),
  man('1283-1-trong'),
  man('1283-2-gio', gio),
  man('1283-11-mo-rong', async function (t) { await gio(t); if (await RONG(t)) await t.click('#posxTo'); }),
  man('1283-3-chuyen-khoan', async function (t) { await gio(t); if (await RONG(t)) { await t.click('[data-pt="Chuyển khoản"]'); } }),
  man('1283-4-ban', async function (t) { if (await RONG(t)) await t.click('#posxBan'); }),
  man('1283-5-banh', async function (t) { await gio(t); await nhom('Bánh lạnh')(t); }),
  man('1283-6-dau-cot', async function (t) {
    await gio(t); if (!(await RONG(t))) return;
    await t.click('#posxBan'); await t.click('.posx-shban [data-ban="B3"]'); await t.waitForTimeout(300);
    await t.$eval('.posx-cuon', function (o) { o.scrollTop = 0; });
  }),
  man('1283-7-khach', async function (t) { await gio(t); if (await RONG(t)) await t.click('#posxKhach'); }),
  man('1283-9-tach-ly', async function (t) {
    if (!(await RONG(t))) return;
    await gio(t); await t.click('.posx [data-tach]'); await t.waitForTimeout(500);
    await t.fill('.sh textarea, .sh input', 'Ít đá'); await t.click('.sh .x'); await t.waitForTimeout(400);
    await them(t, goc(0), 'da');
    var d = await t.$$eval('.posx .posmon', function (ds) { return ds.map(function (x) { return x.getAttribute('data-mon') + ':' + x.querySelector('.pm-dem b').textContent + (x.textContent.indexOf('Ít đá') >= 0 ? ':dặn' : ''); }); });
    console.log('TÁCH LY ' + JSON.stringify(d));
    if (d.filter(function (x) { return x.indexOf(MON[0].name + ':2') === 0; }).length !== 1 || d.filter(function (x) { return x === MON[0].name + ':1:dặn'; }).length !== 1) throw new Error('tách ly sai dòng');
  }),
  man('1283-10-qua-vi', async function (t) {
    if (!(await RONG(t))) return;
    await them(t, goc(0), 'da'); await them(t, goc(0), 'da');
    /* Gắn khách theo số điện thoại (số bịa), máy chủ giả báo khách có quà: quà ra dòng riêng, chọn lại món không cộng vào dòng quà. */
    await t.click('#posxKhach'); await t.fill('#posSdt', '0900000001'); await t.$eval('#posSdt', function (o) { o.dispatchEvent(new Event('change', { bubbles: true })); }); await t.waitForTimeout(1500);
    await t.waitForTimeout(900);
    await t.waitForTimeout(400); await them(t, goc(0), 'da');
    var d = await t.$$eval('.posx .posmon', function (ds) { return ds.map(function (x) { return x.getAttribute('data-mon') + ':' + x.querySelector('.pm-dem b').textContent + (x.textContent.indexOf('Quà trong ví') >= 0 ? ':quà' : ''); }); });
    console.log('QUÀ VÍ ' + JSON.stringify(d));
    if (d.join() !== MON[0].name + ':3,' + MON[0].name + ':1:quà') throw new Error('quà trong ví sai dòng');
  }),
  man('1283-8-dang-go', async function (t) {
    if (!(await RONG(t))) return;
    await gio(t);
    await t.click('#posxTim'); await t.keyboard.type('ca phe');
    /* Màn tự vẽ lại lúc đang gõ (tiền về, tải lại): ô tìm không được rời trang, không mất con trỏ. */
    var kq = await t.evaluate(async function () {
      var o = document.getElementById('posxTim'), mat = 0, luoi = document.querySelector('.posx-luoi');
      o.addEventListener('blur', function () { mat++; }); luoi.scrollTop = 40; var cuon = luoi.scrollTop;
      var roi = 0, mo = new MutationObserver(function (ds) { ds.forEach(function (d) { Array.prototype.forEach.call(d.removedNodes, function (n) { if (n === o || (n.contains && n.contains(o))) roi++; }); }); });
      mo.observe(document.body, { childList: true, subtree: true });
      document.getElementById('vgbTai').onclick(); await new Promise(function (r) { setTimeout(r, 700); }); document.getElementById('vgbTai').onclick(); await new Promise(function (r) { setTimeout(r, 700); });
      mo.disconnect();
      return { mat: mat, roi: roi, cung: document.getElementById('posxTim') === o && document.activeElement === o, luoi: document.querySelector('.posx-luoi') === luoi && luoi.scrollTop === cuon, mot: document.querySelectorAll('.posx-trai').length };
    });
    await t.keyboard.type(' mau'); await t.waitForTimeout(150);
    var sau = await t.evaluate(function () {
      var r = { chu: document.getElementById('posxTim').value, o: document.querySelectorAll('.posx-o').length, nhom: document.querySelectorAll('.posx-n').length };
      document.getElementById('posxXoa').click(); r.xoa = document.getElementById('posxTim').value + document.querySelectorAll('.posx-o').length; return r;
    });
    var dat = !kq.mat && !kq.roi && kq.cung && kq.luoi && kq.mot === 1 && sau.chu === 'ca phe mau' && sau.nhom > 1 && +sau.xoa > sau.o;
    console.log('ĐANG GÕ ' + (dat ? 'ĐẠT ' : 'HỎNG ') + JSON.stringify([kq, sau]));
    if (!dat) throw new Error('ô tìm bị thay khi đang gõ');
  })
];

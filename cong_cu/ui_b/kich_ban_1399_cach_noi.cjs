/* v1399: mục Cách nói với khách trong màn Trợ lý trả lời khách. Dữ liệu bịa, dùng lại kịch bản 964.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1399_cach_noi.cjs --che-do bat --khung 390x844 --ra /tmp/anh1399
 */
'use strict';
var goc = require('./kich_ban_964_pancake.cjs').filter(function (m) { return m.ten === 'ket-noi-pancake'; })[0];
var DU = JSON.parse(JSON.stringify(goc.du_lieu)), P = 'vagabond.cach_noi.';
DU['vagabond.hop_thu_khach.cai_dat'].message.tl_tu_lieu_moi = 1;
var Y = ['Nói mở, không phủ định cụt. Nói lo cho khách, nói "chưa" kèm lý do thật, rồi để khách tự chọn.',
  'Nhắc đúng điều khách kể. Khách nói dịp, người nhận, khẩu vị thì câu trả lời bám vào đó.\n- "Dạ tiệc mừng thọ thì <bánh> rất hợp ạ. Quý khách nhận bánh ngày nào ạ?"',
  'Chọn giúp, không đổ cả danh sách. Khách phân vân thì đưa hai mẫu khác nhau rõ.', 'Khách chê giá cao: đồng cảm, nói thật nguyên liệu làm nên giá.'];
function d(tl, goc_) {
  return { y: Y.map(function (c, i) { return { ma: 'm' + i, chu: c, ten: c.split(/[.:\n]/)[0] }; }), ban: goc_ ? '' : 'b2', goc: goc_ ? 1 : 0, luc: goc_ ? '' : '2027-01-02 10:45:00', nguoi: goc_ ? '' : 'Quản lý Thử',
    tai_lieu: tl, duoc_sua: 1, dai_y: 1200 };
}
var TL = [{ ten: 't1', tep: 'Chăm khách cao cấp, bài 3', trang_thai: 'Chờ duyệt', luc: '2027-01-02 10:50:00', ghi_chu: '', loi: '', y: [
  { ma: 'a', chu: 'Khách chê giá cao: nghe khách nói hết, nhắc lại điều khách lo rồi mới nói về nguyên liệu.\n- "Dạ em hiểu Quý khách đang cân nhắc ạ. <Nguyên liệu thật của bánh> ạ."', ly_do: 'Khách thấy được lắng nghe trước khi nghe giải thích.', thay: 'm3', thay_ten: 'Khách chê giá cao' },
  { ma: 'b', chu: 'Khách quen quay lại: nhắc món từng đặt để khách khỏi kể lại.', ly_do: 'Đỡ cho khách một lượt nhắn.', thay: '', thay_ten: '' }] },
  { ten: 't2', tep: 'Cẩm nang tư vấn', trang_thai: 'Đang đọc', luc: '2027-01-02 10:52:00', ghi_chu: '', loi: '', y: [] },
  { ten: 't3', tep: 'Bài giảng cũ', trang_thai: 'Lỗi', luc: '2027-01-02 09:12:00', ghi_chu: '', loi: 'Máy chưa đọc xong tài liệu. Tải lại, vẫn lỗi thì báo quản trị.', y: [] }];
var LS = [{ ten: 'b2', luc: '2027-01-02 10:45:00', nguoi: 'Quản lý Thử', ghi_chu: 'Sửa: Khách chê giá cao', y: Y, dang: 1 },
  { ten: 'b1', luc: '2027-01-02 10:31:00', nguoi: 'Giám đốc Thử', ghi_chu: 'Thêm: Chọn giúp, không đổ cả danh sách', y: Y.slice(0, 3), dang: 0 },
  { ten: 'goc', luc: '', nguoi: '', ghi_chu: 'Bản gốc đi kèm app', y: Y.slice(0, 2), dang: 0 }];
function man(ten, tl, viec, kiem, goc_) {
  var dl = Object.assign({}, DU); dl[P + 'xem'] = { message: d(tl, goc_) }; dl[P + 'lich_su'] = { message: LS };
  dl[P + 'luu'] = { message: Object.assign(d([]), { doi: 1, nhac: '' }) }; dl[P + 'xu_ly'] = { message: d([]) };
  return Object.assign({}, goc, { ten: ten, du_lieu: dl, kiem: kiem, mo: async function (t) {
    await goc.mo(t); await t.waitForSelector('[data-cnmo]');
    await t.evaluate(function () { document.querySelector('[data-cachnoi]').previousElementSibling.scrollIntoView({ block: 'start' }); document.querySelector('#hkCd').closest('.vb').scrollTop -= 150; });
    if (viec) await viec(t);
    await t.waitForTimeout(400);
  } });
}
/* Gói gửi đi của lần bấm: ghi lại fetch để đối chiếu đúng bản, đúng mã, không mất ý nào. */
async function nghe(t) { await t.evaluate(function () { window.__g = []; var f = window.fetch; window.fetch = function (u, o) { if (String(u).indexOf('cach_noi.') > 0) window.__g.push([String(u), String((o || {}).body || '')]); return f.apply(this, arguments); }; }); }
function goi(t, ham) { return t.evaluate(function (h) { var x = window.__g.filter(function (g) { return g[0].indexOf(h) > 0; }); return x.length ? x[x.length - 1][1] : ''; }, ham); }
function doc(s) { try { return JSON.parse(s); } catch (e) { var r = {}; new URLSearchParams(s).forEach(function (v, k) { r[k] = v; }); return r; } }
module.exports = [
  man('dong', [], null, null, 1),
  man('mo', [], function (t) { return t.click('[data-cnmo]'); }),
  man('cho-duyet', TL),
  man('sua-mo', [], async function (t) { await t.click('[data-cnmo]'); await t.click('[data-cni="1"]'); }),
  man('sua', [], async function (t) { await t.click('[data-cnmo]'); await t.click('[data-cni="1"]'); }, async function (t) {
    await nghe(t); await t.fill('[data-cnchu]', 'Nhắc đúng điều khách kể, bản sửa.'); await t.click('[data-cnluu]'); await t.waitForTimeout(4200);
    var g = doc(await goi(t, 'luu')), y = JSON.parse(g.y || '[]');
    return g.ban === 'b2' && y.length === 4 && y[1].ma === 'm1' && y[1].chu === 'Nhắc đúng điều khách kể, bản sửa.' && y[0].chu === Y[0] && !(await t.$('.sh')) ? [] : ['gói lưu sai: ' + JSON.stringify(g)];
  }),
  man('sua-y-tai-lieu', TL, async function (t) { await t.click('[data-cny="b"] [data-cns]'); }, async function (t) {
    await nghe(t); await t.fill('[data-cnchu]', 'Khách quen: nhắc món từng đặt.'); await t.click('[data-cnluu]'); await t.waitForTimeout(4200);
    var g = doc(await goi(t, 'xu_ly'));
    return g.ten === 't1' && g.ma === 'b' && g.viec === 'duyet' && g.chu === 'Khách quen: nhắc món từng đặt.' && g.ban === 'b2' ? [] : ['gói duyệt sai: ' + JSON.stringify(g)];
  }),
  man('lich-su', [], async function (t) { await t.click('[data-cnls]'); await t.waitForSelector('[data-cnl]'); await t.click('[data-cnl="1"]'); })
];

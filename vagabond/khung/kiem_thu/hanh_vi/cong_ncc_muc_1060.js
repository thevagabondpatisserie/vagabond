/* v1060: các mục Đơn mua hàng, Thanh toán, Lịch nghỉ, quà của Cổng nhà cung cấp, và khối trả lời trên màn Đơn mua hàng. Chạy thật mã trang. Dữ liệu giả. */
'use strict';
const vm = require('vm'), assert = require('assert');
const { doc, nghi, MA, trang } = require('./trang_ncc');
const MON = (them) => Object.assign({ dong: 'd1', ten: 'Bơ <i>lạt', hang: '', dan: '<u>dặn', sl: 1500, nhan: 0, con: 1500, dvt: 'Gram', gia: 200, tien: 300000 }, them);
const DON = (them) => Object.assign({ name: 'DMH-1', ngay: '2026-12-20', hen_goc: '2026-12-28', hen: '2026-12-28', tong: 300000, tien_te: 'VND', nhan: 0, mon: [MON(), MON({ dong: 'd2', ten: 'Sữa', con: 0, nhan: 1500 })], dau: 'D1', nhom: 'cho', tra_loi: null, da_doi: 0 }, them);
const TL = (them) => Object.assign({ ma: 'T1', loai: 'Ngày giao khác', ngay: '2026-12-30', mon: [], cau: 'Xin giao ngày 30/12/2026', ghi_chu: '<b>trễ', ten_nguoi: '<s>Lan', luc: '2026-12-25 10:00', trang_thai: 'Chờ Thu mua', phan_hoi: '' }, them);
const body = (g) => JSON.parse(g[1].body);

(async () => {
  let ds = [DON(), DON({ name: 'DMH-2', nhom: 'giao', nhan: 50, tra_loi: TL({ loai: 'Nhận đơn', trang_thai: 'Đã nhận' }) }), DON({ name: 'DMH-3', nhom: 'huy' })], kq = null, t;
  const may = (ten) => ten === 'don' ? { ok: 1, ds, het: 1, hom_nay: '2026-12-25', xa_nhat: '2027-02-23' } : ten === 'tra_loi' ? kq : ten === 'dang_xuat' ? { ok: 1 } : {};
  t = trang(may, '', { tong: { cho: 1, qua: { ma: 'VGB<X', gia_tri: 100000, han: '2027-02-23', tt: 'con' } } }); await nghi();
  assert(t.hop.location.hash === '#don-mua-hang' && t.goi[0][0] === 'don', 'có đơn chờ nhận thì mở mục Đơn mua hàng');
  assert(t.goi.every((g) => !g[2].includes('abcdef') && g[1].credentials === 'omit') && t.goi[0][2].includes('.cong_ncc_muc.don'), 'mã phiên không nằm trên đường gọi');
  assert(t.dsMuc.includes('DMH-1') && !t.dsMuc.includes('DMH-2') && !t.dsMuc.includes('<i>lạt'), 'mặc định là nhóm chờ nhận, thoát ký tự');
  assert(t.html.includes('VGB&lt;X') && t.html.includes('100.000'), 'có quà thì hiện mã');
  t.bam('data-nhom', ''); assert(t.dsMuc.includes('DMH-3') && t.dsMuc.includes('Đã giao một phần') && t.dsMuc.includes('Đã huỷ'), 'tất cả');
  t.bam('data-don', 'DMH-1');
  assert(!/<i>lạt|<u>dặn/.test(t.html) && t.html.includes('1.500 Gram') && t.html.includes('Nhận đơn, giao ngày 28/12/2026'), 'chi tiết đơn');
  t.gui('dnhan'); await nghi(); assert(!t.goi.some((g) => g[0] === 'tra_loi') && t.html.includes('Ghi họ tên'), 'thiếu tên thì chưa gửi');
  kq = { ok: 1, don: DON({ nhom: 'giao', tra_loi: TL({ loai: 'Nhận đơn', trang_thai: 'Đã nhận', cau: 'Đã nhận đơn' }) }) };
  t.go('ten', 'Người Mẫu'); t.gui('dnhan'); t.gui('dnhan'); await nghi();
  let g = t.goi.filter((x) => x[0] === 'tra_loi');
  assert.strictEqual(g.length, 1, 'bấm hai lần gửi một');
  assert.deepStrictEqual(body(g[0]), { ma: MA, ten_nguoi: 'Người Mẫu', don: 'DMH-1', dau: 'D1', loai: 'nhan', ghi_chu: '' });
  assert(t.html.includes('Cảm ơn quý công ty') && !t.html.includes('Nhận đơn, giao ngày') && !t.html.includes('đơn chờ nhận">') && !/<b>trễ|<s>Lan/.test(t.html), 'nhận xong: hết nút, hết số đếm');
  assert.strictEqual(t.luu.vgb_ncc_ten, 'Người Mẫu', 'nhớ tên cho lần sau');
  /* thiếu món: số kiểu Việt Nam */
  t.bam('data-mo', 'thieu'); assert(t.html.includes('data-o="sl0"') && !t.html.includes('data-o="sl1"') && t.html.includes('value="Người Mẫu"'), 'món đã giao đủ thì không hỏi');
  t.gui('dthieu'); await nghi(); assert(t.html.includes('ít nhất một món') && t.goi.filter((x) => x[0] === 'tra_loi').length === 1, 'chưa ghi món nào');
  t.go('sl0', 'nhiều'); t.gui('dthieu'); await nghi(); assert(t.html.includes('chưa đúng') && t.html.includes('value="nhiều"'), 'số sai thì hỏi lại, giữ chữ');
  for (const [go, ra] of [['1.200', 1200], ['0', 0], ['1,5', 1.5], ['1.5', 1.5]]) {
    kq = { ok: 0, ly_do: 'sai', cau: 'thử' }; t.go('sl0', go); t.gui('dthieu'); await nghi();
    g = t.goi.filter((x) => x[0] === 'tra_loi'); assert.deepStrictEqual(JSON.parse(body(g[g.length - 1]).mon), [{ dong: 'd1', co: ra }], go);
  }
  kq = { ok: 0, ly_do: 'don_doi', don: DON({ dau: 'D2', da_doi: 1 }) }; t.gui('dthieu'); await nghi();
  assert(t.html.includes('vừa sửa đơn này') && !t.html.includes('data-form="dthieu"'), 'đơn đổi giữa chừng thì xem lại');
  t.bam('data-mo', 'ngay'); assert(t.html.includes('min="2026-12-25"') && t.html.includes('max="2027-02-23"'));
  t.go('dngay', '2026-12-30'); kq = { ok: 1, don: DON({ dau: 'D2', nhom: 'giao', tra_loi: TL() }) }; t.gui('dngay'); await nghi();
  g = t.goi.filter((x) => x[0] === 'tra_loi'); assert.strictEqual(body(g[g.length - 1]).dau, 'D2'); assert(t.html.includes('Chờ The Vagabond trả lời'));
  /* trả lời muộn khi đã sang mục khác */
  let mo; const goc = t.hop.fetch; t.hop.fetch = (u, x) => u.includes('tra_loi') ? new Promise((r) => { mo = () => r({ ok: true, status: 200, json: async () => ({ message: { ok: 0, ly_do: 'sai', cau: 'LỖI MUỘN' } }) }); }) : goc(u, x);
  t.bam('data-mo', 'ngay'); t.go('dngay', '2026-12-31'); t.gui('dngay'); await nghi(); t.bam('data-muc', 'lich'); mo(); await nghi();
  assert(!t.html.includes('LỖI MUỘN') && t.html.includes('Lịch nghỉ của quý công ty') && !t.html.includes(' disabled'), 'trả lời muộn không đè mục khác');
  /* đăng xuất: máy chủ xoá phiên, máy này quên mã */
  t.hop.fetch = goc; t.bam('data-thoat'); await nghi();
  assert(t.goi.some((x) => x[0] === 'dang_xuat' && body(x).ma === MA) && t.luu.vgb_ncc === '[]' && t.html.includes('data-form="vao"') && !t.html.includes('DMH-1'), 'đăng xuất');

  /* link của công ty B khi máy chỉ đăng nhập công ty A: không mở A thay cho B */
  t = trang(may, '#bbbbbb9999.BBX'); await nghi();
  assert(t.goi.length === 0 && t.moTong.length === 0 && t.html.includes('data-form="vao"'), 'link công ty khác thì phải đăng nhập');
  const HAI = [{ ma: MA, cong: 'abcdef1234', ten: 'A', cong_ty: 'X' }, { ma: 'bbbbbb9999-' + 'b'.repeat(40), cong: 'bbbbbb9999', ten: 'B', cong_ty: 'X' }];
  t = trang(() => ({ ok: 1, ten: 'B', bb: null, ds: [] }), '#bbbbbb9999.BBX', { kho: HAI }); await nghi();
  assert(t.moTong[0].ma === HAI[1].ma && body(t.goi[0]).ma === HAI[1].ma && t.html.includes('Chưa có kỳ đối chiếu nào'), 'link mở đúng phiên của công ty đó');
  t = trang(may, '', { kho: HAI }); await nghi(); assert(t.moTong.length === 0 && t.html.includes('data-chon="1"'), 'nhiều công ty thì hỏi, không tự chọn');
  /* đổi công ty lúc chờ mạng: phiên A chết muộn không đá phiên B ra */
  let chetA; t = trang((ten, d) => d.ma === MA ? new Promise(() => {}) : { ok: 1, ds, het: 1 }, '', { kho: HAI, tong: { cho: 1 } }); await nghi();
  const g2 = t.hop.fetch; t.hop.fetch = (u, x) => x.body.includes(MA) && u.endsWith('.don') ? new Promise((r) => { chetA = () => r({ ok: true, status: 200, json: async () => ({ message: { ok: 0, ly_do: 'link_sai' } }) }); }) : g2(u, x);
  t.bam('data-chon', '0'); await nghi(); t.bam('data-doicty'); t.bam('data-chon', '1'); await nghi(); chetA(); await nghi();
  assert(t.dsMuc.includes('DMH-1') && !t.html.includes('data-form="vao"'), 'phiên cũ hết hạn không đóng phiên đang xem');
  /* trình duyệt chặn lưu */
  t = trang((ten) => ten === 'vao' ? { ok: 1, ds: [HAI[0]] } : ten === 'gui_ma_vao' ? { ok: 1 } : may(ten), '', { chanLuu: 1, tong: { cho: 1 } }); await nghi();
  t.go('em', 'a@example.com'); t.gui('vao'); await nghi(); t.go('vm', '123456'); t.gui('vaoma'); await nghi(); assert(t.dsMuc.includes('DMH-1'), 'chặn lưu vẫn dùng được');

  /* thanh toán */
  const HD = (x) => Object.assign({ so_hd: '<b>12', ma: 'HDM-1', ngay: '2026-11-01', tong: 5000000, con: 2000000, tien_te: 'VND', tra_hang: 0, tt: 'mot_phan', tra: [{ ngay: '2026-11-20', tien: 3000000, loai: 'Thanh toán' }] }, x);
  t = trang(() => ({ ok: 1, luc: '2026-12-25 10:00', het: 1, tong: [{ tien_te: 'VND', con: 1500000, hoa_don: 2000000, khac: -500000 }], ds: [HD(), HD({ so_hd: '99', con: 0, tt: 'xong' })] }), '#thanh-toan'); await nghi();
  assert(t.goi[0][0] === 'thanh_toan' && t.html.includes('1.500.000') && t.html.includes('-500.000') && t.html.includes('Cập nhật từ sổ lúc 10:00'), 'tổng');
  assert(t.dsMuc.includes('&lt;b&gt;12') && t.dsMuc.includes('ngày 20/11/2026') && !t.dsMuc.includes('số 99'), 'mặc định hoá đơn chưa trả xong');
  t.bam('data-nhom', 'xong'); assert(t.dsMuc.includes('số 99') && t.dsMuc.includes('Đã trả đủ'));
  /* lịch nghỉ */
  t = trang((ten, d) => ({ ok: 1, lich: d.tu ? { tu: d.tu, den: d.den, chot: d.chot, ghi: d.ghi, nguoi: d.ten_nguoi, luc: '2026-12-25 10:00' } : null }), '#lich-nghi'); await nghi();
  t.go('ten', 'Người Mẫu'); t.gui('lich'); await nghi(); assert(t.goi.length === 0 && t.html.includes('Chọn đủ ngày'), 'để trống không phải là xoá lịch');
  t.go('tu', '2027-02-03'); t.go('den', '2027-02-14'); t.gui('lich'); await nghi(); assert(t.html.includes('Đã báo nghỉ từ 03/02/2027 đến hết 14/02/2027') && t.html.includes('data-xoalich'));
  t.bam('data-xoalich'); await nghi(); assert(!t.html.includes('Đã báo nghỉ từ'), 'xoá');
  t = trang(() => ({ ok: 1, ds: [], het: 1 }), '#don-mua-hang', { tong: { qua: { thieu_mst: 1, gia_tri: 100000 } } }); await nghi();
  assert(t.html.includes('chưa có mã số thuế') && t.html.includes('Chưa có đơn mua hàng nào'));

  /* màn Đơn mua hàng của Thu mua */
  const s = doc('public/js/bep/16-mua-hang.js'), goi = [], tin = []; let ly = null;
  const g3 = { h: (x) => String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;'), ngayNgan: String, busy() {}, toast: (x) => tin.push(x), errMsg: (e) => e.message, confirmSheet: async () => true, promptSheet: async () => ly, api: async (m, a) => goi.push([m, a]) };
  vm.createContext(g3); vm.runInContext(s.match(/function dcLuc.*\n/)[0] + s.slice(s.indexOf('var NTL_MAU'), s.indexOf('async function scrDonMua() {')), g3);
  const d = { ncc_tra_loi: TL(), ncc_nghi: { tu: '2027-02-03', den: '2027-02-14', chot: '', ghi: '<i>x' } }, bam = (k) => ({ target: { closest: () => ({ hasAttribute: (a) => a === k }) } });
  let k = g3.ntlKhoi(d); assert(k.includes('data-ntlok="T1"') && k.includes('2027-02-03') && !/<b>trễ|<s>Lan|<i>x/.test(k));
  /* nhiều món thiếu, ghi chú dài: đầu khối chỉ đếm số, phần dài nằm dưới hàng nút và phải bấm mới mở */
  const nhieu = Array.from({ length: 12 }, (_, i) => ({ ten: 'Món ' + i })), dai = g3.ntlKhoi({ ncc_tra_loi: TL({ loai: 'Thiếu món', mon: nhieu, cau: nhieu.map((x) => x.ten + ': hết hàng').join('; '), ghi_chu: 'dài '.repeat(100) }), ncc_nghi: { tu: 'a', den: 'b', ghi: 'x'.repeat(200) } });
  const truocNut = dai.slice(0, dai.indexOf('data-ntlkhong')); assert(truocNut.includes('Thiếu 12 món') && !truocNut.includes('Món 11') && !truocNut.includes('dài dài'), 'phần đọc không đẩy nút xuống');
  assert(dai.indexOf('<details') > dai.indexOf('data-ntlok') && dai.includes('Món 11: hết hàng') && dai.includes('Xem 12 món thiếu và ghi chú') && dai.split('<details').length === 3, 'mở ra đọc đủ');
  assert(!g3.ntlKhoi({ ncc_tra_loi: TL({ trang_thai: 'Đã đồng ý' }) }).includes('data-ntlok') && g3.ntlKhoi({}) === '');
  assert(await g3.ntlBam(bam('data-ntlkhong'), d) === false && goi.length === 0, 'bỏ hộp lý do thì không gửi');
  ly = ' '; assert(await g3.ntlBam(bam('data-ntlkhong'), d) === false && goi.length === 0 && tin.length === 1, 'không đồng ý phải có lý do');
  assert(await g3.ntlBam(bam('data-ntlok'), d) === true); assert.deepStrictEqual({ ...goi[0][1] }, { ma: 'T1', dong_y: 1, phan_hoi: '' });
  console.log('XONG');
})().catch((e) => { console.error(e.stack || e); process.exit(1); });

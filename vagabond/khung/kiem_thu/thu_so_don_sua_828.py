"""v828 Quản lý đơn hàng đặt trước: chi tiết đơn kiểu A, sửa ngay trên màn (anh Việt 15/12/2026).

Chỉ đơn chat lên thẳng ERP (có phiếu đặt) sửa được, qua đúng đường Sửa đơn của Chat tư vấn
(sua_don.mo_sua_don, xem_sua, cap_nhat_don). Đơn Pancake sửa trên Pancake POS; nguồn khác chỉ xem.

Mã của màn chạy thật trong node với DOM giả tối thiểu. Dữ liệu giả, không đụng site.
"""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

from vagabond.khung.kiem_thu import thu_so_don_745 as g  # noqa: E402

GOC_JS = os.path.join(os.path.dirname(__file__), "..", "..", "public", "js", "bep")


def _node(ma):
	r = subprocess.run(["node", "-e", ma], capture_output=True, text=True, timeout=60)
	la("node chạy: " + r.stderr[-400:], r.returncode, 0)
	return json.loads(r.stdout or "{}")


def _js(tep, *ten):
	src = open(os.path.join(GOC_JS, tep), encoding="utf-8").read()
	return "\n".join(("async " if "async function %s(" % x in src else "") + g._ham_js(src, x) for x in ten)


def _bien(tep, ten):
	"""Cắt câu khai báo var ... = {...}; (đếm ngoặc)."""
	src = open(os.path.join(GOC_JS, tep), encoding="utf-8").read()
	i = src.index("var %s = " % ten)
	j = src.index("{", i)
	sau = 0
	for k in range(j, len(src)):
		sau += {"{": 1, "}": -1}.get(src[k], 0)
		if sau == 0:
			return src[i:k + 2]
	raise AssertionError(ten)


NEN = """
function h(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function money(n) { return String(Math.round(Number(n) || 0)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.'); }
function sddKhoiErp() { return ''; } function sddGanErp() {}
function sddChipTt(r) { return '<span>' + h(r.nhan_tt || '') + '</span>'; }
function sddNhanNgay(n, hn) { return n === hn ? 'Hôm nay' : 'Ngày ' + n; }
function sddTenDiem(kq, m) { return m; }
var SDD_TEN_MAN = { HTK: 'Madeleine', VD: 'Vận đơn' };
var SDD_MAN_RIENG = {};
var sdd = { daMo: {}, dangGhi: {}, kq: { hom_nay: '2026-12-16' } };
"""

MAN = ["sddLyDoKhoa", "sddTachHd", "sddNgayThuong", "sddBanSua", "sddKhoi", "sddONhap", "sddChipChon", "sddHangChip", "sddNhanNho",
	"sddDongXem", "sddGioGon", "sddLien", "sddMa", "sddChipMa", "sddHangMa", "sddMoi", "sddLucDat", "sddNguonCt", "sddDemMoi", "sddChuSapMoi", "sddGhiMo", "sddDauCt", "sddMonDong", "sddChanCt", "sddRieng", "sddThieuDiem", "sddThieuDiaChi", "sddTrongO", "sddDemO", "sddViecTra", "sddViecPhu", "sddHaiNut", "sddGoiY", "sddXemChi", "sddNutCo1", "sddChipCo", "coNut", "sddConXem", "sddXem", "sddFormSua", "sddMoSuaChat", "sddLuuSua",
	"sddCoDoi", "sddRoiForm"]


def _ma_man():
	return NEN + _bien("63-don-dat-truoc.js", "SDD_KHOA_SUA") + _js("00-nen.js", "anhMon", "addDays") + \
		_js("97-hop-thu.js", "htkTomSua") + _js("63-don-dat-truoc.js", *MAN)


@ca("v828 thuần: chỉ dòng có mã sửa (đơn chat ERP) sửa được; Pancake, chat lên Pancake, web, quầy, thiết kế, sỉ khoá kèm chỗ sửa")
def _khoa():
	ma = _ma_man() + """
var ra = {};
['pancake', 'chat', 'web', 'quay', 'dat_truoc', 'si', 'la'].forEach(function (n) { ra[n] = sddLyDoKhoa({ nguon: n }); });
ra.erp = sddLyDoKhoa({ nguon: 'chat', sua: 'DHT-0001' });
process.stdout.write(JSON.stringify(ra));
"""
	kq = _node(ma)
	la("đơn chat ERP sửa được", kq["erp"], "")
	la("Pancake", kq["pancake"], "Đơn Pancake: sửa trên Pancake POS.")
	la("chat lên Pancake", kq["chat"], "Đơn chat lên Pancake: sửa trên Pancake POS.")
	dung("nguồn khác có chỗ sửa", all(kq[n] for n in ("web", "quay", "dat_truoc", "si", "la")))


@ca("v828 thuần: tách thông tin hoá đơn lẫn trong lời chúc (công ty, MST, email, số dài) chỉ để xem; lời chúc thường giữ nguyên")
def _tach():
	ma = _ma_man() + """
process.stdout.write(JSON.stringify([
  sddTachHd('Happy Birthday Mẫu, Công ty TNHH Giả, MST 0100000000'),
  sddTachHd('Chúc mừng sinh nhật mẹ'),
  sddTachHd('Mừng thọ - xuất hoá đơn cho email ketoan@gia.vn'),
  sddTachHd(''),
  sddTachHd('0100000000 cty Giả')
]));
"""
	a, b, c, d, e = _node(ma)
	la("cắt ở Công ty", (a["loi_chuc"], a["hd"]), ("Happy Birthday Mẫu", "Công ty TNHH Giả, MST 0100000000"))
	la("lời chúc thường", (b["loi_chuc"], b["hd"]), ("Chúc mừng sinh nhật mẹ", ""))
	la("cắt ở xuất hoá đơn", (c["loi_chuc"], c["hd"]), ("Mừng thọ", "xuất hoá đơn cho email ketoan@gia.vn"))
	la("rỗng", (d["loi_chuc"], d["hd"]), ("", ""))
	la("chỉ hoá đơn", (e["loi_chuc"], e["hd"]), ("", "0100000000 cty Giả"))


@ca("v828 thuần: bản gửi máy chủ giữ ô không đổi (cách trả, giảm, phí, địa chỉ), áp ô đã đổi, món về 0 thì bỏ; chuỗi rỗng Sales xoá vẫn là giá trị (không nuốt)")
def _ban_sua():
	ma = _ma_man() + """
var p = { ten: 'Chị Giả', sdt: '0900000001', thanh_toan: 'chuyen_khoan', giam: 20000, phi_giao: 30000, dia_chi: '1 Đường Giả',
  loi_chuc: 'Cũ', cua_hang: 'TCV', vat: 0, mon: [{ ma: 'A', sl: 2, gia: 100000 }, { ma: 'B', sl: 1, gia: 50000 }] };
var q = sddBanSua(p, { sl: { A: 3, B: 0 }, loi_chuc: '', cua_hang: 'SALES', vat: 1, mst: '0100000000', ngay: '2026-12-20' });
process.stdout.write(JSON.stringify({ q: q, p: p, rong: sddBanSua(p, { sl: {} }) }));
"""
	kq = _node(ma)
	q = kq["q"]
	la("giữ ô không đổi", (q["thanh_toan"], q["giam"], q["phi_giao"], q["dia_chi"], q["ten"]),
		("chuyen_khoan", 20000, 30000, "1 Đường Giả", "Chị Giả"))
	la("áp ô đổi", (q["cua_hang"], q["vat"], q["mst"], q["ngay"], q["loi_chuc"]), ("SALES", 1, "0100000000", "2026-12-20", ""))
	la("món", [(m["ma"], m["sl"], m["gia"]) for m in q["mon"]], [("A", 3, 100000)])
	la("không đụng bản gốc", [m["sl"] for m in kq["p"]["mon"]], [2, 1])
	la("không đổi gì thì như gốc", kq["rong"], kq["p"])


DOM_GIA = """
var ghi = { api: [], toast: [], go: [], xac: [], htk: null, mo: [] };
var DAP = {};
async function api(m, a) { ghi.api.push([m.split('.').pop(), a]); var x = DAP[m.split('.').pop()]; if (x instanceof Error) throw x; return x; }
function vgbManNay() { return function () { return true; }; } function busy() {} function toast(t) { ghi.toast.push(t); } function errMsg(e) { return e.message; }
function go(f) { ghi.go.push(typeof f === 'function' ? (f.name || 'fn') : f); if (typeof f === 'function' && !f.name) f(); }
function scrSoDonDatTruoc() {} function scrHoiThoai(ht) { ghi.man = ['hoi_thoai', ht]; } function scrKhachHt(ht, tab) { ghi.man = ['khach', ht, tab]; }
function sddMo(r) { ghi.mo.push(r.ma); }
function htkMoSua(ht, x, sang) { ghi.htk = [ht, x.name]; sang(); }
async function confirmSheet(t, m, ok) { ghi.xac.push([t, m, ok]); return true; }
/* Khối giao hàng có ca riêng: thu_mot_man_don_hang_1090. */
function sddKhoiGiao() { return ''; } function vdChipXn() { return ''; } function sddGanGiao() {} function sddRong() { return false; }
var OV = null;
function phanTu(id) { return { id: id, innerHTML: '', isConnected: true, remove: function () {} }; }
function sddMoSheetCt(html) {
  var vung = {};
  OV = { html: html, nghe: {}, isConnected: true, vung: vung,
    addEventListener: function (k, f) { this.nghe[k] = f; },
    querySelector: function (s) { var id = s.replace('#', ''); return vung[id] || (vung[id] = phanTu(id)); },
    remove: function () { this.isConnected = false; } };
  return OV;
}
/* Sự kiện giả: target.closest trả phần tử có thuộc tính khớp. */
function bam(attr, gt, them) {
  var el = { disabled: false, getAttribute: function (a) { return a === attr ? gt : (them || {})[a]; } };
  return OV.nghe.click({ target: { closest: function (s) {
    if (s === '[' + attr + ']' || s === '#' + gt && attr === 'id') return el; return null; } } });
}
function go2(k, v) { OV.nghe.input({ target: { value: v, getAttribute: function (a) { return a === 'data-sddo' ? k : null; } } }); }
"""

DON = """
var kq = { hom_nay: '2026-12-15' };
var r = { khoa: 'chat:VGB2612D0001', nguon: 'chat', nhan_nguon: 'Chat', ma: 'VGB2612D0001', khach: 'Chị Giả', sua: 'DHT-0001', mo: 'HT-1',
  man: 'HTK', tt: 'cho_giao', nhan_tt: 'Chờ giao', thu: 0, nhan_thu: 'Khách đã trả', tien: 350000, ngay: '2026-12-16', mon: [] };
DAP.mo_sua_don = { p: { ten: 'Chị Giả', sdt: '0900000001', tai_quay: 0, dia_chi: '1 Đường Giả', cua_hang: '', ngay: '2026-12-16',
    khung_gio: '10h - 12h', loi_chuc: 'Chúc mừng', vat: 0, thanh_toan: 'chuyen_khoan', giam: 0,
    mon: [{ ma: 'A', ten: 'Bánh <A>', sl: 1, gia: 300000, anh: '/files/a.jpg' }, { ma: 'B', ten: 'Nến', sl: 2, gia: 25000, anh: '' }] },
  cua_hang: [{ ma: 'TCV', ten: 'District 1' }, { ma: 'SALES', ten: 'Sales Online' }], khung_gio: ['8h - 10h', '10h - 12h', '12h - 14h'],
  sua: { ma: 'DHT-0001', ma_don: 'VGB2612D0001', nguon: 'ERP', tong_cu: 350000, phien_ban: 'PB1' } };
"""


@ca("v828 form: đơn chat ERP mở mo_sua_don đúng mã; đủ khối, chip điểm, ngày, giờ, ô tên, SĐT, lời chúc, món −/+ có ảnh; chạm 44 điểm, hàng flex khai chiều; chữ khách được thoát")
def _form():
	ma = _ma_man() + DOM_GIA + DON + """
(async function () {
  await sddXem(r, kq);
  var html = OV.html;
  var nhan = OV.vung.sddKNhan ? OV.vung.sddKNhan.innerHTML : '';
  process.stdout.write(JSON.stringify({ api: ghi.api, html: html }));
})();
"""
	kq = _node(ma)
	la("gọi mo_sua_don", kq["api"], [["mo_sua_don", {"ma": "DHT-0001"}]])
	x = kq["html"]
	dung("đủ khối", all(k in x for k in ("KHÁCH HÀNG", "NHẬN BÁNH", "LỜI CHÚC VÀ HOÁ ĐƠN", "MÓN", "THANH TOÁN")))
	dung("chip điểm và báo chưa chọn", 'data-sddch="TCV"' in x and 'data-sddch="SALES"' in x and "Chưa chọn điểm" in x)
	dung("chip ngày", 'data-sddng="2026-12-15"' in x and 'data-sddng="2026-12-16"' in x and 'data-sddng="*"' in x)
	dung("chip giờ đang chọn tô màu", 'data-sddkg="10h - 12h" style="flex:none;display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border-radius:999px;font-size:14.5px;font-weight:700;white-space:nowrap;margin:0;cursor:pointer;background:#0d9488' in x)
	dung("ô điền", all('data-sddo="%s"' % k in x for k in ("ten", "sdt", "loi_chuc", "ghi_chu")))
	dung("món −/+ và ảnh", 'data-sddsl="A" data-sddd="-1"' in x and 'data-sddsl="B" data-sddd="1"' in x and '/files/a.jpg' in x)
	dung("thoát HTML tên món", "Bánh &lt;A&gt;" in x and "Bánh <A>" not in x)
	dung("nút Lưu, Mở màn gốc, Thêm món", 'id="sddLuu"' in x and ">Mở chat</button>" in x and 'id="sddDoiMon"' in x)
	dung("chạm 44 điểm", "width:44px;height:44px" in x and "min-height:48px" in x)
	dung("hàng chip, chân sheet, tên-SĐT khai chiều ngang", x.count("display:flex;flex-direction:row") >= 4)


@ca("v828 lưu: đổi điểm, ngày, giờ, lời chúc, bớt món về 0 rồi Lưu: xem_sua trước, hỏi xác nhận, cap_nhat_don đúng mã, dữ liệu, phiên bản; giữ cách trả")
def _luu():
	ma = _ma_man() + DOM_GIA + DON + """
(async function () {
  await sddXem(r, kq);
  bam('data-sddch', 'SALES'); bam('data-sddng', '2026-12-15'); bam('data-sddkg', '12h - 14h');
  bam('data-sddsl', 'B', { 'data-sddd': '-1' }); bam('data-sddsl', 'B', { 'data-sddd': '-1' }); bam('data-sddsl', 'B', { 'data-sddd': '-1' });
  bam('data-sddsl', 'A', { 'data-sddd': '1' });
  go2('loi_chuc', 'Chúc mới');
  var monHtml = OV.vung.sddKMon.innerHTML, nhanHtml = OV.vung.sddKNhan.innerHTML;
  DAP.xem_sua = { thay_doi: ['Ngày nhận 16/12 thành 15/12'], tong_cu: 350000, tong_moi: 600000, da_tra: 350000, cau: 'Khách còn thiếu 250.000 đ.', loi: [] };
  DAP.cap_nhat_don = { ok: 1, loi_nhan: 'Đã cập nhật đơn VGB2612D0001.', gui_qr: 1 };
  await bam('id', 'sddLuu');
  process.stdout.write(JSON.stringify({ ghi: ghi, mon: monHtml, nhan: nhanHtml, mo: OV.isConnected }));
})();
"""
	kq = _node(ma)
	ghi = kq["ghi"]
	la("thứ tự gọi", [a[0] for a in ghi["api"]], ["mo_sua_don", "xem_sua", "cap_nhat_don"])
	q1 = json.loads(ghi["api"][1][1]["du_lieu"])
	c = ghi["api"][2][1]
	la("cập nhật đúng mã, phiên bản, cùng dữ liệu đã xem", (c["ma"], c["phien_ban"], json.loads(c["du_lieu"])), ("DHT-0001", "PB1", q1))
	la("ô đổi", (q1["cua_hang"], q1["ngay"], q1["khung_gio"], q1["loi_chuc"]), ("SALES", "2026-12-15", "12h - 14h", "Chúc mới"))
	la("món: B về 0 bị bỏ, A tăng", [(m["ma"], m["sl"]) for m in q1["mon"]], [("A", 2)])
	la("giữ cách trả", (q1["thanh_toan"], q1["giam"], q1["dia_chi"]), ("chuyen_khoan", 0, "1 Đường Giả"))
	dung("vẽ lại khối món: B Sẽ bỏ", "Sẽ bỏ khỏi đơn" in kq["mon"])
	dung("vẽ lại khối nhận: chọn SALES, hết báo chưa chọn", "Chưa chọn điểm" not in kq["nhan"])
	la("xác nhận trước khi ghi", ghi["xac"][0][0], "Lưu thay đổi đơn VGB2612D0001")
	dung("câu xác nhận có thay đổi và tiền", "Ngày nhận 16/12 thành 15/12" in ghi["xac"][0][1] and "600.000" in ghi["xac"][0][1])
	dung("tổng tăng thì hỏi mở chat gửi QR", len(ghi["xac"]) == 2 and ghi["xac"][1][2] == "Mở chat")
	la("báo kết quả", ghi["toast"], ["Đã cập nhật đơn VGB2612D0001."])
	la("đóng form", kq["mo"], False)


@ca("v828 lưu: máy chủ báo lỗi hay không đổi gì thì KHÔNG gọi cap_nhat_don; huỷ xác nhận cũng không ghi")
def _luu_chan():
	ma = _ma_man() + DOM_GIA + DON + """
async function thu(xem, dongY) {
  ghi.api = []; ghi.toast = [];
  await sddXem(r, kq);
  DAP.xem_sua = xem;
  confirmSheet = async function () { return dongY; };
  await bam('id', 'sddLuu');
  return { goi: ghi.api.map(function (a) { return a[0]; }), toast: ghi.toast.slice() };
}
(async function () {
  var a = await thu({ thay_doi: ['x'], loi: ['Ngày nhận đã qua.'] }, true);
  var b = await thu({ thay_doi: [], loi: [] }, true);
  var c = await thu({ thay_doi: ['x'], loi: [], tong_cu: 1, tong_moi: 1 }, false);
  process.stdout.write(JSON.stringify([a, b, c]));
})();
"""
	a, b, c = _node(ma)
	la("lỗi", (a["goi"], a["toast"]), (["mo_sua_don", "xem_sua"], ["Ngày nhận đã qua."]))
	la("không đổi", (b["goi"], b["toast"]), (["mo_sua_don", "xem_sua"], ["Đơn chưa có gì thay đổi."]))
	la("huỷ xác nhận", c["goi"], ["mo_sua_don", "xem_sua"])


@ca("v828 khoá: đơn Pancake không gọi máy chủ, hiện xem gọn kèm câu sửa trên Pancake POS; máy chủ báo khoá (đã gọi xe) thì xem gọn kèm lý do; Thêm món mở thẻ Tạo đơn đúng đơn")
def _xem_khoa():
	ma = _ma_man() + DOM_GIA + DON + """
(async function () {
  var pc = Object.assign({}, r, { nguon: 'pancake', sua: '', man: 'VD', loi_chuc: 'HPBD, Công ty Giả MST 0100000000', mon: [{ ten: 'Bánh', sl: 1 }] });
  await sddXem(pc, kq);
  var a = { api: ghi.api.length, html: OV.html };
  DAP.mo_sua_don = new Error('Đơn đã có vận đơn (Đã gọi xe). Huỷ vận đơn trước rồi mới sửa đơn.');
  await sddXem(r, kq);
  var b = OV.html;
  DAP.mo_sua_don = JSON.parse(JSON.stringify(DON_GOC));
  await sddXem(r, kq);
  await bam('id', 'sddDoiMon');
  process.stdout.write(JSON.stringify({ a: a, b: b, htk: ghi.htk, man: ghi.man, xac: ghi.xac.length }));
})();
""".replace("(async function () {\n  var pc", "var DON_GOC = JSON.parse(JSON.stringify(DAP.mo_sua_don));\n(async function () {\n  var pc", 1)
	kq = _node(ma)
	la("Pancake không gọi máy chủ", kq["a"]["api"], 0)
	dung("Pancake: câu khoá, không ô sửa, tách hoá đơn khỏi lời chúc",
		"Đơn Pancake: sửa trên Pancake POS." in kq["a"]["html"] and "data-sddo" not in kq["a"]["html"] and "sddLuu" not in kq["a"]["html"]
		and ">HPBD</span>" in kq["a"]["html"] and "Công ty Giả MST 0100000000" in kq["a"]["html"])
	dung("khoá máy chủ: lý do, không ô sửa", "Đã gọi xe" in kq["b"] and "data-sddo" not in kq["b"])
	la("Thêm món mở thẻ Tạo đơn của đúng hội thoại, đúng đơn", kq["htk"], ["HT-1", "DHT-0001"])
	la("Codex #791: tới thẳng thẻ Tạo đơn (tab 1), không chỉ khung chat", kq["man"], ["khach", "HT-1", 1])
	la("chưa sửa gì thì không hỏi", kq["xac"], 0)


@ca("v828 Codex #791: đã sửa ô (lời chúc, số món) rồi bấm Thêm món hay Mở chat thì hỏi Bỏ thay đổi; Huỷ thì ở lại form, giữ thay đổi để Lưu; đồng ý mới rời")
def _roi_form():
	ma = _ma_man() + DOM_GIA + DON + """
var tra = false;
confirmSheet = async function (t, m, ok) { ghi.xac.push([t, m, ok]); return tra; };
(async function () {
  await sddXem(r, kq);
  go2('loi_chuc', 'Chúc mới'); bam('data-sddsl', 'A', { 'data-sddd': '1' });
  await bam('id', 'sddDoiMon');
  var o1 = { mo: OV.isConnected, htk: ghi.htk, man: ghi.man || null, xac: ghi.xac.map(function (x) { return x[2]; }) };
  await bam('id', 'sddMoGoc');
  var o2 = { mo: OV.isConnected, mo_goc: ghi.mo.slice(), nen: OV._giu(), soHoi: ghi.xac.length };
  DAP.xem_sua = { thay_doi: ['x'], loi: [], tong_cu: 1, tong_moi: 1 };
  confirmSheet = async function (t, m, ok) { ghi.xac.push([t, m, ok]); return false; };
  await bam('id', 'sddLuu');
  var gui = JSON.parse(ghi.api[ghi.api.length - 1][1].du_lieu);
  tra = true;
  confirmSheet = async function (t, m, ok) { ghi.xac.push([t, m, ok]); return tra; };
  await bam('id', 'sddDoiMon');
  process.stdout.write(JSON.stringify({ o1: o1, o2: o2, gui: { lc: gui.loi_chuc, a: gui.mon[0].sl }, mo: OV.isConnected, htk: ghi.htk, man: ghi.man }));
})();
"""
	kq = _node(ma)
	la("hỏi trước khi bỏ, Huỷ thì ở lại", (kq["o1"]["mo"], kq["o1"]["htk"], kq["o1"]["man"], kq["o1"]["xac"]), (True, None, None, ["Bỏ thay đổi"]))
	la("Mở chat cũng hỏi, Huỷ thì ở lại", (kq["o2"]["mo"], kq["o2"]["mo_goc"]), (True, []))
	la("chạm nền ngoài sheet: giữ sheet và hỏi", (kq["o2"]["nen"], kq["o2"]["soHoi"]), (True, 3))
	la("thay đổi còn giữ để Lưu", kq["gui"], {"lc": "Chúc mới", "a": 2})
	la("đồng ý bỏ thì mới rời sang thẻ Tạo đơn", (kq["mo"], kq["htk"], kq["man"]), (False, ["HT-1", "DHT-0001"], ["khach", "HT-1", 1]))


@ca("v828 máy chủ: dòng đơn chat có phiếu đặt mang mã sửa (tên đơn hộp thư); đơn chat lên Pancake không có")
def _may_chu():
	src = open(os.path.join(os.path.dirname(__file__), "..", "..", "so_don.py"), encoding="utf-8").read()
	i = src.index("def _doc_chat(")
	than = src[i:src.index("\ndef ", i + 10)]
	j = than.index('if d.get("phieu_dat"):')
	dung("mã sửa chỉ trong nhánh có phiếu đặt", 'r["sua"] = d.name' in than[j:] and 'r["sua"]' not in than[:j])

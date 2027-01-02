# -*- coding: utf-8 -*-
"""v1391: hoá đơn, phiếu tạm tính, phiếu làm món theo mẫu anh Việt chốt 31/12/2026.

Chạy THẬT posInBill, posInPhieuMon, inPhong trong node; giấy bắt ở inTo. Cái bẫy phải giữ:
html2canvas đo chữ trong khung in nhưng vẽ trên canvas của trang chính, nên phông chỉ nhúng
vào tờ in là chữ ra Arial đè lên nhau (đã thấy khi chụp thử). Mất phông thì giấy vẫn phải ra.
"""

import json
import re
import subprocess

from vagabond import mau_in_quay
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_in_hoa_don_680 import _bill, _ham, _in, _js, _nen


def _node(ma):
	r = subprocess.run(["node", "-e", ma], capture_output=True, text=True, timeout=30)
	if r.returncode != 0:
		raise AssertionError("node lỗi: " + (r.stderr or "")[:600])
	return json.loads(r.stdout.strip())


def _phieu(d, cau=None):
	b = _js("10-bill-quay.js")
	nuoc = re.search(r"\nvar POS_NHOM_NUOC = .*?;\n", b, re.S).group(0)
	return _node(_nen().replace("async function posInPhieuMon() {}", "") + nuoc + _ham(b, "posLaNuoc")
		+ _ham(b, "posMonNuoc") + _ham(b, "posInPhieuMon", True)
		+ "\nCFGBH = %s;posInPhieuMon(%s).then(function () { console.log(JSON.stringify(TO)); });" % (json.dumps(cau or {}), json.dumps(d)))


def _chu(html):
	return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.split("<body>")[1])).strip()


@ca("bill v1391: đầu tờ là tên xếp bằng ký tự, tắt ô logo hay mất phông thì in tên bằng chữ")
def _():
	to = _in(_bill())
	art = re.search(r'<pre class="art">(.*?)</pre>', to, re.S)
	dung("có tên xếp ký tự", bool(art))
	dong = art.group(1).split("\n")
	la("14 hàng, mỗi hàng không quá 47 cột", (len(dong), max(len(x) for x in dong) <= 47), (14, True))
	tat = _in(_bill(), {"mau_in": {"hoa_don": {"logo": 0}}})
	dung("tắt logo", "<pre" not in tat and "<h1>THE VAGABOND</h1>" in tat)
	hong = _node(_nen().replace('return "@font-face{}"', 'return ""')
		+ "\nposInBill(%s).then(function () { console.log(JSON.stringify(TO)); });" % json.dumps(_bill()))
	dung("mất phông vẫn ra giấy, không in ký tự lệch", "<pre" not in hong and "<h1>THE VAGABOND</h1>" in hong and "PHẢI THU" in hong)


@ca("bill v1391: có bàn thì số bàn in to; mang đi thì mã bill in to, mã bill không lặp")
def _():
	to = _in(_bill(so_ban="12"))
	dung("bàn in to", re.search(r'class="to"[^>]*>BÀN 12<', to))
	dung("mã bill vẫn còn", "TCV569MN" in _chu(to))
	to = _in(_bill(thu_ngan="Mẫu Một"))
	dung("mã bill in to", re.search(r'class="to"[^>]*>TCV569MN<', to))
	la("mã bill một lần", _chu(to).count("TCV569MN"), 1)
	dung("mã hoá đơn và thu ngân", "HDB-26-11-03963" in _chu(to) and "Thu ngân: Mẫu Một" in _chu(to))


@ca("bill v1391: số lượng 1 không lặp đơn giá, số lượng khác 1 ghi đơn giá, combo ghi tên bộ")
def _():
	mon = [{"ten": "Trà mẫu", "qty": 2, "rate": 85000, "tc": ["ít đá", "70% đường"]},
		{"ten": "Bánh mẫu", "qty": 1, "rate": 45000, "tc": [], "combo": "Bộ mẫu", "combo_tien": 40000}]
	c = _chu(_in(_bill(mon=mon)))
	dung("dòng trà", "2 Trà mẫu ít đá, 70% đường 2 x 85.000 170.000" in c)
	dung("dòng bánh lấy tiền combo", "1 Bánh mẫu * Bộ mẫu 40.000" in c)


@ca("bill v1391: bill huỷ có khung ĐÃ HUỶ kèm lý do; tạm tính nói rõ chưa phải hoá đơn")
def _():
	c = _chu(_in(_bill(huy=1, huy_ly_do="Lập nhầm")))
	dung("huỷ", "KHÔNG CÓ GIÁ TRỊ THANH TOÁN" in c and "Lý do: Lập nhầm" in c and "HOÁ ĐƠN BÁN HÀNG" not in c)
	to = _in(_bill(tam_tinh=1))
	c = _chu(to)
	dung("tạm tính", "PHIẾU TẠM TÍNH" in c and "hoá đơn thanh toán." in c and "Quét để chuyển khoản" in c and "PHẢI THU" not in c)
	dung("mã chuyển khoản to hơn 4mm", ".qr img{width:30mm;height:30mm}" in to)


@ca("bill v1391: số tiền dài thì chữ nhỏ lại để nằm một hàng, bill thường giữ cỡ lớn")
def _():
	co = lambda thu: float(re.search(r'nowrap;font-size:([\d.]+)px">[\d.]+ đ<', _in(_bill(thu=thu))).group(1))
	la("205.000 cỡ lớn", co(205000), 34.0)
	rong = 66 * 96 / 25.4
	for thu in (12305000, 123456000, 1234567000):
		chu = f"{thu:,} đ"
		dung("%s vừa hàng" % chu, 8 * 26 * 0.4 + 8 + len(chu) * co(thu) * 0.4 <= rong + 0.5)


@ca("bill v1391: địa chỉ lấy ô địa chỉ của điểm bán; chữ người dùng gõ được thoát HTML")
def _():
	to = _node(_nen() + "\nposQuay.dia_chi = '9 Trần Cao Vân, Quận 1';posInBill(%s).then(function () { console.log(JSON.stringify(TO)); });"
		% json.dumps(_bill(ghi_chu="<img src=x>", ten="A<b>", so_ban="<i>")))
	dung("địa chỉ đủ quận", "9 Trần Cao Vân, Quận 1" in to)
	dung("thoát HTML", "<img src=x>" not in to and "A<b>" not in to and "<i>" not in to)
	dung("cấu hình cũ chưa có ô địa chỉ thì in dòng phụ", "9 Trần Cao Vân" in _in(_bill()))
	dung("tắt ô địa chỉ", "Trần Cao Vân" not in _in(_bill(), {"mau_in": {"hoa_don": {"dia_chi": 0}}}))


@ca("phiếu làm món v1391: đủ bàn, giờ, từng yêu cầu một dòng, nhãn IN LẠI, theo các ô bật tắt")
def _():
	d = {"bill": "TCVMAU01", "so_ban": "12", "ghi_chu": "Khách cần gấp", "nhan_phieu": "IN LẠI - KHÔNG PHA THÊM",
		"mon": [{"ten": "Trà mẫu", "item_code": "NU1", "qty": 2, "tc": ["ít đá", "70% đường"], "gc": "Mang ra trước", "combo": "Bộ mẫu"},
			{"ten": "Cà phê mẫu", "item_code": "NU2", "qty": 1, "tc": []}, {"ten": "Bánh mẫu", "item_code": "BA1", "qty": 1}]}
	to = _phieu(d)
	c = _chu(to)
	for x in ("LÀM MÓN", "TCVMAU01", "BÀN 12", "IN LẠI", "KHÔNG PHA THÊM", "2x", "Trà mẫu", "* Bộ mẫu", "&gt; ít đá", "&gt; 70% đường",
		"Mang ra trước", "Cà phê mẫu", "&gt; 100% đường · 100% đá", "GHI CHÚ: Khách cần gấp"):
		dung("có " + x, x in c)
	dung("không có bánh", "Bánh mẫu" not in c)
	dung("có giờ", re.search(r"\d\d:\d\d", c))
	c = _chu(_phieu(d, {"mau_in": {"phieu_mon": {"hien_ban": 0, "hien_gio": 0, "hien_tuy_chon": 0}}}))
	dung("tắt đủ ba ô", "BÀN" not in c and "ít đá" not in c and not re.search(r"\d\d:\d\d", c))
	dung("tắt tuỳ chọn vẫn giữ ghi chú món", "Mang ra trước" in c)


@ca("phiếu làm món v1391: chừa 6mm cuối tờ, in thử giấy thật 02/01/2027 dòng ghi chú nằm sát mép cắt")
def _():
	to = _phieu({"bill": "TCVMAU01", "mon": [{"ten": "Trà mẫu", "item_code": "NU1", "qty": 1}]})
	la("lề cuối tờ", re.findall(r"body\{[^}]*padding-bottom:([\d.]+)mm", to)[-1:], ["6"])


@ca("đầu tờ v1391: không chừa giấy trắng trên tên tiệm, khổ cuộn không khai chiều cao để máy khỏi canh giữa tờ dài")
def _():
	b = _js("10-bill-quay.js")
	to = _phieu({"bill": "TCVMAU01", "mon": [{"ten": "Trà mẫu", "item_code": "NU1", "qty": 1}]})
	dung("lề đầu tờ nửa mm", "padding:.5mm 3mm" in to)
	dung("tên xếp ký tự kéo lên bỏ khoảng trống trên nét", "white-space:pre;margin:-1.5mm " in b)
	la("khổ giấy cuộn", re.findall(r"@page\{size:([^;]*);", to), ["80mm auto"])


@ca("phông in v1391: nạp cho cả trang chính, tải một lần; hỏng thì trả rỗng và lần sau tải lại; treo quá 3 giây vẫn in")
def _():
	b = _js("10-bill-quay.js")
	than = "".join(re.search(r"\nvar %s = .*?;\n" % t, b, re.S).group(0) for t in ("IN_PHONG_TEP", "IN_PHONG_VN", "inPhongCss")) + _ham(b, "inPhong")
	ra = _node(than + r"""
var goi = [], them = [], che = 'hong', cho = [];
var setTimeout = function (f, ms) { cho.push([f, ms]); };
var document = {fonts: {add: function (f) { them.push(f.ten); }}};
function FontFace(ten) { this.ten = ten; this.load = function () { return Promise.resolve(this); }; }
function FileReader() { this.readAsDataURL = function () { this.result = 'data:application/octet-stream;base64,AA'; this.onload(); }; }
function fetch(u) { goi.push(u); return che === 'treo' ? new Promise(function () {}) : Promise.resolve({ok: che === 'tot', status: 500, blob: function () { return {}; }}); }
(async function () {
  var a = await inPhong(); che = 'tot';
  var c = await inPhong(), n = goi.length; await Promise.all([inPhong(), inPhong()]);
  inPhongCss = ''; che = 'treo'; cho = [];
  fetch = (function (cu) { return function (u) { if (che === 'chan') throw new Error('chặn mạng'); return cu(u); }; })(fetch);
  che = 'chan'; var chan = await inPhong(); che = 'treo'; cho = [];
  var p = inPhong(); cho.forEach(function (x) { if (x[1] === 3000) x[0](); });
  var treo = await p;
  console.log(JSON.stringify({a: a, c: c, them: them.length, themLan: goi.length - n, treo: treo, chan: chan, tep: goi.slice(-6)}));
  process.exit(0);
})();""")
	la("hỏng thì rỗng", ra["a"], "")
	la("sáu mặt chữ trong tờ in", ra["c"].count("@font-face"), 6)
	dung("kiểu tệp đúng", "data:font/woff2;base64,AA" in ra["c"])
	la("sáu mặt chữ ở trang chính", ra["them"], 6)
	la("treo thì vẫn in", ra["treo"], "")
	la("trình duyệt chặn fetch tại chỗ gọi thì vẫn in", ra["chan"], "")
	la("đã có thì không tải lại, chỉ lượt treo gọi 6 tệp", ra["themLan"], 6)
	import os
	goc = os.path.dirname(os.path.abspath(mau_in_quay.__file__))
	for t in ra["tep"]:
		dung("có tệp " + t, os.path.exists(os.path.join(goc, "public", t.replace("/assets/vagabond/", ""))))


@ca("thiếu phông v1391: tờ in chỉ khai Arial, vì trang chính có thể đã nạp dở một phần phông riêng")
def _():
	b = _js("10-bill-quay.js")
	ra = _node(_ham(b, "inKhungBill") + "\nconsole.log(JSON.stringify(['', '@font-face{}'].map(function (p) { return inKhungBill(p, 72, 3, 3, 1).css; })))")
	la("không phông thì chỉ còn Arial", set(re.findall(r"font-family:([^;}]*)", ra[0])), {"Arial,sans-serif", "Arial"})
	la("đủ phông thì giữ phông riêng", set(re.findall(r"font-family:([^;}]*)", ra[1])), {"VT323,Arial,sans-serif", "VT323", '"IBM Plex Mono",Arial,sans-serif'})


@ca("mẫu in v1391: bản đã lưu với câu cảm ơn mặc định cũ nhận câu mới, câu quầy tự viết giữ nguyên")
def _():
	doc = lambda x: mau_in_quay.chuan_mot("hoa_don", {"chan_trang": x})["chan_trang"]
	la("câu cũ", doc("Cảm ơn quý khách!"), "Trân trọng cảm ơn Quý khách")
	la("câu tự viết", doc("Hẹn gặp lại Quý khách"), "Hẹn gặp lại Quý khách")
	la("để trống là không in", doc(""), "")


@ca("bill v1391: wifi in chữ khi đã nhập, không in khi để trống hay bill huỷ, không thêm mã QR, theo từng điểm bán")
def _():
	cau = {"mau_in": {"hoa_don": {"wifi_ten": "Wifi <Mẫu>", "wifi_mk": "MatKhau&1"}}}
	for d in (_bill(), _bill(tam_tinh=1)):
		to = _in(d, cau)
		dung("có tên và mật khẩu, thoát HTML", "Wifi Wifi &lt;Mẫu&gt; Mật khẩu wifi MatKhau&amp;1" in _chu(to))
		la("không thêm mã QR", to.count("<img"), _in(d).count("<img"))
	for to in (_in(_bill()), _in(_bill(huy=1), cau), _in(_bill(), {"mau_in": {"hoa_don": {"wifi_mk": "mk"}}})):
		dung("không có dòng wifi", "wifi" not in to.split("<body>")[1].lower())
	c = _chu(_in(_bill(), {"mau_in": {"hoa_don": {"wifi_ten": "Mở"}}}))
	dung("wifi mở không in dòng mật khẩu", "Wifi Mở" in c and "Mật khẩu wifi" not in c)
	to = _in(_bill(), {"mau_in": {"hoa_don": {"wifi_ten": "Mẫu  A", "wifi_mk": "Demo  2026"}}})
	for x in ("Mẫu  A", "Demo  2026"):
		dung("giữ hai dấu cách: " + x, re.search(r'white-space:pre-wrap[^>]*>%s<' % x, to))
	het = mau_in_quay.chuan_het({"diem": {"d1": {"hoa_don": {"wifi_ten": " Mẫu ", "wifi_mk": "mk1"}}}})
	doc = lambda ma: mau_in_quay.wifi_cua(mau_in_quay.mau_cho(het, ma))
	la("đúng điểm", doc("D1"), {"ten": "Mẫu", "mk": "mk1"})
	la("điểm khác không mượn wifi", doc("D2"), None)

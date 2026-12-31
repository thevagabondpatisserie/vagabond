"""v1315: mọi giấy A4 theo khuôn chung `mau_giay`, chữ ký chỉ của chính người đã bấm (anh Việt chốt 31/12/2026).

Phần thuần, dữ liệu giả. Tệp, quyền và mẫu in thật ở kiem_that cùng tên."""
import io
import re

from vagabond import chu_ky_nguoi as ck
from vagabond import don_dat_hang as ddh
from vagabond import giay_ban_hang as gb
from vagabond import giay_de_nghi as gd
from vagabond import giay_khach as gk
from vagabond import giay_noi_bo as gn
from vagabond import mau_giay as mg
from vagabond import tai_san_ban_giao as ts
from vagabond.khung.kiem_thu.nen import ca, dung, la, nem


def _chu(html):
	return re.sub(r"\s+", " ", re.sub(r"<style>.*?</style>|<[^>]*>", " ", html, flags=re.S))


def _nv(s):
	return "/".join(reversed(str(s or "")[:10].split("-"))) if s else ""


def _anh_cua(nguoi, luc):
	return "anh:%s" % nguoi


def _bc(so):
	return "chữ %d" % so


# ---------------------------------------------------------------- chữ ký

@ca("v1315 chữ ký: ký lại không đổi giấy cũ, giấy ký lúc nào lấy bản đang dùng lúc đó; ký trước khi có chữ ký thì lấy bản đầu; chưa có thì trống")
def _ban():
	ban = [("2027-02-01 08:00:00", "moi"), ("2027-01-01 08:00:00", "cu")]
	la("giữa hai bản", ck.ban_theo_luc(ban, "2027-01-15 09:00:00"), "cu")
	la("sau bản mới", ck.ban_theo_luc(ban, "2027-02-02 09:00:00"), "moi")
	la("trước mọi bản", ck.ban_theo_luc(ban, "2026-12-01 09:00:00"), "cu")
	la("không ghi lúc ký", ck.ban_theo_luc(ban, None), "moi")
	la("chưa có", ck.ban_theo_luc([], "2027-01-15"), None)


@ca("v1315 chữ ký: người phải có là phụ trách bộ phận, phụ trách điểm trong Cài đặt nhân sự và người lập, duyệt chi; không gồm Administrator, Guest, ô trống")
def _phai():
	cd = {"bo_phan": {"A": {"phu_trach": ["a@gia.test", ""]}, "B": {}}, "diem": [{"phu_trach": "b@gia.test"}, {"phu_trach": None}]}
	la("gộp", ck.phai_co(cd, ["c@gia.test", "a@gia.test", "Administrator", "Guest"]), {"a@gia.test", "b@gia.test", "c@gia.test"})
	la("chưa cài gì", ck.phai_co({}, []), set())


@ca("v1315 chữ ký: chỉ nhận ảnh PNG dạng data URL; dạng khác, quá lớn, mã hỏng thì từ chối")
def _dang():
	la("đi về", ck.doc_data_url(ck.data_url(b"abc")), b"abc")
	for x in (None, "", "https://gia.test/a.png", "data:image/svg+xml;base64,AAAA", "data:image/png;base64,@@@", "data:image/png;base64," + "A" * (2 * 1024 * 1024)):
		la("từ chối " + str(x)[:24], ck.doc_data_url(x), None)


@ca("v1315 chữ ký: ảnh chụp trên giấy ngả màu, có bóng thì ra nét đen nền trong; ảnh trắng, tối đen, không phải ảnh đều báo lỗi (máy có Pillow)")
def _tach():
	try:
		from PIL import Image, ImageDraw
	except ImportError:
		return

	def tep(anh, dang="JPEG"):
		b = io.BytesIO()
		anh.save(b, dang)
		return b.getvalue()
	giay = Image.new("RGB", (900, 600))
	diem = giay.load()
	for x in range(900):
		for y in range(600):
			diem[x, y] = (235 - x // 12, 228 - x // 12, 205 - x // 12)
	ve = ImageDraw.Draw(giay)
	ve.line([(250, 330), (330, 220), (380, 380), (470, 240), (560, 360), (650, 260)], fill=(35, 40, 95), width=9)
	ra = Image.open(io.BytesIO(ck.tu_anh_chup(tep(giay))))
	la("nền trong", (ra.mode, ra.getpixel((0, ra.height - 1))[3] < 40), ("RGBA", True))
	dung("cắt sát nét, đúng dáng ngang: %s" % (ra.size,), 1.8 < ra.width / float(ra.height) < 3.4)
	a = list(ra.getchannel("A").getdata())
	dung("nét chiếm phần nhỏ", 0.03 < sum(1 for v in a if v > 128) / float(len(a)) < 0.35)
	la("mực một màu", {p[:3] for p in ra.getdata() if p[3] > 200}, {ck.MUC})
	lai = Image.open(io.BytesIO(ck.tu_nen_trong(ck.tu_anh_chup(tep(giay)))))
	dung("lưu ảnh vừa tách giữ dáng", abs(lai.width / float(lai.height) - ra.width / float(ra.height)) < 0.15)
	nem("giấy trắng", lambda: ck.tu_anh_chup(tep(Image.new("RGB", (400, 300), "white"))), ck.KhongThayNet)
	nem("ảnh đen", lambda: ck.tu_anh_chup(tep(Image.new("RGB", (400, 300), "black"))), ck.KhongThayNet)
	nem("không phải ảnh", lambda: ck.tu_anh_chup(b"khong phai anh"), ck.KhongThayNet)
	nem("GIF", lambda: ck.tu_anh_chup(tep(Image.new("P", (40, 30)), "GIF")), ck.KhongThayNet)
	nem("PNG nền đặc", lambda: ck.tu_nen_trong(tep(giay, "PNG")), ck.KhongThayNet)
	nem("chưa ký nét nào", lambda: ck.tu_nen_trong(tep(Image.new("RGBA", (300, 100), (0, 0, 0, 0)), "PNG")), ck.KhongThayNet)


# ---------------------------------------------------------------- không ai ký thay

@ca("v1315 chứng từ thanh toán: chữ ký chỉ hiện khi đúng người đã bấm; bản nháp chưa gửi, chưa duyệt, đã huỷ không ai có chữ ký")
def _ky_chi():
	doc = {"docstatus": 0, "owner": "lap@gia.test", "creation": "2027-01-01", "custom_fin_verified_by": "", "custom_approved_by": "gd@gia.test",
		"custom_approved_on": "2027-01-03", "workflow_state": "Chờ giám đốc"}
	ky = lambda **k: [o["anh"] for o in gn.ky_chi(dict(doc, **k), _anh_cua, str, _nv)]
	la("nháp", ky(), ["", "", ""])
	kt = {"custom_fin_verified_by": "kt@gia.test", "custom_fin_verified_on": "2027-01-02"}
	la("kế toán đã kiểm, giám đốc chưa duyệt", ky(**kt), ["anh:lap@gia.test", "anh:kt@gia.test", ""])
	du = dict(kt, docstatus=1, workflow_state="Đã duyệt - Đã ghi sổ")
	la("đủ ba người", ky(**du), ["anh:lap@gia.test", "anh:kt@gia.test", "anh:gd@gia.test"])
	la("đã huỷ", ky(**dict(du, docstatus=2)), ["", "", ""])
	la("ghi sổ mà không ai bấm kiểm", ky(docstatus=1), ["anh:lap@gia.test", "", ""])
	o = gn.ky_chi(dict(doc, **du), lambda a, b: "", str, _nv)
	la("chưa có ảnh thì ô trống, vẫn có tên", [(x["anh"], x["luc"], x["ten"]) for x in o], [("", "", a) for a in ("lap@gia.test", "kt@gia.test", "gd@gia.test")])


@ca("v1315 giấy đề nghị: thiếu lúc bấm hay thiếu người thì ô trống; hồ sơ nháp, từ chối, huỷ không mang chữ ký")
def _ky_de_nghi():
	hs = {"nguoi_tao": "a@gia.test", "nguoi_tao_ten": "A", "tao_luc": "2027-01-01", "fin_boi": "b@gia.test", "fin_ten": "B", "fin_luc": "", "gd_boi": "", "gd_ten": "", "gd_luc": "", "trang_thai": "Cho giam doc"}
	la("chỉ người đã bấm", [o["anh"] for o in gd.o_ky(hs, _anh_cua, _nv)], ["anh:a@gia.test", "", ""])
	for t in ("Nhap", "Tu choi", "Huy"):
		la(t, [o["anh"] for o in gd.o_ky(dict(hs, trang_thai=t, fin_luc="2027-01-02"), _anh_cua, _nv)], ["", "", ""])


@ca("v1315 biên bản tài sản: chữ ký đúng người giao, người nhận theo lúc bấm; không truyền thì ô để ký tay")
def _ky_tai_san():
	bg = {"name": "BG-GIA", "ho_ten": "Nhận Giả", "nguoi_nhan": "n@gia.test", "nguoi_giao": "g@gia.test", "ten_nguoi_giao": "Giao Giả", "giao_luc": "2027-01-01 08:00:00", "nhan_luc": "2027-01-01 09:00:00", "gia_tri": 1000}
	goi = []
	s = ts.bien_ban_html(bg, {"name": "TB"}, "Công ty Giả", lambda a, b: goi.append((a, b)) or "anh:" + a)
	la("hỏi đúng hai người, đúng lúc", goi, [("g@gia.test", "2027-01-01 08:00:00"), ("n@gia.test", "2027-01-01 09:00:00")])
	dung("ảnh đúng thứ tự ô", s.index("anh:g@gia.test") < s.index("anh:n@gia.test"))
	la("không có ảnh", _chu(ts.bien_ban_html(bg, {"name": "TB"}, "Công ty Giả")).count("Ký, ghi rõ họ tên"), 2)


# ---------------------------------------------------------------- khuôn giấy

@ca("v1315 khuôn: vừa trang thì khối cuối sát đáy, hơi thừa thì đầu giấy gọn, dài thì chảy sang trang; bản in không khối màu; chữ người dùng đều được escape")
def _khuon():
	gon, dem = mg.chia_trang(50, 80)
	la("vừa", (gon, dem > 0), (False, True))
	la("hơi thừa", mg.chia_trang(mg.CAO - mg.DAU - 80 + 10, 80)[0], True)
	la("dài", mg.chia_trang(500, 80), (False, 0))
	la("đệm chừa sáu mm dưới khối cuối", mg.DAU + 50 + 80 + dem, mg.CAO - 6)
	la("vừa khít thì không đệm âm", mg.chia_trang(mg.CAO - mg.DAU - 80 - 2, 80), (False, 0))
	from vagabond import phong_chu
	cu, goi = phong_chu.bao_dam_phong, []
	phong_chu.bao_dam_phong = lambda: goi.append(1)
	try:
		dung("logo có ảnh", mg.logo_uri().startswith("data:image/png;base64,"))
	finally:
		phong_chu.bao_dam_phong = cu
	la("dựng tờ nào cũng chép phông trước", goi, [1])


@ca("v1315 khuôn: bộ dựng co trang thì phóng 1,25, giữ đúng cỡ thì không phóng; đo một lần rồi nhớ; đo hỏng thì theo site")
def _phong_to():
	import types
	from unittest.mock import patch

	import frappe

	nho, goi = {}, []
	kho = types.SimpleNamespace(get_value=nho.get, set_value=lambda k, v, **o: nho.update({k: v}))
	pdf, pypdf = types.ModuleType("frappe.utils.pdf"), types.ModuleType("pypdf")
	pdf.get_pdf = lambda html, **k: goi.append(html) or b""
	with patch.dict("sys.modules", {"frappe.utils.pdf": pdf, "pypdf": pypdf}), patch.object(frappe, "cache", lambda: kho, create=True):
		for trang, to in ((1, "1.25"), (2, "1")):
			nho.clear()
			pypdf.PdfReader = lambda f, trang=trang: types.SimpleNamespace(pages=[0] * trang)
			la("%d trang" % trang, (mg.phong_to(), mg.phong_to()), (to, to))
			to_giay = mg.to_giay(("đơn", "mẫu"), (60, 40), "", "", "")
			dung("vào kiểu của tờ", ".vgb-g{zoom:%s}@supports" % to in to_giay)
		la("mỗi loại chỉ đo một lần", len(goi), 2)
		nho.clear()
		pypdf.PdfReader = lambda f: 1 / 0
		la("đo hỏng", mg.phong_to(), "1.25")
	xanh, trang = (mg.to_giay(("đơn", "mẫu"), (60, 40), "", "", "", b) for b in (False, True))
	dung("bản gửi", 'class="vgb-g"' in xanh)
	dung("bản in", 'class="vgb-g g-in' in trang)
	dung("escape", "<script>" not in mg.ky([{"nhan": "A", "ten": "<script>"}]) + mg.bang_chu("<script>") + mg.chan("<script>", "<script>"))
	la("tiền", [mg.tien(x) for x in (0, 1234567, -5000, None)], ["0", "1.234.567", "-5.000", "0"])
	la("số lượng", [mg.tien(x, 3) for x in (2.5, 1500, 0.125)], ["2,5", "1.500", "0,125"])
	co = [mg.co_so("9" * n) for n in (6, 11, 14, 18)]
	dung("số tổng dài thì nhỏ dần: %s" % co, co == sorted(co, reverse=True) and co[-1] < co[0])


@ca("v1315 khuôn: ước chiều cao theo bề ngang thật của chữ; số chứng từ dài, dòng phụ nhiều mục phải tính đủ dòng để ô ký không rơi sang trang hai")
def _uoc_cao():
	la("số chứng từ xuống dòng", mg.so_dong("ACC-PINV-2026-00012", 36), 2)
	la("chữ ngắn một dòng", mg.so_dong("Bơ lạt", 56), 1)
	la("từ dài hơn ô tự bẻ", mg.so_dong("W" * 40, 20) > 5, True)
	phu = "Gốc: 10.000.000 đ  Đã giảm nợ trước: 2.000.000 đ  Chi đợt này: 4.000.000 đ  Còn nợ lúc in: 8.000.000 đ"
	la("bốn mục không ngắt giữa chừng chiếm hai dòng", round((mg.cao_hang([("a", 50, 10)], phu) - mg.cao_hang([("a", 50, 10)])) / 4.9), 2)
	la("chữ trống, chữ lạ không nổ", (mg.so_dong(None, 10), mg.rong_chu("日") > 0), (1, True))


def _don(**k):
	d = {"name": "DMH-GIA", "docstatus": 1, "supplier": "NCC-GIA", "supplier_name": "Nhà Giả", "net_total": 1000000, "grand_total": 1080000,
		"items": [{"item_code": "M1", "item_name": "Món Giả", "uom": "Kg", "qty": 10, "rate": 100000, "amount": 1000000, "warehouse": "Kho Giả", "item_tax_rate": '{"1331 - Giả": 8}'}],
		"taxes": [{"account_head": "1331 - Giả", "rate": 8, "tax_amount": 80000, "tax_amount_after_discount_amount": 80000}]}
	return dict(d, **k)


def _cong(ds):
	return sum((-1 if s.startswith("-") else 1) * int(re.sub(r"\D", "", s)) for vi, en, s in ds if vi != "Tiền hàng" and vi != "Giảm giá")


@ca("v1315 đơn đặt hàng: tạm tính, thuế, phí cộng đúng bằng tổng đơn; luôn có dòng thuế, đơn không thuế ghi rõ; giảm giá hiện riêng")
def _tien_don():
	la("thường", [(a, c) for a, b, c in ddh.dong_tien(_don())], [("Tạm tính", "1.000.000"), ("Thuế GTGT 8%", "80.000")])
	phi = _don(grand_total=1130000, taxes=_don()["taxes"] + [{"account_head": "6417 - Giả", "tax_amount": 50000}])
	la("có phí giao", (_cong(ddh.dong_tien(phi)), ddh.dong_tien(phi)[-1][2]), (1130000, "50.000"))
	giam = _don(net_total=900000, grand_total=972000, taxes=[dict(_don()["taxes"][0], tax_amount=72000, tax_amount_after_discount_amount=72000)])
	la("giảm giá", (_cong(ddh.dong_tien(giam)), [c for a, b, c in ddh.dong_tien(giam) if a == "Giảm giá"]), (972000, ["-100.000"]))
	het = _don(net_total=0, grand_total=0, taxes=[dict(_don()["taxes"][0], tax_amount_after_discount_amount=0)])
	la("giảm hết: thuế 0, không bịa phí khác", [(a, c) for a, b, c in ddh.dong_tien(het) if a.startswith("Thuế") or a == "Phí khác"], [("Thuế GTGT 8%", "0")])
	chua = _don(taxes=[{"account_head": "1331 - Giả", "rate": 8, "tax_amount": 80000}])
	la("ô sau giảm chưa có thì lấy số trước giảm", [c for a, b, c in ddh.dong_tien(chua) if a.startswith("Thuế")], ["80.000"])
	khong = _don(taxes=[], grand_total=1000000, taxes_and_charges="Không chịu thuế")
	khong["items"] = [dict(khong["items"][0], item_tax_rate="")]
	r = [x for x in ddh.dong_tien(khong) if x[0].startswith("Thuế GTGT")]
	la("không thuế vẫn có dòng thuế", [(a, c) for a, b, c in r], [("Thuế GTGT không chịu thuế", "0")])


D = {"dac_diem": lambda r: [], "ngay": "01/01/2027", "ngay_can": "02/01/2027", "ten_kho": "Kho Giả", "dia_chi": "9 Đường Giả", "nguoi_nhan": "Người Giả (Kho) · 0900 000 000", "nguoi_lap": "Lập Giả", "ngay_ky": "01/01/2027"}


@ca("v1315 đơn đặt hàng: đủ số đơn, món, địa chỉ, tổng; nhà cung cấp luôn để ô trống; nháp và huỷ ghi rõ trên giấy")
def _don_giay():
	s = ddh.dung(_don(), dict(D, chu_ky="anh:lap"))
	c = _chu(s)
	for x in ("DMH-GIA", "Món Giả", "Nhà Giả", "9 Đường Giả", "0900 000 000", "02/01/2027", "1.080.000", "Lập Giả"):
		dung("có " + x, x in c)
	la("đúng một chữ ký, ô nhà cung cấp trống", (s.count('src="anh:'), c.count("Ký, ghi rõ họ tên")), (1, 1))
	dung("nháp", "Bản nháp, chưa gửi" in _chu(ddh.dung(_don(docstatus=0), D)))
	dung("huỷ", "Đơn đã huỷ" in _chu(ddh.dung(_don(docstatus=2), D)))


@ca("v1315 đổi mẫu cũ: chép địa chỉ từng kho và người nhận sang ô cài đặt, đọc lại đúng kho; kho lạ hay mẫu lạ thì rỗng, không đoán")
def _mau_cu():
	cu = ('{% if "KA" in wh %}{% set wh_dc = "1 Đường Giả &amp; 2" %}{% elif "KB" in wh %}{% set wh_dc = "3 Đường Giả" %}{% endif %}'
		'<td>Người nhận: <b>Người Giả</b> (Kho) · 0900 000 000<br></td>')
	chu = ddh.tu_mau_cu(cu)
	la("ô cài đặt", chu.split("\n"), ["KA: 1 Đường Giả & 2", "KB: 3 Đường Giả", "Người nhận: Người Giả (Kho) · 0900 000 000"])
	la("kho B", ddh.doc_giao(chu, "Kho KB - TV"), ("3 Đường Giả", "Người Giả (Kho) · 0900 000 000"))
	la("kho lạ", ddh.doc_giao(chu, "Kho KC - TV"), ("", ""))
	la("chưa cài", ddh.doc_giao("", "Kho KA"), ("", ""))
	la("mẫu lạ", ddh.tu_mau_cu("<td>Người nhận: Ai đó</td>"), "")


@ca("v1315 giấy gửi khách: đã nhận một phần thì số lớn là phần còn lại; thu đủ là 0; hợp đồng cùng cách; đủ thông tin chuyển khoản")
def _khach():
	t = {"ngan_hang": "Ngân hàng Giả", "stk": "0000 0000", "ten": "CONG TY GIA", "noi_dung": "GIA 1", "tien": 700000, "anh": "", "loi": ""}
	d = {"ma_phieu": "CN-GIA", "khach": "K1", "ten_khach": "Khách Giả", "ngay_tao": "2027-01-01", "han_qr": "2027-01-10", "tong_tien": 1000000, "sepay": 300000,
		"dong": [{"ngay": "2027-01-01", "hoa_don": "HD-1", "so_gtgt": "11", "so_tien": 1000000}]}
	lon = lambda h: re.sub(r"\D", "", _chu(re.search(r'<table class="g-to".*?</table>', h, re.S).group(0)))
	for thu, mong in ((0, "1000000"), (300000, "700000"), (1000000, "0"), (1200000, "0")):
		la("công nợ đã nhận %d" % thu, lon(gk.cong_no(dict(d, sepay=thu), t, None, _nv, _bc)), mong)
	c = _chu(gk.cong_no(d, t, None, _nv, _bc))
	for x in ("Khách Giả", "HD-1", "Ngân hàng Giả", "0000 0000", "CONG TY GIA", "GIA 1", "10/01/2027", "chữ 700000"):
		dung("có " + x, x in c)
	h = {"ma_phieu": "HDT-GIA", "ten_khach": "Khách Giả", "so_hop_dong": "HĐ-1", "gia_tri_hd": 5000000, "so_tien": 2000000, "da_thu": 500000, "dot": [{"stt": 1, "noi_dung": "Cọc", "ty_le": "40%", "tinh_trang": "Đang thu", "so_tien": 2000000}]}
	la("hợp đồng còn", lon(gk.hop_dong(h, t, _nv, _bc)), "1500000")


@ca("v1315 biên bản bàn giao tiền và chứng từ: số thực nhận, chênh lệch thừa thiếu, trừ tạm ứng đúng số")
def _noi_bo():
	d = {"ma": "NQ-GIA", "ngay": "2027-01-01", "ca": [{"ca": "CA-1", "quay": "Q", "ngay": "2027-01-01", "tien_mat_dem": 900000}], "menh_gia": [{"menh_gia": 500000, "so_to": 1, "thanh_tien": 500000}],
		"tien_le_giu_lai": 100000, "tien_ky_vong": 800000, "tong_thuc_nhan": 500000, "lech": -300000, "ly_do_lech": "Lý do giả", "ten_nguoi_giao": "Giao Giả"}
	c = _chu(gn.ban_giao_tien(d, _nv, _bc))
	for x in ("800.000", "thiếu", "-300.000", "Lý do giả", "500.000", "chữ 500000"):
		dung("có " + x, x in c)
	dung("thừa", "+300.000" in _chu(gn.ban_giao_tien(dict(d, lech=300000), _nv, _bc)))
	dung("khớp thì không có dòng chênh", "Chênh lệch" not in _chu(gn.ban_giao_tien(dict(d, lech=0), _nv, _bc)))
	doc = {"name": "PC-GIA", "docstatus": 1, "paid_amount": 700000, "total_allocated_amount": 1000000}
	p = {"dong": [{"ngay": "", "so": "1", "nd": "A", "tien": 1000000}], "nhan_ma": ("Mã", "Code"), "ky": []}
	c = _chu(gn.chi_tien(doc, p))
	dung("trừ tạm ứng", "-300.000" in c and "700.000" in c and "Còn lại" in c)
	dung("trả đủ thì không trừ", "tạm ứng" not in _chu(gn.chi_tien(dict(doc, total_allocated_amount=700000), p)))


# ---------------------------------------------------------------- báo giá, giao hàng, giấy bếp

def _to_bao_gia(song_ngu, chu_ky=""):
	d = {"name": "BG-GIA", "song_ngu": song_ngu, "ten": "Tiệc Giả", "ten_en": "Fake party", "ten_khach": "Khách Giả", "ngay_bao_gia": "2027-01-01", "gia_da_gom_vat": 1,
		"ten_nguoi_lap_in": "Lập Giả", "tam_tinh": 1100000, "tong_cong": 1100000, "dat_coc_tien": 550000, "dat_coc_pt": 50, "thue_tien": 100000,
		"tom_tat_thue": {"theo_muc": [{"thue_pt": 10, "tien_hang": 1000000, "tien_thue": 100000}], "tien_hang": 1000000, "tien_thue": 100000, "tong_cong": 1100000},
		"dong": [{"loai": "Món", "ten_mon": "Bánh Giả", "ten_en": "Fake cake", "so_luong": 2.5, "dvt": "kg", "don_gia": 440000, "thanh_tien": 1100000, "thue_pt": 10, "danh_muc_vi": "Bánh", "danh_muc_en": "Cakes"}]}
	return gb.bao_gia(d, {"ten_ban": "Công ty Giả", "web_ban": "web.gia"}, {}, lambda u: "", _nv, _bc, ("Ngày Giả", "Fake day"), chu_ky)


@ca("v1315 báo giá: đủ dòng tiền và thuế, số lẻ giữ nguyên, bản tiếng Việt không lẫn phần dịch, chữ ký chỉ khi truyền vào")
def _bao_gia():
	hai, viet = _to_bao_gia(1), _to_bao_gia(0)
	for h in (hai, viet):
		c = _chu(h)
		for x in ("Bánh Giả", "2,5", "440.000", "1.000.000", "100.000", "1.100.000", "550.000", "Khách Giả", "Lập Giả"):
			dung("có " + x, x in c)
	dung("song ngữ có phần dịch", "Fake cake" in hai and "Fake day" in hai)
	dung("tiếng Việt thì không", not re.search("Fake|Quotation|VAT amount", _chu(viet)))
	la("không có chữ ký thì không có ảnh ký", _to_bao_gia(0).count("KYGIA"), 0)
	la("có thì đúng một lần", _to_bao_gia(0, "data:image/png;base64,KYGIA").count("KYGIA"), 1)


@ca("v1315 dòng thuế: không chịu thuế, thuế 0 vẫn phải in dòng thuế")
def _thue():
	for t in (0, None):
		dung("có dòng thuế", any("huế" in "".join(map(str, x)) for x in gb.dong_thue({"theo_muc": [{"thue_pt": t, "tien_hang": 1000, "tien_thue": 0}], "tien_hang": 1000, "tien_thue": 0, "tong_cong": 1000})))


@ca("v1315 hợp đồng: ô ký luôn để trống cho hai bên ký tay, đóng dấu; chữ lạ trong tên không thành mã trang")
def _hop_dong_ky():
	h = gb.ky_hd([("ĐẠI DIỆN BÊN A", "Party A", "Tên <b>Lạ</b>", "Giám đốc"), ("ĐẠI DIỆN BÊN B", "Party B", "Bán Giả", "Giám đốc")])
	dung("không ảnh", "<img" not in h)
	dung("an toàn", "<b>Lạ</b>" not in h and "Bán Giả" in h)


@ca("v1315 phiếu giao hàng cho khách và nội bộ: đủ người, địa chỉ, mã; không dùng chữ shipper")
def _giao():
	d = {"name": "VD-GIA", "ma_don": "DH-GIA", "ngay_giao": "2027-01-01", "tag_gio": "14:00", "khach": "Khách Giả", "sdt": "0900 000 000", "nguoi_nhan": "Nhận Giả", "sdt_nhan": "0900 000 001",
		"dia_chi": "1 Đường Giả", "ten_shipper": "Giao Giả", "mon": [{"item_name": "Bánh Giả", "qty": 3}]}
	khach = _chu(gb.phieu_giao(d, _nv))
	for x in ("VD-GIA", "Nhận Giả", "0900 000 001", "1 Đường Giả", "Bánh Giả", "Giao Giả"):
		dung("khách có " + x, x in khach)
	nb = _chu(gb.phieu_giao(dict(d, la_dieu_chuyen=1, chung_tu_goc="DC-GIA", ten_kho_xuat="Xuất Giả", ten_kho_nhan="Kho Nhận Giả"), _nv))
	for x in ("DC-GIA", "Xuất Giả", "Kho Nhận Giả"):
		dung("nội bộ có " + x, x in nb)
	dung("không shipper", "shipper" not in (khach + nb).lower())


@ca("v1315 phiếu giao hàng nội bộ của phiếu chuyển kho: hai liên, số lẻ không bị làm tròn, khác đơn vị thì không cộng, ô nhận để trống; nháp ghi rõ")
def _chuyen_kho():
	dong = [{"item_code": "MA-1", "item_name": "Bơ Giả", "uom": "Kg", "qty": 0.5, "s_warehouse": "Kho A - TV", "t_warehouse": "Kho B - TV", "material_request": "YC-GIA"},
		{"item_code": "MA-2", "item_name": "Hộp <i>Giả</i>", "uom": "Kg", "qty": 2}]
	d = {"ngay": "01/01/2027", "nguoi_soan": "Soạn Giả"}
	h = gn.giao_noi_bo({"name": "ST-GIA", "docstatus": 1, "items": dong}, d)
	c = _chu(h)
	la("hai liên", (c.count("Liên 1, kho giao giữ"), c.count("Liên 2, đi theo hàng, kho nhận giữ"), c.count("ST-GIA")), (1, 1, 4))
	for x in ("0,5", "2,5 Kg", "Kho A", "Kho B", "YC-GIA", "Soạn Giả", "không sửa số trên phiếu", "Xác nhận đã nhận hàng"):
		dung("có " + x, x in c)
	dung("bỏ đuôi công ty, chữ lạ an toàn", " - TV" not in c and "<i>Giả</i>" not in h)
	dung("đã chốt thì không ghi nháp", "nháp" not in c)
	c2 = _chu(gn.giao_noi_bo({"name": "ST-GIA", "docstatus": 0, "items": [dong[0], dict(dong[1], uom="Hộp")]}, d))
	dung("khác đơn vị thì đếm mặt hàng", "2 mặt hàng" in c2 and "2,5" not in c2)
	dung("nháp", "Phiếu nháp, chưa chốt" in c2)


@ca("v1315 kế hoạch sản xuất: ba bảng đủ số, nói rõ gom từ phiếu nào, quá hạn, bản nháp; số 0 vẫn in")
def _ke_hoach():
	doc = {"name": "KH-GIA", "docstatus": 0, "vgb_qua_han": 2, "material_requests": [{"material_request": "YC-1"}, {"material_request": "YC-2"}],
		"po_items": [{"item_code": "TP", "planned_qty": 12, "ordered_qty": 0, "stock_uom": "Cái", "warehouse": "Thành phẩm Giả - TV"}],
		"sub_assembly_items": [{"production_item": "BTP", "item_name": "Kem Giả", "bom_level": 1, "qty": 1250.5, "actual_qty": 300, "stock_uom": "Gram"}],
		"mr_items": [{"item_code": "NVL", "item_name": "Đường Giả", "quantity": 12500, "uom": "Gram", "actual_qty": 0}]}
	c = _chu(gn.ke_hoach(doc, {"ngay_bep": "02/01/2027", "nguoi_lap": "Lập Giả", "ten_mon": lambda m: "Bánh Giả"}))
	for x in ("02/01/2027", "BẢN NHÁP, CHƯA CHỐT", "2 phiếu yêu cầu", "YC-1", "YC-2", "2 phiếu quá hạn", "Bánh Giả", "12 Cái", "Kem Giả", "1.250,5 Gram", "Đường Giả", "12.500 Gram", "Bếp trưởng"):
		dung("có " + x, x in c)
	dung("chốt rồi thì không ghi nháp", "NHÁP" not in _chu(gn.ke_hoach(dict(doc, docstatus=1), {"ten_mon": lambda m: m})))


@ca("v1315 chữ ký gắn tay từ trước: ảnh JPG, WEBP vẫn hiện trên giấy; tệp không phải ảnh thì trống, không vỡ tờ")
def _nhung():
	try:
		from PIL import Image
	except ImportError:
		return

	for dang in ("PNG", "JPEG", "WEBP"):
		b = io.BytesIO()
		Image.new("RGB", (60, 20), (10, 10, 10)).save(b, dang)
		dung(dang, ck.nhung(b.getvalue()).startswith("data:image/png;base64,iVBOR"))
	la("không phải ảnh", [ck.nhung(x) for x in (b"", None, b"<svg/>", b"%PDF-1.4")], ["", "", "", ""])


@ca("v1315 giấy đề nghị hoàn ứng nhiều nhà cung cấp: ghi tên nhà ở từng dòng; một nhà thì không lặp")
def _nhieu_nha():
	hs = {"ma": "HU-GIA", "ngay": "2027-01-01", "ten_nhan": "Người Ứng Giả", "tong_tien": 300000, "trang_thai": "Nhap"}
	dong = [{"noi_dung": "Khoản 1", "ben_ban": "Nhà Giả Một", "so_tien": 100000}, {"noi_dung": "Khoản 2", "ben_ban": "Nhà Giả Hai", "so_tien": 200000}]
	c = _chu(gd.dung({"ho_so": hs, "dong": dong}, True, _nv, _bc))
	for x in ("Nhà Giả Một", "Nhà Giả Hai", "Gồm 2 nhà cung cấp", "100.000", "200.000", "300.000"):
		dung("có " + x, x in c)
	dung("một nhà thì không ghi Bên bán", "Bên bán" not in _chu(gd.dung({"ho_so": hs, "dong": dong[:1]}, True, _nv, _bc)))


@ca("v1315 báo giá: tờ nháp không mang chữ ký; đã gửi khách, bản đính thư gửi khách mới có; tên in khác người lập thì trống")
def _bao_gia_nhap():
	import frappe
	from vagabond import bao_gia as bg, chu_ky_nguoi as ck

	cu, cu_ck = frappe.db.get_value, ck.vgb_chu_ky
	frappe.db.get_value = lambda dt, ten, o=None, **k: "Lập Giả" if dt == "User" else "2027-01-01 08:00:00"
	ck.vgb_chu_ky = lambda nguoi, luc=None: "anh:%s" % nguoi
	try:
		d = {"name": "BG-GIA", "nguoi_lap": "a@gia.test", "ten_nguoi_lap_in": "Lập Giả"}
		la("nháp, trống trạng thái", [bg._chu_ky_nguoi_lap(dict(d, trang_thai=t)) for t in ("Nháp", "", None)], ["", "", ""])
		la("đã gửi", bg._chu_ky_nguoi_lap(dict(d, trang_thai="Đã gửi khách")), "anh:a@gia.test")
		la("đang gửi thư từ tờ nháp", bg._chu_ky_nguoi_lap(dict(d, trang_thai="Nháp"), True), "anh:a@gia.test")
		la("tên khác", bg._chu_ky_nguoi_lap(dict(d, trang_thai="Đã gửi khách", ten_nguoi_lap_in="Người Khác")), "")
	finally:
		frappe.db.get_value, ck.vgb_chu_ky = cu, cu_ck

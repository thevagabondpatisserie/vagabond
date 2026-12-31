"""v1311: mọi giấy A4 theo khuôn chung `mau_giay`, chữ ký chỉ của chính người đã bấm (anh Việt chốt 31/12/2026).

Phần thuần, dữ liệu giả. Tệp, quyền và mẫu in thật ở kiem_that cùng tên."""
import io
import re

from vagabond import chu_ky_nguoi as ck
from vagabond import don_dat_hang as ddh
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

@ca("v1311 chữ ký: ký lại không đổi giấy cũ, giấy ký lúc nào lấy bản đang dùng lúc đó; ký trước khi có chữ ký thì lấy bản đầu; chưa có thì trống")
def _ban():
	ban = [("2027-02-01 08:00:00", "moi"), ("2027-01-01 08:00:00", "cu")]
	la("giữa hai bản", ck.ban_theo_luc(ban, "2027-01-15 09:00:00"), "cu")
	la("sau bản mới", ck.ban_theo_luc(ban, "2027-02-02 09:00:00"), "moi")
	la("trước mọi bản", ck.ban_theo_luc(ban, "2026-12-01 09:00:00"), "cu")
	la("không ghi lúc ký", ck.ban_theo_luc(ban, None), "moi")
	la("chưa có", ck.ban_theo_luc([], "2027-01-15"), None)


@ca("v1311 chữ ký: người phải có là phụ trách bộ phận, phụ trách điểm trong Cài đặt nhân sự và người lập, duyệt chi; không gồm Administrator, Guest, ô trống")
def _phai():
	cd = {"bo_phan": {"A": {"phu_trach": ["a@gia.test", ""]}, "B": {}}, "diem": [{"phu_trach": "b@gia.test"}, {"phu_trach": None}]}
	la("gộp", ck.phai_co(cd, ["c@gia.test", "a@gia.test", "Administrator", "Guest"]), {"a@gia.test", "b@gia.test", "c@gia.test"})
	la("chưa cài gì", ck.phai_co({}, []), set())


@ca("v1311 chữ ký: chỉ nhận ảnh PNG dạng data URL; dạng khác, quá lớn, mã hỏng thì từ chối")
def _dang():
	la("đi về", ck.doc_data_url(ck.data_url(b"abc")), b"abc")
	for x in (None, "", "https://gia.test/a.png", "data:image/svg+xml;base64,AAAA", "data:image/png;base64,@@@", "data:image/png;base64," + "A" * (2 * 1024 * 1024)):
		la("từ chối " + str(x)[:24], ck.doc_data_url(x), None)


@ca("v1311 chữ ký: ảnh chụp trên giấy ngả màu, có bóng thì ra nét đen nền trong; ảnh trắng, tối đen, không phải ảnh đều báo lỗi (máy có Pillow)")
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

@ca("v1311 chứng từ thanh toán: chữ ký chỉ hiện khi đúng người đã bấm; bản nháp chưa gửi, chưa duyệt, đã huỷ không ai có chữ ký")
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


@ca("v1311 giấy đề nghị: thiếu lúc bấm hay thiếu người thì ô trống; hồ sơ nháp, từ chối, huỷ không mang chữ ký")
def _ky_de_nghi():
	hs = {"nguoi_tao": "a@gia.test", "nguoi_tao_ten": "A", "tao_luc": "2027-01-01", "fin_boi": "b@gia.test", "fin_ten": "B", "fin_luc": "", "gd_boi": "", "gd_ten": "", "gd_luc": "", "trang_thai": "Cho giam doc"}
	la("chỉ người đã bấm", [o["anh"] for o in gd.o_ky(hs, _anh_cua, _nv)], ["anh:a@gia.test", "", ""])
	for t in ("Nhap", "Tu choi", "Huy"):
		la(t, [o["anh"] for o in gd.o_ky(dict(hs, trang_thai=t, fin_luc="2027-01-02"), _anh_cua, _nv)], ["", "", ""])


@ca("v1311 biên bản tài sản: chữ ký đúng người giao, người nhận theo lúc bấm; không truyền thì ô để ký tay")
def _ky_tai_san():
	bg = {"name": "BG-GIA", "ho_ten": "Nhận Giả", "nguoi_nhan": "n@gia.test", "nguoi_giao": "g@gia.test", "ten_nguoi_giao": "Giao Giả", "giao_luc": "2027-01-01 08:00:00", "nhan_luc": "2027-01-01 09:00:00", "gia_tri": 1000}
	goi = []
	s = ts.bien_ban_html(bg, {"name": "TB"}, "Công ty Giả", lambda a, b: goi.append((a, b)) or "anh:" + a)
	la("hỏi đúng hai người, đúng lúc", goi, [("g@gia.test", "2027-01-01 08:00:00"), ("n@gia.test", "2027-01-01 09:00:00")])
	dung("ảnh đúng thứ tự ô", s.index("anh:g@gia.test") < s.index("anh:n@gia.test"))
	la("không có ảnh", _chu(ts.bien_ban_html(bg, {"name": "TB"}, "Công ty Giả")).count("Ký, ghi rõ họ tên"), 2)


# ---------------------------------------------------------------- khuôn giấy

@ca("v1311 khuôn: vừa trang thì khối cuối sát đáy, hơi thừa thì đầu giấy gọn, dài thì chảy sang trang; bản in không khối màu; chữ người dùng đều được escape")
def _khuon():
	gon, dem = mg.chia_trang(50, 80)
	la("vừa", (gon, dem > 0), (False, True))
	la("hơi thừa", mg.chia_trang(mg.CAO - mg.DAU - 80 + 10, 80)[0], True)
	la("dài", mg.chia_trang(500, 80), (False, 0))
	xanh, trang = (mg.to_giay(("đơn", "mẫu"), (60, 40), "", "", "", b) for b in (False, True))
	dung("bản gửi", 'class="vgb-g"' in xanh)
	dung("bản in", 'class="vgb-g g-in' in trang)
	dung("escape", "<script>" not in mg.ky([{"nhan": "A", "ten": "<script>"}]) + mg.bang_chu("<script>") + mg.chan("<script>", "<script>"))
	la("tiền", [mg.tien(x) for x in (0, 1234567, -5000, None)], ["0", "1.234.567", "-5.000", "0"])
	la("số lượng", [mg.tien(x, 3) for x in (2.5, 1500, 0.125)], ["2,5", "1.500", "0,125"])
	co = [mg.co_so("9" * n) for n in (6, 11, 14, 18)]
	dung("số tổng dài thì nhỏ dần: %s" % co, co == sorted(co, reverse=True) and co[-1] < co[0])


def _don(**k):
	d = {"name": "DMH-GIA", "docstatus": 1, "supplier": "NCC-GIA", "supplier_name": "Nhà Giả", "net_total": 1000000, "grand_total": 1080000,
		"items": [{"item_code": "M1", "item_name": "Món Giả", "uom": "Kg", "qty": 10, "rate": 100000, "amount": 1000000, "warehouse": "Kho Giả", "item_tax_rate": '{"1331 - Giả": 8}'}],
		"taxes": [{"account_head": "1331 - Giả", "rate": 8, "tax_amount": 80000, "tax_amount_after_discount_amount": 80000}]}
	return dict(d, **k)


def _cong(ds):
	return sum((-1 if s.startswith("-") else 1) * int(re.sub(r"\D", "", s)) for vi, en, s in ds if vi != "Tiền hàng" and vi != "Giảm giá")


@ca("v1311 đơn đặt hàng: tạm tính, thuế, phí cộng đúng bằng tổng đơn; luôn có dòng thuế, đơn không thuế ghi rõ; giảm giá hiện riêng")
def _tien_don():
	la("thường", [(a, c) for a, b, c in ddh.dong_tien(_don())], [("Tạm tính", "1.000.000"), ("Thuế GTGT 8%", "80.000")])
	phi = _don(grand_total=1130000, taxes=_don()["taxes"] + [{"account_head": "6417 - Giả", "tax_amount": 50000}])
	la("có phí giao", (_cong(ddh.dong_tien(phi)), ddh.dong_tien(phi)[-1][2]), (1130000, "50.000"))
	giam = _don(net_total=900000, grand_total=972000, taxes=[dict(_don()["taxes"][0], tax_amount=72000, tax_amount_after_discount_amount=72000)])
	la("giảm giá", (_cong(ddh.dong_tien(giam)), [c for a, b, c in ddh.dong_tien(giam) if a == "Giảm giá"]), (972000, ["-100.000"]))
	khong = _don(taxes=[], grand_total=1000000, taxes_and_charges="Không chịu thuế")
	khong["items"] = [dict(khong["items"][0], item_tax_rate="")]
	r = [x for x in ddh.dong_tien(khong) if x[0].startswith("Thuế GTGT")]
	la("không thuế vẫn có dòng thuế", [(a, c) for a, b, c in r], [("Thuế GTGT không chịu thuế", "0")])


D = {"dac_diem": lambda r: [], "ngay": "01/01/2027", "ngay_can": "02/01/2027", "ten_kho": "Kho Giả", "dia_chi": "9 Đường Giả", "nguoi_nhan": "Người Giả (Kho) · 0900 000 000", "nguoi_lap": "Lập Giả", "ngay_ky": "01/01/2027"}


@ca("v1311 đơn đặt hàng: đủ số đơn, món, địa chỉ, tổng; nhà cung cấp luôn để ô trống; nháp và huỷ ghi rõ trên giấy")
def _don_giay():
	s = ddh.dung(_don(), dict(D, chu_ky="anh:lap"))
	c = _chu(s)
	for x in ("DMH-GIA", "Món Giả", "Nhà Giả", "9 Đường Giả", "0900 000 000", "02/01/2027", "1.080.000", "Lập Giả"):
		dung("có " + x, x in c)
	la("đúng một chữ ký, ô nhà cung cấp trống", (s.count('src="anh:'), c.count("Ký, ghi rõ họ tên")), (1, 1))
	dung("nháp", "Bản nháp, chưa gửi" in _chu(ddh.dung(_don(docstatus=0), D)))
	dung("huỷ", "Đơn đã huỷ" in _chu(ddh.dung(_don(docstatus=2), D)))


@ca("v1311 đổi mẫu cũ: chép địa chỉ từng kho và người nhận sang ô cài đặt, đọc lại đúng kho; kho lạ hay mẫu lạ thì rỗng, không đoán")
def _mau_cu():
	cu = ('{% if "KA" in wh %}{% set wh_dc = "1 Đường Giả &amp; 2" %}{% elif "KB" in wh %}{% set wh_dc = "3 Đường Giả" %}{% endif %}'
		'<td>Người nhận: <b>Người Giả</b> (Kho) · 0900 000 000<br></td>')
	chu = ddh.tu_mau_cu(cu)
	la("ô cài đặt", chu.split("\n"), ["KA: 1 Đường Giả & 2", "KB: 3 Đường Giả", "Người nhận: Người Giả (Kho) · 0900 000 000"])
	la("kho B", ddh.doc_giao(chu, "Kho KB - TV"), ("3 Đường Giả", "Người Giả (Kho) · 0900 000 000"))
	la("kho lạ", ddh.doc_giao(chu, "Kho KC - TV"), ("", ""))
	la("chưa cài", ddh.doc_giao("", "Kho KA"), ("", ""))
	la("mẫu lạ", ddh.tu_mau_cu("<td>Người nhận: Ai đó</td>"), "")


@ca("v1311 giấy gửi khách: đã nhận một phần thì số lớn là phần còn lại; thu đủ là 0; hợp đồng cùng cách; đủ thông tin chuyển khoản")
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


@ca("v1311 biên bản bàn giao tiền và chứng từ: số thực nhận, chênh lệch thừa thiếu, trừ tạm ứng đúng số")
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

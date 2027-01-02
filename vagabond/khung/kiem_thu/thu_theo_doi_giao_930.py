"""v930 Trang theo dõi giao hàng cho khách (anh Việt duyệt ảnh 21/12/2026).

Link delivery.thevagabondpatisserie.com/<mã> gửi khách khi bánh rời tiệm. Ca kiểm
giữ các điều anh đã chốt khi duyệt ảnh: ba bước "The Vagabond đã xác nhận đơn, Đang vận
chuyển, Đã giao"; không nói còn mấy điểm giao trước; bản đồ chỉ khi đơn là điểm kế
tiếp; không giá; không nút gọi; nút nhắn tiệm chỉ khi đã giao; hết hạn 24 giờ sau
giao; không chữ "shipper", không gọi khách "anh/chị".

Dữ liệu giả cùng dạng, không đụng site.
"""

import datetime as dt
import json
import os
import re

from vagabond.khung.kiem_thu.nen import ca, dung, la

import sys  # noqa: E402
import types  # noqa: E402

# Frappe giả không có frappe.rate_limiter (theo_doi_giao dùng): dựng tạm như thu_banh_si_630.
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import theo_doi_giao_thuan as T  # noqa: E402
from vagabond import tin_tu_dong_thuan as TT  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MIEN = "delivery.thevagabondpatisserie.com"
MA = "k7m9pq2x4a"
BAY = dt.datetime(2026, 12, 22, 14, 12)


def _vd(**k):
	d = {"name": "VD-1", "trang_thai": "Đang giao", "kenh": "Shipper nội bộ", "ma_don": "VGB2612D0042",
		"ngay_giao": dt.date(2026, 12, 22), "gio_giao": "14:00-16:00", "gio_du_kien": "14:20 - 14:35",
		"dia_chi": "12 đường Số 3, phường Bến Thành", "lat": 10.772, "lng": 106.698,
		"roi_bep_luc": dt.datetime(2026, 12, 22, 13, 55), "giao_luc": None, "anh_giao": "",
		"tracking_url": "", "creation": dt.datetime(2026, 12, 21, 9, 12)}
	d.update(k)
	return d


MON = [{"ten": "Croissant Échiré", "ma_hang": "CRO-ECH", "so_luong": 4, "ghi_chu": "", "anh": "/files/cro.jpg"},
	{"ten": "Croquembouche", "ma_hang": "CQB-30", "so_luong": 1.0, "ghi_chu": "Chúc mừng sinh nhật mẹ", "anh": ""}]
VT = {"lat": 10.78, "lng": 106.69, "luc": dt.datetime(2026, 12, 22, 14, 10)}


def _chu(d):
	return json.dumps(d, ensure_ascii=False, default=str)


@ca("v930 đường: delivery/<mã>, /<mã>/anh và /theo-doi/<mã> trên mọi tên miền; mã sai dạng, đường lạ, tên miền khác thì không nhận")
def _duong():
	la("delivery", T.ma_tu_duong(MIEN, "/" + MA), (MA, ""))
	la("delivery có cổng, chữ hoa", T.ma_tu_duong("Delivery.TheVagabondPatisserie.com:443", "/" + MA + "/"), (MA, ""))
	la("ảnh", T.ma_tu_duong(MIEN, "/%s/anh" % MA), (MA, "anh"))
	la("dự phòng trên order", T.ma_tu_duong("order.thevagabondpatisserie.com", "/theo-doi/" + MA), (MA, ""))
	la("dự phòng ảnh", T.ma_tu_duong("app.thevagabondpatisserie.com", "/theo-doi/%s/anh" % MA), (MA, "anh"))
	la("app không nhận /<mã>", T.ma_tu_duong("app.thevagabondpatisserie.com", "/" + MA), None)
	for sai in ("/bep", "/" + MA[:-1], "/" + MA + "x", "/" + MA.upper(), "/k7m9pq2x4o", "/%s/khac" % MA, "/%s/anh/1" % MA, "/", ""):
		la("không nhận " + sai, T.ma_tu_duong(MIEN, sai), None)
	ma = T.tao_ma(lambda n: 0)
	dung("mã tạo ra hợp lệ", T.ma_hop_le(ma) and len(ma) == T.DO_DAI_MA)
	import secrets
	ds = {T.tao_ma(secrets.randbelow) for _ in range(200)}
	dung("200 mã ngẫu nhiên không trùng, đều hợp lệ", len(ds) == 200 and all(T.ma_hop_le(x) for x in ds))
	la("link", T.link(MA), "https://%s/%s" % (MIEN, MA))


@ca("v930 tên miền delivery chỉ phát trang theo dõi: /, /bep, /app về trang chủ tiệm; /api, /assets, ảnh, trang theo dõi đi tiếp; tên miền khác không đụng")
def _mien():
	nha = "https://thevagabondpatisserie.com"
	for d in ("/", "/bep", "/app", "/app/van-don", "/login", "/banh", "/theo-doi"):
		la("đưa về trang chủ " + d, T.chuyen_mien_giao(MIEN, d), nha)
	for d in ("/api/method/vagabond.theo_doi_giao.trang_thai", "/assets/vagabond/mau_in/Qualy.otf", "/files/a.jpg", "/" + MA, "/%s/anh" % MA,
			"/theo-doi/" + MA, "/favicon.ico"):
		la("đi tiếp " + d, T.chuyen_mien_giao(MIEN, d), "")
	for host in ("app.thevagabondpatisserie.com", "erp.thevagabondpatisserie.com", "thevagabondpatisserie.com", "abc.frappe.cloud"):
		la("không đụng " + host, T.chuyen_mien_giao(host, "/bep"), "")


@ca("v930 hết hạn: 24 giờ sau giờ giao; đơn huỷ hết ngay; chưa giao luôn mở; trang hết hạn không lộ gì của đơn")
def _han():
	g = dt.datetime(2026, 12, 22, 14, 31)
	dung("23 giờ 59", T.con_han("Đã giao", g, g + dt.timedelta(hours=23, minutes=59)))
	dung("24 giờ thì hết", not T.con_han("Đã giao", g, g + dt.timedelta(hours=24)))
	dung("huỷ thì hết", not T.con_han("Huỷ", None, g))
	dung("đang giao vẫn mở", T.con_han("Đang giao", None, g + dt.timedelta(days=3)))
	d = T.dung_trang(_vd(trang_thai="Đã giao", giao_luc=g), MON, g + dt.timedelta(hours=25), "Nguyễn Văn Minh")
	la("chỉ còn cờ hết hạn", d, {"het_han": 1})


@ca("v930 điểm kế tiếp: một đơn thì là; có thứ tự thì thứ tự nhỏ nhất; thiếu thứ tự hay trùng thứ tự thì không đoán")
def _ke_tiep():
	dung("một đơn", T.la_diem_ke_tiep("A", [{"name": "A", "thu_tu": 0}]))
	ds = [{"name": "A", "thu_tu": 3}, {"name": "B", "thu_tu": 1}, {"name": "C", "thu_tu": 2}]
	la("thứ tự nhỏ nhất", [x for x in "ABC" if T.la_diem_ke_tiep(x, ds)], ["B"])
	la("thiếu thứ tự", [x for x in "AB" if T.la_diem_ke_tiep(x, [{"name": "A", "thu_tu": 1}, {"name": "B", "thu_tu": 0}])], [])
	la("trùng thứ tự", [x for x in "AB" if T.la_diem_ke_tiep(x, [{"name": "A", "thu_tu": 1}, {"name": "B", "thu_tu": 1}])], [])
	dung("không có trong chuyến", not T.la_diem_ke_tiep("Z", ds))
	dung("rỗng", not T.la_diem_ke_tiep("A", []))


@ca("v930 đang giao, chưa tới lượt: người giao đủ tên kèm (Nhân viên giao hàng nội bộ), giờ dự kiến; KHÔNG bản đồ, KHÔNG đếm còn mấy điểm")
def _chua_toi():
	d = T.dung_trang(_vd(), MON, BAY, "Nguyễn Văn Minh", VT, ke_tiep=False)
	la("tiêu đề", d["tieu_de"], "Bánh đang trên đường giao")
	dung("giờ dự kiến và khung giờ", "Dự kiến tới <b>14:20 - 14:35</b>" in d["phu"] and d["lich"] == {"ngay": "Thứ 3, 22/12", "gio": "14h - 16h"})
	la("thẻ người giao", (d["the"]["loai"], d["the"]["ten"], d["the"]["nhan"], d["the"]["chu_cai"]),
		("nguoi", "Nguyễn Văn Minh", "(Nhân viên giao hàng nội bộ)", "M"))
	dung("không bản đồ dù có vị trí mới", "ban_do" not in d["the"])
	c = _chu(d)
	dung("không nói còn mấy điểm", not re.search(r"điểm giao|điểm nữa|tới lượt", c))
	la("ba bước đúng tên anh đặt", [b["ten"] for b in d["buoc"]], ["The Vagabond đã xác nhận đơn", "Đang vận chuyển", "Đã giao"])
	la("bước đang", [b["kieu"] for b in d["buoc"]], ["xong", "dang", "cho"])
	la("nhận bánh lúc", d["buoc"][1]["phu"], "Nhận bánh lúc 13:55")
	la("không nút nhắn tiệm khi đang giao", (d["nhan_tiem"], d["chu_nhan_tiem"]), (0, ""))
	la("tự làm mới", d["lam_moi"], 1)


@ca("v930 điểm kế tiếp, vị trí trong 10 phút: có bản đồ và khoảng cách; vị trí cũ hơn 10 phút thì bỏ bản đồ")
def _ban_do():
	d = T.dung_trang(_vd(), MON, BAY, "Nguyễn Văn Minh", VT, ke_tiep=True)
	la("tiêu đề", d["tieu_de"], "Bánh đang tới chỗ quý khách")
	la("bản đồ", d["the"]["ban_do"], {"lat": 10.78, "lng": 106.69, "luc": "14:10"})
	dung("khoảng cách", d["the"]["phu"].startswith("Còn khoảng ") and d["the"]["phu"].endswith(" km"))
	cu = dict(VT, luc=BAY - dt.timedelta(minutes=11))
	dung("vị trí cũ không hiện", "ban_do" not in T.dung_trang(_vd(), MON, BAY, "Nguyễn Văn Minh", cu, ke_tiep=True)["the"])
	dung("không vị trí", "ban_do" not in T.dung_trang(_vd(), MON, BAY, "Nguyễn Văn Minh", None, ke_tiep=True)["the"])
	la("dưới 1 km", T.chu_km(0.4), "dưới 1 km")
	la("2,4 km", T.chu_km(2.44), "2,4 km")


@ca("v930 gọi hãng xe: thẻ Tài xế hãng kèm link của hãng; chưa có tài xế thì chưa sang bước Đang vận chuyển")
def _hang_xe():
	d = T.dung_trang(_vd(kenh="Ahamove", roi_bep_luc=None, tracking_url="https://ahamove.com/s/thu"), MON, BAY)
	la("tiêu đề", d["tieu_de"], "Tài xế đang giao bánh")
	la("thẻ hãng", d["the"], {"loai": "hang_xe", "hang": "Ahamove", "link": "https://ahamove.com/s/thu"})
	la("bước", [b["kieu"] for b in d["buoc"]], ["xong", "dang", "cho"])
	d2 = T.dung_trang(_vd(kenh="GreenSM", roi_bep_luc=None, tracking_url=""), MON, BAY)
	la("chưa có tài xế", (d2["tieu_de"], d2["the"], [b["kieu"] for b in d2["buoc"]]),
		("The Vagabond đang\u00a0chuẩn\u00a0bị\u00a0bánh", None, ["xong", "cho", "cho"]))


@ca("v930 đã giao: ảnh giao hàng thành công, ba bước xong, nút nhắn tiệm với câu anh duyệt, thôi tự làm mới")
def _da_giao():
	g = dt.datetime(2026, 12, 22, 14, 31)
	d = T.dung_trang(_vd(trang_thai="Đã giao", giao_luc=g, anh_giao="/private/files/giao.jpg"), MON, g + dt.timedelta(hours=1),
		"Nguyễn Văn Minh")
	la("tiêu đề", d["tieu_de"], "Bánh đã tới tay quý khách")
	la("thẻ ảnh", d["the"], {"loai": "anh_giao", "phu": "14:31, Nguyễn Văn Minh trao cho người nhận"})
	la("ba bước xong", [b["kieu"] for b in d["buoc"]], ["xong"] * 3)
	la("bước Đã giao", d["buoc"][2]["phu"], "14:31 · có ảnh giao hàng thành công")
	la("nút nhắn tiệm", (d["nhan_tiem"], d["chu_nhan_tiem"]),
		(1, "Xin hãy nhắn tin cho The Vagabond nếu quý khách cần hỗ trợ về đơn hàng."))
	la("thôi làm mới", d["lam_moi"], 0)
	dung("không lộ đường tệp riêng tư", "/private/" not in _chu(d))


@ca("v930 mục bánh như giỏ hàng web: tên, mã, ảnh, số lượng, không ghi chú, mô tả; KHÔNG giá; chữ khách thấy không có shipper, anh/chị")
def _mon():
	d = T.dung_trang(_vd(), [dict(MON[0], gia=75000), MON[1]], BAY, "Nguyễn Văn Minh", VT, True)
	la("món", [(m["ten"], m["phu"], m["so_luong"]) for m in d["mon"]],
		[("Croissant Échiré", "Mã CRO-ECH", "4"), ("Croquembouche", "Mã CQB-30", "1")])
	dung("không ghi chú món", "Chúc mừng" not in _chu(d))
	dung("không giá", all(set(m) == {"ten", "phu", "anh", "so_luong"} for m in d["mon"]) and "75000" not in _chu(d))
	for tt in ({}, {"trang_thai": "Đã giao", "giao_luc": BAY}, {"kenh": "Ahamove", "tracking_url": "https://x"}):
		c = _chu(T.dung_trang(_vd(**tt), MON, BAY, "Nguyễn Văn Minh", VT, True)).lower()
		dung("không shipper, không anh/chị " + str(tt), "shipper" not in c and "anh/chị" not in c)
	la("khung giờ lạ giữ nguyên", T.khung_gio("sáng mai"), "khung giờ sáng mai")
	la("khung giờ có phút", T.khung_gio("9:30-11:00"), "khung giờ 9h30 - 11h")
	d2 = T.dung_trang(_vd(gio_du_kien="<script>"), MON, BAY, "Nguyễn Văn Minh")
	dung("chữ nhét HTML bị thoát", "<script>" not in d2["phu"] and "&lt;script&gt;" in d2["phu"])


@ca("v1271 chip ngày, giờ giao: khung giờ của đơn; giờ lẻ Pancake ghi kèm ngày thì KHÔNG hiện, ghi Trong ngày; đơn event hiện giờ của đơn; đã giao thì thôi")
def _lich():
	def g(**k):
		return T.dung_trang(_vd(**k), [], BAY)["lich"]
	la("khung", g(tag_gio="9h - 11h", gio_giao="02:00"), {"ngay": "Thứ 3, 22/12", "gio": "9h - 11h"})
	la("giờ lẻ (04:00, 17:00), trống", [g(gio_giao=x)["gio"] for x in ("04:00", "17:00", "04:00:00", "", None)], ["Trong ngày"] * 5)
	la("event", [g(gio_giao=x)["gio"] for x in ("2026-12-22 13:00", "2026-12-22 09:30:00", "2026-12-22 00:00")], ["13h", "9h30", "Trong ngày"])
	la("đã giao", g(trang_thai="Đã giao", giao_luc=BAY), None)
	for tt in ({"trang_thai": "Chờ giao", "roi_bep_luc": None}, {}, {"kenh": "BE"}):
		d = T.dung_trang(_vd(gio_giao="04:00", gio_du_kien="", **tt), [], BAY)
		dung("không chỗ nào ghi 04:00 " + str(tt), "04:00" not in _chu(d))


@ca("v930 xưng hô: chưa rõ anh hay chị thì tin tự động gọi \"quý khách\"; mọi tin mặc định điền khi chưa rõ không còn \"anh/chị\"")
def _xung():
	la("đầu câu viết hoa", TT.dien("[anh/chị] ơi, tiệm gửi [anh/chị] nha.", {}), "Quý khách ơi, tiệm gửi Quý khách nha.")
	la("dấu cũ anh/chị cũng thành quý khách", TT.dien("Cảm ơn [anh/chị].", {}, "anh/chị"), "Cảm ơn Quý khách.")
	la("đã rõ thì giữ", TT.dien("Cảm ơn [anh/chị].", {}, "chị"), "Cảm ơn chị.")
	for m in TT.MAU:
		c = TT.dien(m[7], TT.MAU_THU)
		dung("tin %s không có anh/chị" % m[0], "anh/chị" not in c.lower())
	ma = [m[0] for m in TT.MAU]
	dung("có tin Đã phân công giao và Bánh sắp tới", "dang_giao" in ma and "sap_toi" in ma)
	la("Đã phân công giao bắt buộc link", TT.mau("dang_giao")[5], ("[Link theo dõi]",))
	dung("Đã giao xong dùng được link", "[Link theo dõi]" in TT.mau("giao_xong")[6])
	dung("chữ mẫu không gọi shipper", all("shipper" not in m[7].lower() for m in TT.MAU))


@ca("v930 mẫu trang: có chỗ nhúng dữ liệu, chặn máy tìm kiếm, không nút gọi điện, không chữ shipper, giỏ hàng không giá; JSON nhúng chặn thoát thẻ script")
def _mau():
	with open(os.path.join(GOC, "vagabond", "templates", "theo_doi_giao.html"), encoding="utf-8") as f:
		h = f.read()
	dung("chỗ nhúng", "__DU_LIEU__" in h and "__MA__" in h)
	dung("noindex", 'name="robots" content="noindex' in h)
	dung("không gọi điện", "tel:" not in h and "Gọi tiệm" not in h)
	dung("không shipper", "shipper" not in h.lower())
	dung("không giá trong giỏ", "class=\"p\"" not in h and ".p{" not in h)
	dung("dùng khung giỏ hàng web", 'class="cart"' in h and 'class="dg"' in h and "dg-tren" in h and "dg-duoi" in h)
	dung("ảnh đi qua đường của trang, không đường tệp", "/theo-doi/' + MA + '/anh" in h)
	from vagabond import theo_doi_giao as G
	cu = G._doc_mau
	G._doc_mau = lambda: h
	try:
		ra = G.dung_html({"tieu_de": "</script><script>alert(1)</script>"}, MA)
	finally:
		G._doc_mau = cu
	dung("không thoát khỏi thẻ script", "</script><script>alert" not in ra and "<\\/script>" in ra)
	dung("mã đã điền", "var D = {" in ra and 'MA = "%s"' % MA in ra)


@ca("v930 hook before_request (ten_mien.truoc_request thật): delivery / và /bep chuyển 302 về trang chủ tiệm, không đọc Cài đặt; /<mã>, /api đi tiếp; POST không đụng; tên miền một nguồn")
def _hook_mien():
	from vagabond import ten_mien
	from vagabond.khung.kiem_thu.thu_ten_mien_605 import _chay_hook, _Req

	la("tên miền một nguồn", ten_mien.MIEN_GIAO, T.MIEN_GIAO)
	for d in ("/", "/bep", "/app/van-don"):
		e, doc, H = _chay_hook(_Req(MIEN, d))
		la("chuyển " + d, (e.code, e.get_response()), (302, ("REDIRECT", "https://thevagabondpatisserie.com", 302)))
		la("không đọc Cài đặt " + d, doc, [])
	for d in ("/" + MA, "/%s/anh" % MA, "/api/method/vagabond.theo_doi_giao.trang_thai", "/assets/vagabond/mau_in/Qualy.otf"):
		e, doc, H = _chay_hook(_Req(MIEN, d))
		la("đi tiếp " + d, e, None)
	e, doc, H = _chay_hook(_Req(MIEN, "/bep", method="POST"))
	la("POST không đụng", e, None)


class _Cache:
	def __init__(self):
		self.o, self.han = {}, {}

	def set_value(self, k, v, expires_in_sec=None):
		self.o[k], self.han[k] = v, expires_in_sec

	def get_value(self, k):
		return self.o.get(k)

	def delete_value(self, k):
		self.o.pop(k, None)


@ca("v930 Codex #917: vị trí người giao lưu khoá riêng từng người, có hạn thật 30 phút (điện thoại tắt giữa chừng vẫn tự xoá); hết đơn thì xoá ngay; người khác không đè")
def _vi_tri_han():
	import types
	import unittest.mock as um

	from vagabond import theo_doi_giao as G

	c = _Cache()
	dang = {"a@x": 1, "b@x": 1}
	gia = types.SimpleNamespace(cache=lambda: c, session=types.SimpleNamespace(user="a@x"))
	with um.patch.object(G, "frappe", gia), um.patch.object(G, "_kiem_quyen", lambda: None), \
			um.patch.object(G, "_dang_cho", lambda u: dang.get(u)), um.patch.object(G, "now_datetime", lambda: BAY), \
			um.patch.object(G, "get_datetime", lambda x: dt.datetime.fromisoformat(str(x))):
		la("lưu", G.bao_vi_tri(10.78, 106.69), {"luu": 1})
		gia.session.user = "b@x"
		G.bao_vi_tri(10.70, 106.60)
		la("hai khoá riêng, đều có hạn 30 phút", sorted(c.han.items()), [("vgb_vi_tri_giao:a@x", 1800), ("vgb_vi_tri_giao:b@x", 1800)])
		la("đọc đúng người", (G._vi_tri("a@x")["lat"], G._vi_tri("b@x")["lat"]), (10.78, 10.70))
		dang["a@x"] = 0
		gia.session.user = "a@x"
		la("hết đơn đang chở thì không lưu", G.bao_vi_tri(10.79, 106.69), {"luu": 0})
		la("và xoá ngay", (G._vi_tri("a@x"), G._vi_tri("b@x")["lat"]), (None, 10.70))
		la("toạ độ sai không lưu", G.bao_vi_tri(200, 106), {"luu": 0})


@ca("v930 Codex #917: ảnh món đọc ô image của Item (v16 không có website_image); ảnh riêng tư không ra trang khách")
def _anh_item():
	import types
	import unittest.mock as um

	from vagabond import theo_doi_giao as G

	hoi = []

	def gv(dt_, ten, cot, **k):
		hoi.append((dt_, cot))
		if not isinstance(cot, str):
			raise Exception("Unknown column")
		return {"CRO": "/files/cro.jpg", "BI": "/private/files/bi.jpg"}.get(ten)

	gia = types.SimpleNamespace(db=types.SimpleNamespace(get_value=gv))
	with um.patch.object(G, "frappe", gia):
		la("ảnh công khai", G._anh_mon("CRO"), "/files/cro.jpg")
		la("ảnh riêng tư bỏ", G._anh_mon("BI"), "")
		la("không mã", G._anh_mon(""), "")
	la("chỉ hỏi ô image", sorted({x for x in hoi}), [("Item", "image")])


@ca("v930 Codex #917: màn Vận đơn mở lúc chưa chở đơn (máy chủ trả luu 0) thì nghỉ 5 phút; bấm Đã lấy bánh thì bật lại gửi vị trí ngay (chạy thật trong node, hanh_vi/vi_tri_giao_930.js)")
def _vi_tri_node():
	import subprocess

	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "vi_tri_giao_930.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("kết quả", k, {"lan_dau_xem": 1, "sau_luu0_tat": True, "mo_lai_man_trong_5_phut": 1, "sau_bat_dau": 2, "dang_xem": True})

"""v757 Tin tự động gửi khách trong Chat tư vấn khách (anh Việt duyệt 09/12/2026).

Ca kiểm tầng khung:
  - phép thuần (tin_tu_dong_thuan): chữ mặc định xưng anh/chị, điền ô, viết hoa đầu câu,
    bỏ dòng trống, xưng hô theo thứ tự, cửa lưu chặn ô thiếu, số tài khoản, link sai;
    luật mời đánh giá Google (phàn nàn 7 ngày, 90 ngày một lần, chưa khai link);
  - đường chạm hệ trên kho giả: tin tắt không gửi, tin bật gửi một lần theo khoá,
    hết giờ nhắn ghi dòng nội bộ, Vận đơn tìm đúng hội thoại, Lên đơn xếp tin Xác nhận
    đơn, câu hẹn ngoài giờ theo công tắc mới, câu hẹn cũ đã sửa vẫn dùng, nút Mời đánh giá;
  - màn Cài đặt và ô soạn chạy thật trong node (hanh_vi/tin_tu_dong_757.js).

Dữ liệu giả cùng dạng, không đụng site.
"""

import datetime as dt
import json
import os
import re
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem
from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo, frappe

import sys  # noqa: E402
import types  # noqa: E402

# Frappe giả không có frappe.rate_limiter (theo_doi_giao dùng): dựng tạm như thu_banh_si_630.
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import hop_thu_thuan as t  # noqa: E402
from vagabond import tin_tu_dong_thuan as T  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CH = [{"ma": "Q1", "ten": "Cửa hàng Một"}, {"ma": "Q3", "ten": "Cửa hàng Ba"}]
LINK = "https://g.page/r/thu-q3/review"


# ================================================================ phép thuần

@ca("v757 chữ mặc định: mười tin đều lưu được, không tin nào gọi khách là \"mình\", tin có link bắt buộc ô link")
def _mac_dinh():
	la("đủ mười lăm tin (v761 thêm tin Gửi form đặt bánh, v930 thêm tin phân công giao kèm link, Bánh sắp tới, v1149 Hỏi trước khi giao, v1156 Báo đơn đã huỷ)", len(T.MAU), 15)
	for m in T.MAU:
		la("chữ mặc định lưu được: " + m[1], T.kiem_chu(m[0], m[7]), [])
		dung("không gọi mình: " + m[1], "mình" not in m[7].lower())
	la("tin Sales bấm không có công tắc", sorted(m[0] for m in T.MAU if m[3] == "sales"), ["danh_gia", "form", "huy_don", "qr", "the"])
	la("bật sẵn: câu hẹn và hai tin theo dõi giao hàng v930 (anh duyệt 21/12), tin khác tắt", [m[0] for m in T.MAU if m[4]], ["hen", "dang_giao", "sap_toi"])


@ca("v757 điền ô: [anh/chị] theo cách gọi, đầu câu viết hoa; ô trống bỏ cả dòng nhãn; ngoặc rỗng không lọt; ô lạ không tới khách")
def _dien():
	chu = T.dien(T.mau("xac_nhan")[7], {"[Mã đơn]": "CHT2612D0042", "[Danh sách món]": "- 2 x Bánh Thử", "[Cách nhận]": "Nhận tại Cửa hàng Ba",
		"[Giờ nhận]": "14:00-16:00", "[Ngày nhận]": "24/12", "[Địa chỉ]": "", "[Tổng tiền]": "780.000", "[Thanh toán]": ""}, "chị")
	la("xác nhận đơn tại quầy", chu, "The Vagabond xin xác nhận đơn hàng CHT2612D0042 của chị:\n- 2 x Bánh Thử\nNhận tại Cửa hàng Ba lúc 14:00-16:00 ngày 24/12\n"
		"Tổng tiền: 780.000 đ\nVui lòng kiểm tra thông tin và phản hồi nếu cần điều chỉnh.")
	la("không rõ gọi quý khách (anh Việt 21/12), đầu tin viết hoa", T.dien("[anh/chị] ơi, tiệm gửi [anh/chị] nha.", {}), "Quý khách ơi, tiệm gửi Quý khách nha.")
	la("ô lạ bỏ", T.dien("Mã [Mã lạ] nè", {}), "Mã nè")


@ca("v757 xưng hô: Sales chọn > giới tính hồ sơ > khách tự xưng (chỉ một chữ, có dấu) > anh/chị")
def _xung():
	la("Sales chọn thắng hồ sơ", T.xung_ho("Anh", "Female", ["chị cần bánh"]), "anh")
	la("hồ sơ nữ", T.xung_ho("", "Female", []), "chị")
	la("khách tự xưng chị", T.xung_ho("", None, ["Chị muốn đặt bánh"]), "chị")
	la("cả hai chữ thì không đoán", T.xung_ho("", None, ["anh chị ơi"]), "anh/chị")
	la("không dấu không đoán", T.xung_ho("", None, ["cho chi hoi chi tiet"]), "anh/chị")


@ca("v757 cửa lưu: chỉ lưu chữ khác mặc định; tin QR thiếu [Link QR], chữ có số tài khoản, ô lạ, link không https đều bị chặn; công tắc 0 giữ là tắt")
def _kiem_luu():
	cu = T.doc_cai("")
	j, loi = T.kiem_luu(cu, {"tin": {"hen": {"bat": 0}, "qr": {"chu": "Dạ gửi [anh/chị] mã QR: [Link QR]"}}, "link_danh_gia": {"Q3": LINK}})
	la("lưu được", loi, [])
	d = json.loads(j)
	la("câu hẹn tắt, chữ mặc định không lưu", d["tin"]["hen"], {"bat": 0})
	la("tin QR chỉ lưu chữ, không công tắc", d["tin"]["qr"], {"chu": "Dạ gửi [anh/chị] mã QR: [Link QR]"})
	la("đọc lại: tắt là tắt (0 không thành mặc định)", T.doc_cai(j)["tin"]["hen"]["bat"], 0)
	la("đọc lại link", T.doc_cai(j)["link_danh_gia"], {"Q3": LINK})
	for d2, nhan in (({"tin": {"qr": {"chu": "Dạ gửi mã QR ạ"}}}, "phải có ô [Link QR]"),
			({"tin": {"hen": {"chu": "Chuyển vào 0123456789 nha"}}}, "giống số tài khoản"),
			({"tin": {"hen": {"chu": "Chào [Tên khách]"}}}, "không điền được"),
			({"tin": {}, "link_danh_gia": {"Q3": "http://g.page/r/x"}}, "https://")):
		_j, loi = T.kiem_luu(cu, d2)
		dung("chặn: " + nhan, any(nhan in x for x in loi))


@ca("v757 mời đánh giá: có phàn nàn 7 ngày thì khoá; mời rồi chưa đủ 90 ngày thì khoá; chưa khai link thì khoá; \"không ngon\" không phải lời khen")
def _danh_gia_thuan():
	la("phàn nàn", T.quyet_danh_gia(True, None, True)[0], 0)
	la("89 ngày", T.quyet_danh_gia(False, 89, True)[0], 0)
	la("90 ngày được", T.quyet_danh_gia(False, 90, True), (1, ""))
	la("chưa link", T.quyet_danh_gia(False, None, False)[0], 0)
	dung("khen", T.co_khen(["Bánh ngon quá tiệm ơi"]))
	dung("không ngon không phải khen", not T.co_khen(["Bánh hôm nay không ngon"]))


@ca("v757 một nguồn: không còn câu QR, câu thẻ tự viết ở hop_thu_thuan; mọi đường gửi QR, link thẻ đi qua tin_tu_dong.soan")
def _mot_nguon():
	dung("bỏ cau_gui_qr", not hasattr(t, "cau_gui_qr"))
	dung("bỏ cau_gui_the", not hasattr(t, "cau_gui_the"))
	con = []
	for goc, _d, tep in os.walk(os.path.join(GOC, "vagabond")):
		if "kiem_thu" in goc or "kiem_that" in goc or "node_modules" in goc:
			continue
		for f in tep:
			if f.endswith(".py"):
				s = open(os.path.join(goc, f), encoding="utf-8").read()
				if "cau_gui_qr(" in s or "cau_gui_the(" in s:
					con.append(f)
	la("không tệp nào tự viết câu QR, thẻ", con, [])
	from vagabond import hop_thu_tro_ly as tl

	for x in ("anh", "chị", "anh/chị"):
		luat = tl.LUAT_SALES_GUI_KHACH % {"kenh": "Facebook", "goi": tl.cach_goi(x)}
		dung("luật trợ lý không dặn gọi mình (%s)" % x, 'thì gọi "mình"' not in luat and 'Không bao giờ gọi khách là "mình"' in luat)
	# Anh Việt 02/01/2027: trong chat xưng đúng anh, chị; chưa rõ thì hỏi kèm tên, không gọi "quý khách".
	g = tl.cach_goi("anh/chị", "Thu Giả 🌸")
	dung("chưa rõ thì hỏi anh hay chị kèm tên", "anh hay chị Thu Giả ạ?" in g and 'Không gọi "quý khách"' in g)
	la("đã rõ thì không hỏi", tl.cach_goi("chị", "Thu Giả"), 'gọi khách là "chị".')
	la("tên khách tự đặt: bỏ tên tạm, tên quá dài, dấu câu và xuống dòng", [tl.ten_de_hoi(x) for x in ("Khách Facebook", "a" * 41, 'Thu"\nGiả.', None)], ["", "", "Thu Giả", ""])
	dung("không có tên thì câu hỏi vẫn trọn", "anh hay chị ạ?" in tl.cach_goi("anh/chị"))
	from vagabond import tin_tu_dong_thuan as TT

	la("nhắc người nhận, gọi người trực chat thì không phải tự xưng; tự xưng vẫn nhận; Sales chọn thì theo Sales",
		[TT.xung_ho(c, "", [x]) for c, x in (("", "Bánh tặng chị gái giá bao nhiêu?"), ("", "tặng cho anh ạ"), ("", "anh trai em thích vị gì"), ("", "Chị ơi còn bánh không"),
			("", "Cho chị hỏi giá"), ("", "chị tặng chị gái"), ("", "anh đặt bánh mừng chị nhà"), ("chị", "Bánh tặng anh trai"))],
		["anh/chị"] * 4 + ["chị", "chị", "anh", "chị"])
	from vagabond import skill_tra_loi as SK

	mau = [x for x in SK.skill().split("\n") if x.startswith('- "')]
	la("câu mẫu của skill: không Quý khách, không chiếc", [x for x in mau if re.search("quý khách|chiếc", x, re.I)], [])


# ================================================================ đường chạm hệ

class KhoTd(Kho):
	"""Kho giả thêm phép lọc "like" và "is set" mà tin_tu_dong dùng."""

	@staticmethod
	def _khop(r, loc):
		if isinstance(loc, dict):
			them = {}
			for k, v in loc.items():
				if isinstance(v, (list, tuple)) and v[0] == "like":
					if not str(r.get(k) or "").startswith(v[1].rstrip("%")):
						return False
				elif isinstance(v, (list, tuple)) and v[0] == "is":
					if not r.get(k):
						return False
				else:
					them[k] = v
			loc = them
		return Kho._khop(r, loc)

	def tim(self, dtp, loc):
		return [r for r in self.bang.get(dtp, {}).values() if self._khop(r, loc)]


class MoiTd(Moi):
	def __enter__(self):
		hk = super().__enter__()
		from vagabond import tin_tu_dong as td

		self.va3 = [um.patch.object(td, "now_datetime", lambda: BAY_GIO), um.patch.object(td, "get_datetime", frappe.utils.get_datetime),
			um.patch.object(td, "ds_cua_hang", lambda: list(CH))]
		for v in self.va3:
			v.start()
		return hk

	def __exit__(self, *a):
		for v in self.va3:
			v.stop()
		super().__exit__(*a)


def _kho(tin=None, link=None, gio=1, **cd):
	k = KhoTd(dict(CD_BAT, tin_tu_dong=json.dumps({"tin": tin or {}, "link_danh_gia": link or {}}), **cd))
	_ht_mo(k, gio)
	return k


def _tin(k):
	return list(k.bang["Vagabond Tin Nhan"].values())


@ca("v757 gửi theo sự kiện: tin tắt không gửi; tin bật gửi đúng chữ đã điền và xưng chị theo chip; chạy lại cùng khoá không gửi lần hai")
def _gui_su_kien():
	from vagabond import tin_tu_dong as td

	k = _kho()
	goi = []
	with MoiTd(k) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "mid"):
		la("tin tắt", td.gui_su_kien("giao_xong", "HT-1", {"[Mã đơn]": "CHT2612D0001"}, "td:gg:VD-1"), "tat")
		la("xếp khi tắt", td.xep("giao_xong", "HT-1", {}, "td:gg:VD-1"), 0)
	la("không gửi, không ghi", (goi, _tin(k), k.hang_doi), ([], [], []))
	k = _kho({"giao_xong": {"bat": 1}})
	k.bang["Vagabond Hoi Thoai"]["HT-1"]["xung_ho"] = "Chị"
	goi = []
	with MoiTd(k) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "mid-%d" % len(goi)):
		la("lần một gửi", td.gui_su_kien("giao_xong", "HT-1", {"[Mã đơn]": "CHT2612D0001"}, "td:gg:VD-1"), "gui")
		la("lần hai cùng khoá", td.gui_su_kien("giao_xong", "HT-1", {"[Mã đơn]": "CHT2612D0001"}, "td:gg:VD-1"), "da_co")
	la("kênh nhận một tin", len(goi), 1)
	dung("chữ đã điền, gọi chị", goi and goi[0].startswith("Đơn hàng CHT2612D0001 đã được giao thành công. Trân trọng cảm ơn chị"))
	dung("không còn ngoặc vuông", goi and "[" not in goi[0])
	la("dòng gửi mang khoá sự kiện, nguồn Hệ thống", [(x["khoa_gui"], x["nguon"]) for x in _tin(k)], [("td:gg:VD-1", "Hệ thống")])


@ca("v757 hết giờ nhắn (quá 24 giờ Facebook): không gửi, ghi MỘT dòng nội bộ \"Chưa gửi tin ...\" để Sales gọi khách; chạy lại không ghi thêm")
def _het_gio():
	from vagabond import tin_tu_dong as td

	k = _kho({"xac_nhan": {"bat": 1}}, gio=30)
	goi = []
	with MoiTd(k) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "mid"):
		la("lần một bị chặn", td.gui_su_kien("xac_nhan", "HT-1", {"[Mã đơn]": "CHT2612D0002"}, "td:xn:D-1"), "chan")
		la("lần hai", td.gui_su_kien("xac_nhan", "HT-1", {"[Mã đơn]": "CHT2612D0002"}, "td:xn:D-1"), "da_co")
	la("kênh không nhận", goi, [])
	r = _tin(k)
	la("một dòng nội bộ", [x["chieu"] for x in r], ["Nội bộ"])
	dung("câu nói rõ tin nào chưa gửi", r[0]["noi_dung"].startswith("Chưa gửi tin Xác nhận đơn cho khách: "))


def _don(k, ten="DON-1", pid="P-77", ma="CHT2612D0003", p=None):
	k.bang["Vagabond Don Hop Thu"][ten] = {"name": ten, "hoi_thoai": "HT-1", "trang_thai": "Đã lên đơn", "don_pancake": pid, "ma_don": ma,
		"du_lieu": json.dumps(p or {"cua_hang": "Q3", "khung_gio": "14:00-16:00"}), "tong": 780000}


@ca("v757 Vận đơn: tìm hội thoại theo mã đơn Pancake rồi theo mã CHT; gọi xe không có link theo dõi thì không gửi; Vận đơn không từ chat thì thôi; tin tắt không xếp. v930: link là trang theo dõi của tiệm, tạo mã lỗi thì dùng link hãng")
def _van_don():
	import re

	from vagabond import theo_doi_giao as G
	from vagabond import tin_tu_dong as td
	from vagabond.khung.kiem_thu.nen import Doi

	def _loi(vd):
		raise RuntimeError("gia lap")

	k = _kho({"goi_xe": {"bat": 1}, "san_sang": {"bat": 1}})
	k.bang["Van Don"] = {"VD-1": {"name": "VD-1"}}
	_don(k)
	_don(k, "DON-2", "", "CHT2612D0009")
	with MoiTd(k):
		vd = Doi({"name": "VD-1", "pancake_id": "P-77", "kenh": "Ahamove", "tracking_url": "https://ahamove.com/s/thu", "booking_id": "AHA-123"})
		la("gọi xe theo mã Pancake", td.sau_van_don(vd, "goi_xe"), 1)
		with um.patch.object(G, "link_cua", _loi):
			la("tạo mã lỗi vẫn gửi bằng link hãng", td.sau_van_don(Doi(vd, name="VD-4", booking_id="AHA-4"), "goi_xe"), 1)
		with um.patch.object(G, "link_cua", lambda v: ""):
			la("gọi xe chưa có link", td.sau_van_don(Doi(vd, tracking_url=""), "goi_xe"), 0)
		la("theo mã CHT", td.sau_van_don(Doi({"name": "VD-2", "ma_don": "CHT2612D0009", "diem_pickup": "Q3"}), "san_sang"), 1)
		la("không từ chat", td.sau_van_don(Doi({"name": "VD-3", "pancake_id": "P-khac"}), "san_sang"), 0)
		la("tin tắt", td.sau_van_don(vd, "giao_xong"), 0)
	x = [a[1] for a in k.hang_doi]
	la("ba việc nền", [(v["ma"], v["ht"], v["khoa"]) for v in x],
		[("goi_xe", "HT-1", "td:gx:VD-1:AHA-123"), ("goi_xe", "HT-1", "td:gx:VD-4:AHA-4"), ("san_sang", "HT-1", "td:ss:VD-2")])
	lk = x[0]["gia_tri"]["[Link theo dõi]"]
	# v1085: tên miền giao hàng, đuôi là mã của đơn (một link cho cả đơn); mã theo dõi riêng vẫn nằm trên Vận đơn.
	dung("link là trang của đơn: " + lk, re.fullmatch(r"https://delivery\.thevagabondpatisserie\.com/CHT2612D0003-[2-9a-z]{8}", lk))
	dung("Vận đơn có mã theo dõi", re.fullmatch(r"[2-9a-z]{10}", k.bang["Van Don"]["VD-1"].get("ma_theo_doi") or ""))
	la("ô link hãng khi tạo mã lỗi, hãng, cửa hàng", (x[1]["gia_tri"]["[Link theo dõi]"], x[0]["gia_tri"]["[Hãng xe]"], x[2]["gia_tri"]["[Cửa hàng]"]),
		("https://ahamove.com/s/thu", "Ahamove", "Cửa hàng Ba"))
	dung("xếp sau commit, không trùng việc", all(v.get("enqueue_after_commit") and v.get("deduplicate") for v in x))


@ca("v757 Lên đơn: tin Xác nhận đơn xếp việc nền với khoá theo bản nháp, ô danh sách món, tổng tiền; tin tắt thì không xếp")
def _len_don():
	from vagabond import tin_tu_dong as td
	from vagabond.khung.kiem_thu.nen import Doi

	p = {"mon": [{"ma": "M1", "ten": "Bánh Thử", "sl": 2}], "tai_quay": 0, "dia_chi": "12 Đường Thử", "ngay": "2026-12-24",
		"khung_gio": "14:00-16:00", "thanh_toan": "chuyen_khoan", "cua_hang": "Q3"}
	d = Doi({"name": "DON-1", "hoi_thoai": "HT-1", "ma_don": "CHT2612D0004", "tong": 780000})
	k = _kho()
	with MoiTd(k):
		la("tắt", td.sau_len_don(d, p), 0)
	k = _kho({"xac_nhan": {"bat": 1}})
	with MoiTd(k):
		la("bật", td.sau_len_don(d, p), 1)
	v = k.hang_doi[0][1]
	la("khoá, món, tổng, ngày", (v["khoa"], v["gia_tri"]["[Danh sách món]"], v["gia_tri"]["[Tổng tiền]"], v["gia_tri"]["[Ngày nhận]"]),
		("td:xn:DON-1", "- 2 x Bánh Thử", "780.000", "24/12"))


@ca("v757 câu hẹn ngoài giờ: tắt ở mục mới thì không gửi; câu đã sửa ở ô cũ (trước v757) vẫn dùng; câu cũ mặc định gọi \"mình\" thì đổi sang chữ mới")
def _cau_hen():
	from vagabond import hop_thu_tro_ly as tl
	from vagabond import tin_tu_dong as td

	k = _kho({"hen": {"bat": 0}})
	goi = []
	with MoiTd(k) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "mid"):
		la("tắt thì không gửi", tl._gui_cau_hen("HT-1", hk.cd(), BAY_GIO), 0)
	la("kênh không nhận", goi, [])
	k = _kho(cau_hen="Dạ tiệm nghỉ rồi, mai em trả lời [anh/chị] nha.")
	with MoiTd(k) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "mid"):
		tl._gui_cau_hen("HT-1", hk.cd(), BAY_GIO)
		tl._gui_cau_hen("HT-1", hk.cd(), BAY_GIO)
	la("câu cũ đã sửa, một lần mỗi ngày", goi, ["Dạ tiệm nghỉ rồi, mai em trả lời Quý khách nha."])
	k = _kho(cau_hen=t.CAU_HEN_MAC_DINH)
	with MoiTd(k) as hk:
		x = td.cai(hk.cd())["tin"]["hen"]
	la("câu mặc định cũ thay bằng chữ mới", (x["chu"], x["da_sua"]), (T.mau("hen")[7], 0))


@ca("v757 lưu cài đặt: link đánh giá cho cửa hàng không còn nhận đơn bị chặn; chữ thiếu ô bắt buộc thì không lưu gì; lưu được thì ghi ô tin_tu_dong")
def _luu_man():
	from vagabond import tin_tu_dong as td

	k = _kho()
	with MoiTd(k) as hk:
		c = hk.cd()
		nem("cửa hàng lạ", lambda: td.luu_tu_man(c, {}, {"Q9": LINK}))
		nem("thiếu [Link QR]", lambda: td.luu_tu_man(c, {"qr": {"chu": "QR nè"}}, None))
		la("chưa ghi", json.loads(c.tin_tu_dong)["tin"], {})
		td.luu_tu_man(c, [{"ma": "giao_xong", "bat": 1}], [{"ma": "Q3", "url": LINK}, {"ma": "Q1", "url": ""}])
		d = json.loads(c.tin_tu_dong)
	la("ghi công tắc và link", (d["tin"]["giao_xong"], d["link_danh_gia"]), ({"bat": 1}, {"Q3": LINK}))


@ca("v757 nút Mời đánh giá: khách có tin khiếu nại thì chặn; cửa hàng chưa có link thì chặn; gửi được thì khoá dg:, bấm lại cùng khoá không gửi lần hai; lần mời mới trong 90 ngày bị chặn")
def _moi_danh_gia():
	from vagabond import tin_tu_dong as td

	k = _kho(link={"Q3": LINK})
	k.bang["Vagabond Tin Nhan"]["T0"] = {"name": "T0", "hoi_thoai": "HT-1", "chieu": "Vào", "loai": "Chữ",
		"noi_dung": "Bánh bị hư, tiệm hoàn tiền giúp chị", "luc": BAY_GIO - dt.timedelta(days=2), "nhom": "khieu_nai"}
	goi = []
	with MoiTd(k) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "mid"), \
			um.patch.object(frappe, "session", type("S", (), {"user": "sales@thu.vn"})(), create=True):
		la("đọc điều kiện: có phàn nàn", td.danh_gia("HT-1")["duoc"], 0)
		nem("có phàn nàn", lambda: td.moi_danh_gia("HT-1", "Q3", "k1"))
	la("không gửi", goi, [])
	k = _kho(link={"Q3": LINK})
	k.bang["Vagabond Tin Nhan"]["T0"] = {"name": "T0", "hoi_thoai": "HT-1", "chieu": "Vào", "loai": "Chữ",
		"noi_dung": "Bánh ngon quá tiệm ơi", "luc": BAY_GIO - dt.timedelta(hours=2)}
	with MoiTd(k) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: goi.append(c) or "mid-%d" % len(goi)), \
			um.patch.object(frappe, "session", type("S", (), {"user": "sales@thu.vn"})(), create=True):
		dg = td.danh_gia("HT-1")
		la("được mời, gợi ý vì khách khen, chỉ cửa hàng có link", (dg["duoc"], dg["goi_y"], [x["ma"] for x in dg["cua_hang"]]), (1, 1, ["Q3"]))
		nem("cửa hàng chưa có link", lambda: td.moi_danh_gia("HT-1", "Q1", "k0"))
		td.moi_danh_gia("HT-1", "Q3", "k1")
		td.moi_danh_gia("HT-1", "Q3", "k1")
		la("bấm lại cùng khoá: một tin", len(goi), 1)
		nem("lần mời mới trong 90 ngày", lambda: td.moi_danh_gia("HT-1", "Q3", "k2"))
	dung("tin mời có link và gọi khách", goi and LINK in goi[0] and "[" not in goi[0])
	la("khoá dg:", [x["khoa_gui"] for x in _tin(k) if x.get("chieu") != "Vào"], ["dg:k1"])


@ca("v757 màn Cài đặt trợ lý và ô soạn chạy thật trong node: mục Tin tự động, công tắc, sheet Sửa chữ (lời trả muộn không đè), link đánh giá, gói Lưu cài đặt, một hàng nút soạn, Mời đánh giá khoá có lý do, Gọi khách ở Việc khác")
def _man_node():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "tin_tu_dong_757.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi", k.get("loi"), None)
	la("vẽ mục", k.get("ve"), {"so_tin": 4, "cong_tac": ["hen", "xac_nhan"], "sales_bam": 3, "nut_sua": 4, "o_hen_cu": False})
	la("bấm công tắc", k.get("bam_cong_tac"), {"xac_nhan": 1, "hen": 1, "so_tay": "Sổ tay đang gõ", "aria": "true"})
	la("sheet Sửa chữ", k.get("sua_chu"), {"goi_ma": "qr", "chen": "Lần hai [Link QR][Mã đơn]", "xem": "Điền thử lần hai", "lan_xem": 1})
	la("bấm Xong", k.get("sau_xong"), {"chu": "Lần hai [Link QR][Mã đơn]", "da_sua": 1, "con_sheet": False,
		"toast": "Bấm Lưu cài đặt để lưu chữ mới.", "chip": True})
	luu = k.get("luu") or {}
	la("gói lưu: tin Sales không có công tắc", (luu.get("tin") or {}).get("qr"), {"chu": "Lần hai [Link QR][Mã đơn]"})
	la("gói lưu: công tắc", ((luu.get("tin") or {}).get("xac_nhan") or {}).get("bat"), 1)
	la("gói lưu: link", [x["url"] for x in luu.get("link") or []], ["https://g.page/r/mot/review", "https://g.page/r/cu/review"])
	la("gói lưu: không còn ô cau_hen, giữ sổ tay", (luu.get("co_cau_hen"), luu.get("so_tay")), (False, "Sổ tay đang gõ"))
	la("ô soạn", k.get("soan"), {"so_chip": 6, "goi": "Gọi khách là: Chị", "phu": "Khách có tin khiếu nại.", "khoa_bao": "Khách có tin khiếu nại.", "goi_api": 0, "sheet": 0})
	la("khách vừa khen: nút mời tự hiện", k.get("goi_y"), {"lop": "chip goi hk-khen", "chu": "Khách vừa khen: mời đánh giá Google"})
	la("mời", k.get("moi"), {"cua_hang": "Q3", "co_khoa": True, "mac_dinh": "Q3", "toast": "Đã gửi lời mời đánh giá."})
	la("Gọi khách", k.get("xung"), {"ds": ["Anh", "Chị", "Để máy đoán"], "chip": "Gọi khách là: Anh", "toast": "Từ giờ gọi khách là anh."})


@ca("v757 mời đánh giá: Vận đơn của đơn chat giao không được trong 7 ngày cũng khoá nút, dù khách chưa nhắn phàn nàn")
def _danh_gia_van_don_loi():
	from vagabond import tin_tu_dong as td

	k = _kho(link={"Q3": LINK})
	_don(k)
	k.bang["Van Don"] = {"VD-1": {"name": "VD-1", "pancake_id": "P-77", "trang_thai": "Không giao được", "modified": BAY_GIO - dt.timedelta(days=1)}}
	with MoiTd(k):
		la("giao không được: khoá", td.danh_gia("HT-1")["duoc"], 0)
		k.bang["Van Don"]["VD-1"]["modified"] = BAY_GIO - dt.timedelta(days=9)
		la("quá 7 ngày: mời được", td.danh_gia("HT-1")["duoc"], 1)


@ca("v757 Codex #694: tin máy tự gửi (sự kiện, câu hẹn ngoài giờ) là thông báo, không phải trả lời: hội thoại vẫn Chưa trả lời, số chưa đọc giữ nguyên, giai đoạn không đổi; Sales gửi tay thì vẫn hết chờ")
def _thong_bao_giu_cho():
	from vagabond import hop_thu_tro_ly as tl
	from vagabond import tin_tu_dong as td

	for ten, lam in (("Đã giao xong", lambda hk: td.gui_su_kien("giao_xong", "HT-1", {"[Mã đơn]": "CHT2612D0001"}, "td:gg:VD-1")),
			("câu hẹn ngoài giờ", lambda hk: tl._gui_cau_hen("HT-1", hk.cd(), BAY_GIO))):
		k = _kho({"giao_xong": {"bat": 1}})
		k.bang["Vagabond Hoi Thoai"]["HT-1"].update({"so_chua_doc": 2})
		with MoiTd(k) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: "mid"):
			lam(hk)
		h = k.bang["Vagabond Hoi Thoai"]["HT-1"]
		la("giữ chờ: " + ten, (h["cho_tra_loi"], h["so_chua_doc"], h["giai_doan"], h["sales"]), (1, 2, "Mới hỏi", None))
		la("đã gửi: " + ten, [x["trang_thai"] for x in _tin(k)], ["Đã gửi"])
	k = _kho()
	with MoiTd(k) as hk, um.patch.object(hk, "_gui_kenh", lambda h, c: "mid"):
		hk.gui_trong_khoa("HT-1", "Dạ có ạ", "Sales", "s@x", "k1")
	la("Sales trả lời thì hết chờ", k.bang["Vagabond Hoi Thoai"]["HT-1"]["cho_tra_loi"], 0)


@ca("v757 Codex #694: câu hẹn đã sửa ở ô cũ chỉ dùng khi chưa lưu mục mới; bấm Về chữ mặc định rồi Lưu thì dùng chữ mặc định")
def _hen_cu_sau_luu():
	cu = T.doc_cai("", {"hen": "Câu hẹn cũ cho [anh/chị]."})
	la("chưa lưu mục mới: dùng câu cũ", (cu["tin"]["hen"]["chu"], cu["tin"]["hen"]["da_sua"]), ("Câu hẹn cũ cho [anh/chị].", 1))
	j, loi = T.kiem_luu(cu, {"tin": {"hen": {"chu": T.mau("hen")[7]}}})
	la("lưu được", loi, [])
	moi = T.doc_cai(j, {"hen": "Câu hẹn cũ cho [anh/chị]."})
	la("đọc lại: chữ mặc định", (moi["tin"]["hen"]["chu"], moi["tin"]["hen"]["da_sua"]), (T.mau("hen")[7], 0))

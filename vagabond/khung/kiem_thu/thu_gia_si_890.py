# -*- coding: utf-8 -*-
"""v890: giá sỉ ba tầng trên cùng mã bánh (anh Việt duyệt ảnh 17/12/2026).

Chốt những điều tiền và quyền của gia_si.py và chỗ banh_si.py gọi nó:
  1. ba tầng, tầng trên thắng: giá hợp đồng > bảng của quán > bảng quán mới;
  2. mức số lượng: đặt càng nhiều cái một món trong một đơn càng rẻ, ngưỡng
     đúng biên 49/50, 199/200; dữ liệu cũ không có mức thì giá phẳng;
  3. giá hợp đồng thấp hơn bảng mức sàn (hoặc món chưa có ở bảng mức sàn) thì
     chờ Kế toán duyệt, bằng hoặc cao hơn thì ghi ngay;
  4. chỉ giám đốc sửa bảng, kể cả qua Desk (validate);
  5. quán bấm Nhận bảng giá nhận tin Zalo ngay, tối đa 3 lần một số một ngày,
     chưa khai mẫu Zalo thì không gửi mà không làm hỏng việc đăng ký;
  6. nạp Excel đúng mẫu, lỗi nêu dòng và mã món.
Dữ liệu trong ca là dữ liệu giả cùng dạng.
"""

import re
import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
_fr = sys.modules["frappe"]
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

import vagabond  # noqa: E402
from vagabond import banh_si as bs  # noqa: E402
from vagabond import gia_si as gs  # noqa: E402

HOM = "2026-12-17"
BA = gs.KIEU_BA
MOT = gs.KIEU_MOT


# ----------------------------------------------------------------- mức giá

@ca("v890 giá sỉ: dòng bảng thành mức số lượng; một giá chỉ mức 1, ba mức bỏ mức trống và ngưỡng không tăng")
def _muc_cua_dong():
	la("một giá", gs.muc_cua_dong(MOT, 50, 200, 30000, 28000, 26000), [[1, 30000]])
	la("ba mức đủ", gs.muc_cua_dong(BA, 50, 200, 30000, 28000, 26000), [[1, 30000], [50, 28000], [200, 26000]])
	la("mức 2 trống thì mức 1 kéo tới 200", gs.muc_cua_dong(BA, 50, 200, 30000, None, 26000), [[1, 30000], [200, 26000]])
	la("giá mức 1 trống là món không có trong bảng", gs.muc_cua_dong(BA, 50, 200, None, 28000, 26000), [])
	la("ngưỡng 3 không lớn hơn ngưỡng 2 thì bỏ", gs.muc_cua_dong(BA, 50, 40, 30000, 28000, 26000), [[1, 30000], [50, 28000]])


@ca("v890 giá sỉ: giá theo số cái đúng biên 1, 49, 50, 199, 200, 500; giá thấp nhất để so mức sàn")
def _gia_theo_sl():
	m = [[1, 30000], [50, 28000], [200, 26000]]
	la("các biên", [gs.gia_theo_sl(m, s) for s in (1, 49, 50, 199, 200, 500)], [30000, 30000, 28000, 28000, 26000, 26000])
	la("số 0 vẫn có giá mức 1 (không chia cho 0, không giá 0)", gs.gia_theo_sl(m, 0), 30000)
	la("giá thấp nhất", gs.gia_thap_nhat(m), 26000)
	la("không có mức", gs.gia_thap_nhat([]), None)
	la("dòng cũ không có mức: giá phẳng", bs._gia_sl({"gia": 31000}, 300), 31000)
	la("dòng có mức: theo số cái", bs._gia_sl({"gia": 30000, "muc": m}, 60), 28000)


@ca("v890 trang bảng giá: mỗi cột lấy đúng giá theo số cái của cột, món bỏ trống mức 2 không bị lệch cột (Codex PR 851)")
def _():
	# Món chỉ khai mức 1 và mức 3: [[1, 30000], [200, 26000]] mà cột là Dưới 50, 50 - 199, Từ 200.
	la("bỏ trống mức 2", gs.cot_gia_cong_khai([[1, 30000], [200, 26000]], True, 50, 200), [30000, 30000, 26000])
	la("bỏ trống mức 3", gs.cot_gia_cong_khai([[1, 30000], [50, 28000]], True, 50, 200), [30000, 28000, 28000])
	la("đủ ba mức", gs.cot_gia_cong_khai([[1, 30000], [50, 28000], [200, 26000]], True, 50, 200),
		[30000, 28000, 26000])
	la("chỉ mức 1", gs.cot_gia_cong_khai([[1, 30000]], True, 50, 200), [30000, 30000, 30000])
	la("bảng một giá", gs.cot_gia_cong_khai([[1, 30000]], False, 50, 200), [30000])
	# Ngưỡng của dòng khác ngưỡng cột thì cột theo ngưỡng của bảng.
	la("ngưỡng món 100", gs.cot_gia_cong_khai([[1, 30000], [100, 27000]], True, 50, 200), [30000, 30000, 27000])


@ca("v890 giá sỉ: ba tầng trên cùng mã, hợp đồng thắng bảng của quán, bảng của quán thắng bảng quán mới; món chỉ có ở tầng dưới vẫn có giá")
def _chon_tang():
	ra = gs.chon_tang({"A": 25000, "Z": 0},
		{"A": [[1, 27000]], "B": [[1, 27500]]},
		{"A": [[1, 30000], [50, 28000]], "B": [[1, 31000]], "C": [[1, 33000], [200, 29000]]})
	la("nguồn", {k: v["nguon"] for k, v in ra.items()}, {"A": gs.NGUON_HD, "B": gs.NGUON_BAC, "C": gs.NGUON_CHUNG})
	la("giá", {k: v["gia"] for k, v in ra.items()}, {"A": 25000, "B": 27500, "C": 33000})
	la("hợp đồng là một giá, không mức", ra["A"]["muc"], [[1, 25000]])
	la("bảng quán mới giữ mức", ra["C"]["muc"], [[1, 33000], [200, 29000]])
	dung("giá hợp đồng 0 bị bỏ", "Z" not in ra)
	la("không tầng nào", gs.chon_tang({}, {}, {}), {})


@ca("v890 giá sỉ: gia_cua_khach gộp đủ ba tầng qua chon_tang, giá hợp đồng mang mã dòng giá riêng, giá bảng không")
def _gia_cua_khach_ba_tang():
	def get_all(dt, filters=None, **k):
		if dt == "Item Price":
			return [_fr._dict(name="IP-A", item_code="A", price_list_rate=25000, valid_from="2026-12-01", valid_upto=None,
				modified="2026-12-01 10:00:00", uom="Cái")]
		if dt == "Item":
			return [_fr._dict(name=m, item_name="Bánh " + m, image="", stock_uom="Cái", item_group="Bánh mì") for m in filters["name"][1]]
		return []
	tang = lambda k, n: ("Sỉ thường", {"A": [[1, 27000]], "B": [[1, 27500]]}, "Sỉ chung", {"C": [[1, 33000], [50, 31000]]})
	with mock.patch.object(_fr, "get_all", get_all), mock.patch.object(gs, "tang_bang", tang):
		ra = bs.gia_cua_khach("SI00012", HOM)
	la("ba món", sorted(ra), ["A", "B", "C"])
	la("nguồn", [ra[m]["nguon"] for m in "ABC"], [gs.NGUON_HD, gs.NGUON_BAC, gs.NGUON_CHUNG])
	la("mã dòng giá riêng chỉ ở hợp đồng", [ra[m]["ip"] for m in "ABC"], ["IP-A", "", ""])
	la("mức của bảng quán mới tới tay trang khách", ra["C"]["muc"], [[1, 33000], [50, 31000]])
	# Lập đơn: 60 cái món C thì giá mức 50.
	la("lập đơn theo mức", bs._gia_sl(ra["C"], 60), 31000)


# ---------------------------------------------------------- kiểm nhập liệu

@ca("v890 giá sỉ: giá gõ tay, dòng ba mức không được tăng giá khi mua nhiều, tên bảng và ngưỡng")
def _kiem_dong():
	la("dấu chấm và đ", gs.doc_gia("32.000 đ"), 32000)
	la("trống", gs.doc_gia(""), None)
	nem("chữ lạ", lambda: gs.doc_gia("ba mươi"), ValueError)
	nem("giá 0", lambda: gs.doc_gia("0"), ValueError)
	nem("quá trần", lambda: gs.doc_gia(20000001), ValueError)
	la("ba mức hợp lệ", gs.kiem_dong(BA, "30000", "28000", "26000"), (30000, 28000, 26000))
	la("một giá bỏ mức 2, 3", gs.kiem_dong(MOT, "30000", "28000", "26000"), (30000, None, None))
	nem("mức 2 cao hơn mức 1", lambda: gs.kiem_dong(BA, 30000, 31000, None), ValueError)
	nem("mức 3 cao hơn mức 2", lambda: gs.kiem_dong(BA, 30000, 28000, 29000), ValueError)
	nem("thiếu mức 1", lambda: gs.kiem_dong(BA, None, 28000, None), ValueError)
	la("tên gọn khoảng trắng, ngưỡng mặc định", gs.kiem_thong_tin_bang("  Sỉ   lớn ", BA, None, None), ("Sỉ lớn", BA, gs.MUC_2, gs.MUC_3))
	nem("tên 1 ký tự", lambda: gs.kiem_thong_tin_bang("A", MOT, 0, 0), ValueError)
	nem("kiểu lạ", lambda: gs.kiem_thong_tin_bang("Sỉ X", "Phần trăm", 0, 0), ValueError)
	nem("ngưỡng 2 không nhỏ hơn ngưỡng 3", lambda: gs.kiem_thong_tin_bang("Sỉ X", BA, 200, 200), ValueError)


@ca("v890 giá sỉ: gộp thay đổi từ màn, bỏ món, không đổi thì không đếm, lỗi nêu tên món")
def _gop_thay_doi():
	dang = {"A": (30000, 28000, None), "B": (31000, None, None)}
	moi, doi = gs.gop_thay_doi(dang, [{"ma": "A", "g1": 30000, "g2": 28000}, {"ma": "B", "bo": 1}, {"ma": "C", "g1": "33.000"},
		{"ma": "X", "bo": 1}, {"ma": ""}], BA)
	la("dòng mới", moi, {"A": (30000, 28000, None), "C": (33000, None, None)})
	la("đếm đổi: bỏ B, thêm C (A giữ nguyên, X không có)", doi, 2)
	la("không đụng dict cũ", dang["B"], (31000, None, None))
	try:
		gs.gop_thay_doi({}, [{"ma": "D", "ten": "Tart trứng", "g1": 30000, "g2": 35000}], BA)
		dung("phải báo lỗi", False)
	except ValueError as e:
		dung("lỗi nêu tên món", "Tart trứng" in str(e))


@ca("v890 giá sỉ: nạp Excel đúng mẫu, bỏ dòng trống giá, lỗi nêu số dòng và mã")
def _doc_excel():
	dau = list(gs.COT_EXCEL)
	la("đọc", gs.doc_bang_excel([dau, ["A", "Bánh A", "", 30000, 28000, ""], ["B", "Bánh B", "", "", "", ""], [None]], BA),
		[{"ma": "A", "g1": 30000, "g2": 28000, "g3": None}])
	nem("sai mẫu", lambda: gs.doc_bang_excel([["Mã", "Tên"]], BA), ValueError)
	try:
		gs.doc_bang_excel([dau, ["A", "", "", 30000], ["B", "", "", 30000, 40000]], BA)
		dung("phải báo lỗi", False)
	except ValueError as e:
		dung("nêu dòng 3 và mã B", "Dòng 3" in str(e) and "(B)" in str(e))


@ca("v890 giá hợp đồng: thấp hơn mức sàn, hoặc món chưa có ở bảng mức sàn, thì chờ Kế toán; bằng hay cao hơn thì ghi ngay")
def _can_ke_toan():
	la("thấp hơn", gs.can_ke_toan(29000, 30000), True)
	la("bằng", gs.can_ke_toan(30000, 30000), False)
	la("cao hơn", gs.can_ke_toan(31000, 30000), False)
	la("chưa có mức sàn", gs.can_ke_toan(31000, None), True)
	la("mức sàn 0 coi như chưa có", gs.can_ke_toan(31000, 0), True)


@ca("v890 giá hợp đồng: ngày áp dụng trống là hôm nay, không lùi quá hôm qua, ngày hết hạn sau ngày áp, qua cuối tháng và năm nhuận")
def _ngay_hd():
	from datetime import date
	la("trống", gs.ngay_hd(None, None, HOM), (date(2026, 12, 17), None))
	la("hôm qua được", gs.ngay_hd("2026-12-16", "2027-02-28", HOM), (date(2026, 12, 16), date(2027, 2, 28)))
	nem("lùi hai ngày", lambda: gs.ngay_hd("2026-12-15", None, HOM), ValueError)
	nem("hết hạn trước ngày áp", lambda: gs.ngay_hd("2026-12-31", "2026-12-30", HOM), ValueError)
	la("29/02 năm nhuận", gs.ngay_hd("2028-02-29", None, HOM)[0], date(2028, 2, 29))


def _gui_hd(san, gia):
	"""Chạy gui_gia_hd trên Frappe giả; trả (kết quả, đã ghi ngay?, đã báo Kế toán?, các câu SQL)."""
	ap, bao, sql = [], [], []

	class Doc(dict):
		name = "GHD-T1"

		def __getattr__(self, k):
			return self.get(k)

		def insert(self, **k):
			return self

	with mock.patch.object(bs, "_kiem_quyen_sales", lambda: None), \
			mock.patch.object(gs, "_hom_nay", lambda: HOM), \
			mock.patch.object(gs, "san_cua_mon", lambda ma, hn=None: san), \
			mock.patch.object(gs, "_ap_hd", lambda d, g="": ap.append((d["gia"], g))), \
			mock.patch.object(_fr, "enqueue", lambda viec, **k: bao.append((viec, k)), create=True), \
			mock.patch.object(gs, "_ten", lambda u: "Sales A", create=True), \
			mock.patch.object(_fr.db, "exists", lambda *a, **k: True), \
			mock.patch.object(_fr.db, "sql", lambda q, *a, **k: sql.append(q) or []), \
			mock.patch.object(_fr.db, "get_value", lambda *a, **k: "Quán Giả"), \
			mock.patch.object(_fr.db, "commit", lambda: None), \
			mock.patch.object(_fr, "get_all", lambda *a, **k: []), \
			mock.patch.object(_fr, "get_doc", lambda d: Doc(d)):
		kq = gs.gui_gia_hd("SI00012", "BANU00001", gia)
	return kq, ap, bao, sql


@ca("v890 giá hợp đồng: Sales gửi dưới mức sàn thì chờ Kế toán và Zalo Kế toán; bằng mức sàn thì ghi giá ngay; khoá hàng khách trước khi đọc phiếu chờ")
def _gui_gia_hd():
	kq, ap, bao, sql = _gui_hd(30000, "29.000")
	la("chờ", kq["trang_thai"], gs.TT_CHO)
	la("chưa ghi giá", ap, [])
	# v1256: tin đi ở việc nền sau khi lưu xong (nội dung tin: thu_de_xuat_gia_si_1256).
	la("báo Kế toán đúng phiếu, sau khi lưu", [(v, k["ma_phieu"], k["enqueue_after_commit"]) for v, k in bao],
		[("vagabond.gia_si.bao_hd_cho_nen", "GHD-T1", True)])
	dung("khoá hàng khách", any("for update" in q for q in sql))
	kq, ap, bao, sql = _gui_hd(30000, 30000)
	la("ghi ngay", (kq["trang_thai"], [g for g, _ in ap]), (gs.TT_DUYET, [30000]))
	la("không báo Kế toán", bao, [])
	kq, ap, bao, sql = _gui_hd(None, 45000)
	la("món chưa có ở bảng mức sàn thì chờ", kq["trang_thai"], gs.TT_CHO)


@ca("v890 Giá hợp đồng sỉ: ô tìm lọc theo món, quán, số hợp đồng, không dấu; đếm chip theo kết quả tìm (Codex PR 851)")
def _():
	def dong(name, ten_mon, ten_khach, so_hd, tt=gs.TT_CHO):
		return _fr._dict(name=name, khach="SI" + name, ten_khach=ten_khach, mon="M" + name, ten_mon=ten_mon, gia=1, gia_san=2,
			so_hd=so_hd, tep="", tu_ngay="", den_ngay="", trang_thai=tt, nguoi_gui="", luc_gui="", nguoi_duyet="",
			luc_duyet="", ly_do="")
	goc = [dong("1", "Croissant bơ", "Quán A", "HĐ 01"), dong("2", "Pain suisse", "Quán B", "HĐ 02"),
		dong("3", "Croissant hạnh nhân", "Quán B", "", gs.TT_DUYET)]

	def get_all(dt, **k):
		return list(goc) if dt == gs.DT_HD else []
	with mock.patch.object(gs, "duyet_hd_duoc", lambda *a: True), mock.patch.object(gs, "_vai", lambda: {"Accounts User"}), \
			mock.patch.object(gs.frappe, "get_all", get_all), mock.patch.object(gs, "_hom_nay", lambda: HOM):
		kq = gs.ds_hd(trang_thai="", tim="croissant")
		la("theo tên món không dấu", sorted(r.name for r in kq["rows"]), ["1", "3"])
		la("đếm chip theo kết quả tìm", kq["dem_tt"], {gs.TT_CHO: 1, gs.TT_DUYET: 1})
		la("theo số hợp đồng", [r.name for r in gs.ds_hd(trang_thai="", tim="HĐ 02")["rows"]], ["2"])
		la("theo tên quán", sorted(r.name for r in gs.ds_hd(trang_thai="", tim="quan b")["rows"]), ["2", "3"])
		la("trống là tất cả", len(gs.ds_hd(trang_thai="")["rows"]), 3)


@ca("v890 quyền: chỉ giám đốc sửa bảng giá sỉ, kể cả lưu trên Desk; Kế toán duyệt giá hợp đồng; Sales chỉ xem")
def _quyen():
	la("giám đốc sửa", gs.sua_bang_duoc({"Giám đốc"}), True)
	la("Sales không sửa", gs.sua_bang_duoc({"Sales User", "Sales Manager"}), False)
	la("Kế toán không sửa bảng", gs.sua_bang_duoc({"Accounts User"}), False)
	la("Kế toán duyệt", gs.duyet_hd_duoc({"Accounts User"}), True)
	la("giám đốc không phải người duyệt giá hợp đồng (anh Việt 17/12)", gs.duyet_hd_duoc({"Giám đốc"}), False)
	la("Sales không duyệt", gs.duyet_hd_duoc({"Sales Manager"}), False)
	doc = _fr._dict(ten="Sỉ lớn", kieu=MOT, muc_2=0, muc_3=0, dong=[])
	with mock.patch.object(gs, "_vai", lambda: {"Sales Manager"}):
		nem("Desk: Sales lưu bảng bị chặn", lambda: gs.kiem_bang_doc(doc), Exception)


@ca("v890 Nhận bảng giá: gửi Zalo ngay có link trang bảng giá; tối đa 3 lần một số một ngày; chưa khai mẫu, chưa có bảng hay ca kiểm thì không gửi và ghi lý do")
def _gui_bang_gia():
	gui, ghi = [], {}
	zalo = types.ModuleType("vagabond.zalo")
	zalo.gui_tin = lambda c, so, mau, ts, dau_vet=None: gui.append((so, mau, ts)) or (True, "")

	def chay(lan=0, mau="MAU1", bang="Sỉ chung", kiem=False, che_do="Bật", so_thu=""):
		gui.clear()
		with mock.patch.dict(sys.modules, {"vagabond.zalo": zalo}), mock.patch.object(vagabond, "zalo", zalo, create=True), \
				mock.patch.object(gs, "bang_cong_khai", lambda: bang), \
				mock.patch.object(gs, "_so_lan_gui", lambda s, n: lan), \
				mock.patch.object(gs, "_hom_nay", lambda: HOM), \
				mock.patch.object(gs, "link_xem", lambda ma: "https://khach.example/bang-gia-si?k=" + ma), \
				mock.patch("vagabond.lib.cfg", lambda: {"zns_template_bang_gia_si": mau, "bang_gia_si_tu_gui": che_do,
					"bang_gia_si_so_thu": so_thu}), \
				mock.patch("vagabond.lib.sdt84", lambda s: "84" + s[1:]), \
				mock.patch.object(_fr, "flags", _fr._dict(vagabond_kiem_that=kiem)), \
				mock.patch.object(_fr.db, "set_value", lambda dt, n, k, v, **kw: ghi.__setitem__(n, v)):
			return gs.gui_bang_gia("DK-1", "0900000001", "Quán Giả Có Tên Rất Dài Hơn Ba Mươi Ký Tự", "a" * 32)
	ok, cau = chay()
	la("gửi", ok, True)
	la("một tin, số 84, đúng mẫu", [(g[0], g[1]) for g in gui], [("84900000001", "MAU1")])
	dung("link trang bảng giá có mã", gui[0][2]["link"].endswith("/bang-gia-si?k=" + "a" * 32))
	la("tên quán cắt 30 ký tự cho mẫu ZNS", len(gui[0][2]["ten_quan"]), 30)
	la("ghi kết quả lên đăng ký", ghi["DK-1"], "Đã gửi qua Zalo")
	ok, cau = chay(lan=2)
	la("lần thứ 3 trong ngày vẫn gửi", (ok, len(gui)), (True, 1))
	ok, cau = chay(lan=3)
	la("lần thứ 4 không gửi", (ok, len(gui)), (False, 0))
	dung("ghi lý do giới hạn", "3 lần" in ghi["DK-1"])
	ok, cau = chay(mau="")
	dung("chưa khai mẫu", not ok and not gui and "mẫu Zalo" in ghi["DK-1"])
	ok, cau = chay(bang=None)
	dung("chưa có bảng quán mới", not ok and not gui and "chưa có bảng giá" in ghi["DK-1"])
	ok, cau = chay(kiem=True)
	dung("ca bench không gửi Zalo thật", not ok and not gui)
	la("còn gửi được", [gs.con_gui_duoc(n) for n in (0, 2, 3, 9)], [True, True, False, False])
	# v899 (anh Việt 18/12): chưa bật tự gửi thì không gửi, Sales gửi tay như cũ.
	for cd in (None, "", "Tắt", "bat"):
		ok, cau = chay(che_do=cd)
		dung("chế độ %r không gửi" % (cd,), not ok and not gui and "chưa bật tự gửi" in ghi["DK-1"])
	ok, cau = chay(che_do="Chỉ gửi số thử", so_thu="0911 111 111, 0900000002")
	dung("số thử: số lạ không gửi", not ok and not gui)
	ok, cau = chay(che_do="Chỉ gửi số thử", so_thu="0911111111,+84 900 000 001")
	la("số thử: đúng số thì gửi (so 9 số cuối, có +84)", (ok, len(gui)), (True, 1))


@ca("v890 trang bảng giá: mọi chữ khách thấy đi qua sổ nhãn chu-mac-dinh.json, Marketing sửa được (Codex PR 851)")
def _():
	import json
	import os

	goc = os.path.dirname(vagabond.__file__)
	html = open(os.path.join(goc, "www", "bang-gia-si.html"), encoding="utf-8").read()
	so = json.load(open(os.path.join(goc, "public", "web_order", "chu-mac-dinh.json"), encoding="utf-8"))
	khoa = re.findall(r"chu\(\s*['\"]([a-z0-9_]+)['\"]", html)
	dung("trang có dùng sổ nhãn", len(khoa) >= 10)
	thieu = sorted({k for k in khoa if k not in so})
	dung("mọi khoá có trong chu-mac-dinh.json: " + (", ".join(thieu) or "đủ"), not thieu)
	# Bỏ khối style, lệnh Jinja và thẻ HTML: phần còn lại là chữ gõ cứng khách thấy.
	than = re.sub(r"<style.*?</style>", " ", html, flags=re.S)
	than = re.sub(r"\{\{.*?\}\}|\{%.*?%\}", " ", than, flags=re.S)
	than = re.sub(r"<[^>]*>", " ", than)
	con = [w for w in than.split() if re.search(r"[A-Za-zÀ-ỹ]", w)]
	dung("không còn chữ gõ cứng: " + (" ".join(con[:12]) or "sạch"), not con)
	thuoc_tinh = re.findall(r"(?:alt|title|aria-label)=\"([^\"{]+)\"", html)
	dung("alt, title không gõ cứng: " + (", ".join(thuoc_tinh) or "sạch"), not thuoc_tinh)
	# Khoá có biến: mặc định giữ đúng biến trang điền.
	for k, bien in (("bgs890_gui_rieng", "{ten}"), ("bgs890_ap_tu", "{ngay}"), ("bgs890_cot_duoi", "{so}"),
			("bgs890_cot_tu", "{so}"), ("bgs890_nut_zalo", "{zalo}")):
		dung(k + " có " + bien, bien in so.get(k, {}).get("mac_dinh", ""))


@ca("v890 link xem bảng giá: mã 32 ký tự khó đoán, cùng hạt cho cùng mã; mã lạ thì trang không đọc gì")
def _ma_xem():
	a, b = gs.ma_xem("DK-1"), gs.ma_xem("DK-2")
	dung("dạng hex 32", len(a) == 32 and all(c in "0123456789abcdef" for c in a))
	dung("khác nhau", a != b)
	la("ổn định", gs.ma_xem("DK-1"), a)
	with mock.patch.object(_fr.db, "get_value", lambda *x, **k: dung("không được đọc csdl với mã lạ", False)):
		la("mã lạ", gs.trang_bang_gia("../../etc"), None)
		la("mã trống", gs.trang_bang_gia(""), None)


@ca("v890 tin Zalo: tin Kế toán có số tiền và chỗ duyệt; tin nhóm Bán hàng KHÔNG có số tiền")
def _tin():
	t = gs.tin_hd_cho("Quán Giả", "Croissant bơ", 29000, 30000, "HĐ 01", "Sales A")
	dung("tin Kế toán", "29.000 đ" in t and "30.000 đ" in t and "Giá hợp đồng sỉ" in t)
	for duyet in (True, False):
		k = gs.tin_hd_kq("Quán Giả", "Croissant bơ", 29000, duyet, "thấp quá")
		dung("tin Bán hàng không có tiền", "29.000" not in k and not re.search(r"\d\s*đ\b", k))
	dung("trả lại có lý do", "thấp quá" in gs.tin_hd_kq("Q", "M", 1, False, "thấp quá"))

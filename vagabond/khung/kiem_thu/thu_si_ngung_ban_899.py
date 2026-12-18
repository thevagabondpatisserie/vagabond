# -*- coding: utf-8 -*-
"""v899: tách "Bỏ giá hợp đồng" khỏi "Ngừng bán món cho quán" (anh Việt 18/12/2026, PR 851).

Chốt:
  1. món Sales đã Ngừng bán cho quán không hiện, không đặt được, kể cả khi bảng
     giá chung có giá (gia_cua_khach là một nguồn);
  2. món đã bị nút Thôi bán cũ khoá hạn (trước v890) được bản vá chuyển thành
     Ngừng bán, trừ khi ngày hết hạn trùng hạn một giá hợp đồng;
  3. Ngừng bán bấm hai lần không tạo hai dòng, khoá hàng khách trước khi đọc;
  4. gửi giá hợp đồng cho món đang ngừng bán bị chặn;
  5. tự gửi bảng giá sỉ qua Zalo: Tắt mặc định, Chỉ gửi số thử, Bật.
Dữ liệu trong ca là dữ liệu giả cùng dạng.
"""

import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
_fr = sys.modules["frappe"]
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import banh_si as bs  # noqa: E402
from vagabond import gia_si as gs  # noqa: E402

HOM = "2026-12-18"


def _d(ma, den, tu="2026-11-01"):
	return {"item_code": ma, "valid_from": tu, "valid_upto": den}


@ca("v899 thoi_ban_cu: món chỉ còn dòng giá đã hết hạn là đã thôi bán; còn dòng đang áp, sắp áp hay không hạn thì không")
def _():
	la("hết hạn hôm qua", bs.thoi_ban_cu([_d("A", "2026-12-17")], HOM), {"A"})
	la("hết hạn hôm nay vẫn đang áp", bs.thoi_ban_cu([_d("A", HOM)], HOM), set())
	la("không hạn", bs.thoi_ban_cu([_d("A", None)], HOM), set())
	la("chuỗi rỗng là không hạn", bs.thoi_ban_cu([_d("A", "")], HOM), set())
	la("dòng cũ hết hạn nhưng có dòng mới đang áp", bs.thoi_ban_cu([_d("A", "2026-10-01"), _d("A", None, "2026-10-02")], HOM), set())
	la("dòng sắp áp", bs.thoi_ban_cu([_d("A", "2026-10-01"), _d("A", "2027-01-31", "2027-01-01")], HOM), set())
	la("nhiều món", bs.thoi_ban_cu([_d("A", "2026-12-01"), _d("B", None), _d("C", "2026-02-28")], HOM), {"A", "C"})
	la("không dòng", bs.thoi_ban_cu([], HOM), set())


@ca("v899 thoi_ban_cu: dòng hết hạn đúng ngày hết của giá hợp đồng là hợp đồng hết hạn, quán về giá bảng, không phải thôi bán")
def _():
	rows = [_d("A", "2026-11-30"), _d("B", "2026-11-30")]
	la("trùng hạn hợp đồng món A", bs.thoi_ban_cu(rows, HOM, {("A", "2026-11-30")}), {"B"})
	la("hạn hợp đồng khác ngày", bs.thoi_ban_cu(rows, HOM, {("A", "2026-11-29")}), {"A", "B"})
	# Món có hai dòng: hợp đồng cũ hết 31/10, sau đó Sales bấm Thôi bán dòng mới (hết 30/11).
	rows = [_d("A", "2026-10-31"), _d("A", "2026-11-30", "2026-11-01")]
	la("lấy dòng hết muộn nhất", bs.thoi_ban_cu(rows, HOM, {("A", "2026-10-31")}), {"A"})


@ca("v899 thoi_ban_cu: chỉ tính dòng sửa TRƯỚC lúc v890 chạy; sau đó nút đó là Bỏ giá hợp đồng, quán vẫn bán giá bảng")
def _():
	def d(ma, den, sua):
		return dict(_d(ma, den), modified=sua)
	moc = "2026-12-17 22:30:00"
	rows = [d("A", "2026-12-10", "2026-12-11 09:00:00"), d("B", "2026-12-16", "2026-12-17 23:10:00"),
		d("C", "2026-12-16", "2026-12-17 22:29:59")]
	la("trước mốc là thôi bán, sau mốc là bỏ giá hợp đồng", bs.thoi_ban_cu(rows, HOM, (), moc), {"A", "C"})
	la("đúng mốc tính là sau", bs.thoi_ban_cu([d("A", "2026-12-16", moc)], HOM, (), moc), set())
	la("không mốc thì không giới hạn", bs.thoi_ban_cu(rows, HOM), {"A", "B", "C"})
	# Hai dòng cùng hết một ngày: lấy dòng sửa muộn nhất để quyết.
	rows = [d("A", "2026-12-16", "2026-12-01 09:00:00"), d("A", "2026-12-16", "2026-12-18 08:00:00")]
	la("hai dòng cùng hạn, dòng sau mốc quyết", bs.thoi_ban_cu(rows, HOM, (), moc), set())


def _gia(ngung, bang_chung):
	"""gia_cua_khach trên Frappe giả: không giá hợp đồng, bảng chung có `bang_chung`."""
	def get_all(dt, filters=None, **k):
		if dt == "Item":
			return [_fr._dict(name=m, item_name="Bánh " + m, image="", stock_uom="Cái", item_group="Bánh mì") for m in filters["name"][1]]
		return []
	tang = lambda k, n: ("", {}, "Sỉ chung", {m: [[1, 30000]] for m in bang_chung})
	with mock.patch.object(_fr, "get_all", get_all), mock.patch.object(gs, "tang_bang", tang), \
			mock.patch.object(bs, "mon_ngung", lambda kh: set(ngung)):
		return bs.gia_cua_khach("SI00012", HOM)


@ca("v899 gia_cua_khach: món đang Ngừng bán cho quán bị bỏ dù bảng giá chung có giá (không còn mở bán lại)")
def _():
	la("có ngừng", sorted(_gia({"B"}, ["A", "B"])), ["A"])
	la("không ngừng", sorted(_gia(set(), ["A", "B"])), ["A", "B"])
	la("ngừng hết", _gia({"A", "B"}, ["A", "B"]), {})


@ca("v899 mon_ngung: đọc đủ mọi dòng đang ngừng của đúng khách (không giới hạn trang), khách trống thì rỗng")
def _():
	goi = []

	def get_all(dt, **k):
		goi.append((dt, k))
		return ["M%d" % i for i in range(30)]
	with mock.patch.object(_fr, "get_all", get_all):
		la("30 món", len(bs.mon_ngung("SI00012")), 30)
		la("khách trống", bs.mon_ngung(""), set())
	la("một lần gọi", len(goi), 1)
	dt, k = goi[0]
	la("đúng bảng", dt, bs.DT_NGUNG)
	la("lọc khách và đang ngừng", k["filters"], {"khach": "SI00012", "dang_ngung": 1})
	la("không giới hạn trang", k.get("limit_page_length"), 0)


@ca("v899 gửi giá hợp đồng cho món đang ngừng bán bị chặn, phải Bán lại trước")
def _():
	with mock.patch.object(bs, "mon_ngung", lambda kh: {"BANU00001"}):
		nem("chặn", lambda: bs.chan_neu_ngung("SI00012", "BANU00001"))
		bs.chan_neu_ngung("SI00012", "BANU00002")
	# Đi thật qua gui_gia_hd: chặn sau khi khoá hàng khách, chưa ghi gì.
	sql, ghi = [], []
	with mock.patch.object(bs, "_kiem_quyen_sales", lambda: None), \
			mock.patch.object(gs, "_hom_nay", lambda: HOM), \
			mock.patch.object(gs, "san_cua_mon", lambda ma, hn=None: 30000), \
			mock.patch.object(gs, "_ap_hd", lambda d, g="": ghi.append(d)), \
			mock.patch.object(_fr.db, "exists", lambda *a, **k: True), \
			mock.patch.object(_fr.db, "sql", lambda q, *a, **k: sql.append(q) or []), \
			mock.patch.object(_fr.db, "get_value", lambda *a, **k: "Quán Giả"), \
			mock.patch.object(_fr, "get_all", lambda *a, **k: []), \
			mock.patch.object(_fr, "get_doc", lambda d: ghi.append(d)), \
			mock.patch.object(bs, "mon_ngung", lambda kh: {"BANU00001"}):
		nem("gui_gia_hd chặn", lambda: gs.gui_gia_hd("SI00012", "BANU00001", 30000))
	la("không ghi gì", ghi, [])
	dung("đã khoá hàng khách", any("for update" in q for q in sql))


def _ngung(da_co):
	"""Chạy ngung_ban; trả (kết quả, thứ tự gọi, các doc đã tạo)."""
	thu_tu, tao = [], []

	class Doc(dict):
		def insert(self, **k):
			tao.append(dict(self))
			return self

	def exists(dt, f=None, *a, **k):
		if dt == bs.DT_NGUNG:
			thu_tu.append("doc")
			return "NG-1" if da_co else None
		return True
	with mock.patch.object(bs, "_kiem_quyen_sales", lambda: None), \
			mock.patch.object(_fr.db, "exists", exists), \
			mock.patch.object(_fr.db, "sql", lambda q, *a, **k: thu_tu.append("khoa" if "for update" in q else "sql") or []), \
			mock.patch.object(_fr.db, "commit", lambda: None), \
			mock.patch.object(_fr, "get_doc", lambda d: Doc(d)):
		kq = bs.ngung_ban("SI00012", "BANU00001", "  quán   đổi  nhà cung cấp ")
	return kq, thu_tu, tao


@ca("v899 ngung_ban: khoá hàng khách TRƯỚC khi đọc dòng ngừng; bấm hai lần không tạo dòng thứ hai; lý do gọn khoảng trắng")
def _():
	kq, thu_tu, tao = _ngung(False)
	la("thứ tự", thu_tu, ["khoa", "doc"])
	la("tạo một dòng", len(tao), 1)
	la("dòng đúng", {k: tao[0][k] for k in ("doctype", "khach", "mon", "dang_ngung", "ly_do")},
		{"doctype": bs.DT_NGUNG, "khach": "SI00012", "mon": "BANU00001", "dang_ngung": 1, "ly_do": "quán đổi nhà cung cấp"})
	kq, thu_tu, tao = _ngung(True)
	la("lần hai không tạo", tao, [])
	la("báo đã có", kq.get("da_co"), 1)


@ca("v899 ban_lai: mở lại mọi dòng đang ngừng của đúng khách và món, giữ dòng làm lịch sử")
def _():
	doi, thu_tu = [], []
	with mock.patch.object(bs, "_kiem_quyen_sales", lambda: None), \
			mock.patch.object(_fr.db, "sql", lambda q, *a, **k: thu_tu.append("khoa") or []), \
			mock.patch.object(_fr, "get_all", lambda dt, filters=None, **k: thu_tu.append(("doc", dt, filters)) or ["NG-1", "NG-2"]), \
			mock.patch.object(_fr.db, "set_value", lambda dt, n, v, *a, **k: doi.append((n, v["dang_ngung"]))), \
			mock.patch.object(_fr.db, "commit", lambda: None):
		kq = bs.ban_lai("SI00012", "BANU00001")
	la("khoá trước khi đọc", thu_tu[0], "khoa")
	la("lọc đúng", thu_tu[1][2], {"khach": "SI00012", "mon": "BANU00001", "dang_ngung": 1})
	la("tắt cả hai dòng", doi, [("NG-1", 0), ("NG-2", 0)])
	la("đếm", kq["so"], 2)


@ca("v899 tự gửi bảng giá sỉ: mặc định Tắt (cả ô trống, giá trị lạ); Chỉ gửi số thử so 9 số cuối; Bật thì gửi")
def _():
	la("trống", gs.duoc_tu_gui(None, "0900000001"), False)
	la("chuỗi rỗng", gs.duoc_tu_gui("", "0900000001"), False)
	la("Tắt", gs.duoc_tu_gui(gs.TU_GUI_TAT, "0900000001", "0900000001"), False)
	la("giá trị lạ", gs.duoc_tu_gui("bat", "0900000001"), False)
	la("Bật", gs.duoc_tu_gui(gs.TU_GUI_BAT, "0900000001"), True)
	thu = gs.TU_GUI_THU
	la("số thử có +84 và khoảng trắng", gs.duoc_tu_gui(thu, "0900000001", "0911111111, +84 900 000 001"), True)
	la("xuống dòng, chấm phẩy", gs.duoc_tu_gui(thu, "0900000001", "0911111111;\n0900 000 001"), True)
	la("số khác", gs.duoc_tu_gui(thu, "0900000002", "0911 111 111, 0900000001"), False)
	la("ô số thử trống", gs.duoc_tu_gui(thu, "0900000001", ""), False)
	la("số quán trống", gs.duoc_tu_gui(thu, "", "0900000001"), False)

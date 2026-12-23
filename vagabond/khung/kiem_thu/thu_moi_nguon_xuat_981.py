# -*- coding: utf-8 -*-
"""v981 (anh Việt 23/12/2026): hoá đơn của MỌI nguồn đều phải xuất, và các lỗi lặp trên màn Hôm nay.

61 tờ đã ghi sổ của hai nguồn máy ghi (QR tại bàn, WEBORDER) không có hoá đơn điện tử vì hai tên đó
không nằm trong danh sách nguồn, và phép đếm tờ sót lọc cùng danh sách nên im lặng. Ca chốt:
  - lưu Cài đặt cuối ngày, sửa điểm bán không làm rơi nguồn máy ghi;
  - nguồn mới của điểm đang bật tự vào danh sách trước khi phát hành; điểm tắt, phiếu không nguồn thì KHÔNG;
  - lệch tổng Pancake không kêu oan vì phí giao, lệch thật vẫn kêu;
  - mã tin dài hơn 140 ký tự vẫn ghi được, mã ngắn giữ nguyên;
  - yêu cầu hoá đơn nhận mã số thuế 12 số;
  - tên nhóm lỗi trên màn Hôm nay.
Dữ liệu trong ca là dữ liệu giả."""

import ast
import types
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import diem_ban, gia_pancake, hddt_cho_xuat as X  # noqa: E402
from vagabond import hop_thu_thuan as H, loi_gian, suc_khoe_thuan as T  # noqa: E402

GOC = Path(__file__).resolve().parents[2]


def _ham(ten, g, tep="ban_hang.py"):
	cay = ast.parse((GOC / tep).read_text(encoding="utf-8"))
	fn = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == ten)
	exec(compile(ast.Module(body=[fn], type_ignores=[]), tep, "exec"), g)
	return g[ten]


@ca("v981 danh sách nguồn xuất luôn đủ nguồn máy ghi; không điểm nào bật thì không tự bật")
def _du():
	r = X.du_nguon(["Pancake", " Tại chỗ", "Pancake", ""])
	la("đủ và không trùng", r, ["Pancake", "Tại chỗ", "QR tại bàn", "WEBORDER", "Web giao"])
	la("chạy lại không đổi", X.du_nguon(r), r)
	la("rỗng giữ rỗng", X.du_nguon([]), [])


@ca("v981 nguồn mới của điểm bật xuất thì thêm; điểm tắt, phiếu không nguồn, nguồn đã có thì không")
def _thieu():
	rows = [{"custom_nguon": "Kênh mới", "vgb_quay": "Q1"}, {"custom_nguon": "Kênh mới", "vgb_quay": "Q1"},
		{"custom_nguon": "Kênh tắt", "vgb_quay": "Q9"}, {"custom_nguon": "", "vgb_quay": "Q1"},
		{"custom_nguon": None, "vgb_quay": ""}, {"custom_nguon": "Pancake", "vgb_quay": ""},
		{"custom_nguon": "Online mới", "vgb_quay": ""}]
	la("có bán online", X.nguon_con_thieu(rows, ["Pancake"], ["@", "Q1"]), ["Kênh mới", "Online mới"])
	la("online tắt", X.nguon_con_thieu(rows, ["Pancake"], ["Q1"]), ["Kênh mới"])


def _site(nguon, quay, rows, no=False):
	ghi, loi = [], []

	def lay(*a, **k):
		if no:
			raise ValueError("đọc hỏng giả")
		return rows
	fr = types.SimpleNamespace(
		db=types.SimpleNamespace(get_all=lay, set_value=lambda *a, **k: ghi.append(a[-1]), commit=lambda: None),
		clear_document_cache=lambda *a: None, log_error=lambda *a, **k: loi.append(k.get("title")),
		get_traceback=lambda: "vết giả")
	return fr, ghi, loi, um.patch.object(X, "_cai_dat_minvoice", lambda: ({"nguon": "\n".join(nguon)}, nguon or ["Pancake"], quay))


@ca("v981 bổ sung nguồn trước khi phát hành: ghi đúng một lần; đủ rồi thì không ghi; đọc hỏng không ném")
def _bo_sung():
	rows = [{"custom_nguon": "QR tại bàn", "vgb_quay": "Q1"}]
	for nguon, quay, no, mong in ((["Tại chỗ"], ["Q1"], False, 1), (["Tại chỗ", "QR tại bàn"], ["Q1"], False, 0),
			(["Tại chỗ"], ["Q2"], False, 0), ([], ["Q1"], False, 0),
			# Codex #968: chưa khai danh sách quầy (cài đặt kiểu cũ) là không lọc quầy; còn tắt hết điểm
			# thì ô nguồn rỗng, không được tự bật thay người.
			(["Tại chỗ"], [], False, 1), ([], [], False, 0), (["Tại chỗ"], ["Q1"], True, 0)):
		fr, ghi, loi, va = _site(nguon, quay, rows, no)
		with va, um.patch.object(X, "frappe", fr), um.patch.object(X, "getdate", lambda x: x):
			X.bo_sung_nguon("2026-12-23")
		la("số lần ghi %s %s" % (nguon, quay), len(ghi), mong)
		if mong:
			dung("giữ nguồn cũ, thêm nguồn mới", ghi[0].split("\n")[:2] == ["Tại chỗ", "QR tại bàn"])
		la("đọc hỏng để lại một dòng", len(loi), 1 if (no or mong) else 0)


@ca("v981 lượt phát hành bổ sung nguồn TRƯỚC khi gọi kịch bản m-invoice")
def _thu_tu():
	viec = []
	g = {"MOI_LO_HDDT": 5, "TOI_DA_LO_HDDT": 2, "frappe": None, "_con_trong_ngay": lambda n: True, "QUA_NUA_DEM": "",
		"hddt_cho_xuat": types.SimpleNamespace(bo_sung_nguon=lambda n: viec.append(("nguon", n))),
		"_goi_server_script": lambda *a: viec.append(("gui", a[1]["ngay"])) or {"tim_thay": 0},
		"hddt_bu": types.SimpleNamespace(con_goi_lo_tiep=lambda *a: False, gom_lo=lambda ds: ds)}
	_ham("_phat_hanh_theo_lo", g)("2026-12-23")
	la("thứ tự", viec, [("nguon", "2026-12-23"), ("gui", "2026-12-23")])


@ca("v981 lưu Cài đặt cuối ngày không làm rơi nguồn máy ghi")
def _luu():
	ghi = {}
	db = types.SimpleNamespace(set_single_value=lambda dt, k, v: ghi.__setitem__(k, v),
		set_value=lambda dt, n, k, v: ghi.__setitem__(k, v), commit=lambda: None)
	g = {"frappe": types.SimpleNamespace(db=db, get_roles=lambda: ["Q"], whitelist=lambda *a, **k: (lambda f: f)),
		"_kiem_quyen_ban": lambda: None, "QUYEN_SUA_NGAY": {"Q"}, "cint": int, "_gio_hop_le": lambda x: x,
		"_diem_ban_hddt": lambda: [{"ma": "D1", "quay": "Q1", "nguon": ["Tại chỗ"]}, {"ma": "D2", "quay": "Q2", "nguon": ["Khác"]}],
		"HDDT_QUAY_ONLINE": "@", "TRUONG_HDDT_QUAY": "vgb_hddt_quay", "hddt_cho_xuat": X,
		"_ghi_vet_cai_dat": lambda *a: None, "cai_dat_cuoi_ngay": lambda: None}
	_ham("luu_cai_dat_cuoi_ngay", g)(1, "23:00", ["D1"], ["D1"])
	la("nguồn", ghi["nguon"].split("\n"), ["Tại chỗ", "QR tại bàn", "WEBORDER", "Web giao"])
	la("quầy", ghi["vgb_hddt_quay"], "Q1")
	_ham("luu_cai_dat_cuoi_ngay", g)(1, "23:00", ["D1"], [])
	la("tắt hết thì rỗng", ghi["nguon"], "")
	la("điểm bán dùng chung hàm", diem_ban._du_nguon(["Tại chỗ"]), X.du_nguon(["Tại chỗ"]))


@ca("v981 lệch tổng Pancake: total_price gồm hay không gồm phí giao đều khớp, lệch thật vẫn kêu")
def _lech():
	f = gia_pancake.lech_niem_yet
	la("không gồm phí", f(500000, 30000, 500000), 0.0)
	la("gồm phí", f(500000, 30000, 530000), 0.0)
	la("lệch thật, có phí", f(560000, 30000, 500000), 60000.0)
	la("thiếu dòng hàng", f(400000, 30000, 500000), -70000.0)
	la("không phí, lệch đúng 30.000 vẫn kêu", f(530000, 0, 500000), 30000.0)
	la("Pancake không gửi tổng", f(500000, 30000, 0), 0.0)


@ca("v981 khoá tin: mã ngắn giữ nguyên, mã dài băm vừa ô 140, hai mã dài khác nhau ra hai khoá")
def _tin():
	la("ngắn", H.khoa_tin("Facebook", "m_abc"), "Facebook:m_abc")
	vua = "x" * (140 - len("Instagram:"))
	la("vừa đủ 140 giữ nguyên", H.khoa_tin("Instagram", vua), "Instagram:" + vua)
	a, b = H.khoa_tin("Instagram", "y" * 200 + "1"), H.khoa_tin("Instagram", "y" * 200 + "2")
	dung("vừa ô", len(a) <= 140 and a.startswith("Instagram:"))
	dung("khác nhau", a != b)
	la("gọi lại ra cùng khoá", a, H.khoa_tin("Instagram", "y" * 200 + "1"))
	s = (GOC / "hop_thu_khach.py").read_text(encoding="utf-8")
	dung("không còn chỗ tự ghép khoá", '"%s:%s" % (tin["kenh"], tin["ma_tin"])' not in s and '"%s:%s" % (h.kenh, ma)' not in s)


@ca("v981 yêu cầu hoá đơn nhận mã số thuế 10, 12, 13 số; số khác vẫn chặn")
def _mst():
	s = (GOC / "vagabond/doctype/vagabond_hoa_don/vagabond_hoa_don.py").read_text(encoding="utf-8")

	class Chan(Exception):
		pass

	def nem(*a):
		raise Chan()
	g = {}
	cay = ast.parse(s)
	cay.body = [n for n in cay.body if isinstance(n, ast.ClassDef)]
	g.update(Document=object, frappe=types.SimpleNamespace(throw=nem))
	exec(compile(cay, "hd", "exec"), g)
	for so, duoc in (("0" * 10, 1), ("0" * 12, 1), ("0" * 10 + "-001", 1), ("0" * 11, 0), ("", 0), ("0" * 14, 0)):
		d = g["VagabondHoaDon"]()
		d.ma_so_thue = so
		try:
			d.validate()
			ra = 1
		except Chan:
			ra = 0
		la("%d ký tự" % len(so), ra, duoc)
	js = (GOC / "trang/xhd.js").read_text(encoding="utf-8")
	la("trang khách điền hoá đơn cùng luật", js.count("so.length !== 12"), 2)


@ca("v981 nhóm lỗi: câu lỗi Python không thành tên mô-đun, tiêu đề cũ về đúng nhóm, có tên nghiệp vụ")
def _nhom():
	for td, n in (("argument of type 'NoneType' is not iterable", "khac"), ("ban_hang tu ghi so: HDB-GIA", "ban_hang"),
			("hom_nay_gd: đọc hỏng", "hom_nay_gd"), ("Don web: chua gui duoc su kien Meta", "don_web"),
			("Vagabond: ZNS khong gui duoc", "zalo"), ("frappe.core.x", "frappe"), ("", "khac")):
		la(td, T.nhom_loi(td), n)
	la("có tên", T.cau_nhom("ban_hang", "Một lỗi lặp 9 lần."), "Bán hàng, ghi sổ hoá đơn: một lỗi lặp 9 lần.")
	la("chưa có tên", T.cau_nhom("la_lam", "Một lỗi."), "Một lỗi.")
	dung("dòng giãn mới giữ sự cố", loi_gian.la_dong_gian("ban_hang tu ghi so: HDB-GIA"))


@ca("v981 (QT-34) số Kiểm bánh không nằm trên đường lưu, ghi sổ, phát hành của hoá đơn bán")
def _tham_chieu():
	from vagabond import hooks

	def ds(x):
		return [x] if isinstance(x, str) else list(x or [])
	for pham_vi in ("Sales Invoice", "*"):
		for su_kien, ham in (hooks.doc_events.get(pham_vi) or {}).items():
			for h in ds(ham):
				dung("%s %s: %s" % (pham_vi, su_kien, h), ".mua_vu" not in h)
				# Kiểm bánh theo ngày chỉ được cập nhật SAU, và tự nuốt lỗi của nó.
				if ".kiem_banh" in h:
					dung("chỉ sau huỷ", su_kien in ("on_cancel", "on_trash", "on_update", "on_submit") and h.endswith("khi_doi_hoa_don"))
	for tep in ("ban_hang.py", "diem_ban.py", "goi_mon_ban.py", "hddt_cho_xuat.py", "hddt_bu.py", "minvoice_an_toan.py"):
		cay = ast.parse((GOC / tep).read_text(encoding="utf-8"))
		ten = {getattr(n, "attr", None) or getattr(n, "id", None) for n in ast.walk(cay)}
		dung(tep + " không gọi phép kiểm hạn mức", not ten & {"kiem_han_muc", "kiem_truoc_khi_ban", "chan_ban_lo"})
	from vagabond import mua_vu
	dung("không còn hàm chặn", not hasattr(mua_vu, "chan_ban_lo"))

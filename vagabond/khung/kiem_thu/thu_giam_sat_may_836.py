# -*- coding: utf-8 -*-
"""v836 (anh Việt 16/12/2026): cửa đọc site cho GitHub Actions.

Workflow kiem-site.yml gọi vagabond.giam_sat_may.bao_cao bằng khoá API của tài
khoản máy riêng. Repo công khai nên log job ai cũng đọc: ca chốt
  - không chuỗi nào trả ra mang nội dung lỗi thô, tên bản ghi, số điện thoại,
    thư điện tử hay tên khách (dữ liệu giả cài vào mọi ô đầu vào);
  - chỉ tài khoản có vai "VGB - Giám sát máy" (hoặc System Manager) gọi được;
  - hàm chỉ đọc: không đụng tới lệnh ghi nào của frappe.db;
  - đọc chạm trần thì báo bi_cat, không im lặng (sổ mẫu lỗi loại 2);
  - mốc giờ: rỗng là 24 giờ, sai dạng và tương lai bị từ chối, quá 7 ngày bị kéo về;
  - vai được dựng lúc migrate, không vào Desk.
Dữ liệu trong ca là dữ liệu giả.
"""

import datetime as dt
import json
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

import frappe  # noqa: E402

from vagabond import giam_sat_may as GS  # noqa: E402
from vagabond import giam_sat_may_thuan as T  # noqa: E402
from vagabond import vai_cua_hang  # noqa: E402

BAY_GIO = dt.datetime(2026, 12, 16, 9, 30, 0)
# Dữ liệu giả cùng dạng dữ liệu thật: không được lọt ra kết quả.
BI_MAT = ("0912345678", "khach.gia@example.com", "Trần Thị Giả", "SINV-26-00099", "9704229912345678", "mật khẩu giả")
VET = (
	'Traceback (most recent call last):\n'
	'  File "/home/frappe/frappe-bench/apps/frappe/frappe/app.py", line 114, in application\n'
	'    response = frappe.api.handle(request)\n'
	'  File "/home/frappe/frappe-bench/apps/vagabond/vagabond/don_web.py", line 812, in tao_don\n'
	'    sdt = "0912345678"\n'
	'  File "/home/frappe/frappe-bench/apps/vagabond/vagabond/giao_hang.py", line 40, in phi_giao\n'
	'    raise frappe.ValidationError("Trần Thị Giả khach.gia@example.com mật khẩu giả")\n'
	'frappe.exceptions.ValidationError: Trần Thị Giả 0912345678 khach.gia@example.com 9704229912345678\n'
)


def _dong_loi():
	return [
		{"method": "don_web: tao don Trần Thị Giả", "error": VET, "reference_doctype": "Sales Invoice",
			"reference_name": "SINV-26-00099", "creation": BAY_GIO - dt.timedelta(hours=1)},
		{"method": "don_web: tao don 0912345678", "error": VET, "reference_doctype": "Sales Invoice",
			"reference_name": "SINV-26-00099", "creation": BAY_GIO - dt.timedelta(hours=3)},
		{"method": "Trần Thị Giả gửi lỗi", "error": "KeyError: 'khach.gia@example.com'", "reference_doctype": None,
			"creation": BAY_GIO - dt.timedelta(hours=2)},
		{"method": "0912345678", "error": "", "reference_doctype": "Khách <Trần>", "creation": BAY_GIO},
	]


def _lot(obj):
	s = json.dumps(obj, ensure_ascii=False, default=str)
	return [b for b in BI_MAT if b in s]


@ca("v836 làm sạch: tên nhóm chỉ lấy tên mã đầu tiêu đề, lớp lỗi không kèm câu lỗi")
def _phep_le():
	la("tiêu đề tên mã", T.nhom_tu_tieu_de("vai_cua_hang: dung vai x loi"), "vai_cua_hang")
	la("tiêu đề chữ người", T.nhom_tu_tieu_de("Trần Thị Giả: lỗi"), "khac")
	la("tiêu đề là số điện thoại", T.nhom_tu_tieu_de("0912345678"), "khac")
	la("tiêu đề rỗng", T.nhom_tu_tieu_de(None), "khac")
	la("lớp lỗi", T.lop_loi(VET), "ValidationError")
	la("lớp lỗi không có vết", T.lop_loi(""), "khong_ro")
	la("chỗ trong app là khung vagabond cuối, không lộ đường dẫn máy chủ",
		T.cho_trong_app(VET), "vagabond/giao_hang.py:40 phi_giao")
	la("lỗi không qua app", T.cho_trong_app('File "/x/apps/frappe/frappe/a.py", line 1, in f'), "")
	la("lưới cuối che số dài và thư", T.lam_sach("gọi 0912345678 hoặc khach.gia@example.com"), "gọi [so] hoặc [thu]")
	la("doctype lạ bị bỏ", T.doctype_an_toan("Khách <Trần>"), "")


@ca("v836 gom Error Log: không chuỗi nào lộ dữ liệu khách, tên bản ghi hay câu lỗi; đếm đúng nhóm")
def _gom_loi():
	kq = T.gom_loi(_dong_loi())
	la("không lộ dữ liệu giả", _lot(kq), [])
	dau = kq[0]
	la("nhóm nhiều lần nhất đứng đầu", (dau["nhom"], dau["lop_loi"], dau["cho"], dau["doctype"], dau["so_lan"]),
		("don_web", "ValidationError", "vagabond/giao_hang.py:40 phi_giao", "Sales Invoice", 2))
	la("giờ đầu, giờ cuối", (dau["dau"], dau["cuoi"]), ("2026-12-16 06:30:00", "2026-12-16 08:30:00"))
	la("số nhóm", len(kq), 3)
	nhieu = [{"method": "m%d" % i, "error": "", "creation": BAY_GIO} for i in range(T.TRAN_NHOM + 15)]
	la("gom trả đủ nhóm", len(T.gom_loi(nhieu)), T.TRAN_NHOM + 15)
	giu, bo = T.cat_bot(T.gom_loi(nhieu), T.TRAN_NHOM)
	la("cắt về trần và đếm số bị bỏ", (len(giu), bo), (T.TRAN_NHOM, 15))
	la("không vượt trần thì không bỏ", T.cat_bot([1, 2], 5), ([1, 2], 0))
	la("Patch Log giữ phần mới nhất", T.cat_bot([1, 2, 3], 2, giu_cuoi=True), ([2, 3], 1))


@ca("v836 Patch Log và tác vụ nền hỏng chỉ trả tên mã, giờ, số lần")
def _ban_va_tac_vu():
	bv = T.ds_ban_va([
		{"patch": "vagabond.patches.dong_bo_cau_truc #v836", "skipped": 0, "creation": BAY_GIO},
		{"patch": "Trần Thị Giả 0912345678", "skipped": 1, "creation": BAY_GIO - dt.timedelta(minutes=5)},
	])
	la("bản vá xếp theo giờ", [x["ban_va"] for x in bv], ["khac", "vagabond.patches.dong_bo_cau_truc #v836"])
	la("bỏ qua", [x["bo_qua"] for x in bv], [1, 0])
	tv = T.gom_tac_vu_hong([
		{"scheduled_job_type": "doi_soat_sepay.quet", "creation": BAY_GIO},
		{"scheduled_job_type": "doi_soat_sepay.quet", "creation": BAY_GIO - dt.timedelta(hours=1)},
		{"scheduled_job_type": "0912345678 Trần", "creation": BAY_GIO},
	])
	la("gom tác vụ", [(x["tac_vu"], x["so_lan"]) for x in tv], [("doi_soat_sepay.quet", 2), ("khac", 1)])
	la("không lộ", _lot([bv, tv]), [])


@ca("v836 mốc giờ: rỗng 24 giờ, sai dạng và tương lai bị từ chối, quá 7 ngày bị kéo về")
def _moc():
	la("rỗng", T.doc_moc("", BAY_GIO), (BAY_GIO - dt.timedelta(hours=24), False))
	la("dạng giờ phút", T.doc_moc("2026-12-16 08:00", BAY_GIO), (dt.datetime(2026, 12, 16, 8, 0), False))
	la("dạng ISO", T.doc_moc("2026-12-16T08:00:05", BAY_GIO)[0], dt.datetime(2026, 12, 16, 8, 0, 5))
	la("quá 7 ngày", T.doc_moc("2026-11-01 00:00", BAY_GIO), (BAY_GIO - dt.timedelta(days=7), True))
	nem("sai dạng", lambda: T.doc_moc("16/12/2026", BAY_GIO), ValueError)
	nem("tương lai", lambda: T.doc_moc("2026-12-17 00:00", BAY_GIO), ValueError)
	# Cuối tháng, nửa đêm (sổ mẫu lỗi loại 6).
	cuoi = dt.datetime(2027, 3, 1, 0, 0, 0)
	la("qua cuối tháng 2", T.doc_moc("2027-02-28 23:59", cuoi)[0], dt.datetime(2027, 2, 28, 23, 59))


class _DbChiDoc:
	"""Bản giả frappe.db chỉ có count. Gọi bất kỳ lệnh nào khác (ghi, sql) là hỏng ca."""

	def __init__(self, tong):
		self.tong = tong
		self.goi = []

	def count(self, doctype, filters=None):
		self.goi.append(doctype)
		return self.tong.get(doctype, 0)

	def __getattr__(self, ten):
		raise AssertionError("bao_cao gọi frappe.db.%s: hàm chỉ được đọc" % ten)


def _cam_get_doc(*a, **k):
	raise AssertionError("bao_cao gọi frappe.get_doc: hàm chỉ được đọc tóm tắt")


def _goi(user, vai, tong=None, dong=None, tu_luc=None):
	tong = tong if tong is not None else {}
	dong = dong if dong is not None else {}
	db = _DbChiDoc(tong)
	da_doc = []

	def get_all(doctype, filters=None, fields=None, order_by=None, limit_page_length=None, **k):
		da_doc.append((doctype, limit_page_length, filters))
		return [dict(x) for x in dong.get(doctype, [])][: limit_page_length or None]

	with um.patch.object(frappe, "session", types.SimpleNamespace(user=user)), \
			um.patch.object(frappe, "get_roles", lambda u=None: list(vai)), \
			um.patch.object(frappe, "PermissionError", Exception, create=True), \
			um.patch.object(frappe, "db", db), \
			um.patch.object(frappe, "get_all", get_all), \
			um.patch.object(frappe.utils, "now_datetime", lambda: BAY_GIO), \
			um.patch.object(GS, "_hen_gio_tat", lambda: 0), \
			um.patch.object(frappe, "get_doc", _cam_get_doc):
		kq = GS.bao_cao(tu_luc)
	return kq, db, da_doc


@ca("v836 bao_cao: chỉ vai Giám sát máy hoặc System Manager gọi được")
def _quyen():
	nem("khách vãng lai", lambda: _goi("Guest", []))
	nem("nhân viên không có vai", lambda: _goi("nv@vagabond.test", ["Sales User", "VGB - Quản lý cửa hàng"]))
	kq, _, _ = _goi("may@vagabond.test", [GS.VAI_GIAM_SAT])
	dung("vai Giám sát máy đọc được", isinstance(kq, dict))
	kq, _, _ = _goi("admin@vagabond.test", ["System Manager"])
	dung("System Manager đọc được", isinstance(kq, dict))
	la("cửa chỉ nhận GET", getattr(GS.bao_cao, "__vgb_methods__", None), ["GET"])


@ca("v836 bao_cao chỉ đọc, đọc từ mốc, báo bi_cat khi chạm trần, không lộ dữ liệu")
def _bao_cao():
	dong = {"Error Log": _dong_loi(),
		"Patch Log": [{"patch": "vagabond.patches.dong_bo_cau_truc #v836", "skipped": 0, "creation": BAY_GIO}],
		"Scheduled Job Log": [{"scheduled_job_type": "doi_soat_sepay.quet", "creation": BAY_GIO}]}
	tong = {"Error Log": T.TRAN_DONG + 5, "Patch Log": 1, "Scheduled Job Log": 1}
	kq, db, da_doc = _goi("may@vagabond.test", [GS.VAI_GIAM_SAT], tong, dong, "2026-12-16 08:00")
	la("đếm đủ ba bảng", sorted(db.goi), ["Error Log", "Patch Log", "Scheduled Job Log"])
	la("mọi lần đọc có trần", sorted({x[1] for x in da_doc}), [T.TRAN_DONG])
	la("mọi lần đọc lọc từ mốc", [x[2][0] for x in da_doc], [["creation", ">=", dt.datetime(2026, 12, 16, 8, 0)]] * 3)
	la("tác vụ nền chỉ lấy Failed", da_doc[2][2][1:], [["status", "=", "Failed"]])
	la("Error Log quá trần báo bị cắt", (kq["loi"]["tong"], kq["loi"]["bi_cat"]), (T.TRAN_DONG + 5, 1))
	la("Patch Log không cắt", kq["ban_va"]["bi_cat"], 0)
	la("mốc trả lại", kq["tu_luc"], "2026-12-16 08:00:00")
	la("không lộ dữ liệu giả", _lot(kq), [])
	nem("mốc sai dạng", lambda: _goi("may@vagabond.test", [GS.VAI_GIAM_SAT], tu_luc="hôm qua"))


@ca("v836 Codex #805: cắt sau bước gom (hơn 60 nhóm, hơn 200 bản vá) cũng báo bi_cat và số bị bỏ")
def _cat_sau_gom():
	n = T.TRAN_NHOM + 1
	dong = {"Error Log": [{"method": "nhom_%d" % i, "error": "", "creation": BAY_GIO} for i in range(n)],
		"Patch Log": [{"patch": "vagabond.patches.p%d" % i, "skipped": 0, "creation": BAY_GIO - dt.timedelta(minutes=i)}
			for i in range(T.TRAN_BAN_VA + 1)],
		"Scheduled Job Log": [{"scheduled_job_type": "viec_%d.chay" % i, "creation": BAY_GIO} for i in range(n)]}
	tong = {"Error Log": n, "Patch Log": T.TRAN_BAN_VA + 1, "Scheduled Job Log": n}
	kq, _, _ = _goi("may@vagabond.test", [GS.VAI_GIAM_SAT], tong, dong)
	for khoa, ds in (("loi", "nhom"), ("ban_va", "ds"), ("tac_vu_hong", "nhom")):
		k = kq[khoa]
		la(khoa + " báo cắt sau gom", (k["bi_cat"], k["doc_bi_cat"], k["so_bi_bo"], len(k[ds]) + k["so_bi_bo"]),
			(1, 0, 1, tong[{"loi": "Error Log", "ban_va": "Patch Log", "tac_vu_hong": "Scheduled Job Log"}[khoa]]))
	la("Patch Log giữ bản mới nhất", kq["ban_va"]["ds"][-1]["ban_va"], "vagabond.patches.p0")


@ca("v836 vai Giám sát máy được dựng lúc migrate, không vào Desk, cùng tên với máy chủ")
def _vai():
	muc = [m for m in vai_cua_hang.BANG_VAI if m["vai"] == GS.VAI_GIAM_SAT]
	la("có trong BANG_VAI", len(muc), 1)
	la("không vào Desk, không gắn hồ sơ", (muc[0].get("desk"), muc[0]["ho_so"]), (0, ""))
	tao = []

	class _Doc(dict):
		flags = types.SimpleNamespace()

		def insert(self, **k):
			tao.append(dict(self))

	with um.patch.object(frappe.db, "exists", lambda *a, **k: None), \
			um.patch.object(frappe, "get_doc", lambda d: _Doc(d)):
		vai_cua_hang._dung_vai(GS.VAI_GIAM_SAT, 0)
		vai_cua_hang._dung_vai("VGB - Vai giả", 1)
	la("desk_access theo bảng", [(x["role_name"], x["desk_access"]) for x in tao],
		[(GS.VAI_GIAM_SAT, 0), ("VGB - Vai giả", 1)])

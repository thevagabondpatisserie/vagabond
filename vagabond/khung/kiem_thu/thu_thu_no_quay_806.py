# -*- coding: utf-8 -*-
"""v808 (#761): cà thẻ tại quầy (POS) cho bill còn nợ.

Ca chốt ở tầng khung (không Frappe thật; bench ở khung/kiem_that/thu_thu_no_quay_806.py):

  - Chỉ hình thức "Thẻ - ..." bật ở quầy là máy thẻ; OnePay, chuyển khoản,
    tiền mặt không lọt vào (tránh nhầm OnePay hay tiền mặt).
  - Khoá chống trùng là ĐÚNG khoá lõi thu_tien tự tính (một nguồn), đọc ngược
    được, mẫu LIKE của ca quầy và của dò mã trùng bắt đúng nó.
  - Cửa thu chặn: hoá đơn chưa ghi sổ, trả hàng, huỷ, không khách, khác pháp
    nhân, đã tất toán, màn cũ, thu quá số nợ, máy chưa
    báo thành công, thiếu hoặc sai dạng mã chuẩn chi, mã đã ghi cho hoá đơn
    khác. Thu một phần đúng luật thì cho.
  - Màn xem trước chặn ngay mọi điều biết ở mức tờ (cùng phép với lúc ghi),
    (Codex #768).
  - v816 (anh Việt 14/12): hoá đơn đang nằm trong phiếu đòi nợ VẪN cà được;
    `thu` khoá phiếu TRƯỚC hoá đơn, ghi phiếu thu rồi trừ số đã cà vào phiếu;
    lỗi trừ phiếu lùi riêng phần phiếu, giữ phiếu thu.
  - MỘT lượt cà mỗi tờ: `bat_dau` khoá hàng TRƯỚC khi đọc lượt và số còn nợ,
    tờ đã có lượt thì không giữ thêm; `thu` chỉ ghi đúng lượt đang giữ, lấy
    quầy, máy, số từ lượt; `bo_cho` cần lý do và đúng lượt. Gọi lại cùng mã
    trả lại phiếu đã có, không gọi lõi lần hai.
  - Ca quầy cộng theo hình thức thẻ; đối soát thẻ MỖI LẦN CÀ một ứng viên,
    khoá theo phiếu thu, hai lần cà cùng tờ nối được hai dòng báo cáo.
  - Màn bill quầy chạy THẬT trong node từ app_bep.js (scrPosBill), hai máy
    dùng chung máy chủ giả: chỉ một màn được bảo cà.
"""

import json
import os
import re
import subprocess
from contextlib import ExitStack
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import thu_no_quay as q  # noqa: E402
from vagabond import thu_tien  # noqa: E402

GOI = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))
SH = "Thẻ - ShinhanBank"
PT = [
	{"ten": "Tiền mặt", "quay": 1, "tien_ve": "ngay"},
	{"ten": "Chuyển khoản", "quay": 1, "tien_ve": "ngay"},
	{"ten": SH, "quay": 1, "tien_ve": "ngay", "mau": r"^[A-Z0-9]{6}$"},
	{"ten": "Thẻ - Payoo", "quay": 1, "tien_ve": "ngay"},
	{"ten": "Thẻ - VNPay", "quay": 1, "tien_ve": "ngay", "dung": 0},
	{"ten": "OnePay", "quay": 1, "tien_ve": "ngay"},
	{"ten": "Công nợ", "quay": 1, "tien_ve": "cong_no"},
	{"ten": "Grab Dine-Out", "quay": 1, "tien_ve": "sau"},
]
THE = [SH, "Thẻ - Payoo"]
HD = {"name": "HD-GIA-0001", "docstatus": 1, "is_return": 0, "vgb_huy": 0, "customer": "KH-GIA", "company": "CT-GIA",
	"customer_name": "Khách Giả Định", "posting_date": "2026-12-10"}
TOM = {"tong_don": 500000.0, "da_thu": 200000.0, "con_no": 300000.0}


def _loi(hd=None, tom=None, pt=SH, so=300000, con_bao=300000, ma="f6 2221", may_ok=True, ct="CT-GIA", khac=""):
	h = dict(HD)
	h.update(hd or {})
	return q.loi_thu(h, tom if tom is not None else TOM, pt, THE, so, con_bao, ma, r"^[A-Z0-9]{6}$", "Mã sai dạng.",
		may_ok, ct, khac)


def _like(mau, s):
	"""LIKE của MariaDB thành regex (đủ cho % và _)."""
	r = "^" + "".join(".*" if c == "%" else "." if c == "_" else re.escape(c) for c in mau) + "$"
	return bool(re.match(r, s))


@ca("v808 máy thẻ tại quầy: chỉ hình thức Thẻ - ... đang bật ở quầy; OnePay, chuyển khoản, tiền mặt, công nợ không lọt vào")
def _pt():
	la("đúng hai máy thẻ đang bật", q.pt_the_quay(PT), THE)


@ca("v808 khoá chống trùng: đúng khoá lõi thu_tien tự tính, đọc ngược được, mẫu LIKE của ca quầy và dò mã trùng bắt đúng nó")
def _khoa():
	k = q.khoa("HD-GIA-0001", "qg1", SH, "f6 2221")
	la("trùng từng ký tự với khoá lõi", k, thu_tien.khoa_chong_trung("HD-GIA-0001", "POS:QG1:F62221|" + SH))
	la("đọc ngược", q.doc_khoa(k), {"si": "HD-GIA-0001", "quay": "QG1", "ma": "F62221", "pt": SH})
	dung("mẫu ca quầy QG1 bắt", _like(q.mau_like_quay("QG1"), k))
	dung("mẫu ca quầy khác không bắt", not _like(q.mau_like_quay("QG2"), k))
	dung("mẫu dò mã trùng bắt", _like(q.mau_like_ma(SH, "F62221"), k))
	dung("mẫu dò mã khác máy thẻ không bắt", not _like(q.mau_like_ma("Thẻ - Payoo", "F62221"), k))
	la("phiếu thu thường không phải POS", q.doc_khoa(thu_tien.khoa_chong_trung("HD-GIA-0001", "ghi_so|" + SH)), None)


@ca("v808 cửa thu chặn đủ mười ba trường hợp sai và cho thu đủ hoặc thu một phần đúng luật")
def _loi_thu():
	la("hợp lệ, thu đủ", _loi(), "")
	la("hợp lệ, thu một phần", _loi(so=100000), "")
	dung("chưa ghi sổ", "chưa ghi sổ" in _loi(hd={"docstatus": 0}))
	dung("trả hàng", "trả hàng" in _loi(hd={"is_return": 1}))
	dung("huỷ", "đã huỷ" in _loi(hd={"vgb_huy": 1}))
	dung("không khách", "chưa có khách" in _loi(hd={"customer": ""}))
	dung("khác pháp nhân", "pháp nhân khác" in _loi(ct="CT-KHAC"))
	dung("OnePay không phải máy thẻ quầy", "Chọn đúng máy thẻ" in _loi(pt="OnePay"))
	dung("tiền mặt không phải máy thẻ", "Chọn đúng máy thẻ" in _loi(pt="Tiền mặt"))
	dung("đã tất toán", "không còn nợ" in _loi(tom=dict(TOM, con_no=0)))
	dung("màn cũ: tờ vừa được thu ở chỗ khác", "đã cũ" in _loi(tom=dict(TOM, con_no=100000)))
	dung("thu quá số nợ", "lớn hơn số còn nợ" in _loi(so=300001))
	dung("dưới 1.000 đ", "phải từ" in _loi(so=500))
	dung("máy chưa báo thành công", "THÀNH CÔNG" in _loi(may_ok=False))
	dung("thiếu mã chuẩn chi", "mã chuẩn chi" in _loi(ma=" "))
	la("sai dạng mã", _loi(ma="1234567"), "Mã sai dạng.")
	dung("mã đã ghi cho hoá đơn khác", "HD-GIA-0002" in _loi(khac="HD-GIA-0002"))
	la("không có máy thẻ nào bật", "Chưa có hình thức cà thẻ" in q.loi_thu(HD, TOM, SH, [], 300000, 300000, "F62221", "", "", True), True)


@ca("v808 màn xem trước và cửa giữ lượt chặn cùng một phép ở mức tờ: tất toán, khác pháp nhân bị chặn TRƯỚC khi bảo cà")
def _loi_truoc():
	la("tờ hợp lệ", q.loi_hd(HD, TOM, "CT-GIA"), "")
	dung("tất toán chặn ở mức tờ", "không còn nợ" in q.loi_hd(HD, dict(TOM, con_no=0), "CT-GIA"))
	dung("khác pháp nhân chặn ở mức tờ", "pháp nhân khác" in q.loi_hd(HD, TOM, "CT-KHAC"))
	la("giữ lượt không đòi mã, không đòi máy báo thành công", q.loi_bat_dau(HD, TOM, SH, THE, 300000, 300000, "CT-GIA"), "")
	dung("giữ lượt chặn OnePay", "Chọn đúng máy thẻ" in q.loi_bat_dau(HD, TOM, "OnePay", THE, 300000, 300000, "CT-GIA"))
	dung("giữ lượt chặn quá số nợ", "lớn hơn số còn nợ" in q.loi_bat_dau(HD, TOM, SH, THE, 300001, 300000, "CT-GIA"))


@ca("v816 hoá đơn trong phiếu đòi nợ không còn bị chặn ở bất kỳ cửa nào (anh Việt 14/12: cho cà thẻ luôn)")
def _phieu_khong_chan():
	import inspect

	for ham in (q.loi_hd, q.loi_bat_dau, q.loi_thu):
		dung("%s không nhận phiếu đòi nợ" % ham.__name__, "phieu_doi" not in inspect.signature(ham).parameters)
	dung("không còn câu chặn phiếu đòi nợ", "gỡ hoá đơn khỏi phiếu" not in open(q.__file__, encoding="utf-8").read())


@ca("v816 trừ vào phiếu đòi nợ: cộng dồn Đã thu, không vượt tổng phiếu, đủ thì Đã thu đủ, thiếu thì Thu thiếu (cùng luật OnePay)")
def _tinh_tru_phieu():
	la("trừ một phần", q.tinh_tru_phieu(500000, 0, 300000), {"da_thu": 300000.0, "tru": 300000.0, "trang_thai": "Thu thieu", "con": 200000.0})
	la("trừ đủ", q.tinh_tru_phieu(500000, 200000, 300000), {"da_thu": 500000.0, "tru": 300000.0, "trang_thai": "Da thu du", "con": 0.0})
	la("không vượt tổng", q.tinh_tru_phieu(500000, 400000, 300000), {"da_thu": 500000.0, "tru": 100000.0, "trang_thai": "Da thu du", "con": 0.0})
	la("lệch dưới 1 đ coi như đủ", q.tinh_tru_phieu(500000, 0, 499999.5)["trang_thai"], "Da thu du")
	la("số âm không trừ", q.tinh_tru_phieu(500000, 100000, -5)["da_thu"], 100000.0)
	la("ô trống đọc là 0", q.tinh_tru_phieu(500000, None, 300000)["da_thu"], 300000.0)


@ca("v808 ô lượt đang xử lý: đọc ghi đúng, ô hỏng hay rỗng là không có lượt; lượt màn gửi phải đúng lượt đang giữ")
def _o_cho():
	o = q.lap_cho("P1", "qg1", SH, 300000, 300000, "u@gia.invalid", "2026-12-14 10:00:00.123")
	la("đọc lại", q.doc_cho(o), {"phien": "P1", "quay": "QG1", "pt": SH, "so": 300000.0, "con": 300000.0,
		"nguoi": "u@gia.invalid", "luc": "2026-12-14 10:00:00"})
	la("rỗng", q.doc_cho(""), None)
	la("hỏng", q.doc_cho("{x"), None)
	la("thiếu phiên", q.doc_cho('{"quay": "QG1"}'), None)
	dung("không có lượt", "không có lượt" in q.loi_dung_cho(None, "P1"))
	dung("lượt cũ", "đã cũ" in q.loi_dung_cho(q.doc_cho(o), "P0"))
	la("đúng lượt", q.loi_dung_cho(q.doc_cho(o), "P1"), "")


@ca("v808 ô lượt nhớ lượt đã xong (phiên nào ghi phiếu nào): ghi xong hết lượt đang giữ, giữ tối đa 10 lượt, lượt mới mang theo danh sách")
def _o_xong():
	o = q.ghi_xong(None, "P1", "PE-1")
	la("ghi xong", (q.doc_cho(o), q.xong_cua(o), q.phieu_cua_luot(o, "P1"), q.phieu_cua_luot(o, "P2"), q.phieu_cua_luot(o, "")),
		(None, [{"phien": "P1", "pe": "PE-1"}], "PE-1", "", ""))
	for i in range(2, 14):
		o = q.ghi_xong(o, "P%d" % i, "PE-%d" % i)
	la("tối đa 10", [d["phien"] for d in q.xong_cua(o)], ["P%d" % i for i in range(4, 14)])
	o2 = q.lap_cho("P20", "QG1", SH, 1000, 1000, "u", "x", q.xong_cua(o))
	la("lượt mới mang danh sách", (q.doc_cho(o2)["phien"], q.phieu_cua_luot(o2, "P13")), ("P20", "PE-13"))
	la("bỏ lượt không còn gì thì rỗng", q.bo_luot(q.lap_cho("P1", "QG1", SH, 1, 1, "u", "x")), None)
	la("ô hỏng", (q.xong_cua("{x"), q.xong_cua('{"xong": [1, {"phien": "P"}]}')), ([], []))


@ca("v808 cửa ghi kết thúc ảnh chụp cũ (commit) TRƯỚC khi chờ khoá hoá đơn, rồi đọc ô lượt bằng phép đọc hiện hành có khoá")
def _khoa_doc_moi():
	import frappe

	thu_tu = []

	def sql(cau, *a, **k):
		thu_tu.append(("sql", "for update" in cau, "vgb_tnq_cho" in cau))
		return [['{"phien": "P1"}']]
	with patch.object(frappe.db, "commit", lambda: thu_tu.append("commit")), patch.object(frappe.db, "sql", sql), \
		patch.object(frappe.db, "get_value", lambda *a, **k: thu_tu.append("get_value") or {}), \
		patch.object(frappe, "get_meta", lambda dt: type("M", (), {"has_field": lambda self, f: True})(), create=True):
		q._hd("HD-GIA-0001", khoa_hang=True)
		la("commit rồi mới khoá, rồi mới đọc", thu_tu, ["commit", ("sql", True, False), "get_value"])
		del thu_tu[:]
		la("đọc ô lượt có khoá", q._doc_o("HD-GIA-0001", khoa=True), '{"phien": "P1"}')
		la("bằng for update", thu_tu, [("sql", True, True)])
		del thu_tu[:]
		q._hd("HD-GIA-0001")
		la("chỉ xem: không commit, không khoá", thu_tu, ["get_value"])


@ca("v808 ca quầy cộng theo hình thức thẻ; đối soát thẻ mỗi LẦN CÀ một ứng viên (khoá phiếu thu), hai lần cà cùng tờ nối hai dòng báo cáo, chân thẻ lúc bán vẫn nối riêng")
def _gom():
	from vagabond import doi_soat_khop as khop

	k1 = q.khoa("HD-GIA-0001", "QG1", SH, "F62221")
	k2 = q.khoa("HD-GIA-0001", "QG1", SH, "A00001")
	la("ca cộng theo hình thức", q.gom_theo_pt([{"mode_of_payment": SH, "paid_amount": 300000},
		{"mode_of_payment": SH, "paid_amount": 50000}, {"mode_of_payment": "Thẻ - Payoo", "paid_amount": 20000}]),
		{SH: 350000.0, "Thẻ - Payoo": 20000.0})
	uv = q.ung_vien_tu_phieu([
		{"reference_no": k2, "paid_amount": 200000, "ngay": "2026-12-15", "name": "PE2"},
		{"reference_no": k1, "paid_amount": 100000, "ngay": "2026-12-14", "name": "PE1"},
		{"reference_no": "THU:HD-GIA-0004:ghi_so|" + SH, "paid_amount": 1, "ngay": "2026-12-14", "name": "PE4"},
	], "SH")
	la("hai ứng viên, cùng hoá đơn, khác phiếu thu, bỏ phiếu thường",
		[(u["name"], u["pe"], u["ngay"], u["tien"], u["ma"]) for u in uv],
		[("HD-GIA-0001", "PE1", "2026-12-14", 100000, ["F62221"]), ("HD-GIA-0001", "PE2", "2026-12-15", 200000, ["A00001"])])
	la("khoá ứng viên", [khop.khoa_ung_vien(u) for u in uv], ["PE1", "PE2"])
	ban = dict(name="HD-GIA-0001", ngay="2026-12-10", tien=200000, ma=["Z99999"], tien_to="")
	dong = [dict(loai="ban", ngay="2026-12-14", ma_tham_chieu="F62221", tien_hang=100000, giam_gia=0, thuc_nhan=100000),
		dict(loai="ban", ngay="2026-12-15", ma_tham_chieu="A00001", tien_hang=200000, giam_gia=0, thuc_nhan=200000),
		dict(loai="ban", ngay="2026-12-10", ma_tham_chieu="Z99999", tien_hang=200000, giam_gia=0, thuc_nhan=200000)]
	kq = khop.khop_hoa_don("shinhan", dong, uv + [ban])
	la("ba dòng nối ba giao dịch, hai lần cà mang phiếu thu",
		[(kq[i]["trang_thai"], kq[i]["hoa_don"], kq[i].get("pe", "")) for i in range(3)],
		[("Đã nối", "HD-GIA-0001", "PE1"), ("Đã nối", "HD-GIA-0001", "PE2"), ("Đã nối", "HD-GIA-0001", "")])
	dung("xác nhận cũ trỏ lần cà thứ hai còn đúng",
		khop.xac_nhan_con_dung("shinhan", dict(dong[1], sales_invoice="HD-GIA-0001", payment_entry="PE2"), uv + [ban]))
	dung("xác nhận chân lúc bán không lấy nhầm lần cà",
		khop.xac_nhan_con_dung("shinhan", dict(dong[2], sales_invoice="HD-GIA-0001", payment_entry=None), uv + [ban]))


class _May(object):
	"""Máy chủ giả cho cửa thu: tờ hoá đơn, ô lượt, thứ tự gọi."""

	def __init__(self, con_no=300000, cho=None, da_co=None, ghi=("PE-GIA-1",), phieu_doi=None, loi_tru=None, phieu_con=800000.0, giu=()):
		self.thu_tu, self.o, self.con_no, self.da_co, self.ghi = [], cho, con_no, da_co, ghi
		self.phieu_doi = {"name": "CN-GIA-1", "ma_phieu": phieu_doi} if phieu_doi else None
		self.loi_tru, self.tru, self.phieu_con, self.giu = loi_tru, [], phieu_con, list(giu)


def _chay(may, ham, *a):
	import frappe

	def _hd(si, khoa_hang=False, khoa_phieu=None):
		if khoa_phieu:
			may.thu_tu.append(("khoa_phieu", khoa_phieu))
		may.thu_tu.append("khoa" if khoa_hang else "doc")
		return frappe._dict(HD)

	def _tru(ten, si, pe, so, quay, ma):
		may.thu_tu.append(("tru_phieu", ten, pe, so))
		if may.loi_tru:
			raise may.loi_tru
		may.tru.append((ten, pe, so))
		return "Đã trừ vào phiếu đòi nợ %s, phiếu còn phải thu 0 đ." % may.phieu_doi["ma_phieu"]

	def _tom(si):
		may.thu_tu.append("tom_tat")
		return dict(TOM, con_no=may.con_no)

	def _doc_o(si, khoa=False):
		may.thu_tu.append("doc_cho")
		return may.o

	def _dat_cho(si, v):
		may.thu_tu.append(("dat_cho", bool(v)))
		may.o = v

	def _ghi(si, dong, nguon, ngay=None, ghi_chu="", dinh=None):
		may.thu_tu.append(("ghi", nguon, dong[0]["pt"], dong[0]["so_tien"]))
		return list(may.ghi)

	vá = [(q, "_kiem_quyen", lambda: may.thu_tu.append("quyen")), (q, "_cac_quay", lambda: {"QG1"}),
		(q, "_ca_mo", lambda quay: "CA-GIA"), (q, "_hd", _hd), (q, "_ds_pt", lambda: PT), (q, "_cong_ty", lambda: "CT-GIA"),
		(q, "_phieu_doi_mo", lambda si: may.phieu_doi), (q, "_ma_tren_hd_khac", lambda si, pt, ma: ""),
		(q, "_phieu_theo_ma", lambda si, ma: may.da_co), (q, "_phieu_theo_khoa", lambda k: None),
		(q, "_ghi_vet", lambda si, v: None), (q, "_co_o_cho", lambda: True), (q, "_doc_o", _doc_o),
		(q, "_dat_cho", _dat_cho), (q, "_da_thu_pos", lambda si: []), (q, "_ten_nguoi", lambda u: "Thu Ngân Giả"),
		(thu_tien, "tom_tat_thu", _tom), (thu_tien, "ghi_thu_tien", _ghi),
		(thu_tien, "tk_tien_thu", lambda ct, pt: ("1314 - GIA", None)), (frappe, "generate_hash", lambda length=10: "PGIA"),
		(frappe.db, "exists", lambda *x, **k: True), (frappe, "has_permission", lambda *x, **k: True), (frappe.db, "commit", lambda: may.thu_tu.append("commit")),
		(q, "_tru_vao_phieu", _tru), (q, "_con_phieu", lambda ten: may.phieu_con), (q, "_giu_tren_phieu", lambda ten, si: list(may.giu)),
		(frappe.db, "savepoint", lambda ten: may.thu_tu.append(("savepoint", ten))),
		(frappe.db, "rollback", lambda save_point=None, **k: may.thu_tu.append(("rollback", save_point))),
		(frappe, "log_error", lambda *x, **k: may.thu_tu.append(("log_error",))),
		(frappe, "get_traceback", lambda *x, **k: "tb")]
	with ExitStack() as st:
		for o, ten, f in vá:
			st.enter_context(patch.object(o, ten, f, create=True))
		try:
			return ham(*a)
		except frappe.ValidationError as e:
			return {"loi": str(e)}


def _ten(tt):
	return [x if isinstance(x, str) else x[0] for x in tt]


@ca("v808 giữ lượt: kiểm quyền, khoá hàng hoá đơn TRƯỚC khi đọc lượt và số còn nợ, ghi lượt rồi commit ngay; tờ đã có lượt thì không giữ thêm, trả lượt đó")
def _bat_dau():
	m = _May()
	r = _chay(m, q.bat_dau, "HD-GIA-0001", "qg1", SH, 300000, 300000)
	la("giữ được", (r.get("ok"), r["cho"]["phien"], r["cho"]["quay"], r["cho"]["so"]), (1, "PGIA", "QG1", 300000.0))
	la("thứ tự", _ten(m.thu_tu), ["quyen", "khoa", "doc_cho", "tom_tat", "dat_cho", "commit", "doc_cho"])
	m.thu_tu = []
	r2 = _chay(m, q.bat_dau, "HD-GIA-0001", "QG1", SH, 300000, 300000)
	la("máy thứ hai: không giữ thêm, thấy lượt đang giữ", (r2.get("ok"), r2["cho"]["phien"]), (0, "PGIA"))
	dung("máy thứ hai không ghi ô, không đọc số nợ", ("dat_cho", True) not in m.thu_tu and "tom_tat" not in m.thu_tu)
	m3 = _May(phieu_doi="DNTT-GIA")
	r3 = _chay(m3, q.bat_dau, "HD-GIA-0001", "QG1", SH, 300000, 300000)
	dung("v816 hoá đơn trong phiếu đòi nợ: vẫn giữ lượt", r3.get("ok") == 1 and q.doc_cho(m3.o)["phien"] == "PGIA")
	m5 = _May(phieu_doi="DNTT-GIA", phieu_con=120000.0)
	r5 = _chay(m5, q.bat_dau, "HD-GIA-0001", "QG1", SH, 300000, 300000)
	dung("Codex #780: cà quá số phiếu còn phải thu (khách đã chuyển một phần): không giữ lượt",
		"chỉ còn được cà 120.000" in r5.get("loi", "") and m5.o is None)
	r6 = _chay(_May(phieu_doi="DNTT-GIA", phieu_con=120000.0), q.bat_dau, "HD-GIA-0001", "QG1", SH, 120000, 300000)
	la("cà đúng số phiếu còn phải thu thì giữ lượt", r6.get("ok"), 1)
	# Codex #780 vòng 3: hai bill cùng phiếu xin lượt nối nhau.
	m7 = _May(phieu_doi="DNTT-GIA", phieu_con=300000.0, giu=[300000.0])
	r7 = _chay(m7, q.bat_dau, "HD-GIA-0001", "QG1", SH, 300000, 300000)
	dung("bill khác cùng phiếu đang giữ hết số phiếu còn: không giữ lượt", "đang giữ lượt cà" in r7.get("loi", "") and m7.o is None)
	la("khoá phiếu TRƯỚC tờ khi giữ lượt", _ten(m7.thu_tu)[:3], ["quyen", "khoa_phieu", "khoa"])
	m8 = _May(phieu_doi="DNTT-GIA", phieu_con=500000.0, giu=[300000.0])
	r8 = _chay(m8, q.bat_dau, "HD-GIA-0001", "QG1", SH, 300000, 300000)
	dung("phần còn lại sau lượt bill khác: cà quá thì chặn, nói lượt kia", "200.000" in r8.get("loi", "") and "đang giữ lượt cà 300.000" in r8.get("loi", ""))
	la("cà đúng phần còn lại thì giữ lượt", _chay(_May(phieu_doi="DNTT-GIA", phieu_con=500000.0, giu=[300000.0]), q.bat_dau,
		"HD-GIA-0001", "QG1", SH, 200000, 300000).get("ok"), 1)
	m9 = _May()
	_chay(m9, q.bat_dau, "HD-GIA-0001", "QG1", SH, 300000, 300000)
	dung("tờ ngoài phiếu: không khoá phiếu", "khoa_phieu" not in _ten(m9.thu_tu))
	m4 = _May(con_no=100000)
	r4 = _chay(m4, q.bat_dau, "HD-GIA-0001", "QG1", SH, 300000, 300000)
	dung("tờ vừa được thu chỗ khác: không giữ lượt", "đã cũ" in r4.get("loi", "") and m4.o is None)


@ca("v808 xem trước: tờ đang có lượt thì không được thu, trả lượt cho màn; v816 tờ trong phiếu đòi nợ thu được, màn biết phiếu và số phiếu còn phải thu")
def _xem_truoc():
	m = _May(phieu_doi="DNTT-GIA")
	x = _chay(m, q.xem_truoc, "HD-GIA-0001", "QG1")
	la("phiếu đòi nợ", (x["duoc_thu"], x["chan"], x["phieu_doi"], x["phieu_con"], x["toi_da"]), (1, "", "DNTT-GIA", 800000.0, 300000.0))
	# Codex #780: phiếu đã nhận chuyển khoản một phần (SePay chưa khớp) thì cà tối đa số phiếu còn phải thu.
	xs = _chay(_May(phieu_doi="DNTT-GIA", phieu_con=120000.0), q.xem_truoc, "HD-GIA-0001", "QG1")
	la("phiếu còn ít hơn nợ của tờ: tối đa theo phiếu", (xs["duoc_thu"], xs["toi_da"], xs["phieu_con"]), (1, 120000.0, 120000.0))
	xd = _chay(_May(phieu_doi="DNTT-GIA", phieu_con=0.0), q.xem_truoc, "HD-GIA-0001", "QG1")
	dung("phiếu đã nhận đủ chuyển khoản: chặn ngay, nói lý do", xd["duoc_thu"] == 0 and "đã nhận đủ tiền" in xd["chan"])
	xh = _chay(_May(phieu_doi="DNTT-GIA", phieu_con=None), q.xem_truoc, "HD-GIA-0001", "QG1")
	la("đọc phiếu hỏng: không chặn theo phiếu, tối đa theo tờ", (xh["duoc_thu"], xh["toi_da"]), (1, 300000.0))
	m2 = _May(cho=q.lap_cho("P9", "QG2", SH, 300000, 300000, "u", "2026-12-14 10:00:00"))
	x2 = _chay(m2, q.xem_truoc, "HD-GIA-0001", "QG1")
	la("đang có lượt", (x2["duoc_thu"], x2["cho"]["phien"], x2["cho"]["quay"]), (0, "P9", "QG2"))
	x3 = _chay(_May(), q.xem_truoc, "HD-GIA-0001", "QG1")
	la("tờ thường thu được", (x3["duoc_thu"], x3["chan"], x3["cho"], x3["phieu_doi"], x3["phieu_con"], x3["toi_da"]), (1, "", None, "", 0.0, 300000.0))


@ca("v808 ghi: chỉ ghi đúng lượt đang giữ, quầy, máy, số lấy từ lượt; xong thì bỏ lượt; không có lượt hay lượt cũ thì chặn, không gọi lõi")
def _thu():
	o = q.lap_cho("P1", "QG1", SH, 250000, 300000, "u", "2026-12-14 10:00:00")
	m = _May(cho=o)
	r = _chay(m, q.thu, "HD-GIA-0001", "P1", "f6 2221", 1)
	la("trả phiếu mới", (r.get("ok"), r.get("da_co"), r.get("pe"), r.get("so")), (1, 0, "PE-GIA-1", 250000.0))
	la("thứ tự", _ten(m.thu_tu), ["quyen", "khoa", "doc_cho", "tom_tat", "ghi", "dat_cho", "commit", "tom_tat"])
	la("tờ ngoài phiếu: không trừ phiếu, không câu báo phiếu", (m.tru, r.get("bao_phieu")), ([], ""))
	la("ghi đúng nguồn, máy, số của lượt", m.thu_tu[4], ("ghi", "POS:QG1:F62221", SH, 250000.0))
	la("hết lượt đang giữ, nhớ lượt P1 đã ghi phiếu nào", (q.doc_cho(m.o), q.phieu_cua_luot(m.o, "P1")), (None, "PE-GIA-1"))
	m2 = _May()
	r2 = _chay(m2, q.thu, "HD-GIA-0001", "P1", "F62221", 1)
	dung("không có lượt: chặn, không gọi lõi", "không có lượt" in r2.get("loi", "") and not [x for x in m2.thu_tu if x[0] == "ghi" and not isinstance(x, str)])
	m3 = _May(cho=o)
	r3 = _chay(m3, q.thu, "HD-GIA-0001", "P0", "F62221", 1)
	dung("lượt cũ: chặn, lượt vẫn giữ", "đã cũ" in r3.get("loi", "") and m3.o == o)
	m4 = _May(cho=o)
	r4 = _chay(m4, q.thu, "HD-GIA-0001", "P1", "F62221", 0)
	dung("máy chưa báo thành công: chặn, lượt vẫn giữ", "THÀNH CÔNG" in r4.get("loi", "") and m4.o == o)


@ca("Codex #780: chặn cà quá số PHIẾU còn phải thu ở bước giữ lượt; phiếu đã nhận đủ thì chặn; đọc hỏng thì không chặn theo phiếu")
def _loi_phieu_con():
	P = {"ma": "DNTT-GIA", "con": 200000.0}
	la("không phiếu", q.loi_phieu_con(300000, None), "")
	la("đọc hỏng", q.loi_phieu_con(300000, {"ma": "DNTT-GIA", "con": None}), "")
	la("đúng số phiếu còn", q.loi_phieu_con(200000, P), "")
	dung("quá số phiếu còn", "chỉ còn được cà 200.000" in q.loi_phieu_con(200001, P))
	dung("phiếu đã nhận đủ", "đã nhận đủ tiền" in q.loi_phieu_con(1000, {"ma": "DNTT-GIA", "con": 500}))
	dung("giữ lượt áp phép phiếu", "chỉ còn được cà" in q.loi_bat_dau(HD, TOM, SH, THE, 300000, 300000, "CT-GIA", P))
	la("giữ lượt tờ ngoài phiếu như cũ", q.loi_bat_dau(HD, TOM, SH, THE, 300000, 300000, "CT-GIA", None), "")
	la("lúc ghi không chặn theo phiếu (máy đã trừ tiền khách)", _loi(), "")


@ca("Codex #780 vòng 3: số phiếu còn được cà trừ lượt đang giữ trên bill khác cùng phiếu; đọc hỏng thì không chặn")
def _con_kha_dung():
	la("không lượt nào", q.con_kha_dung(500000, []), 500000.0)
	la("trừ lượt bill khác", q.con_kha_dung(500000, [300000, 100000]), 100000.0)
	la("không âm", q.con_kha_dung(200000, [300000]), 0.0)
	la("đọc hỏng", q.con_kha_dung(None, [300000]), None)


@ca("Codex #780: câu báo sau khi trừ phiếu dùng ĐÚNG phép số phiếu còn phải thu (đã tính chuyển khoản theo phiếu), không tự tính tổng trừ đã thu")
def _tru_bao_dung_phep():
	import frappe

	class _Doc(frappe._dict):
		def save(self, **k):
			self.luu = True

		def add_comment(self, kieu, cau):
			self.cau = cau

	d = _Doc(name="CN-GIA-1", ma_phieu="DNTT-GIA", trang_thai="Cho thu", tong_tien=500000, da_thu=0, khach="KH-GIA",
		ten_khach="Khách Giả", dong=[], flags=frappe._dict())
	import sys
	import types

	tin = []
	kz = types.ModuleType("vagabond.kenh_zalo")
	kz.bao = lambda *a, **k: tin.append(k)
	with patch.object(frappe, "get_doc", lambda *a, **k: d), patch.object(q, "_con_phieu", lambda ten: 0.0), \
			patch.dict(sys.modules, {"vagabond.kenh_zalo": kz}):
		cau = q._tru_vao_phieu("CN-GIA-1", "HD-GIA-0001", "PE-GIA-1", 300000, "QG1", "F62221")
	la("phiếu ghi đúng", (d.da_thu, d.trang_thai, getattr(d, "luu", None)), (300000.0, "Thu thieu", True))
	dung("câu báo màn: còn phải thu 0 đ (khách đã chuyển phần còn lại theo phiếu)", "còn phải thu 0 đ" in cau)
	dung("vết trên phiếu cùng số", "Phiếu còn phải thu 0 đ" in d.cau)
	la("một tin kế toán", [k.get("ma_tin") for k in tin], ["kt_tnq_phieu"])


@ca("v816 thu tờ trong phiếu đòi nợ: khoá phiếu TRƯỚC hoá đơn, ghi phiếu thu rồi mới trừ đúng số của lượt vào phiếu, trong điểm lưu riêng, commit sau cùng")
def _thu_trong_phieu():
	o = q.lap_cho("P1", "QG1", SH, 250000, 300000, "u", "2026-12-14 10:00:00")
	m = _May(cho=o, phieu_doi="DNTT-GIA")
	r = _chay(m, q.thu, "HD-GIA-0001", "P1", "F62221", 1)
	la("ghi được, có câu báo phiếu", (r.get("ok"), r.get("pe"), "DNTT-GIA" in r.get("bao_phieu", "")), (1, "PE-GIA-1", True))
	la("thứ tự", _ten(m.thu_tu), ["quyen", "khoa_phieu", "khoa", "doc_cho", "tom_tat", "ghi", "dat_cho", "savepoint",
		"tru_phieu", "commit", "tom_tat"])
	la("khoá đúng phiếu", m.thu_tu[1], ("khoa_phieu", "CN-GIA-1"))
	la("trừ đúng phiếu, đúng phiếu thu, đúng số của lượt", m.tru, [("CN-GIA-1", "PE-GIA-1", 250000.0)])
	m2 = _May(cho=o, phieu_doi="DNTT-GIA", loi_tru=RuntimeError("hỏng giả"))
	r2 = _chay(m2, q.thu, "HD-GIA-0001", "P1", "F62221", 1)
	la("trừ phiếu hỏng: phiếu thu vẫn giữ, lượt vẫn xong", (r2.get("ok"), r2.get("pe"), q.phieu_cua_luot(m2.o, "P1")), (1, "PE-GIA-1", "PE-GIA-1"))
	dung("lùi đúng điểm lưu phiếu rồi mới commit", ("rollback", "tnq_phieu") in m2.thu_tu
		and m2.thu_tu.index(("rollback", "tnq_phieu")) < m2.thu_tu.index("commit"))
	dung("báo màn chưa trừ được", "Chưa trừ được vào phiếu đòi nợ DNTT-GIA" in r2.get("bao_phieu", ""))
	m4 = _May(cho=o, phieu_doi="DNTT-GIA", phieu_con=100000.0)
	r4 = _chay(m4, q.thu, "HD-GIA-0001", "P1", "F62221", 1)
	la("lúc ghi máy đã trừ tiền khách: phiếu còn ít hơn vẫn ghi phiếu thu, không chặn", (r4.get("ok"), r4.get("pe")), (1, "PE-GIA-1"))
	m3 = _May(cho=o)
	_chay(m3, q.thu, "HD-GIA-0001", "P1", "F62221", 1)
	dung("tờ ngoài phiếu: không khoá phiếu, không điểm lưu", not [x for x in m3.thu_tu if not isinstance(x, str) and x[0] in ("khoa_phieu", "savepoint")])


@ca("v808 bấm lại sau khi mất phản hồi: CHÍNH lượt đã ghi thì trả lại phiếu đó, không gọi lõi lần hai; mã của lần cà KHÁC thì chặn, giữ lượt mới, không nhận phiếu cũ")
def _thu_goi_lai():
	import frappe

	cu = frappe._dict({"name": "PE-GIA-1", "paid_amount": 100000, "mode_of_payment": SH, "docstatus": 1})
	o = q.ghi_xong(None, "P1", "PE-GIA-1")
	m = _May(cho=o, con_no=0, da_co=cu)
	r = _chay(m, q.thu, "HD-GIA-0001", "P1", "F62221", 1)
	la("trả phiếu cũ", (r.get("ok"), r.get("da_co"), r.get("pe")), (1, 1, "PE-GIA-1"))
	dung("không gọi lõi ghi, không đổi ô", not [x for x in m.thu_tu if not isinstance(x, str) and x[0] in ("ghi", "dat_cho")])
	# Codex #768: lượt mới P2 (200.000) mà thu ngân gõ nhầm mã của lần cà P1.
	o2 = q.lap_cho("P2", "QG1", SH, 200000, 200000, "u", "2026-12-14 11:00:00", q.xong_cua(o))
	m2 = _May(cho=o2, con_no=200000, da_co=cu)
	r2 = _chay(m2, q.thu, "HD-GIA-0001", "P2", "F62221", 1)
	dung("mã lần trước: chặn, nói phiếu cũ", "lần cà khác" in r2.get("loi", "") and "PE-GIA-1" in r2.get("loi", ""))
	la("lượt mới vẫn giữ nguyên, không gọi lõi", (m2.o, [x for x in m2.thu_tu if not isinstance(x, str)]), (o2, []))
	k = _chay(_May(cho=o2, da_co=cu), q.kiem_lan_thu, "HD-GIA-0001", "F62221", "P2")
	la("kiểm lại lượt P2 với mã lần trước: chưa ghi, báo mã thuộc phiếu khác", (k["co"], k["ma_khac"], k["cho"]["phien"]), (0, "PE-GIA-1", "P2"))
	k1 = _chay(_May(cho=o2, da_co=cu), q.kiem_lan_thu, "HD-GIA-0001", "F62221", "P1")
	la("kiểm lại đúng lượt P1: đã ghi", (k1["co"], k1["pe"]), (1, "PE-GIA-1"))


@ca("v808 lõi bỏ qua mà không đọc lại được phiếu: báo Kiểm tra lại, không bảo cà lại, lượt vẫn giữ")
def _thu_loi_rong():
	o = q.lap_cho("P1", "QG1", SH, 300000, 300000, "u", "2026-12-14 10:00:00")
	m = _May(cho=o, ghi=())
	r = _chay(m, q.thu, "HD-GIA-0001", "P1", "F62221", 1)
	dung("câu báo", "Kiểm tra lại" in r.get("loi", "") and "KHÔNG cà thẻ" in r.get("loi", ""))
	la("lượt vẫn giữ", m.o, o)


@ca("v808 bỏ lượt: cần lý do đúng và đúng lượt; bỏ xong thì tờ được bắt đầu lại")
def _bo_cho():
	o = q.lap_cho("P1", "QG1", SH, 300000, 300000, "u", "2026-12-14 10:00:00")
	m = _May(cho=o)
	dung("thiếu lý do", "lý do" in _chay(m, q.bo_cho, "HD-GIA-0001", "P1", "").get("loi", "") and m.o == o)
	dung("lượt cũ", "đã cũ" in _chay(m, q.bo_cho, "HD-GIA-0001", "P0", "da_huy").get("loi", "") and m.o == o)
	la("bỏ được", _chay(m, q.bo_cho, "HD-GIA-0001", "P1", "khong_thanh_cong"), {"ok": 1})
	la("hết lượt", m.o, None)
	m5 = _May(cho=q.lap_cho("P2", "QG1", SH, 1000, 1000, "u", "x", [{"phien": "P1", "pe": "PE-GIA-1"}]))
	_chay(m5, q.bo_cho, "HD-GIA-0001", "P2", "da_huy")
	la("bỏ lượt vẫn nhớ lượt đã xong", (q.doc_cho(m5.o), q.phieu_cua_luot(m5.o, "P1")), (None, "PE-GIA-1"))
	la("bắt đầu lại được", _chay(m, q.bat_dau, "HD-GIA-0001", "QG1", SH, 300000, 300000).get("ok"), 1)


_KQ = {}


def _kq():
	if not _KQ:
		r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "thu_no_quay_806.js")], capture_output=True)
		la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
		_KQ.update(json.loads(r.stdout.decode("utf-8")))
	return _KQ


@ca("v808 màn bill thật, hai máy cùng tờ bấm Bắt đầu cà cùng lúc: chỉ MỘT màn được bảo cà, màn kia thấy lượt đang xử lý, không có nút cà mới")
def _man_hai_may():
	k = _kq()["hai_man"]
	la("trước khi máy chủ giữ lượt không màn nào được bảo cà", k["truoc_khi_giu_khong_bao"], True)
	la("số màn được bảo cà", k["so_man_duoc_bao_ca"], 1)
	la("hai lời xin giữ", k["goi_bat_dau"], 2)
	la("màn sau", (k["man_sau_bao_dang_co_luot"], k["man_sau_khong_nut_ca_moi"]), (True, True))


@ca("v808 màn bill thật: khối Tiền của tờ này, máy chưa khai không chọn được, bảo cà SAU khi giữ lượt, chưa tích máy thành công thì không ghi, ghi đúng lượt")
def _man_thanh_cong():
	k = _kq()["thanh_cong"]
	la("khối và nút", (k["khoi"], k["co_nut"]), (True, True))
	la("máy chưa khai tài khoản không chọn được", k["payoo_chua_khai_khong_chon_duoc"], True)
	la("sheet bày bill, tổng, đã thu", k["sheet_bay_bill"], True)
	la("bảo cà sau khi giữ lượt", k["bao_ca_sau_khi_giu"], True)
	la("chưa tích máy thành công thì không gọi ghi", k["chua_tich_khong_goi"], True)
	la("gọi ghi một lần, đúng lượt, mã chuẩn hoá", (k["goi_thu"], k["tham_so"]),
		(1, {"si": "HD-GIA-0001", "phien": "P1", "ma": "F62221", "may_ok": 1}))
	la("hết lượt, xoá mã chờ, vẽ lại bill hết nợ", (k["het_luot"], k["xoa_ma_cho"], k["ve_lai_het_no"]), (True, True, True))


@ca("v808 mất phản hồi khi ghi: giữ mã theo TỪNG tờ, báo KHÔNG cà lại; mở lại chỉ có Kiểm tra lại; đã ghi thì không gửi lại; chưa ghi thì gửi lại cùng mã, cùng lượt")
def _man_mat_phan_hoi():
	k = _kq()["mat_phan_hoi_da_ghi"]
	la("giữ mã và báo", (k["giu_ma_theo_to"], k["bao_khong_ca_lai"]), (True, True))
	la("mở lại: có Kiểm tra lại, không có nút cà mới", (k["co_kiem_lai"], k["an_nut_ca_moi"]), (True, True))
	la("đã ghi: kiểm một lần, không gửi lại, một lần thu, xoá mã", (k["goi_kiem"], k["goi_thu"], k["mot_lan_thu"], k["xoa_ma"]), (1, 1, 1, True))
	k2 = _kq()["mat_phan_hoi_chua_ghi"]
	la("chưa ghi", k2, {"con_luot": True, "co_kiem_lai": True, "an_nut_ca_moi": True, "gui_lai_cung_ma_cung_luot": True,
		"mot_lan_thu": 1, "xoa_ma": True})


@ca("v808 đổi máy hoặc tải lại trang khi đang cà: thấy đúng lượt, không có nút cà mới, ghi tiếp KHÔNG bảo cà lại mà bảo xem máy thẻ, ghi đúng lượt, không xin lượt mới")
def _man_doi_may():
	la("đổi máy", _kq()["doi_may"], {"thay_luot": True, "khong_nut_ca_moi": True, "co_ghi_tiep": True, "co_bo": True,
		"mo_thang_buoc2": True, "ghi_tiep_khong_bao_ca": True, "ghi_tiep_bao_xem_may": True,
		"ghi_dung_luot": True, "bat_dau_mot_lan": 1, "het_luot": True})


@ca("v808 mất phản hồi ngay sau khi máy chủ giữ lượt: màn chưa được bảo cà; mở lại, ghi mã không có lệnh cà nhưng vẫn ghi được giao dịch thành công đúng lượt")
def _man_mat_phan_hoi_khi_giu():
	la("mất phản hồi khi giữ", _kq()["mat_phan_hoi_khi_giu"], {"chua_bao_ca": True, "may_chu_giu": True, "bao_chua_ca": True,
		"thay_luot": True, "ghi_tiep_khong_bao_ca": True, "bao_xem_may": True, "ghi_dung_luot": True,
		"bat_dau_mot_lan": 1, "mot_lan_thu": 1, "het_no": True})


@ca("v808 hai màn bắt đầu cùng lúc chỉ một màn được bảo cà; thu một phần xong, màn kia xin lượt MỚI được bảo cà phần còn lại, hai lần thu nối tiếp hợp lệ")
def _man_hai_phan_noi_tiep():
	la("hai phần nối tiếp", _kq()["hai_phan_noi_tiep"], {"mot_man_bao_ca": True, "lan_1": True, "so_mac_dinh_moi": True,
		"b_duoc_bao_ca_luot_moi": True, "lan_2": True, "hai_luot": True})


@ca("v808 máy báo không thành công: chọn lý do rồi mới bỏ lượt, không ghi tiền, bill mở lại nút cà")
def _man_bo_luot():
	la("bỏ lượt", _kq()["bo_luot"], {"chua_chon_khong_nut": True, "goi_bo": True, "khong_ghi": True, "mo_lai_nut": True})


@ca("v808 máy chủ từ chối khi ghi (mã đã ghi cho hoá đơn khác): nói lý do, không bảo cà lại, lượt vẫn giữ để sửa mã")
def _man_tu_choi():
	la("từ chối", _kq()["tu_choi"], {"noi_ly_do": True, "khong_ca_lai": True, "con_luot": True, "khong_giu_ma": True, "van_o_buoc2": True})


@ca("v808 quá số nợ chặn ngay trên màn, không xin lượt; tờ bị chặn (khác pháp nhân) không có nút, nói lý do; hết nợ thì không có khối")
def _man_chan():
	la("quá số nợ", _kq()["qua_so_no"], {"chan": True, "khong_giu": True})
	la("chặn trước", _kq()["chan_truoc"], {"khong_nut": True, "noi_ly_do": True})
	la("hết nợ", _kq()["het_no"], {"rong": True, "khong_nut": True})


@ca("v816 tờ trong phiếu đòi nợ: có nút cà, màn và hộp cà nói trước máy trừ vào phiếu kèm số phiếu còn phải thu; cà xong báo đã trừ; tờ thường không có dòng này")
def _man_trong_phieu():
	la("trong phiếu", _kq()["trong_phieu"], {"co_nut": True, "bao_truoc": True, "duoi_nut": True, "thu_gon": True, "sheet_bao": True,
		"ghi": True, "bao_da_tru": True, "to_thuong_khong_bao": True})


@ca("Codex #780: phiếu đã nhận chuyển khoản một phần: hộp cà mặc định số phiếu còn phải thu, gõ quá thì chặn ngay, không xin lượt")
def _man_phieu_con_it():
	la("phiếu còn ít", _kq()["phieu_con_it"], {"mac_dinh": True, "noi_phieu": True, "chan": True})


@ca("v808 lịch sử cà thẻ nằm dưới nút, hiện số lần và 2 lần gần nhất, bấm mới mở hết")
def _man_lich_su():
	la("lịch sử", _kq()["lich_su"], {"dem": True, "hien_hai": 2, "duoi_nut": True, "co_mo_them": True, "mo_het": 5})


@ca("v808 lượt mới gõ nhầm mã chuẩn chi của lần cà trước: máy chủ chặn, màn nói lý do, lượt vẫn giữ, không nhận phiếu cũ; gõ đúng mã thì ghi lần hai")
def _man_ma_lan_truoc():
	la("mã lần trước", _kq()["ma_lan_truoc"], {"noi_ly_do": True, "con_luot": True, "mot_phieu": True, "van_o_buoc2": True,
		"khong_giu_ma_sai": True, "ghi_dung": True})


@ca("v808 Kiểm tra lại gửi kèm lượt: mã thuộc phiếu của lần cà khác thì báo lượt này CHƯA ghi, không gửi lại mã đó, lượt vẫn giữ")
def _man_kiem_lai_ma_khac():
	la("kiểm lại mã khác", _kq()["kiem_lai_ma_khac"], {"gui_phien": True, "bao_ma_khac": True, "khong_gui_lai": True,
		"con_luot": True, "xoa_ma": True})


@ca("v808 kế toán xác nhận nối theo tiền lần cà thứ hai của cùng bill (phiếu thu khác) thì được; cùng phiếu thu đã nối chắc thì vẫn chặn (Codex #768)")
def _xac_nhan_hai_lan_ca():
	from contextlib import nullcontext
	from vagabond import doi_soat_khop as K
	from vagabond import doi_soat_vendor as V

	class Hang(dict):
		__getattr__ = dict.get
	da_noi = [Hang(nguon="N-1", sales_invoice="SI-9", payment_entry="PE-1")]

	def chay(pe):
		ghi = {}
		with patch.object(V, "_chan", lambda *a, **k: None), patch.object(V, "_chan_cong_ty", lambda ct: None), \
				patch.object(V, "khoa_doi_chieu", lambda *a, **k: nullcontext()), \
				patch.object(V.frappe.db, "get_value", lambda dt, n, f=None, **k: Hang(name=n, nguon="N-2", company="CT",
					trang_thai_khop="Nối theo tiền", sales_invoice="SI-9", payment_entry=pe), create=True), \
				patch.object(V.frappe, "get_all", lambda *a, **k: list(da_noi), create=True), \
				patch.object(V, "_kieu_nguon", lambda n: "shinhan"), patch.object(V, "_goi_y_con_dung", lambda n: True), \
				patch.object(V, "_dem_noi", lambda n: None), patch.object(V.frappe, "get_doc", lambda *a: None, create=True), \
				patch.object(V.frappe, "session", type("S", (), {"user": "ketoan@x"})(), create=True), \
				patch.object(V.frappe.utils, "now", lambda: "2026-12-14 10:00:00", create=True), \
				patch.object(V.frappe.db, "set_value", lambda dt, n, v, **k: ghi.__setitem__(n, v), create=True), \
				patch("vagabond.doi_soat_thu.kiem_xac_nhan", lambda n: None, create=True):
			try:
				V.xac_nhan_noi(name="R2")
				return ghi, ""
			except Exception as e:
				return ghi, str(e)
	ghi, loi = chay("PE-2")
	la("lần cà thứ hai (PE-2) xác nhận được", (loi, (ghi.get("R2") or {}).get("trang_thai_khop")), ("", "Đã nối"))
	ghi, loi = chay("PE-1")
	dung("cùng phiếu PE-1 đã nối chắc: chặn", "đã nối chắc" in loi and "N-1" in loi and not ghi)
	la("hàm thuần: khoá phiếu thu, cùng kiểu kênh", (K.nguon_trung_noi({"sales_invoice": "SI-9", "payment_entry": "PE-2"}, da_noi, "shinhan", lambda n: "shinhan"),
		K.nguon_trung_noi({"sales_invoice": "SI-9", "payment_entry": "PE-1"}, da_noi, "grab", lambda n: "shinhan"),
		K.nguon_trung_noi({"sales_invoice": "SI-9"}, [Hang(nguon="N-3", sales_invoice="SI-9")], "grab", lambda n: "grab")), (None, None, "N-3"))

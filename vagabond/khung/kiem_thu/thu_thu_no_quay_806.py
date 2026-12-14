# -*- coding: utf-8 -*-
"""v806 (#761): cà thẻ tại quầy (POS) cho bill còn nợ.

Ca chốt ở tầng khung (không Frappe thật; bench ở khung/kiem_that/thu_thu_no_quay_806.py):

  - Chỉ hình thức "Thẻ - ..." bật ở quầy là máy thẻ; OnePay, chuyển khoản,
    tiền mặt không lọt vào (tránh nhầm OnePay hay tiền mặt).
  - Khoá chống trùng là ĐÚNG khoá lõi thu_tien tự tính (một nguồn), đọc ngược
    được, mẫu LIKE của ca quầy và của dò mã trùng bắt đúng nó.
  - Cửa thu chặn: hoá đơn chưa ghi sổ, trả hàng, huỷ, không khách, khác pháp
    nhân, đang trong phiếu đòi nợ, đã tất toán, màn cũ, thu quá số nợ, máy chưa
    báo thành công, thiếu hoặc sai dạng mã chuẩn chi, mã đã ghi cho hoá đơn
    khác. Thu một phần đúng luật thì cho.
  - Cửa `thu` khoá hàng hoá đơn TRƯỚC khi đọc số còn nợ; gọi lại cùng mã trả
    lại phiếu đã có, không gọi lõi lần hai.
  - Ca quầy cộng theo hình thức thẻ; đối soát thẻ mỗi hoá đơn một ứng viên.
  - Màn bill quầy (10-bill-quay.js phần v806) chạy THẬT trong node.
"""

import json
import os
import re
import subprocess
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
HD = {"name": "HD-GIA-0001", "docstatus": 1, "is_return": 0, "vgb_huy": 0, "customer": "KH-GIA", "company": "CT-GIA"}
TOM = {"tong_don": 500000.0, "da_thu": 200000.0, "con_no": 300000.0}


def _loi(hd=None, tom=None, pt=SH, so=300000, con_bao=300000, ma="f6 2221", may_ok=True, ct="CT-GIA", phieu="", khac=""):
	h = dict(HD)
	h.update(hd or {})
	return q.loi_thu(h, tom if tom is not None else TOM, pt, THE, so, con_bao, ma, r"^[A-Z0-9]{6}$", "Mã sai dạng.",
		may_ok, ct, phieu, khac)


def _like(mau, s):
	"""LIKE của MariaDB thành regex (đủ cho % và _)."""
	r = "^" + "".join(".*" if c == "%" else "." if c == "_" else re.escape(c) for c in mau) + "$"
	return bool(re.match(r, s))


@ca("v806 máy thẻ tại quầy: chỉ hình thức Thẻ - ... đang bật ở quầy; OnePay, chuyển khoản, tiền mặt, công nợ không lọt vào")
def _pt():
	la("đúng hai máy thẻ đang bật", q.pt_the_quay(PT), THE)


@ca("v806 khoá chống trùng: đúng khoá lõi thu_tien tự tính, đọc ngược được, mẫu LIKE của ca quầy và dò mã trùng bắt đúng nó")
def _khoa():
	k = q.khoa("HD-GIA-0001", "qg1", SH, "f6 2221")
	la("trùng từng ký tự với khoá lõi", k, thu_tien.khoa_chong_trung("HD-GIA-0001", "POS:QG1:F62221|" + SH))
	la("đọc ngược", q.doc_khoa(k), {"si": "HD-GIA-0001", "quay": "QG1", "ma": "F62221", "pt": SH})
	dung("mẫu ca quầy QG1 bắt", _like(q.mau_like_quay("QG1"), k))
	dung("mẫu ca quầy khác không bắt", not _like(q.mau_like_quay("QG2"), k))
	dung("mẫu dò mã trùng bắt", _like(q.mau_like_ma(SH, "F62221"), k))
	dung("mẫu dò mã khác máy thẻ không bắt", not _like(q.mau_like_ma("Thẻ - Payoo", "F62221"), k))
	la("phiếu thu thường không phải POS", q.doc_khoa(thu_tien.khoa_chong_trung("HD-GIA-0001", "ghi_so|" + SH)), None)


@ca("v806 cửa thu chặn đủ mười bốn trường hợp sai và cho thu đủ hoặc thu một phần đúng luật")
def _loi_thu():
	la("hợp lệ, thu đủ", _loi(), "")
	la("hợp lệ, thu một phần", _loi(so=100000), "")
	dung("chưa ghi sổ", "chưa ghi sổ" in _loi(hd={"docstatus": 0}))
	dung("trả hàng", "trả hàng" in _loi(hd={"is_return": 1}))
	dung("huỷ", "đã huỷ" in _loi(hd={"vgb_huy": 1}))
	dung("không khách", "chưa có khách" in _loi(hd={"customer": ""}))
	dung("khác pháp nhân", "pháp nhân khác" in _loi(ct="CT-KHAC"))
	dung("đang trong phiếu đòi nợ", "phiếu đòi nợ DNTT-GIA" in _loi(phieu="DNTT-GIA"))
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


@ca("v806 ca quầy cộng theo hình thức thẻ; đối soát thẻ mỗi hoá đơn một ứng viên theo ngày thu và mã chuẩn chi")
def _gom():
	k1 = q.khoa("HD-GIA-0001", "QG1", SH, "F62221")
	k2 = q.khoa("HD-GIA-0001", "QG1", SH, "A00001")
	k3 = q.khoa("HD-GIA-0003", "QG1", SH, "B00002")
	la("ca cộng theo hình thức", q.gom_theo_pt([{"mode_of_payment": SH, "paid_amount": 300000},
		{"mode_of_payment": SH, "paid_amount": 50000}, {"mode_of_payment": "Thẻ - Payoo", "paid_amount": 20000}]),
		{SH: 350000.0, "Thẻ - Payoo": 20000.0})
	uv = q.ung_vien_tu_phieu([
		{"reference_no": k2, "paid_amount": 50000, "ngay": "2026-12-15", "name": "PE2"},
		{"reference_no": k1, "paid_amount": 300000, "ngay": "2026-12-14", "name": "PE1"},
		{"reference_no": k3, "paid_amount": 70000, "ngay": "2026-12-14", "name": "PE3"},
		{"reference_no": "THU:HD-GIA-0004:ghi_so|" + SH, "paid_amount": 1, "ngay": "2026-12-14", "name": "PE4"},
	], da_co={"HD-GIA-0003"})
	la("một ứng viên cho HD-GIA-0001 (lần thu sớm nhất), bỏ hoá đơn đã là ứng viên, bỏ phiếu thường",
		[(u["name"], u["ngay"], u["tien"], u["ma"]) for u in uv], [("HD-GIA-0001", "2026-12-14", 300000, ["F62221"])])


class _Ghi(object):
	def __init__(self):
		self.thu_tu = []


def _goi_thu(da_co=None, con_no=300000, ghi=("PE-GIA-1",)):
	g = _Ghi()

	def _hd(si, khoa_hang=False):
		import frappe
		g.thu_tu.append("khoa" if khoa_hang else "doc")
		return frappe._dict(HD)

	def _tom(si):
		g.thu_tu.append("tom_tat")
		return dict(TOM, con_no=con_no)

	def _ghi(si, dong, nguon, ngay=None, ghi_chu="", dinh=None):
		g.thu_tu.append(("ghi", nguon, dong[0]["pt"], dong[0]["so_tien"]))
		return list(ghi)

	import frappe
	with patch.object(q, "_kiem_quyen", lambda: g.thu_tu.append("quyen")), \
		patch.object(q, "_cac_quay", lambda: {"QG1"}), patch.object(q, "_ca_mo", lambda quay: "CA-GIA"), \
		patch.object(q, "_hd", _hd), patch.object(q, "_ds_pt", lambda: PT), patch.object(q, "_cong_ty", lambda: "CT-GIA"), \
		patch.object(q, "_phieu_doi_mo", lambda si: ""), patch.object(q, "_ma_tren_hd_khac", lambda si, pt, ma: ""), \
		patch.object(q, "_phieu_theo_khoa", lambda k: da_co), patch.object(q, "_ghi_vet", lambda si, v: None), \
		patch.object(thu_tien, "tom_tat_thu", _tom), patch.object(thu_tien, "ghi_thu_tien", _ghi), \
		patch.object(thu_tien, "tk_tien_thu", lambda ct, pt: ("1314 - GIA", None)), \
		patch.object(frappe.db, "exists", lambda *a, **k: True, create=True), \
		patch.object(frappe.db, "commit", lambda: None, create=True):
		try:
			r = q.thu("HD-GIA-0001", "qg1", SH, 300000, 300000, "f62221", 1)
		except frappe.ValidationError as e:
			r = {"loi": str(e)}
	return r, g.thu_tu


@ca("v806 cửa thu: kiểm quyền, khoá hàng hoá đơn TRƯỚC khi đọc số còn nợ, rồi mới ghi qua lõi đúng nguồn POS:quầy:mã")
def _thu_thu_tu():
	r, tt = _goi_thu()
	la("trả phiếu mới", (r.get("ok"), r.get("da_co"), r.get("pe")), (1, 0, "PE-GIA-1"))
	la("thứ tự", [x if isinstance(x, str) else x[0] for x in tt], ["quyen", "khoa", "tom_tat", "ghi", "tom_tat"])
	la("ghi đúng nguồn, hình thức, số", tt[3], ("ghi", "POS:QG1:F62221", SH, 300000.0))


@ca("v806 bấm lại sau khi mất phản hồi: cùng mã thì trả lại phiếu đã có, không gọi lõi ghi lần hai, kể cả khi số còn nợ đã về 0")
def _thu_goi_lai():
	cu = {"name": "PE-GIA-1", "paid_amount": 300000, "mode_of_payment": SH}
	import frappe
	cu = frappe._dict(cu)
	r, tt = _goi_thu(da_co=cu, con_no=0)
	la("trả phiếu cũ", (r.get("ok"), r.get("da_co"), r.get("pe")), (1, 1, "PE-GIA-1"))
	dung("không gọi lõi ghi", not [x for x in tt if not isinstance(x, str)])


@ca("v806 lõi bỏ qua (một lượt khác vừa ghi cùng khoá) mà không đọc lại được phiếu: báo Kiểm tra lại, không bảo cà lại")
def _thu_loi_rong():
	r, _tt = _goi_thu(ghi=())
	dung("câu báo", "Kiểm tra lại" in r.get("loi", "") and "KHÔNG cà thẻ" in r.get("loi", ""))


_KQ = {}


def _kq():
	if not _KQ:
		r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "thu_no_quay_806.js")], capture_output=True)
		la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
		_KQ.update(json.loads(r.stdout.decode("utf-8")))
	return _KQ


@ca("v806 màn bill quầy: khối Tiền của tờ này có Tổng, Đã thu, Còn nợ; sheet đọc lại số nợ trước khi bảo cà; chưa tích máy thành công thì không ghi; ghi đúng tham số, giữ lần chờ trước khi gọi")
def _man_thanh_cong():
	k = _kq()["thanh_cong"]
	la("khối và nút", (k["khoi"], k["co_nut"]), (True, True))
	la("đọc lại số còn nợ trước khi bảo cà", k["buoc1_doc_lai"], 2)
	la("máy chưa khai tài khoản không chọn được", k["payoo_chua_khai_khong_chon_duoc"], True)
	la("sheet bày bill, tổng, đã thu", k["sheet_bay_bill"], True)
	la("chưa tích máy thành công thì không gọi ghi", k["chua_tich_khong_goi"], True)
	la("gọi ghi một lần, đúng tham số, mã chuẩn hoá", (k["goi_thu"], k["tham_so"]),
		(1, {"si": "HD-GIA-0001", "quay": "QG1", "pt": SH, "so": 300000, "con_bao": 300000, "ma": "F62221", "may_ok": 1}))
	la("giữ lần chờ trước khi gọi, xoá sau khi ghi, vẽ lại bill", (k["giu_cho_truoc_khi_goi"], k["xoa_cho_sau_ok"], k["ve_lai"]),
		(True, True, True))


@ca("v806 mất phản hồi: giữ lần chờ, báo KHÔNG cà thẻ lại; mở lại bill chỉ có Kiểm tra lại; kiểm thấy đã ghi thì xoá lần chờ")
def _man_mat_phan_hoi():
	k = _kq()["mat_phan_hoi"]
	la("giữ lần chờ và báo", (k["con_cho"], k["bao_khong_ca_lai"]), (True, True))
	la("mở lại: có Kiểm tra lại, không có nút cà thẻ mới", (k["co_kiem_lai"], k["an_nut_ca_moi"]), (True, True))
	la("kiểm một lần, đã ghi thì không gửi lại, xoá lần chờ", (k["goi_kiem"], k["goi_thu_lai"], k["xoa_cho"]), (1, 1, True))


@ca("v806 kiểm lại thấy chưa ghi: gửi lại xác nhận với CÙNG mã chuẩn chi (máy chủ chống trùng), không bắt cà lại")
def _man_gui_lai():
	k = _kq()["gui_lai_cung_ma"]
	la("gửi lại một lần, cùng mã, xoá lần chờ", (k["goi_thu"], k["cung_ma"], k["xoa_cho"]), (1, "F62221", True))


@ca("v806 tờ vừa được thu ở chỗ khác lúc màn đang mở: không sang bước cà, báo CHƯA cà thẻ; thu quá số nợ bị chặn ngay trên màn")
def _man_cu():
	k = _kq()["man_cu"]
	la("màn cũ", (k["khong_sang_buoc2"], k["bao_chua_ca"], k["goi_thu"]), (True, True, 0))
	la("quá số nợ", _kq()["qua_so_no"], {"chan": True, "doc_lai": 1})


@ca("v806 máy chủ từ chối (mã đã ghi cho hoá đơn khác): xoá lần chờ, nói lý do và nhắc huỷ giao dịch trên máy thẻ")
def _man_tu_choi():
	la("từ chối", _kq()["tu_choi"], {"xoa_cho": True, "bao_huy_tren_may": True, "noi_ly_do": True})


@ca("v806 bill đã hết nợ: không có khối, không có nút; quầy chưa mở ca: không có nút, nói rõ lý do")
def _man_het_no():
	la("hết nợ", _kq()["het_no"], {"rong": True, "khong_nut": True})
	la("chưa mở ca", _kq()["chua_mo_ca"], {"khong_nut": True, "noi_ly_do": True})

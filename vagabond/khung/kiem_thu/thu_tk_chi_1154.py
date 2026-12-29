# -*- coding: utf-8 -*-
"""v1154 (anh Việt 28/12/2026): hồ sơ nhà cung cấp chọn được tài khoản chi, ví dụ thấu chi.

Trước đó hồ sơ luôn lấy tài khoản mặc định của hình thức Chuyển khoản. Ca chốt
các lúc KHÔNG được đổi, đổi đúng một ô, và màn gọi đúng cửa. Dữ liệu giả.
"""
import os
import subprocess
from contextlib import ExitStack
from unittest.mock import MagicMock, patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import frappe  # noqa: E402

from vagabond import bo_sao_ke_db as bs  # noqa: E402
from vagabond import ho_so_tt as hs  # noqa: E402
from vagabond import lo_chi as lc  # noqa: E402
from vagabond import tra_tien_app as tt  # noqa: E402

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TK = [{"ma": "CHINH"}, {"ma": "THAUCHI"}]


class _Doc(dict):
	__getattr__ = dict.get

	def db_set(self, o, v, **k):
		self.setdefault("da_ghi", []).append((o, v))
		self[o] = v


def _chay(tk="THAUCHI", dong=(), but_toan=(), lo="", ra="", cty="CTY", kiem=None, **o):
	doc = _Doc(dict({"name": "APP-GIA", "loai": "NCC", "trang_thai": hs.TT_DA_DUYET}, **o))
	with ExitStack() as s:
		for vao, ten, tra in ((hs, "_kiem", None), (bs, "khoa_phieu", None), (hs, "_cong_ty_hoa_don", cty),
				(hs, "_tk_cong_ty", TK), (bs, "doc_hien_tai", {"dong": list(dong)}), (hs, "_but_toan_cua_ho_so", list(but_toan)),
				(lc, "_lo_khac", lo), (lc, "tk_da_ra", ra), (hs, "_so_phai_chuyen", {"con": 1}), (hs, "_do_chinh_xac", 0), (hs, "_nguon_chi_cho_man", {"ma": "CHINH"}), (hs, "_ghi_vet", None)):
			s.enter_context(patch.object(vao, ten, MagicMock(return_value=tra)))
		if kiem:
			s.enter_context(patch.object(hs, "_kiem", kiem))
		s.enter_context(patch.object(frappe, "get_doc", MagicMock(return_value=doc)))
		try:
			hs.chon_tk_chi("APP-GIA", tk)
			loi = ""
		except Exception as e:
			loi = str(e) or type(e).__name__
	return doc.get("da_ghi") or [], loi


@ca("v1154 chọn tài khoản chi: mọi bước trước khi thanh toán đều đổi được, chỉ ghi đúng ô tk_chi, không hạ bước duyệt")
def _duoc():
	for t in (hs.TT_NHAP, hs.TT_CHO_FIN, hs.TT_CHO_GD, hs.TT_DA_DUYET, hs.TT_TU_CHOI):
		for loai in ("NCC", "Hoan ung HD", None):
			la("%s %s" % (t, loai), _chay(trang_thai=t, loai=loai), ([("tk_chi", "THAUCHI")], ""))
	la("v1180 trong lô mà tiền đã ra đúng từ tài khoản chọn: đổi được", _chay(lo="LC-GIA", ra="THAUCHI"), ([("tk_chi", "THAUCHI")], ""))
	la("chọn lại đúng tài khoản cũ: không ghi gì", _chay(tk_chi="THAUCHI"), ([], ""))


@ca("v1154 chọn tài khoản chi: các lúc không được đổi thì không ghi ô nào")
def _khong_duoc():
	for ten, k, chu in (
		("đã thanh toán", dict(trang_thai=hs.TT_DA_TRA), "không đổi tài khoản chi được"),
		("đã huỷ", dict(trang_thai=hs.TT_HUY), "không đổi tài khoản chi được"),
		("chi từ TK công ty", dict(loai="TK cong ty"), "từng khoản"),
		("hoàn ứng không hoá đơn", dict(loai="Hoan ung"), "từng khoản"),
		("đang cấn tạm ứng", dict(vgb_can_ung="JE-GIA"), "Bỏ cấn"),
		("không rõ công ty", dict(cty=""), "hoá đơn"),
		("tài khoản ngoài danh sách", dict(tk="CUA-NCC"), "danh sách"),
		("để trống", dict(tk=""), "danh sách"),
		("đã gắn mã sao kê", dict(ma_giao_dich="BT-GIA"), "Bỏ đối chiếu"),
		("đã giữ bộ sao kê", dict(dong=[{"name": "BT-GIA"}]), "Bỏ đối chiếu"),
		("đã có bút toán", dict(but_toan=[{"name": "PE-GIA"}]), "bút toán"),
		("trong lô, sao kê chưa về", dict(lo="LC-GIA"), "LC-GIA"),
		("trong lô, tiền đã ra từ tài khoản khác", dict(lo="LC-GIA", ra="CHINH"), "đã đi từ tài khoản CHINH"),
	):
		ghi, loi = _chay(**k)
		la("%s: không ghi" % ten, ghi, [])
		dung("%s: câu báo nói việc cần làm (%s)" % (ten, loi), chu in loi)

	def chan(vai, viec):
		la("chỉ vai kế toán", vai, hs.VAI_FIN)
		raise ValueError("thiếu quyền")
	la("thiếu quyền: không ghi", _chay(kiem=chan), ([], "thiếu quyền"))


@ca("v1154 ô Tiền đi từ: bày mặc định khi chưa chọn, hồ sơ đã trả theo mặc định cũ thì không đoán, chi thẳng không bày")
def _bay():
	def man(vai=("Accounts Manager",), **o):
		doc = _Doc(dict({"loai": "NCC", "trang_thai": hs.TT_DA_DUYET}, **o))
		with patch.object(hs, "_cong_ty_hoa_don", return_value="CTY"), patch.object(hs, "_vai", return_value=set(vai)), \
				patch.object(tt, "tk_tien_chi", side_effect=lambda c, p, b: ("SC", b or "CHINH")), \
				patch.object(frappe.db, "get_value", return_value=frappe._dict(account_name="Tên", bank="MB", bank_account_no="0001234")):
			n = hs._nguon_chi_cho_man(doc)
		return n and (n["ma"], n["mac_dinh"], n["doi_duoc"])
	la("chưa chọn", man(), ("CHINH", 1, 1))
	la("đã chọn", man(tk_chi="THAUCHI"), ("THAUCHI", 0, 1))
	la("người lập không phải kế toán", man(vai=("Purchase User",)), ("CHINH", 1, 0))
	la("đang cấn tạm ứng", man(vgb_can_ung="JE"), ("CHINH", 1, 0))
	la("đã trả, chưa từng chọn", man(trang_thai=hs.TT_DA_TRA), None)
	la("đã trả từ thấu chi", man(trang_thai=hs.TT_DA_TRA, tk_chi="THAUCHI"), ("THAUCHI", 0, 0))
	la("chi từ TK công ty", man(loai="TK cong ty"), None)


@ca("v1154 màn Hồ sơ: nút Chọn tài khoản chi hiện đúng người, chọn xong gọi đúng cửa, thôi thì không gọi (hanh_vi/tk_chi_1154.js)")
def _man():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "tk_chi_1154.js")],
		capture_output=True, text=True, timeout=120)
	dung("bộ hành vi chạy đạt:\n" + (r.stdout + r.stderr)[-2500:], r.returncode == 0)


@ca("v1180 tiền của hồ sơ đã ra từ tài khoản nào: đọc đúng dòng gộp của nó, chưa chắc thì để trống")
def _tk_da_ra():
	for ten, phan, mong in (("có dòng", {"bt": "BT-2"}, "THAUCHI"), ("lô chưa tách được", {"bt": ""}, ""), ("không ở lô nào", None, "")):
		with patch.object(lc, "phan_cua_ho_so", return_value=phan), \
				patch.object(frappe.db, "get_value", side_effect=lambda dt, n, o: {"BT-2": "THAUCHI"}[n]):
			la(ten, lc.tk_da_ra("APP-GIA", 1), mong)

"""Cùng loại Codex #1228 ở phân hệ Khách hàng: người chỉ được thêm ô Nhóm khách, Sổ đồng ý, Chiến dịch
không nhận số điện thoại khách và không dò ra khách bằng số. Người có vai giữ nguyên như cũ.
"""
import json
from unittest.mock import patch

import frappe

from vagabond import crm
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world
from vagabond.khung.kiem_thu.thu_quyen_chi_mua import Dong

SDT = "0900000009"
LOC_SDT = json.dumps({"sdt": [SDT]})


def _bi_tu_choi(ham, *a):
	try:
		ham(*a)
	except Exception as e:
		assert "số điện thoại chỉ dành cho" in str(e), str(e)
		return
	raise AssertionError("dò được khách bằng số: " + ham.__name__)


def _chay(o, viec, vai=()):
	"""Chạy `viec` với bảng giả; trả (kết quả, mọi tham số câu SQL đã gửi)."""
	gui = []

	def sql(cau, ts=None, **k):
		gui.append((cau, ts))
		if "c.mobile_no sdt" in cau:
			return [Dong(khach="KH-THU", ten="Khách thử", sdt=SDT, nhom="Mới"), Dong(khach="KH-TRONG", ten="Khách chưa có số", sdt="", nhom="Mới")]
		if "where (" in cau and "h.name=%s" in cau:
			return [("KH-THU",)]
		return []
	with _world([o], scope=[o]), patch.object(frappe, "get_roles", return_value=list(vai)), patch.object(frappe.db, "sql", side_effect=sql), \
			patch.object(frappe.db, "count", return_value=0, create=True), patch.object(crm, "_co_cot", return_value=False):
		return viec(), gui


@ca("che liên hệ CRM: xem khách theo nhóm không trả số, gõ số không dò ra khách, bộ lọc theo số bị từ chối")
def _nhom():
	for vai, thay in (((), False), (("Marketing",), True)):
		kq, gui = _chay("CRMNHOM", lambda: crm.ds_khach_loc('{"nhom": ["Mới"]}', 30, SDT), vai)
		assert (SDT in json.dumps(kq, ensure_ascii=False)) == thay, (vai, kq)
		assert kq["dong"][1]["sdt"] == ""
		assert any("mobile_no, ''), ' '" in c for c, _ in gui) == thay, "dò theo số điện thoại"
	_chay("CRMNHOM", lambda: _bi_tu_choi(crm.ds_khach_loc, LOC_SDT))
	_chay("CRMNHOM", lambda: _bi_tu_choi(crm.ho_so_nhom, "KH-THU", LOC_SDT))


@ca("che liên hệ CRM: hồ sơ, bộ lọc đã lưu, chiến dịch không trả ghi chú gọi hay danh sách số")
def _con_lai():
	def loi(ten, tra):
		return patch.object(crm, ten, side_effect=lambda *a, **k: json.loads(json.dumps(tra)))
	for vai, thay in (((), False), (("Marketing",), True)):
		with loi("_doc_ho_so_crm", {"lien_he": [{"ghi_chu": "Gọi " + SDT, "luc": "x"}]}), \
				loi("_doc_nhom_khach", {"bo_loc": [{"name": "a", "loc": {"sdt": [SDT]}}, {"name": "b", "loc": {"nhom": ["Mới"]}}]}), \
				loi("_doc_chien_dich", {"loc": {"sdt": [SDT], "nhom": ["Mới"]}, "mo_ta_loc": "trong danh sách 1 số điện thoại"}):
			for o, viec in (("CRMNHOM", lambda: crm.ho_so_nhom("KH-THU", "{}")), ("CRMNHOM", crm.nhom_khach), ("CRMCD", lambda: crm.doc_chien_dich("CD-THU"))):
				kq, _gui = _chay(o, viec, vai)
				assert (SDT in json.dumps(kq, ensure_ascii=False)) == thay, (vai, kq)
				if "bo_loc" in kq:
					assert [b["name"] for b in kq["bo_loc"]] == (["a", "b"] if thay else ["b"])


@ca("che liên hệ CRM: Sổ đồng ý tìm bằng số chỉ dò được khi có vai")
def _so_dong_y():
	for vai, thay in (((), False), (("Marketing",), True)):
		_kq, gui = _chay("CRMDY", lambda: crm.so_dong_y(tim=SDT), vai)
		assert any("mobile_no, ''), ' '" in c for c, _ in gui) == thay

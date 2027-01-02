"""v1047: lượt kéo đơn 5 phút không giữ khoá mọi vận đơn tới cuối lượt."""
import contextlib
import json
import os
import types
import unittest.mock as um

from vagabond import don_ve_erp, van_don
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _chay(hong=None, no_cuoi=False):
	"""Chạy thật _dong_bo_pancake với ba đơn giả; ghi lại thứ tự lưu, commit, lùi."""
	viec = []

	def luu(o):
		viec.append("luu " + o["id"])
		if o["id"] == hong:
			raise RuntimeError("hỏng")

	def bo_sung(ds, ngay, c, k, loi, doi_chieu, den=None):
		if no_cuoi:
			doi_chieu["ngay"] = {}
		return ds
	db = types.SimpleNamespace(savepoint=lambda *a: None, commit=lambda: viec.append("commit"),
		rollback=lambda save_point=None: viec.append("lui " + (save_point or "het")))
	ds = [{"id": x, "status": 6} for x in ("A", "B", "C")]
	with um.patch.multiple(van_don, _khoa_pancake=lambda cho: contextlib.nullcontext(), cfg=lambda: types.SimpleNamespace(pancake_shop_id="GIA"),
			key=lambda *a: "k", _khoang_unix=lambda n: (0, 1), _keo_don_giao=lambda *a: ds, _bo_sung_don_da_co=bo_sung,
			_quay_da_thu=lambda d: {}, _web_da_tra=lambda d: {}, _theo_don_huy=luu), \
			um.patch.object(van_don.frappe, "db", db, create=True), um.patch.object(van_don.frappe, "log_error", lambda *a, **k: None, create=True), \
			um.patch.object(van_don.frappe, "get_traceback", lambda *a: "", create=True), um.patch.object(don_ve_erp, "dong_bo", lambda d: None):
		try:
			ra = van_don._dong_bo_pancake("2026-12-25")
		except KeyError:
			ra = None
	return viec, ra


@ca("v1047 vận đơn: lưu xong đơn nào chốt đơn đó trước khi khoá đơn kế, không ôm khoá cả lượt")
def _():
	viec, ra = _chay()
	la("thứ tự", viec, ["commit", "luu A", "commit", "luu B", "commit", "luu C", "commit"])
	la("đếm", (ra["bo_qua"], ra["loi"]), (3, []))


@ca("v1047 vận đơn: một đơn hỏng chỉ lùi đúng đơn đó, đơn trước và sau vẫn được chốt")
def _():
	viec, ra = _chay(hong="B")
	la("thứ tự", viec, ["commit", "luu A", "commit", "luu B", "lui van_don_mot_don", "commit", "luu C", "commit"])
	la("báo một đơn lỗi", (len(ra["loi"]), ra["bo_qua"]), (1, 2))


@ca("v1047 vận đơn: hỏng sau vòng đơn thì lùi hẳn, không lùi về điểm lưu đã mất vì commit")
def _():
	viec, ra = _chay(no_cuoi=True)
	la("kết", (viec[-1], ra), ("lui het", None))


@ca("v1047 vận đơn: ô mã Pancake và ngày giao khai chỉ mục trong doctype, bản vá hoá đơn đã đăng ký")
def _():
	with open(os.path.join(GOC, "vagabond", "doctype", "van_don", "van_don.json"), encoding="utf-8") as f:
		o = {x["fieldname"]: x.get("search_index") for x in json.load(f)["fields"]}
	la("chỉ mục", (o["pancake_id"], o["ngay_giao"]), (1, 1))
	with open(os.path.join(GOC, "patches.txt"), encoding="utf-8") as f:
		dung("đăng ký bản vá", "vagabond.patches.v1047_chi_muc_ma_pancake" in f.read().split("\n"))

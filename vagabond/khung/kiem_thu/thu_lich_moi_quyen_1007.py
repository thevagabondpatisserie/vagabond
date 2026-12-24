"""v1007 dòng Đã có lịch tuần ở Việc cần làm, và mở thông báo cho nhân viên không mang vai bán hàng. Dữ liệu giả."""

import datetime
import os
import subprocess
import sys
import types
from unittest.mock import patch

from vagabond import cham_cong as cc
from vagabond import thong_bao as tb
from vagabond import viec_can_lam as vcl
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
HN = datetime.date(2026, 12, 31)   # thứ Năm, tuần 28/12 vắt qua năm mới


@ca("v1007 lịch tuần chưa xem gom mỗi tuần một dòng, đúng khoảng ngày và ca gần nhất; không có ca chưa xem thì không có dòng")
def _gom():
	ds = [{"ngay": n, "gio_vao": g} for n, g in (("2027-01-05", "14:00"), ("2027-01-04", "07:00"), ("2027-01-01", "07:00"), ("2027-01-12", "07:00"))]
	ra = cc.gom_lich_moi(ds, HN)
	la("tuần nay, sau, xa", [(x["ma"], x["tuan"], x["tu"], x["tieu_de"]) for x in ra], [
		("lich-2026-12-28", "nay", "2026-12-28", "Đã có lịch tuần 28/12 - 03/01"),
		("lich-2027-01-04", "sau", "2027-01-04", "Đã có lịch tuần 04/01 - 10/01"),
		("lich-2027-01-11", "xa", "2027-01-11", "Đã có lịch tuần 11/01 - 17/01")])
	dung("đếm và ca gần nhất", ra[1]["phu"].startswith("2 ca bạn chưa xem") and "04/01" in ra[1]["phu"] and ra[1]["phu"].endswith("07:00"))
	la("rỗng", cc.gom_lich_moi([], HN), [])


@ca("v1007 lich_tuan: ai cũng thấy dòng của chính mình, kể cả người không mang vai bán hàng và giám đốc; có tên và nhãn trạng thái")
def _loai():
	dung("mọi vai", all(vcl.thay_duoc("lich_tuan", v) for v in (set(), {"Employee"}, {"Giám đốc"})))
	dung("không cần cổng bán hàng", "lich_tuan" in vcl.VIEC_KHONG_CAN_BAN_HANG)
	la("nhãn", vcl.NHAN_TT["chua_xem"], "chưa xem")


@ca("v1007 bật thông báo: người có hồ sơ nhân sự bật được dù không mang vai bán hàng; khách và tài khoản lạ thì chặn")
def _cong():
	class Loi(Exception):
		pass

	def nem(*a, **k):
		raise Loi(a[0])

	# ban_hang nạp requests, CI không có: ca chỉ cần bộ vai.
	bh = types.SimpleNamespace(QUYEN_BAN_HANG={"Sales User"})

	def thu(vai, nguoi, co_hs):
		with patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(tb.frappe, "get_roles", lambda *a: vai, create=True), patch.object(tb.frappe, "session", type("S", (), {"user": nguoi})(), create=True), \
				patch.object(tb.frappe.db, "exists", lambda *a, **k: co_hs, create=True), patch.object(tb.frappe, "throw", nem, create=True), \
				patch.object(tb.frappe, "PermissionError", Loi, create=True):
			try:
				tb._kiem_nguoi_nhan()
				return 1
			except Loi:
				return 0
	la("bốn trường hợp", [thu(["Sales User"], "a@example.com", False), thu(["Employee"], "b@example.com", True), thu(["Employee"], "c@example.com", False), thu(["Guest"], "Guest", True)], [1, 1, 0, 0])


@ca("v1007 hộp hỏi quyền trên điện thoại chạy thật trong DOM giả (hanh_vi/quyen_dien_thoai_1007.js)")
def _hop():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/quyen_dien_thoai_1007.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	dung((r.stdout + r.stderr)[-1500:], r.returncode == 0)

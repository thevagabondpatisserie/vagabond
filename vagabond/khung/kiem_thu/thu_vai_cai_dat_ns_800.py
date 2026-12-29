"""Ca kiểm v800: vai riêng "VGB - Cài đặt nhân sự" mở các màn Cài đặt nhân sự cho người không phải
Kế toán, giám đốc (anh Việt 13/12/2026: quản lý cửa hàng không thấy nút Cài đặt nhân sự).

Chạy THẬT các cửa máy chủ (cham_cong, onboard, bo_phan_ns, cong_viec, bao_cao_ns) với vai giả: qua cửa thì
hàm đi tiếp tới chỗ đọc cơ sở dữ liệu, ở đó ca chặn bằng một lỗi đánh dấu. Các màn KHÔNG thuộc Cài đặt
nhân sự (Báo cáo nhân sự) vẫn chỉ Kế toán và giám đốc. App chạy nguyên app_bep.js trong node (hanh_vi/cai_dat_ns_800.js). Dữ liệu giả."""

import json
import os
import subprocess
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import cham_cong as cc
from vagabond import quyen_bo_phan as qb
from vagabond import quyen_hieu_luc as qh
from vagabond import onboard, bo_phan_ns, cong_viec, bao_cao_ns, vai_cua_hang, dao_tao_soan

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VAI_MOI = "VGB - Cài đặt nhân sự"
QLCH = ["VGB - Quản lý cửa hàng", "Sales Manager", "Sales User"]


class _Chan(Exception):
	"""Ném bởi frappe.throw: cửa từ chối."""


class _QuaCua(Exception):
	"""Ném khi hàm đã qua cửa và chạm cơ sở dữ liệu."""


def _qua_cua(ham, vai):
	"""'qua' khi cửa cho qua (hàm chạm tới cơ sở dữ liệu), 'chan' khi cửa từ chối."""
	def throw(m, *a, **k):
		raise _Chan(m)

	def db_cham(*a, **k):
		raise _QuaCua()
	db = NS(sql=db_cham, get_value=db_cham, get_all=db_cham, exists=db_cham)
	f = cc.frappe
	with patch.object(f, "get_roles", lambda u=None: list(vai), create=True), \
			patch.object(f, "throw", throw, create=True), \
			patch.object(f, "db", db, create=True), \
			patch.object(f, "get_all", db_cham, create=True), \
			patch.object(f, "get_doc", db_cham, create=True), \
			patch.object(f, "PermissionError", Exception, create=True), \
			patch.object(f, "session", NS(user="nguoi@example.com"), create=True), \
			patch.object(cc, "_cd", db_cham), \
			patch.object(onboard, "_cai_dat_tho", db_cham):
		try:
			ham()
		except _Chan:
			return "chan"
		except _QuaCua:
			return "qua"
	return "qua"


CUA_CAI_DAT = (
	("quyen_hieu_luc.trang_thai", lambda: qh.trang_thai()),
	("quyen_hieu_luc.lich_su", lambda: qh.lich_su()),
	("quyen_bo_phan.xem", lambda: qb.xem()),
	("quyen_bo_phan.xem_truoc", lambda: qb.xem_truoc()),
	("quyen_bo_phan.xem_nguoi", lambda: qb.xem_nguoi(ho_so="HS-thu")),
	("quyen_bo_phan.soan_de_xuat", lambda: qb.soan_de_xuat(ban=0)),
	("quyen_bo_phan.luu_bo_phan", lambda: qb.luu_bo_phan(bo_phan="Bếp thử", cap="nhan_vien", cac_o=[], ban=1)),
	("quyen_bo_phan.luu_nguoi", lambda: qb.luu_nguoi(user="thu@example.invalid", kiem_nhiem=[], ngoai_le=[], ban=1)),
	("cham_cong.cai_dat_xem", lambda: cc.cai_dat_xem()),
	("cham_cong.cai_dat_luu", lambda: cc.cai_dat_luu(du_lieu="{}", ban=None, lay_ip_cho="")),
	("cham_cong.ds_nguoi", lambda: cc.ds_nguoi()),
	("cham_cong.ds_nguoi_nsq", lambda: cc.ds_nguoi_nsq()),
	("cham_cong.ds_nguoi_nscdc", lambda: cc.ds_nguoi_nscdc()),
	("cham_cong.cai_dat_xem_nsq", lambda: cc.cai_dat_xem_nsq()),
	("bo_phan_ns.ds_nscdc", lambda: bo_phan_ns.ds_nscdc()),
	("onboard.cai_dat_xem", lambda: onboard.cai_dat_xem()),
	("onboard.cai_dat_luu", lambda: onboard.cai_dat_luu(du_lieu="{}")),
	("bo_phan_ns.ds", lambda: bo_phan_ns.ds()),
	("cong_viec.cai_dat_xem", lambda: cong_viec.cai_dat_xem()),
	("bao_cao_ns.cai_dat_tong_quan", lambda: bao_cao_ns.cai_dat_tong_quan()),
	# v898 kho câu hỏi Pâtisserie University (dao_tao_soan.py) mở cho vai Cài đặt nhân sự.
	("dao_tao_soan.danh_sach", lambda: dao_tao_soan.danh_sach()),
)


@ca("v800 la_cai_dat_ns: Kế toán, giám đốc hoặc vai VGB - Cài đặt nhân sự; quản lý cửa hàng thường thì không")
def _thuan():
	la("tên vai một nguồn", cc.VAI_CAI_DAT_NS, VAI_MOI)
	dung("vai riêng", cc.la_cai_dat_ns(QLCH + [VAI_MOI]))
	dung("Kế toán", cc.la_cai_dat_ns(["Accounts Manager"]))
	dung("giám đốc", cc.la_cai_dat_ns(["Giám đốc"]))
	la("quản lý cửa hàng không có vai riêng", cc.la_cai_dat_ns(QLCH), False)
	la("Phòng Nhân sự không tự có", cc.la_cai_dat_ns(["VGB - Phòng Nhân sự"]), False)
	la("không có vai", cc.la_cai_dat_ns([]), False)
	la("vai riêng KHÔNG thành Kế toán, giám đốc", cc.la_ke_toan_gd([VAI_MOI]), False)


@ca("v800 chạy THẬT mọi cửa của Cài đặt nhân sự: vai riêng qua, quản lý cửa hàng không có vai bị chặn, Kế toán vẫn qua")
def _cua_that():
	for ten, ham in CUA_CAI_DAT:
		la(ten + ": vai riêng", _qua_cua(ham, QLCH + [VAI_MOI]), "qua")
		la(ten + ": quản lý cửa hàng", _qua_cua(ham, QLCH), "chan")
		la(ten + ": Kế toán", _qua_cua(ham, ["Accounts Manager"]), "qua")


@ca("v800 vai riêng KHÔNG mở các màn ngoài Cài đặt nhân sự: Báo cáo nhân sự vẫn chỉ Kế toán và giám đốc")
def _ngoai_pham_vi():
	ham = lambda: bao_cao_ns.bao_cao_tong_quan()
	la("Báo cáo nhân sự: vai riêng", _qua_cua(ham, QLCH + [VAI_MOI]), "chan")
	la("Báo cáo nhân sự: Kế toán", _qua_cua(ham, ["Accounts Manager"]), "qua")


@ca("v800 vai được dựng lúc migrate (BANG_VAI), cùng tên với máy chủ và app")
def _dung_vai():
	la("BANG_VAI có vai", [m for m in vai_cua_hang.BANG_VAI if m["vai"] == cc.VAI_CAI_DAT_NS],
		[{"vai": VAI_MOI, "ho_so": "", "them_san": ()}])
	# Tên vai trên app được chốt bằng chạy thật cả app (ca _app_that dùng đúng chữ VAI_MOI).


@ca("v800 Codex #750: nạp NGUYÊN app, mở trang chủ rồi ô Cài đặt nhân sự: vai riêng thấy ô, vào được các nhóm, bấm dòng gọi đúng máy chủ; quản lý thường không có ô, mở đường dẫn thấy khoá, không gọi máy chủ")
def _app_that():
	r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "cai_dat_ns_800.js")], capture_output=True, text=True, timeout=120)
	kq = json.loads(r.stdout or "{}")
	la("node chạy xong", kq.get("loi"), None)
	v, q, kt = kq.get("vai_rieng") or {}, kq.get("quan_ly") or {}, kq.get("ke_toan") or {}
	NHOM = ["chung", "ho_so", "thu_viec", "diem", "ca", "cham", "yc", "bp", "quyen", "viec", "dt"]
	la("vai riêng: có ô trên trang chủ", v.get("o_trang_chu"), True)
	la("vai riêng: không khoá", v.get("khoa"), False)
	dung("vai riêng: gọi tình trạng nhóm", "vagabond.bao_cao_ns.cai_dat_tong_quan" in (v.get("goi") or []))
	la("vai riêng không quyền KPI: các nhóm, không có Hoa hồng", v.get("nhom"), NHOM)
	la("vai riêng: bấm Email Phòng Nhân sự mở màn cài đặt", v.get("mo_email"), ["vagabond.onboard.cai_dat_xem"])
	la("quản lý thường: không có ô", q.get("o_trang_chu"), False)
	la("quản lý thường: mở đường dẫn thấy khoá", q.get("khoa"), True)
	la("quản lý thường: không gọi máy chủ cài đặt", [x for x in (q.get("goi") or []) if "cai_dat" in x], [])
	la("Kế toán: đủ nhóm kể cả Hoa hồng", kt.get("nhom"), NHOM + ["hh"])
	la("Kế toán: có ô", kt.get("o_trang_chu"), True)
	# Codex #750 vòng 3: mọi dòng vai riêng thấy chỉ dẫn tới màn có cửa mở cho vai (CUA_CAI_DAT), không dòng nào lỗi quyền.
	mo = {"vagabond." + t for t, _h in CUA_CAI_DAT}
	goi = {x for ds in (v.get("moi_dong") or {}).values() for x in ds}
	la("vai riêng: mọi màn đích gọi cửa đã mở cho vai", sorted(goi - mo), [])
	la("vai riêng: dòng nào cũng mở màn", [k for k, ds in (v.get("moi_dong") or {}).items() if not ds], [])
	la("vai riêng chưa có quyền Xếp lịch: không có dòng Mẫu lịch", "mau_lich" in (v.get("dong") or []), False)
	vx = kq.get("vai_rieng_xep") or {}
	la("vai riêng có quyền Xếp lịch: có Mẫu lịch, bấm mở Xếp lịch", ("mau_lich" in (vx.get("dong") or []), vx.get("mo_mau_lich")),
		(True, ["vagabond.cham_cong.xep_lich_xem"]))
	la("Kế toán: có Mẫu lịch", "mau_lich" in (kt.get("dong") or []), True)

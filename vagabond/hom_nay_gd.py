# -*- coding: utf-8 -*-
"""v822 Màn Hôm nay của giám đốc: phần chạm Frappe. Phép dựng thẻ nằm ở hom_nay_gd_thuan.py.

Chỉ ĐỌC. Mỗi con số lấy từ đúng hàm đếm mà màn của bộ phận đó đang dùng (một nguồn), gọi
dưới quyền của chính người đang xem; hàm nào báo không có quyền thì bỏ dòng đó.
"""

import frappe

from vagabond import hom_nay_gd_thuan as T

VAI_XEM = frozenset(["Giám đốc", "AP Giám đốc", "System Manager"])


def _kiem():
	if not (set(frappe.get_roles()) & VAI_XEM):
		frappe.throw("Màn Hôm nay của giám đốc chỉ dành cho Giám đốc và AP Giám đốc.", frappe.PermissionError)


def _im_lang(ham):
	"""Gọi một hàm đếm; lỗi quyền hay lỗi khác đều trả (False, None) và xoá câu báo frappe.throw
	vừa đẩy vào hàng tin, để màn không bật hộp lỗi của màn khác."""
	tin = getattr(frappe.local, "message_log", None)
	dai = len(tin) if isinstance(tin, list) else 0
	try:
		return True, ham()
	except frappe.PermissionError:
		ok = False
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hom_nay_gd: đọc chỉ số hỏng")
		ok = None
	tin = getattr(frappe.local, "message_log", None)
	if isinstance(tin, list):
		del tin[dai:]
	return ok, None


def _lay(ham, khoa):
	def chay():
		kq = ham() or {}
		return kq.get(khoa) if isinstance(kq, dict) else None
	return chay


def _co_vai(vai):
	return bool(set(vai) & set(frappe.get_roles()))


# Cổng quyền cho các hàm đếm của trang chủ trả 0 khi thiếu quyền thay vì báo lỗi (Codex #789):
# 0 đó nghĩa là "không hiện huy hiệu", không phải "không có việc tồn", nên thiếu quyền phải bỏ dòng.
def _cong_chat(mod):
	return mod._co(mod.VAI_XEM) and bool(frappe.utils.cint(mod.cd().get("bat")))


def _cong_dat_ban(mod):
	return _co_vai(mod.QUYEN_DAT_BAN)


def _cong_tuyen_dung(mod):
	return mod.co_quyen()


def _nguon():
	"""(mã chỉ số, hàm trả số). Nạp mô-đun trong thân hàm: hỏng một mô-đun không làm hỏng cả màn.
	cong: hàm đếm nào trả 0 khi thiếu quyền thì kiểm quyền trước, thiếu thì coi như báo lỗi quyền."""
	def m(ten, ham, khoa, cong=None):
		def chay():
			import importlib
			mod = importlib.import_module("vagabond." + ten)
			if cong is not None and not cong(mod):
				raise frappe.PermissionError("thiếu quyền " + ten)
			return _lay(getattr(mod, ham), khoa)()
		return chay
	return (
		("chat", m("hop_thu_khach", "dem", "so", _cong_chat)),
		("don_treo", m("ban_hang", "dem_don_treo", "so")),
		("dat_ban", m("dat_ban", "dem_cho_xac_nhan", "so", _cong_dat_ban)),
		("tru_kho", m("tru_kho_bu", "dem_chua_tru_kho", "so")),
		("hang_tang", m("hang_tang", "dem_cho_duyet", "cho")),
		("co_hoi", _co_hoi_mo),
		("hoan_tien", m("hoan_tien", "dem_cho_chi", "cho_chi")),
		("ung_vien", m("tuyen_dung", "dem_cho_goi", "so", _cong_tuyen_dung)),
	)


def _co_hoi_mo():
	from vagabond import co_hoi
	if not co_hoi._co(co_hoi.XEM):
		raise frappe.PermissionError("thiếu quyền co_hoi")
	return frappe.db.count(co_hoi.DT, {"trang_thai": "Mở"})


def so_lieu():
	"""{mã: số}; không có quyền thì bỏ mã, đọc hỏng thì None."""
	ra = {}
	for ma, ham in _nguon():
		ok, so = _im_lang(ham)
		if ok is False:
			continue
		ra[ma] = so if ok else None
	return ra


def _viec_ca():
	from vagabond import cong_viec
	hom_nay = frappe.utils.today()
	def dem():
		tong = frappe.db.count(cong_viec.DT, {"ngay": hom_nay})
		xong = frappe.db.count(cong_viec.DT, {"ngay": hom_nay, "trang_thai": ["in", [cong_viec.XONG, cong_viec.XONG_MUON]]})
		return xong, tong
	ok, kq = _im_lang(dem)
	if not ok:
		return T.viec_ca(None, None)
	return T.viec_ca(kq[0], kq[1])


def _kiem_banh():
	"""v1200: đếm bánh cuối ngày của Sales và các quầy. Đọc hỏng thì bỏ dòng, đã có Error Log."""
	from vagabond import kiem_cuoi_ngay
	ok, kq = _im_lang(kiem_cuoi_ngay.tong_quan)
	return T.kiem_banh(kq, frappe.utils.today()) if ok else None


def _cho_anh():
	from vagabond import viec_can_lam
	ok, kq = _im_lang(lambda: viec_can_lam.danh_sach())
	if not ok or not isinstance(kq, dict):
		return {"ds": [], "tong": 0, "hien": 0, "khac": 0, "khac_ai": [], "loi": 1}
	ds = (kq.get("ds") or []) + (kq.get("cho_ben_khac") or [])
	return T.cho_anh(ds, _ra_ho_so(ds), _dem_don_ns(ds))


def _ra_ho_so(ds):
	"""Kết quả rà hồ sơ chờ giám đốc, cùng nguồn với màn Rà hồ sơ chờ duyệt. Không có hồ sơ chờ thì không rà."""
	if not any(x.get("loai") == "ho_so_tt" and not x.get("phieu_chi") and not x.get("ben_cho") for x in ds):
		return []
	from vagabond import ra_app
	ok, kq = _im_lang(lambda: ra_app.ds()["rows"])
	return kq if ok else None


def _dem_don_ns(ds):
	"""{loại đơn: số đơn chính người xem phải duyệt}. Đọc hỏng thì None ở mọi loại, dòng vẫn hiện như cũ."""
	if not any(x.get("loai") == "yeu_cau_ns" and x.get("mo") == "duyet" for x in ds):
		return {}
	from vagabond import nhac_duyet_ns
	ok, kq = _im_lang(nhac_duyet_ns.dem_cua_toi)
	return kq if ok else None


@frappe.whitelist()
def tong_hop():
	"""Toàn bộ số cho màn Hôm nay của giám đốc. Chỉ đọc."""
	_kiem()
	from vagabond import bon_so_lai, chi_phi_ai, diem_sang_tuan, suc_khoe
	cho = _cho_anh()
	vc = _viec_ca()
	bp = T.bo_phan(so_lieu(), vc, _kiem_banh())
	ok, ai = _im_lang(chi_phi_ai.tom_tat_hom_nay)
	# #793 Sức khoẻ hệ thống: đọc bảng sự cố máy kiểm nền đã ghi; đọc hỏng thì None (màn ghi
	# "chưa đọc được", không tô xanh).
	ok_sk, sk = _im_lang(suc_khoe.cho_man)
	# v1046 Bốn số lãi: máy tính sẵn mỗi sáng, đây chỉ đọc kết quả theo quyền người xem.
	ok_bs, bs = _im_lang(bon_so_lai.cho_man)
	# Điểm sáng trong tuần: máy tính sẵn, đọc hỏng thì None, màn bỏ khối này.
	ok_ds, ds = _im_lang(diem_sang_tuan.cho_man)
	return {"dau": T.dau_trang(cho, bp, vc), "cho_anh": cho, "bo_phan": bp,
		"chi_phi_ai": ai if ok else None, "suc_khoe": sk if ok_sk else None, "bon_so": bs if ok_bs else None, "diem_sang": ds if ok_ds else None,
		"luc": str(frappe.utils.now_datetime())[:16]}

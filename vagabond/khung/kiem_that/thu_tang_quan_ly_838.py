"""v838 ca TÍCH HỢP: quản lý duyệt hàng tặng tại quầy trước khi giao.

Tầng khung chốt phép thuần (trạng thái bậc quản lý, chặng, câu chặn, quyền). Tầng này hỏi điều bản giả
không trả lời: các ô vgb_tang_ql_* có thật trên Sales Invoice; hook before_save thật giữ Chờ quản lý khi
tờ bị lưu giả Đã duyệt; hook before_submit thật chặn ghi sổ; đổi số lượng trên tờ thật làm dấu vân lệch
nên rơi về Chờ quản lý; người xin không tự duyệt; bản vá v838 gọi thật execute().

Luật bench #592: người dùng giả (email kiem838-...@example.com) có vai thật, hoá đơn thử của nen.py trong
điểm lưu; bản vá chỉ thấy đơn của ca (lọc get_all) và có phép kiểm đơn ngoài phạm vi giữ nguyên.
"""

import uuid
from contextlib import contextmanager
from unittest.mock import patch

import frappe

from vagabond import ban_hang
from vagabond import hang_tang as ht
from vagabond import tra_truoc_khach
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cau_loi, dung, la
from vagabond.khung.kiem_that.thu_hang_tang_227 import _hoa_don

VAI_QL = "VGB - Quản lý cửa hàng"


def _vai(ten):
	if not frappe.db.exists("Role", ten):
		r = frappe.get_doc({"doctype": "Role", "role_name": ten, "desk_access": 1})
		r.insert(ignore_permissions=True)
		nen._DA_TAO.append(("Role", r.name))


def _nguoi(tag, ten, vai):
	for v in vai:
		_vai(v)
	email = "kiem838-%s-%s@example.com" % (ten, tag)
	u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 838 %s" % ten,
		"send_welcome_email": 0, "user_type": "System User", "enabled": 1, "roles": [{"role": r} for r in vai]})
	u.flags.ignore_permissions = True
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", u.name))
	return u.name


@contextmanager
def _la(email):
	cu = frappe.session.user
	frappe.set_user(email)
	try:
		yield
	finally:
		frappe.set_user(cu)


@contextmanager
def _chi_nguoi(ds):
	"""Codex #802 (luật #592): danh sách quản lý chỉ đọc tài khoản của ca, không đọc Has Role, User thật."""
	goc = frappe.get_all

	def loc(dt, *a, **k):
		if dt in ("Has Role", "User"):
			khoa = "parent" if dt == "Has Role" else "name"
			f = k.get("filters")
			f = dict(f or {}) if isinstance(f, dict) or f is None else f
			cu = f.get(khoa) if isinstance(f, dict) else None
			# Chỉ thu hẹp truy vấn quét nhiều người (không lọc hoặc lọc "in"); hỏi đúng một người (get_roles) giữ nguyên.
			if isinstance(f, dict) and (cu is None or (isinstance(cu, (list, tuple)) and len(cu) == 2 and cu[0] == "in")):
				ten = set(ds) if cu is None else set(cu[1]) & set(ds)
				f[khoa] = ["in", sorted(ten) or ["__khong_co__"]]
				k = dict(k, filters=f)
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=loc):
		yield


def _chon_pt(si, pt, doi_pt=True):
	# Phương thức thanh toán của site thử không phải việc của ca này: chỉ đặt ô như cửa thật làm.
	si.vgb_pt_thanh_toan = ht.PT_TANG


@contextmanager
def _cua_pt():
	with patch.object(ban_hang, "_kiem_pt", lambda pt, nguon: ht.PT_TANG), \
			patch.object(tra_truoc_khach, "chon_pt_ca_don", _chon_pt):
		yield


def _ql(name):
	return frappe.db.get_value("Sales Invoice", name, ["vgb_tang_ql_tt", "vgb_tang_ql", "vgb_tang_ql_nguoi_xin",
		"vgb_tang_ql_dau", "vgb_tang_duyet"], as_dict=True)


def _nem(nhan, ham, chu):
	try:
		ham()
		dung("%s phải bị chặn" % nhan, False)
		return ""
	except frappe.ValidationError as e:
		frappe.clear_messages()
		c = cau_loi(e)
		dung("%s: câu chặn có '%s' (được: %s)" % (nhan, chu, c[:160]), chu in c)
		return c


@ca("v838 thật: nhân viên lưu Hàng tặng xin quản lý thì Chờ quản lý; lưu giả Đã duyệt vẫn Chờ; ghi sổ bị chặn câu quản lý; người xin không tự duyệt; quản lý Duyệt ghi người, dấu vân; đổi số lượng rơi về Chờ; từ chối thì cả đơn Từ chối")
def _luong():
	tag = uuid.uuid4().hex[:6]
	nv = _nguoi(tag, "nv", ["Sales User"])
	# Codex #802: quản lý chỉ có vai Quản lý cửa hàng (không vai bán) vẫn mở và bấm duyệt được.
	ql = _nguoi(tag, "ql", [VAI_QL])
	khac = _nguoi(tag, "ql2", [VAI_QL])
	hd = _hoa_don(tang=False)
	with _cua_pt(), _chi_nguoi([nv, ql, khac]):
		la("danh sách quản lý chỉ gồm tài khoản của ca", sorted(r["u"] for r in ht.ds_quan_ly()), sorted([ql, khac]))
		with _la(nv):
			dung("người duyệt có trong danh sách chọn", ql in {r["u"] for r in ht.ds_quan_ly(tru=nv)})
			dung("người xin không có trong danh sách chọn", nv not in {r["u"] for r in ht.ds_quan_ly(tru=nv)})
			_nem("lưu tặng không chọn quản lý", lambda: ht.luu_tang(hd.name, "V1", "Khách Kiểm Thử"), "Chọn một quản lý")
			_nem("chọn chính mình", lambda: ht.luu_tang(hd.name, "V1", "Khách Kiểm Thử", quan_ly=nv), "Không tự duyệt")
			r = ht.luu_tang(hd.name, "V1", "Khách Kiểm Thử", quan_ly=ql)
			la("trả Chờ quản lý", r["ql_tt"], ht.QL_CHO)
			d = _ql(hd.name)
			la("ô bậc quản lý trên tờ thật", (d.vgb_tang_ql_tt, d.vgb_tang_ql, d.vgb_tang_ql_nguoi_xin), (ht.QL_CHO, ql, nv))
			dung("đơn chờ quản lý thì tin nhắc còn gửi", ht.con_cho_ql(hd.name))
			si = frappe.get_doc("Sales Invoice", hd.name)
			si.vgb_tang_ql_tt = ht.QL_DUYET
			si.flags.ignore_permissions = True
			si.save()
			la("lưu giả Đã duyệt bị hook trả về Chờ", _ql(hd.name).vgb_tang_ql_tt, ht.QL_CHO)
			_nem("người xin tự bấm Duyệt", lambda: ht.ql_duyet(hd.name), "không tự duyệt")
		# Giám đốc đã duyệt mà ô quản lý còn Chờ (đặt lệch bằng đường khác): hook ghi sổ vẫn chặn.
		si = frappe.get_doc("Sales Invoice", hd.name)
		frappe.db.set_value("Sales Invoice", hd.name, {"vgb_tang_duyet": ht.TT_DUYET, "vgb_tang_dau_van": ht._dau_van_cua_to(si)},
			update_modified=False)
		si = frappe.get_doc("Sales Invoice", hd.name)
		si.flags.ignore_permissions = True
		_nem("ghi sổ khi quản lý chưa duyệt", si.submit, "quản lý")
		la("tờ vẫn nháp", frappe.db.get_value("Sales Invoice", hd.name, "docstatus"), 0)
		frappe.db.set_value("Sales Invoice", hd.name, {"vgb_tang_duyet": ht.TT_CHO, "vgb_tang_dau_van": ""}, update_modified=False)
		with _la(khac):
			_nem("quản lý khác (không phải người được xin)", lambda: ht.ql_duyet(hd.name), "Chỉ người đó")
		with _la(ql):
			# Chỉ đọc đơn của ca (không gọi ds_don hay chi_tiet: chúng cộng cả đơn thật trên site, luật #592).
			la("quản lý chỉ có vai Quản lý cửa hàng qua cổng, đọc được trạng thái", ht.ql_trang_thai(hd.name)["ql_tt"], ht.QL_CHO)
			la("quản lý Duyệt", ht.ql_duyet(hd.name)["ql_tt"], ht.QL_DUYET)
			la("bấm lại không ghi lần hai", ht.ql_duyet(hd.name).get("da_co"), 1)
		d = _ql(hd.name)
		la("người duyệt là quản lý", (d.vgb_tang_ql_tt, d.vgb_tang_ql), (ht.QL_DUYET, ql))
		si = frappe.get_doc("Sales Invoice", hd.name)
		la("dấu vân quản lý khớp ruột đơn", d.vgb_tang_ql_dau, ht._dau_van_cua_to(si))
		dung("đã duyệt thì tin nhắc thôi gửi", not ht.con_cho_ql(hd.name))
		# Sửa ruột đơn sau khi quản lý duyệt: rơi về Chờ quản lý.
		si.items[0].qty = 3
		si.flags.ignore_permissions = True
		si.save()
		d = _ql(hd.name)
		la("đổi số lượng thì về Chờ quản lý", d.vgb_tang_ql_tt, ht.QL_CHO)
		la("dấu vân quản lý bị xoá", d.vgb_tang_ql_dau or "", "")
		with _la(ql):
			_nem("từ chối không lý do", lambda: ht.ql_tu_choi(hd.name, ""), "lý do")
			ht.ql_tu_choi(hd.name, "Tặng quá nhiều món cho một khách")
		d = _ql(hd.name)
		la("từ chối: bậc quản lý và cả đơn", (d.vgb_tang_ql_tt, d.vgb_tang_duyet), (ht.QL_TU_CHOI, ht.TT_TU_CHOI))


@ca("v838 thật: giám đốc duyệt đơn tặng (_ghi_duyet) ghi luôn bậc quản lý Đã duyệt; quà VIP máy gắn (dat_hang_tang) là Không cần quản lý; giám đốc từ chối đơn chờ quản lý thì bậc quản lý cũng Từ chối")
def _giam_doc():
	hd = _hoa_don(tang=True)
	d = _ql(hd.name)
	la("giám đốc duyệt thì bậc quản lý Đã duyệt", (d.vgb_tang_ql_tt, d.vgb_tang_duyet), (ht.QL_DUYET, ht.TT_DUYET))
	dung("có dấu vân quản lý", bool(d.vgb_tang_ql_dau))
	hd2 = _hoa_don(tang=False)
	with _cua_pt():
		si = frappe.get_doc("Sales Invoice", hd2.name)
		ht.dat_hang_tang(si, "V3", "Khách Kiểm Thử")
	la("quà VIP không cần quản lý", _ql(hd2.name).vgb_tang_ql_tt, ht.QL_KHONG_CAN)
	# Giám đốc (phiên Administrator của bench) từ chối một đơn còn chờ quản lý: bậc quản lý cũng Từ chối, tin nhắc thôi gửi.
	hd3 = _hoa_don(tang=False)
	frappe.db.set_value("Sales Invoice", hd3.name, {"vgb_pt_thanh_toan": ht.PT_TANG, "vgb_tang_loai": "vip",
		"vgb_tang_ly_do": "Tặng sinh nhật khách: Khách Kiểm Thử", "vgb_tang_ql_tt": ht.QL_CHO}, update_modified=False)
	dung("phiên bench là giám đốc", ht.duoc_duyet())
	ht.tu_choi(hd3.name, "Không đúng đối tượng tặng")
	d = _ql(hd3.name)
	la("giám đốc từ chối đơn chờ quản lý", (d.vgb_tang_duyet, d.vgb_tang_ql_tt), (ht.TT_TU_CHOI, ht.QL_TU_CHOI))
	dung("tin nhắc quản lý thôi gửi", not ht.con_cho_ql(hd3.name))


@ca("v838 thật: bản vá execute() đánh dấu đơn tặng nháp cũ (ô quản lý trống) là Không cần quản lý, chạy lại không đổi; đơn đã có trạng thái và đơn ngoài phạm vi giữ nguyên")
def _ban_va():
	from vagabond.patches import v838_tang_quan_ly as vp

	cu = _hoa_don(tang=False)
	co = _hoa_don(tang=False)
	ngoai = _hoa_don(tang=False)
	for t in (cu.name, co.name, ngoai.name):
		frappe.db.set_value("Sales Invoice", t, {"vgb_pt_thanh_toan": ht.PT_TANG, "vgb_tang_ql_tt": None}, update_modified=False)
	frappe.db.set_value("Sales Invoice", co.name, "vgb_tang_ql_tt", ht.QL_CHO, update_modified=False)
	goc = frappe.get_all

	def chi_ca(dt, *a, **k):
		if dt == "Sales Invoice":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", [cu.name, co.name]]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_ca):
		la("lần đầu đánh dấu một đơn", vp.execute(), 1)
		la("chạy lại không đổi", vp.execute(), 0)
	la("đơn cũ thành Không cần quản lý", _ql(cu.name).vgb_tang_ql_tt, ht.QL_KHONG_CAN)
	la("đơn đang Chờ giữ nguyên", _ql(co.name).vgb_tang_ql_tt, ht.QL_CHO)
	la("đơn ngoài phạm vi giữ nguyên", _ql(ngoai.name).vgb_tang_ql_tt or "", "")
	la("tham số chi cũng chỉ đụng đơn của ca", ht.danh_dau_don_cu(chi=[ngoai.name]), 1)
	la("chi rỗng không đụng gì", ht.danh_dau_don_cu(chi=[]), 0)

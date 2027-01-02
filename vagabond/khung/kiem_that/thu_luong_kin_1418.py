"""v1418: thông tin lương, thưởng, hoa hồng chỉ kế toán trưởng và giám đốc xem, kiểm bằng tài khoản thật từng vai.

Anh Việt 02/01/2027: "phải khóa lại để chỉ có mỗi kế toán và giám đốc thôi". Người, phiếu và kỳ công (năm 2001) là
dữ liệu giả của ca. Phiếu nào cũng kèm một phiếu chi thường làm đối chứng, để biết màn không trống vì lý do khác.
"""
import json
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import now_datetime, today

from vagabond import bien_dong_ns as bd
from vagabond import chuong
from vagabond import de_nghi_chi as dc
from vagabond import doi_soat_sepay as dss
from vagabond import giao_viec
from vagabond import gioi_thieu as gt
from vagabond import kpi
from vagabond import luong_kin as lk
from vagabond import luong_ky
from vagabond import ttnb_thuong as tt
from vagabond import viec_can_lam as vcl
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_kpi_tu_khai_1379 import _phieu as _phieu_kpi
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi
from vagabond.khung.kiem_that.thu_ttnb_may_1040 import _chan, _ky, _tep, _thuong

# Đúng bộ vai đang dùng trên site: kế toán giá thành, mua hàng, quản lý cửa hàng, nhân viên.
CHAN = {"kế toán giá thành": ["Accounts Manager", "Accounts User"], "mua hàng": ["AP Officer", "Purchase Manager"],
	"quản lý cửa hàng": ["Sales Manager"], "nhân viên": ["Sales User"]}
XEM = {"kế toán trưởng": ["AP Kiểm soát (FIN)", "Accounts Manager"], "giám đốc bếp": ["AP Giám đốc", "Accounts Manager"],
	"giám đốc": ["Giám đốc", "Accounts Manager"]}


def _tk(ten, vai):
	# Vai vào app như tài khoản thật: thiếu vai này thì màn chặn từ cửa, ca không thử được phần khoá lương.
	vai = vai + ["Bộ phận đặt hàng"]
	for v in vai:
		if not frappe.db.exists("Role", v):
			frappe.get_doc({"doctype": "Role", "role_name": v, "desk_access": 1}).insert(ignore_permissions=True)
			_DA_TAO.append(("Role", v))
	u = frappe.get_doc({"doctype": "User", "email": "kt1418-%s@example.test" % uuid.uuid4().hex[:8], "first_name": "Kiểm " + ten,
		"enabled": 1, "send_welcome_email": 0, "roles": [{"role": v} for v in vai]}).insert(ignore_permissions=True)
	_DA_TAO.append((u.doctype, u.name))
	return u.name


def _chi(ten, phan_loai, buoc, nguoi, them=None):
	ma = dc.tao(json.dumps({"loai_nghiep_vu": dc.NV_CHI_PHI, "ngay_can_tt": today(), "hinh_thuc": dc.HT_NHAN_VIEN, "phuong_thuc": "Tiền mặt",
		"cac_khoan": [{"noi_dung": ten, "so_tien": 120000, "phan_loai": phan_loai, "tep": [_tep(uuid.uuid4().hex)]}
			for ten in [ten] + ([them] if them else [])]}))["ma"]
	_DA_TAO.append((dc.DT, ma))
	frappe.db.set_value(dc.DT, ma, {"trang_thai": buoc, "nguoi_tao": nguoi, "owner": nguoi})
	return ma


TEN_NGUOI = {"ToDo": "allocated_to", "Vagabond Tin Kenh": "nguoi_giu"}


def _tin_cu(ma, nguoi):
	"""Việc giao và tin chuông kiểu trước v1418: chép nguyên số tiền, nội dung."""
	chu = "%s · 120.000 đ · Lương giả" % ma
	for d in ({"doctype": "ToDo", "allocated_to": nguoi, "reference_type": dc.DT, "reference_name": ma, "description": chu, "status": "Open"},
		{"doctype": "Vagabond Tin Kenh", "khoa": uuid.uuid4().hex, "nhom": chuong.CHUONG_RIENG, "nguoi_giu": nguoi, "loai": "viec", "chu_de": "cong_no",
			"noi_dung": chu, "nguon": ma, "ma_tin": "kt_de_nghi_chi", "trang_thai": chuong.DA_GUI[0], "luc_gui": now_datetime()}):
		x = frappe.get_doc(d).insert(ignore_permissions=True)
		_DA_TAO.append((x.doctype, x.name))


def _doc(ham):
	"""Kết quả, hoặc None khi máy chủ chặn vì quyền."""
	try:
		return ham()
	except (frappe.ValidationError, frappe.PermissionError):
		return None


def _thay(ma):
	"""Mọi đường một người có thể chạm tới phiếu chi `ma`. Trả tên các đường còn thấy."""
	ra = []
	def ghi(ten, co):
		if co:
			ra.append(ten)
	man = _doc(lambda: dc.ds_man(chip="tat_ca", so_ngay=0, tim=ma)) or {}
	ghi("danh sách", any(x["name"] == ma for x in man.get("ds") or []))
	ghi("số đếm, tổng", man.get("tong_loc") or sum((man.get("dem") or {}).values()))
	ghi("nhóm duyệt gộp", ma in json.dumps(man.get("gop") or [], default=str))
	ghi("cửa đối soát chung", _doc(lambda: dss.ung_vien("ttnb", ma)))
	ghi("danh sách cũ", any(x["name"] == ma for x in (_doc(lambda: dc.danh_sach("", 500)) or {}).get("ds") or []))
	ghi("chi tiết", _doc(lambda: dc.chi_tiet(ma)))
	ghi("danh sách API", _doc(lambda: frappe.get_list(dc.DT, filters={"name": ma})))
	ghi("dòng con API", _doc(lambda: frappe.get_list(lk.DT_DONG, filters={"parent": ma}, parent_doctype=dc.DT)))
	ghi("mở bản ghi", frappe.has_permission(dc.DT, "read", doc=frappe.get_doc(dc.DT, ma)))
	for f in frappe.get_all("File", filters={"attached_to_doctype": dc.DT, "attached_to_name": ma, "is_private": 1}, pluck="name"):
		ghi("tệp đính kèm", frappe.has_permission("File", "read", doc=frappe.get_doc("File", f)))
	ghi("việc được giao", any(x["reference_name"] == ma for x in giao_viec.cua_toi(0)["dong"]))
	ghi("chuông", ma in json.dumps(chuong.thong_bao()["ds"], default=str))
	for dt, o in (("ToDo", "reference_name"), ("Vagabond Tin Kenh", "nguon")):
		ghi(dt + " API", _doc(lambda: frappe.get_list(dt, filters={o: ma, TEN_NGUOI[dt]: frappe.session.user})))
	for v in frappe.get_all("ToDo", filters={"reference_name": ma, "allocated_to": frappe.session.user}, pluck="name"):
		ghi("mở việc được giao", frappe.has_permission("ToDo", "read", doc=frappe.get_doc("ToDo", v)))
	vai = set(frappe.get_roles())
	ghi("việc cần làm", any(x["ma"] == ma for x in vcl._viec_de_nghi_chi(vai)))
	ghi("biến động nhân sự", any(x["ma"] == ma for x in (_doc(bd.ds) or {}).get("dong") or []))
	return ra


@ca("v1418 phiếu thưởng, phiếu chi lương: kế toán giá thành, mua hàng, quản lý, nhân viên không thấy ở bất kỳ đường nào; kế toán trưởng, hai giám đốc thấy; tiền vẫn vào lương")
def _phieu_kin():
	goc = frappe.session.user
	_hs, nv, _bp, _ho = _nguoi("LK" + uuid.uuid4().hex[:5], 2)
	chan, xem = {k: _tk(k, v) for k, v in CHAN.items()}, {k: _tk(k, v) for k, v in XEM.items()}
	mua = chan["mua hàng"]
	with _ky(nv):
		thuong = _thuong(nv, [100000, 200000])
		cho = _thuong(nv[:1], [50000], gui=0)
		frappe.db.set_value(dc.DT, cho, {"trang_thai": dc.TT_CHO_GIAM_DOC, "nguoi_tao": xem["kế toán trưởng"]})
		la("vẫn cộng vào lương", sorted((d["phieu"], d["tien"]) for d in tt.cua_thang("2001-03", nv)), [(thuong, 100000), (thuong, 200000)])
	luong = _chi("Trả công ca giả", "Tiền lương", dc.TT_CHO_DUYET, mua)
	luong_kt = _chi("Mua đá giả", "Chi phí quản lý doanh nghiệp", dc.TT_CHO_KE_TOAN, mua, "Trả Lương tháng giả")
	thuong_chi = _chi("Mua đá giả", "Chi phí quản lý doanh nghiệp", dc.TT_CHO_KE_TOAN, xem["giám đốc"])
	for u in list(chan.values()) + [xem["kế toán trưởng"]]:
		for ma in (thuong, cho, luong, luong_kt, thuong_chi):
			_tin_cu(ma, u)
	try:
		for k, u in chan.items():
			frappe.set_user(u)
			for ten, ma in (("thưởng đã vào lương", thuong), ("thưởng chờ duyệt", cho)):
				la("%s, phiếu %s" % (k, ten), _thay(ma), [])
			if u != mua:
				la("%s, phiếu chi lương" % k, [_thay(luong), _thay(luong_kt)], [[], []])
			for ma in (thuong, cho, luong, luong_kt):
				_chan("%s duyệt" % k, lambda ma=ma: dc.duyet(ma))
				if ma not in (luong, luong_kt) or u != mua:
					_chan("%s huỷ" % k, lambda ma=ma: dc.huy(ma, "Ca kiểm 1418"))
			_chan("%s lập phiếu thưởng" % k, lambda: _thuong(nv, [1000, 1000]))
			_chan("%s tra người đã thưởng" % k, lambda: tt.nguoi_lam("2001-03-10"))
			la("%s không có loại thưởng" % k, dc.NV_THUONG in ((_doc(dc.danh_muc) or {}).get("loai_nghiep_vu") or []), False)
		frappe.set_user(chan["kế toán giá thành"])
		thay = _thay(thuong_chi)
		dung("đối chứng: phiếu chi thường vẫn thấy đủ: %s" % thay, {"danh sách", "số đếm, tổng", "chi tiết", "danh sách API", "mở bản ghi", "việc cần làm", "cửa đối soát chung", "việc được giao", "chuông", "ToDo API", "Vagabond Tin Kenh API", "mở việc được giao"} <= set(thay))
		frappe.set_user(mua)
		thay = _thay(luong)
		dung("người lập vẫn theo dõi phiếu của mình, không phải duyệt: %s" % thay, {"danh sách", "chi tiết", "mở bản ghi", "việc được giao", "chuông"} <= set(thay) and "việc cần làm" not in thay)
		for k, u in xem.items():
			frappe.set_user(u)
			t = _thay(thuong)
			dung("%s mở được phiếu thưởng ở Biến động nhân sự: %s" % (k, t), {"chi tiết", "biến động nhân sự"} <= set(t))
			la("%s cũng không thấy ở Thanh toán nội bộ" % k, {"danh sách", "số đếm, tổng", "nhóm duyệt gộp", "danh sách cũ"} & set(t), set())
			dung("%s thấy phiếu chi lương" % k, {"danh sách", "chi tiết"} <= set(_thay(luong)))
		frappe.set_user(xem["kế toán trưởng"])
		_chan("kế toán trưởng không duyệt thay giám đốc", lambda: dc.duyet(luong))
		frappe.set_user(xem["giám đốc bếp"])
		dc.duyet(luong)
		dung("giám đốc duyệt thay bước Mua hàng", frappe.db.get_value(dc.DT, luong, "trang_thai") != dc.TT_CHO_DUYET)
	finally:
		frappe.set_user(goc)


@ca("v1418 phiếu hoa hồng, tệp tính lương, hoa hồng giới thiệu: kế toán giá thành, mua hàng, quản lý không thấy tiền; quản lý trực tiếp chỉ chấm điểm; chính chủ vẫn xem phiếu mình")
def _kpi():
	goc = frappe.session.user
	chan, xem = {k: _tk(k, v) for k, v in CHAN.items()}, {k: _tk(k, v) for k, v in XEM.items()}
	minh, cap_duoi, ql = _tk("chính chủ", ["Sales User"]), _tk("cấp dưới", ["Sales User"]), chan["quản lý cửa hàng"]
	p = _phieu_kpi(minh, 1234000)
	cham = frappe.get_doc({"doctype": kpi.DT, "ky": "2001-03", "tu_ngay": "2001-03-01", "den_ngay": "2001-03-28", "nguoi": cap_duoi,
		"ten_nguoi": "Kiểm Cấp Dưới", "bo": "sales", "hoa_hong": 777000, "hoa_hong_tho": 777000, "he_so": 1, "trang_thai": kpi.TT_QUAN_LY})
	cham.flags.ignore_permissions = cham.flags.vgb_kpi_buoc = True
	cham.insert(ignore_permissions=True)
	_DA_TAO.append((cham.doctype, cham.name))
	frappe.db.set_value(kpi.DT, cham.name, "hoa_hong", 777000)
	def api(ma):
		return bool(_doc(lambda: frappe.get_list(kpi.DT, filters={"name": ma}))) or bool(
			frappe.has_permission(kpi.DT, "read", doc=frappe.get_doc(kpi.DT, ma)))
	try:
		# Số liệu bán hàng của kỳ đọc cột riêng của site, bench không có và ca này không kiểm phần đó.
		with patch.object(kpi, "_quan_ly_cua", lambda n: ql if n in (minh, cap_duoi) else ""), patch.object(kpi, "so_lieu_tu_dong", lambda ky=None: {}):
			for k, u in chan.items():
				frappe.set_user(u)
				la("%s không mở phiếu hoa hồng" % k, [_doc(lambda: kpi.chi_tiet(p)), api(p), api(cham.name)], [None, False, False])
				_chan("%s duyệt" % k, lambda: kpi.duyet(p))
				_chan("%s cộng lương" % k, lambda: kpi.cong_luong(p))
				ds = _doc(lambda: kpi.danh_sach("2001-03")) or {}
				la("%s, danh sách không có tiền" % k, [ds.get("tong_hoa_hong"), [x["name"] for x in ds.get("ds") or [] if "hoa_hong" in x]], [None, []])
				la("%s, phiếu thấy được" % k, [x["name"] for x in ds.get("ds") or [] if x["name"] in (p, cham.name)], [cham.name] if u == ql else [])
				_chan("%s tải tệp tính lương" % k, lambda: luong_ky.tai_tep("2001-03"), "")
				_chan("%s gửi lại tệp tính lương" % k, lambda: luong_ky.gui_lai("2001-03"))
				_chan("%s xuất hoa hồng giới thiệu" % k, lambda: gt.xuat_ds("2001-03"))
				_chan("%s đưa vào KPI" % k, lambda: gt.dua_vao_kpi("2001-03"))
				bang = _doc(lambda: gt.toan_tiem("2001-03"))
				la("%s, bảng giới thiệu không có tiền" % k, (bang or {}).get("xem_tien", 0), 0)
			frappe.set_user(ql)
			ct = kpi.chi_tiet(cham.name)
			la("quản lý trực tiếp mở phiếu chấm điểm, không có tiền", [ct.get("xem_tien"), [o for o in kpi.O_GIAU + ("tien_phieu",) if o in ct], "777000" in json.dumps(ct, default=str)],
				[0, [], False])
			frappe.set_user(minh)
			la("chính chủ thấy tiền của mình", [kpi.chi_tiet(p)["hoa_hong"], frappe.has_permission(kpi.DT, "read", doc=frappe.get_doc(kpi.DT, p)) in (True, False)], [1234000, True])
			for k, u in xem.items():
				frappe.set_user(u)
				ds = kpi.danh_sach("2001-03")
				la("%s thấy đủ" % k, sorted(x["hoa_hong"] for x in ds["ds"] if x["name"] in (p, cham.name)), [777000, 1234000])
				la("%s mở phiếu" % k, kpi.chi_tiet(p)["hoa_hong"], 1234000)
	finally:
		frappe.set_user(goc)

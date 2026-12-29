# -*- coding: utf-8 -*-
"""v838: hàng tặng phải được quản lý duyệt tại quầy trước khi giao (anh Việt chốt 16/12/2026).

Các ca chốt:
  1. Trạng thái bậc quản lý sau mỗi lần lưu: đơn tặng mới là Chờ quản lý, quà theo đợt là Không cần,
     đổi ruột sau khi duyệt thì rơi về Chờ quản lý, bỏ Hàng tặng thì xoá trắng.
  2. Không ai tự đặt "Quản lý đã duyệt" bằng Desk hay API: hook trả về giá trị trong cơ sở dữ liệu.
  3. Không ghi sổ được đơn còn chờ quản lý hay bị quản lý từ chối (giám đốc duyệt thì ghi thay bậc quản lý).
  4. Người xin không tự duyệt; chỉ người được xin hoặc giám đốc quyết.
  5. Tin Zalo cho nhóm quầy không mang số tiền.
"""

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem
import frappe
from vagabond import hang_tang as ht
from vagabond import kenh_zalo


class Don(dict):
	"""Tờ hoá đơn giả: đọc ghi như Document, có cờ, có bản trước khi lưu."""

	def __init__(self, truoc=None, moi=False, **o):
		super().__init__(**o)
		self.__dict__["flags"] = frappe._dict() if hasattr(frappe, "_dict") else {}
		self.__dict__["_truoc"] = truoc
		self.__dict__["_moi"] = moi

	def __getattr__(self, k):
		return self.get(k)

	def __setattr__(self, k, v):
		self[k] = v

	def set(self, k, v):
		self[k] = v

	def is_new(self):
		return self._moi

	def get_doc_before_save(self):
		return self._truoc


def _don(**o):
	d = {"vgb_pt_thanh_toan": ht.PT_TANG, "docstatus": 0, "grand_total": 120000, "name": "HDB-GIA-0001",
		"items": [{"item_code": "BANH-GIA-1", "qty": 1}, {"item_code": "NUOC-GIA-1", "qty": 1}]}
	d.update(o)
	return d


def _co_flags(d):
	class F(dict):
		def __getattr__(self, k):
			return self.get(k)

		def __setattr__(self, k, v):
			self[k] = v
	d.__dict__["flags"] = F()
	return d


@ca("v838 quản lý duyệt tặng: trạng thái sau mỗi lần lưu (thuần)")
def _():
	m = ht.ql_trang_thai_moi
	la("đơn tặng mới chờ quản lý", m("", True, False, "", "x"), ht.QL_CHO)
	la("quà VIP theo đợt không cần quản lý", m("", True, True, "", "x"), ht.QL_KHONG_CAN)
	la("bỏ Hàng tặng thì xoá trắng", m(ht.QL_DUYET, False, False, "a", "a"), "")
	la("duyệt rồi, ruột không đổi: giữ", m(ht.QL_DUYET, True, False, "a", "a"), ht.QL_DUYET)
	la("duyệt rồi, đổi món: xin lại", m(ht.QL_DUYET, True, False, "a", "b"), ht.QL_CHO)
	la("đang chờ thì vẫn chờ", m(ht.QL_CHO, True, False, "", "b"), ht.QL_CHO)
	la("bị từ chối giữ từ chối tới khi xin lại", m(ht.QL_TU_CHOI, True, False, "", "b"), ht.QL_TU_CHOI)
	la("đơn cũ đánh dấu Không cần giữ nguyên", m(ht.QL_KHONG_CAN, True, False, "", "b"), ht.QL_KHONG_CAN)


@ca("v838 quản lý duyệt tặng: chặng Chờ quản lý đứng trước Chờ duyệt, câu chặn giám đốc")
def _():
	la("Chưa khai xong rồi mới tới Chờ quản lý (v1178)", ht.KHOA_CHANG[:2], ("chua_khai", "cho_quan_ly"))
	la("nháp chờ quản lý", ht.chang_cua("", 0, ht.QL_CHO), "cho_quan_ly")
	la("nháp quản lý đã duyệt về chờ giám đốc", ht.chang_cua("Chờ duyệt", 0, ht.QL_DUYET), "cho_duyet")
	la("đã ghi sổ là hoàn tất dù ô quản lý còn chờ", ht.chang_cua("Đã duyệt", 1, ht.QL_CHO), "hoan_tat")
	la("không truyền ô quản lý vẫn chạy như cũ", ht.chang_cua("Đã duyệt", 0), "cho_ghi_so")
	dung("chờ quản lý thì chặn", bool(ht.ql_chan(ht.QL_CHO)))
	dung("quản lý từ chối thì chặn", bool(ht.ql_chan(ht.QL_TU_CHOI)))
	for tt in (ht.QL_DUYET, ht.QL_KHONG_CAN, ""):
		la("không chặn khi %r" % tt, ht.ql_chan(tt), "")
	la("giám đốc đã từ chối thì chặng Từ chối dù ô quản lý còn Chờ", ht.chang_cua(ht.TT_TU_CHOI, 0, ht.QL_CHO), "tu_choi")


@ca("v838 quản lý duyệt tặng: hook lưu không cho tự đặt Quản lý đã duyệt")
def _():
	# Đang chờ trong cơ sở dữ liệu, ai đó sửa thẳng ô thành Đã duyệt (Desk, frappe.client.set_value).
	truoc = Don(**_don(vgb_tang_ql_tt=ht.QL_CHO))
	d = _co_flags(Don(truoc=truoc, **_don(vgb_tang_ql_tt=ht.QL_DUYET)))
	ht._ql_khi_luu(d)
	la("sửa tay bị trả về Chờ quản lý", d["vgb_tang_ql_tt"], ht.QL_CHO)
	d = _co_flags(Don(truoc=truoc, **_don(vgb_tang_ql_tt=ht.QL_KHONG_CAN)))
	ht._ql_khi_luu(d)
	la("sửa tay sang Không cần cũng bị trả về", d["vgb_tang_ql_tt"], ht.QL_CHO)
	d = _co_flags(Don(moi=True, **_don(vgb_tang_ql_tt=ht.QL_DUYET)))
	ht._ql_khi_luu(d)
	la("tờ mới tạo sẵn Đã duyệt bằng API vẫn phải chờ", d["vgb_tang_ql_tt"], ht.QL_CHO)
	# Đường máy (cờ) thì được.
	d = _co_flags(Don(truoc=truoc, **_don(vgb_tang_ql_tt=ht.QL_KHONG_CAN)))
	d.flags.vgb_ql_may = True
	ht._ql_khi_luu(d)
	la("đường máy đặt Không cần", d["vgb_tang_ql_tt"], ht.QL_KHONG_CAN)


@ca("v838 quản lý duyệt tặng: đổi ruột sau khi quản lý duyệt thì xin lại; bỏ Hàng tặng thì xoá")
def _():
	goc = _don()
	dau = ht._dau_van_cua_to(Don(**goc))
	truoc = Don(**_don(vgb_tang_ql_tt=ht.QL_DUYET, vgb_tang_ql_dau=dau))
	d = _co_flags(Don(truoc=truoc, **_don(vgb_tang_ql_tt=ht.QL_DUYET, vgb_tang_ql_dau=dau, vgb_tang_ql_luc="2026-08-15 09:00")))
	ht._ql_khi_luu(d)
	la("ruột không đổi giữ Đã duyệt", d["vgb_tang_ql_tt"], ht.QL_DUYET)
	d = _co_flags(Don(truoc=truoc, **_don(vgb_tang_ql_tt=ht.QL_DUYET, vgb_tang_ql_dau=dau, vgb_tang_ql_luc="x",
		grand_total=850000, items=[{"item_code": "BANH-KEM-GIA", "qty": 1}])))
	ht._ql_khi_luu(d)
	la("đổi sang bánh kem thì về Chờ quản lý", d["vgb_tang_ql_tt"], ht.QL_CHO)
	la("xoá dấu cũ", d["vgb_tang_ql_dau"], "")
	la("xoá giờ duyệt cũ", d["vgb_tang_ql_luc"], None)
	d = _co_flags(Don(truoc=truoc, **_don(vgb_pt_thanh_toan="Tiền mặt", vgb_tang_ql_tt=ht.QL_DUYET, vgb_tang_ql="ql@gia")))
	ht._ql_khi_luu(d)
	la("đổi sang tiền mặt thì xoá trắng", (d["vgb_tang_ql_tt"], d["vgb_tang_ql"]), ("", None))
	d = _co_flags(Don(moi=True, **_don(vgb_phieu_qua="PQ-GIA-1")))
	ht._ql_khi_luu(d)
	la("tờ quà theo đợt không cần quản lý", d["vgb_tang_ql_tt"], ht.QL_KHONG_CAN)


def _voi(nguoi, gd=False, ds=None):
	"""Chạy với người đăng nhập giả, quyền giám đốc giả, danh sách quản lý giả."""
	cu = (frappe.session.user, ht.duoc_duyet, ht.ds_quan_ly)
	frappe.session.user = nguoi
	ht.duoc_duyet = lambda u=None: gd if (u in (None, nguoi)) else False
	ht.ds_quan_ly = lambda tru=None: [r for r in (ds if ds is not None else [{"u": "ql1@gia"}, {"u": "gd@gia"}]) if r["u"] != tru]

	def tra():
		frappe.session.user, ht.duoc_duyet, ht.ds_quan_ly = cu
	return tra


@ca("v838 quản lý duyệt tặng: xin duyệt phải chọn đúng một quản lý khác mình")
def _():
	tra = _voi("thungan@gia")
	try:
		si = Don(**_don())
		nem("không chọn quản lý", lambda: ht._xin_ql(si, "", "V1"), frappe.ValidationError)
		nem("tự chọn mình", lambda: ht._xin_ql(si, "thungan@gia", "V1"), frappe.ValidationError)
		nem("chọn người không có vai quản lý", lambda: ht._xin_ql(si, "khach@gia", "V1"), frappe.ValidationError)
		r = ht._xin_ql(si, "ql1@gia", "V1")
		la("xin đúng: chờ quản lý, đúng người, ghi người xin",
			(r["vgb_tang_ql_tt"], r["vgb_tang_ql"], r["vgb_tang_ql_nguoi_xin"]), (ht.QL_CHO, "ql1@gia", "thungan@gia"))
		dau = ht._dau_van_cua_to(si)
		da = Don(**_don(vgb_tang_ql_tt=ht.QL_DUYET, vgb_tang_ql="ql1@gia", vgb_tang_ql_dau=dau, vgb_tang_ma_ly_do="V1"))
		la("đã duyệt, cùng lý do, thêm ảnh: giữ nguyên", ht._xin_ql(da, "", "V1"), None)
		la("đổi lý do thì là lần xin mới", ht._xin_ql(da, "ql1@gia", "V3")["vgb_tang_ql_tt"], ht.QL_CHO)
		nem("đổi lý do mà không chọn quản lý", lambda: ht._xin_ql(da, "", "V3"), frappe.ValidationError)
		la("quà theo đợt không đụng", ht._xin_ql(Don(**_don(vgb_phieu_qua="PQ-1")), "", "V1"), None)
		# Codex #802: đơn đã Không cần quản lý (nháp cũ bản vá đánh dấu) lưu lại lý do, ảnh thì giữ miễn.
		la("đơn Không cần quản lý lưu lại: giữ nguyên", ht._xin_ql(Don(**_don(vgb_tang_ql_tt=ht.QL_KHONG_CAN)), "", "V3"), None)
	finally:
		tra()
	tra = _voi("gd@gia", gd=True)
	try:
		la("giám đốc tự lập: không cần quản lý", ht._xin_ql(Don(**_don()), "", "V1")["vgb_tang_ql_tt"], ht.QL_KHONG_CAN)
	finally:
		tra()


@ca("v838 quản lý duyệt tặng: chỉ người được xin hoặc giám đốc quyết, người xin không tự duyệt")
def _():
	si = Don(**_don(vgb_tang_ql_tt=ht.QL_CHO, vgb_tang_ql="ql1@gia", vgb_tang_ql_nguoi_xin="thungan@gia"))
	for nguoi, gd, duoc in (("ql1@gia", False, True), ("gd@gia", True, True), ("ql2@gia", False, False),
			("thungan@gia", False, False), ("thungan@gia", True, False)):
		tra = _voi(nguoi, gd=gd)
		try:
			if duoc:
				ht._kiem_ql_duoc(si)
				dung("%s quyết được" % nguoi, True)
			else:
				nem("%s không quyết được (giám đốc=%s)" % (nguoi, gd), lambda: ht._kiem_ql_duoc(si), frappe.ValidationError)
		finally:
			tra()
	nem("tờ đã ghi sổ không quyết nữa", lambda: ht._kiem_ql_duoc(Don(**_don(docstatus=1, vgb_tang_ql="ql1@gia"))),
		frappe.ValidationError)


@ca("v838 quản lý duyệt tặng (Codex #802): người chỉ có vai Quản lý cửa hàng mở được màn duyệt và bấm được; người không vai nào bị chặn")
def _():
	cu = (frappe.get_roles, ht._quyen)
	chan = []

	def quyen_ban():
		chan.append(1)
		raise frappe.ValidationError("chưa được cấp quyền bán hàng")
	try:
		ht._quyen = quyen_ban
		frappe.get_roles = lambda u=None: ["VGB - Quản lý cửa hàng"]
		ht._quyen_ql()
		la("vai Quản lý cửa hàng qua cổng, không hỏi quyền bán", chan, [])
		frappe.get_roles = lambda u=None: ["Employee"]
		nem("không vai nào thì hỏi quyền bán và bị chặn", ht._quyen_ql, frappe.ValidationError)
		import inspect
		for ten in ("ql_duyet", "ql_tu_choi", "ql_trang_thai", "ds_don", "chi_tiet"):
			ham = getattr(ht, ten)
			ham = getattr(ham, "__wrapped__", ham)
			dung("%s dùng cổng quản lý" % ten, "_quyen_ql()" in inspect.getsource(ham))
		la("cổng quản lý và danh sách chọn cùng một tập vai", ht.VAI_QL >= {"VGB - Quản lý cửa hàng"}, True)
	finally:
		frappe.get_roles, ht._quyen = cu


@ca("v838 quản lý duyệt tặng: ghi sổ bị chặn khi quản lý chưa duyệt hoặc đã từ chối")
def _():
	dau = ht._dau_van_cua_to(Don(**_don()))
	for tt in (ht.QL_CHO, ht.QL_TU_CHOI):
		d = Don(**_don(vgb_tang_ql_tt=tt, vgb_tang_duyet=ht.TT_DUYET, vgb_tang_dau_van=dau, vgb_tang_loai="vip",
			vgb_tang_ly_do="Tặng sinh nhật khách: Chị Giả"))
		try:
			ht.truoc_khi_ghi_so(d)
			dung("ghi sổ khi %s phải bị chặn" % tt, False)
		except frappe.ValidationError as e:
			dung("chặn đúng vì bậc quản lý (%s)" % tt, "quản lý" in str(e).lower())
	d = Don(**_don(vgb_tang_ql_tt=ht.QL_DUYET, vgb_tang_duyet=ht.TT_DUYET, vgb_tang_dau_van=dau, vgb_tang_loai="vip",
		vgb_tang_ly_do="Tặng sinh nhật khách: Chị Giả", items=[]))
	try:
		ht.truoc_khi_ghi_so(d)
	except frappe.ValidationError as e:
		dung("quản lý đã duyệt thì không chặn vì bậc quản lý", "quản lý" not in str(e).lower())


@ca("v838 quản lý duyệt tặng: danh sách người duyệt bỏ người xin, tài khoản tắt, quản lý trước giám đốc")
def _():
	cu = frappe.get_all

	def get_all(dt, **k):
		if dt == "Has Role":
			return [{"parent": "gd@gia", "role": "Giám đốc"}, {"parent": "ql1@gia", "role": "VGB - Quản lý cửa hàng"},
				{"parent": "tat@gia", "role": "VGB - Quản lý cửa hàng"}, {"parent": "Administrator", "role": "Giám đốc"},
				{"parent": "thungan@gia", "role": "VGB - Quản lý cửa hàng"}]
		if dt == "User":
			return ["gd@gia", "ql1@gia", "Administrator", "thungan@gia"]
		return []
	frappe.get_all = get_all
	try:
		ds = ht.ds_quan_ly(tru="thungan@gia")
	finally:
		frappe.get_all = cu
	la("đúng người, đúng thứ tự", [r["u"] for r in ds], ["ql1@gia", "gd@gia"])
	la("mỗi người có dòng giải thích", [bool(r["giai"]) for r in ds], [True, True])


@ca("v838 quản lý duyệt tặng: tin Zalo nhóm quầy không mang tiền, nói rõ quầy đang chờ")
def _():
	tieu, dong = ht.soan_tin_ql("#95001", "TCV", 2, "Tặng sinh nhật khách: Chị Giả", "Thu ngân Giả", "Quản lý Giả")
	la("tiêu đề", tieu, "Quầy TCV xin duyệt hàng tặng 2 món")
	tin = "\n".join([tieu] + dong)
	dung("không có số tiền", not kenh_zalo.MAU_TIEN.search(tin))
	dung("nói chưa giao hàng", "chưa giao hàng" in tin)
	dung("mã tin thuộc nhóm Bán hàng", kenh_zalo.TIN["bh_tang_cho_ql"][0] == "Bán hàng, cửa hàng")
	dung("có phép kiểm lại trước khi gửi", kenh_zalo.DIEU_KIEN.get("tang_cho_ql") == "vagabond.hang_tang.con_cho_ql")

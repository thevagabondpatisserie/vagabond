# -*- coding: utf-8 -*-
"""v946: người chỉ giữ Quản lý người dùng không cấp được quyền giám đốc, không tự thêm quyền cho mình.

Anh Việt 22/12/2026. Các ca đổi quyền chạy THẬT dat_goi, sua_quyen_le, moi qua cửa _chan_leo_quyen
(lớp giả _Canh của bộ cũ tắt cửa này, nên ở đây trả cửa thật lại).
"""

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem
from vagabond.khung.kiem_thu.thu_goi_nhieu_582 import CO_THAT, G, _Kho, _vai, nd  # noqa: E402
from vagabond.khung.kiem_thu.thu_quan_ly_nguoi_dung import _Canh, _UserGia  # noqa: E402

CUA_THAT = nd._chan_leo_quyen
QL = {nd.VAI_QLND}
GD = {nd.ROLE_GIAM_DOC, nd.VAI_QLND}
QT = {nd.VAI_QUAN_TRI}


@ca("v946 phép chặn: quyền giám đốc với mọi tài khoản, thêm quyền cho chính mình, gỡ bớt của mình thì được")
def _phep():
	f = nd.loi_leo_quyen
	for v in sorted(nd.VAI_CAP_GD):
		dung("cấp %s bị chặn" % v, "giám đốc" in f(QL, {v}, set()))
		dung("gỡ %s bị chặn" % v, "giám đốc" in f(QL, set(), {v}))
		la("đã có sẵn %s, không đổi thì được" % v, f(QL, {v, "Sales User"}, {v}), "")
		la("Giám đốc cấp %s được" % v, f(GD, {v}, set()), "")
	la("Quản lý người dùng xếp Kế toán cho người khác được", f(QL, _vai("ketoan"), set()), "")
	dung("tự xếp Kế toán bị chặn", "chính mình" in f(QL, QL | _vai("ketoan"), QL, True))
	la("tự gỡ bớt được", f(QL, QL, QL | {"Sales User"}, True), "")
	la("Giám đốc tự thêm được", f(GD, GD | {"Sales User"}, GD, True), "")
	dung("Giám đốc không cấp được quản trị", "quản trị" in f(GD, QT, set()))
	la("Chủ công ty cấp được mọi quyền", f(QT, QT | GD, set()), "")


def _chay(vai_toi, email, vai_dau, viec, toi="ql@vgb"):
	"""Chạy viec() với cửa thật. Trả vai sau của tài khoản bị đổi."""
	doc = _UserGia(email, set(vai_dau))
	cu = nd.frappe.db.exists, nd._ghi_vet, nd._vai_toi, nd.frappe.session.user
	nd.frappe.db.exists = lambda *a, **k: True
	nd._ghi_vet = lambda *a, **k: None
	nd._vai_toi = lambda *a: set(vai_toi)
	nd.frappe.session.user = toi
	try:
		with _Canh(doc, CO_THAT), _Kho():
			nd._chan_leo_quyen = CUA_THAT
			viec()
	finally:
		nd.frappe.db.exists, nd._ghi_vet, nd._vai_toi, nd.frappe.session.user = cu
	return doc


@ca("v946 đổi gói và chỉnh quyền lẻ: Quản lý người dùng không cấp được Giám đốc cho mình hay cho ai; Giám đốc cấp được")
def _duong_ghi():
	vh = set(G["gdvh"]["vai"])
	nem("tự xếp gói Giám đốc", lambda: _chay(vh, "ql@vgb", vh, lambda: nd.dat_goi("ql@vgb", "giamdoc")))
	nem("tự xếp gói Kế toán", lambda: _chay(vh, "ql@vgb", vh, lambda: nd.dat_goi("ql@vgb", "gdvh,ketoan")))
	nem("cấp gói Giám đốc cho người khác", lambda: _chay(vh, "a@vgb", set(), lambda: nd.dat_goi("a@vgb", "giamdoc")))
	nem("chỉnh lẻ duyệt chi giám đốc", lambda: _chay(vh, "a@vgb", set(), lambda: nd.sua_quyen_le("a@vgb", ["AP Giám đốc"])))
	nem("hạ gói của Giám đốc", lambda: _chay(vh, "gd@vgb", _vai("giamdoc"), lambda: nd.dat_goi("gd@vgb", "quay")))
	la("xếp Kế toán cho người khác vẫn được", _chay(vh, "a@vgb", set(), lambda: nd.dat_goi("a@vgb", "ketoan")).vai(), _vai("ketoan"))
	la("Giám đốc cấp được gói Giám đốc", _chay(GD, "a@vgb", set(), lambda: nd.dat_goi("a@vgb", "giamdoc")).vai(), _vai("giamdoc"))


@ca("v946 mời tài khoản mới với gói Giám đốc: chặn trước khi tạo tài khoản, thư mời không đi")
def _moi():
	tao = []
	cu_gv = nd.frappe.db.get_value

	def viec():
		nd.frappe.db.get_value = lambda *a, **k: None
		nd.frappe.get_doc = lambda *a, **k: tao.append(a)
		nd.moi("moi@example.com", "Người Mới", goi="giamdoc")

	try:
		nem("mời Giám đốc", lambda: _chay(QL, "moi@example.com", set(), viec))
	finally:
		nd.frappe.db.get_value = cu_gv
	la("chưa tạo tài khoản nào", tao, [])

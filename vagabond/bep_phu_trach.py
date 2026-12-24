# -*- coding: utf-8 -*-
"""v1002: thêm lựa chọn "Quầy D1" vào ô "Bếp phụ trách" của Món và Nhóm hàng.

Anh Việt duyệt 24/12/2026 (thống nhất mã BTP, thành phẩm): bán thành phẩm và đồ uống pha
tại quầy D1 khai "Quầy D1" ở ô "Bếp phụ trách (ưu tiên hơn nhóm)". Ý này có từ Khải
14/12/2026 (PR 773 đã đóng, chữ "D1"); bản này dùng lại cách làm đó với chữ "Quầy D1".
Ô này là Custom Field tạo trên Desk ngày 29/07/2026
(Select: trống, Bếp Pastry, Bếp Baker, Bếp Lab), không nằm trong mã nguồn.

Không khai lại cả trường (rủi ro ghi đè). Mỗi lần migrate chỉ đọc danh sách lựa chọn
đang có rồi CHÈN THÊM lựa chọn còn thiếu vào cuối, giữ nguyên thứ tự và mọi lựa chọn cũ,
như trang_thai_thu._them_lua_chon_dang_cho. Site chưa có ô thì bỏ qua, không tạo ô mới.
Không ghi giá trị lên Món hay Nhóm hàng nào.

Chọn Quầy D1 không tự ánh xạ sang bếp Baker, Pastry (kho_san_xuat.bep_tu_chuoi chỉ nhận
hai bếp đó). Kho mặc định của mã bán thành phẩm khai Quầy D1 là Kho D1 (ten_btp.kho_mac_dinh).
"""

import frappe

O_BEP = "custom_bep_phu_trach"
LOAI_CO_O = ("Item", "Item Group")
LUA_CHON_MOI = ("Quầy D1",)


def them_lua_chon(options, moi=LUA_CHON_MOI):
	"""Chuỗi lựa chọn Select sau khi chèn các lựa chọn còn thiếu vào cuối. THUẦN.

	Trả (chuỗi mới, danh sách đã thêm). Giữ nguyên từng dòng cũ (kể cả dòng trống đầu)
	và thứ tự; so khớp bỏ khoảng trắng hai đầu để không thêm trùng.
	"""
	cu = "" if options is None else str(options)
	dong = cu.split("\n")
	co = {d.strip() for d in dong}
	them = []
	for x in moi:
		x = str(x).strip()
		if x and x not in co:
			dong.append(x)
			co.add(x)
			them.append(x)
	if not them:
		return cu, []
	return "\n".join(dong), them


def _them_vao(loai):
	ten = frappe.db.get_value("Custom Field", {"dt": loai, "fieldname": O_BEP}, "name")
	if not ten:
		return []
	cu = frappe.db.get_value("Custom Field", ten, "options")
	moi, them = them_lua_chon(cu)
	if them:
		frappe.db.set_value("Custom Field", ten, "options", moi)
		frappe.clear_cache(doctype=loai)
	return them


def dung():
	"""after_migrate: chạy lại bao nhiêu lần cũng được, không xoá hay đổi lựa chọn cũ.

	Site chưa có ô thì bỏ qua (không lỗi). Lỗi đọc, ghi Custom Field thì ghi Error Log
	rồi NÉM RA để lượt migrate báo hỏng, không báo xong khi Quầy D1 chưa thêm (Codex #773).
	Vẫn thử ô còn lại trước khi ném, để Error Log đủ lỗi của cả hai ô.
	"""
	kq = {}
	loi = None
	for loai in LOAI_CO_O:
		try:
			kq[loai] = _them_vao(loai)
		except Exception as e:
			frappe.log_error(frappe.get_traceback(), "bep_phu_trach: them lua chon %s" % loai)
			if loi is None:
				loi = e
	if loi is not None:
		raise loi
	return kq

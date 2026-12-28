# -*- coding: utf-8 -*-
"""Đổi tạm người đang làm việc trong một lượt gọi, rồi trả lại ĐỦ phiên đăng nhập (v1150).

Anh Việt 28/12/2026: bấm duyệt đợt dự chi, bấm lùi thì ra màn đăng nhập.

`frappe.set_user` không chỉ đổi tên người: nó đặt `session.sid` bằng tên người và
thay `session.data` bằng bản trống. Gọi `set_user(người cũ)` để trả lại thì tên
đúng, còn sid và data vẫn hỏng. Trả lời xong, Frappe (`Session.update`) ghi bản
trống đó vào bộ đệm dưới mã phiên THẬT của người bấm. Lượt gọi kế tiếp đọc ra
phiên không có tên người nên coi là khách: người đó bị văng đăng nhập.

Mọi chỗ đổi người trong lượt gọi của người dùng phải đi qua đây. Ca khung
`thu_doi_nguoi_1150` chặn chỗ mới gọi thẳng `frappe.set_user`.
"""
import frappe


class giu_phien(object):
	"""Ghi nhớ người, mã phiên, dữ liệu phiên lúc vào; trả lại nguyên vẹn lúc ra.

	Trả lại hỏng thì ném lỗi, không chạy tiếp bằng quyền của người khác (Codex #437)."""

	def __enter__(self):
		p = frappe.session
		self.goc = p.user
		self.sid = getattr(p, "sid", None)
		self.data = getattr(p, "data", None)
		return self.goc

	def __exit__(self, *loi):
		if frappe.session.user != self.goc:
			frappe.set_user(self.goc)
		if frappe.session.user != self.goc:
			raise frappe.PermissionError("Không trả lại được người dùng sau khi đổi tạm.")
		if self.sid is not None:
			frappe.session.sid = self.sid
		if self.data is not None:
			frappe.session.data = self.data
		return False


class lam_thay(giu_phien):
	"""`with lam_thay(người):` chạy khối lệnh bằng quyền của người đó. Trả về người gọi."""

	def __init__(self, nguoi="Administrator"):
		self.nguoi = nguoi

	def __enter__(self):
		goc = super().__enter__()
		if self.nguoi and self.nguoi != goc:
			frappe.set_user(self.nguoi)
		return goc

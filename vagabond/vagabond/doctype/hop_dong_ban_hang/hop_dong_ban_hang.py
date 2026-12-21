"""Hop dong ban hang: catering, event, teabreak, banh thiet ke, B2B.

Nguyen tac chot voi anh Viet 02/08/2026: KHONG sinh Item moi cho tung hop
dong. Dong hoa don dung Item dich vu chung (BAEV, DVBH, DVTI...) va sua
Mo ta dong theo dung cau chu hop dong; doanh thu, cong no theo doi qua
truong custom_hop_dong tren Sales Invoice / Sales Order.
"""

import frappe
from frappe.model.document import Document


class HopDongBanHang(Document):
	def validate(self):
		self._chan_sua_tay_don_event()
		if self.so_hop_dong:
			self.so_hop_dong = self.so_hop_dong.strip()

	def _chan_sua_tay_don_event(self):
		"""Don event (v930) chi doi trang thai qua vagabond.don_event (Codex #913): o Desk hay
		duong khac doi trang thai thi bo qua kiem phieu xuat kho, ly do huy va bao bep."""
		if not self.get("ma_event") or self.is_new() or self.flags.get("don_event"):
			return
		cu = self.get_doc_before_save()
		if cu and cu.get("trang_thai") != self.get("trang_thai"):
			frappe.throw("Đây là đơn event. Đổi trạng thái, huỷ ở ô Đơn event trong Bán hàng.")

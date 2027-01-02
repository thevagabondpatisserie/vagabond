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
		"""Don event (v930) chi sua qua vagabond.don_event (Codex #913 vong 1, 2): o Desk hay duong
		khac sua mon, ngay gio, trang thai thi bo qua khoa 24 gio, so ban, lich su va tin bep.
		Cac o khac (tep dinh kem, chu ky...) van luu duoc."""
		if self.flags.get("don_event"):
			return
		from vagabond import don_event_thuan as t

		if self.is_new():
			if self.get("ma_event"):
				frappe.throw("Đơn event chỉ lên ở ô Đơn event trong Đơn hàng và Sales.")
			return
		cu = self.get_doc_before_save()
		if not cu or not (cu.get("ma_event") or self.get("ma_event")):
			return
		doi = t.truong_bi_doi(_chup(cu), _chup(self))
		if doi:
			frappe.throw("Đây là đơn event. Sửa món, ngày giờ, trạng thái ở ô Đơn event trong Đơn hàng và Sales "
				"để bếp được báo và có lịch sử (ô bị sửa: %s)." % ", ".join(doi))


def _chup(doc):
	from vagabond import don_event_thuan as t

	d = {k: doc.get(k) for k in t.TRUONG_KHOA}
	d["mon_event"] = [{k: x.get(k) for k in t.TRUONG_MON} for x in doc.get("mon_event") or []]
	return d

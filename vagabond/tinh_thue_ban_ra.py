"""Lớp tính tiền của lõi ERPNext, thêm một nhịp đổi mức thuế theo ngày (v1020).

Tách khỏi thue_ban_ra.py vì tệp đó phải nạp được khi không có ERPNext.
Lõi controllers/taxes_and_totals.py _calculate gọi update_item_tax_map rồi mới
initialize_taxes, determine_exclusive_rate: đổi ngay sau update_item_tax_map thì
mọi phép sau đó, bảng thuế và sổ cái đều đọc cùng một mức.
"""
from erpnext.controllers.taxes_and_totals import calculate_taxes_and_totals
from erpnext.selling.doctype.sales_order.sales_order import SalesOrder

from vagabond.thue_ban_ra import dat_muc


class TinhThueBanRa(calculate_taxes_and_totals):
	def update_item_tax_map(self):
		super().update_item_tax_map()
		dat_muc(self.doc)


def tinh_loi(doc):
	"""Thay AccountsController.calculate_taxes_and_totals cho chứng từ bán."""
	TinhThueBanRa(doc)
	doc.calculate_commission()
	doc.calculate_contribution()


class PhieuDatBan(SalesOrder):
	def calculate_taxes_and_totals(self):
		tinh_loi(self)

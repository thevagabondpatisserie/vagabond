"""Lớp tính tiền của lõi ERPNext, thêm một nhịp đổi mức thuế theo ngày (v1020).

Tách khỏi thue_ban_ra.py vì tệp đó phải nạp được khi không có ERPNext.
Lõi controllers/taxes_and_totals.py _calculate gọi update_item_tax_map rồi mới
initialize_taxes, determine_exclusive_rate: đổi dòng đầu phiếu ngay trước và mức
từng món ngay sau update_item_tax_map thì
mọi phép sau đó, bảng thuế và sổ cái đều đọc cùng một mức.
"""
from erpnext.controllers.taxes_and_totals import calculate_taxes_and_totals
from erpnext.buying.doctype.purchase_order.purchase_order import PurchaseOrder
from erpnext.selling.doctype.sales_order.sales_order import SalesOrder

from vagabond.thue_ban_ra import dat_dau, dat_dong
from vagabond.thue_don_mua import O_GOM, dat_bang_mon, ep_lua_chon


class TinhThueBanRa(calculate_taxes_and_totals):
	def update_item_tax_map(self):
		doi = dat_dau(self.doc)
		super().update_item_tax_map()
		dat_dong(self.doc, doi)


class TinhThueMua(calculate_taxes_and_totals):
	"""Chứng từ mua: lựa chọn thuế trên đơn trước, rồi mới đổi 8% thành 10% theo ngày."""

	def _calculate(self):
		ep_lua_chon(self.doc)
		super()._calculate()

	def update_item_tax_map(self):
		doi = dat_dau(self.doc)
		super().update_item_tax_map()
		dat_bang_mon(self.doc)
		dat_dong(self.doc, doi)


def tinh_loi(doc):
	"""Thay AccountsController.calculate_taxes_and_totals cho chứng từ bán."""
	TinhThueBanRa(doc)
	doc.calculate_commission()
	doc.calculate_contribution()


class PhieuDatBan(SalesOrder):
	def calculate_taxes_and_totals(self):
		tinh_loi(self)


class DonMua(PurchaseOrder):
	"""Đơn mua: thuế theo ngày cần hàng. Hoá đơn mua không đi đường này, thuế
	của nó lấy đúng hoá đơn điện tử nhà cung cấp gửi."""

	def calculate_taxes_and_totals(self):
		TinhThueMua(self)


def phieu_nhap_theo_ngay(doc):
	"""Phiếu nhập kho: thuế theo ngày nhập, chỉ đổi số trên phiếu. Gọi từ hook validate.

	Tính lại bằng đúng phép của lõi, không ghi đè lớp Phiếu nhập kho. Thuế đầu vào không
	ghi sổ ở phiếu nhập nên bút toán kho giữ nguyên. Chạy lại bao nhiêu lần cũng ra một số."""
	TinhThueMua(doc)
	if doc.get(O_GOM):
		# Giá đã gồm thuế: đổi mức thuế làm tiền hàng trước thuế đổi theo, nên giá kho phải
		# tính lại, không thì giá trị nhập kho và bút toán lệch nhau.
		doc.update_valuation_rate()
	doc.set_total_in_words()

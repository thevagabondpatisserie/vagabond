"""#227: chỉ hoá đơn tặng mới ghi VAT, không sinh 511/131 theo giá thị trường.

ERPNext de59166: SalesInvoice.make_gl_entries gọi get_gl_entries rồi dùng
general_ledger.make_gl_entries/make_reverse_gl_entries. Giữ nguyên hai
đường ghi/đảo chuẩn, chỉ thay bản đồ sổ cái cho phiếu có dấu mới.
"""

from erpnext.accounts.doctype.sales_invoice.sales_invoice import SalesInvoice
from erpnext.controllers.stock_controller import StockController
import frappe
from frappe.utils import flt


class HoaDonHangTang(SalesInvoice):
	def insert(self, *args, **kwargs):
		# Document.insert cũng chạy on_submit nếu client gửi docstatus=1.
		# Buộc tạo nháp trước để mọi đường ghi sổ đi qua điểm lưu bên dưới.
		if self.docstatus == 1:
			frappe.throw('Lưu hoá đơn nháp trước rồi ghi sổ. Không tạo thẳng hoá đơn đã ghi sổ.')
		return super().insert(*args, **kwargs)

	def _save(self, *args, **kwargs):
		# Document._save ghi parent trước on_submit; caller có thể bắt lỗi
		# rồi commit các đơn khác. Điểm lưu giữ SI/SLE/GL cùng thành bại.
		if self.docstatus != 1 or self.is_new():
			return super()._save(*args, **kwargs)
		cu = frappe.db.get_value('Sales Invoice', self.name, 'docstatus', for_update=True)
		if cu != 0:
			return super()._save(*args, **kwargs)
		moc = 'si_' + frappe.generate_hash(length=12)
		frappe.db.savepoint(moc)
		# Database.rollback(save_point=...) không dọn CallbackManager.
		# Không để job/chuông của lần submit hỏng chạy khi caller commit sau.
		hang_doi = [(getattr(frappe.db, k), getattr(frappe.db, k)._functions.copy())
			for k in ('before_commit', 'after_commit')]
		frappe.db._disable_transaction_control += 1
		try:
			return super()._save(*args, **kwargs)
		except Exception as loi:
			# Codex #395 F5: quyết định lùi TRƯỚC khi reload. Tờ nháp cũ chỉ
			# đủ điều kiện trừ kho ngay trong lượt ghi sổ này (cờ nằm trong bộ
			# nhớ); reload về bản nháp trong DB là mất cờ và chặn bán.
			from vagabond.hach_toan_kho import co_the_lui
			from vagabond.loi_csdl import chet_giao_dich
			lui = co_the_lui(self, loi)
			try:
				frappe.db.rollback(save_point=moc)
			except Exception:
				# Deadlock thì MariaDB đã lùi cả giao dịch, điểm lưu mất theo (lỗi 1305). Ném lại đúng lỗi khoá,
				# không để câu "SAVEPOINT does not exist" che mất, thì nơi gọi mới biết đường dừng hay thử lại.
				if chet_giao_dich(loi):
					raise loi
				raise
			finally:
				for bo, cu in hang_doi:
					bo._functions = cu
			self.reload()
			# v542: bán trừ kho mà lõi báo lỗi kho (lô, tồn tương lai...) thì
			# ghi sổ lại MỘT lần không trừ kho, đánh dấu cho kế toán. Không
			# bao giờ để thu ngân hay nhịp Pancake đứng vì tồn chưa khớp.
			if not lui:
				raise
			frappe.clear_last_message()
			self.vgb_tru_kho_ban = 1
			self.vgb_chua_tru_kho = 1
			self.vgb_ly_do_chua_tru_kho = ("Lõi báo lỗi khi trừ kho: %s" % loi)[:1000]
			self.update_stock = 0
			self.flags.vgb_lui_tru_kho = True
			frappe.db._disable_transaction_control -= 1
			try:
				return self.submit()
			finally:
				# Chỉ dùng cho đúng lượt ghi lại này; người ghi lại sau trên cùng bản thì đếm tồn lại.
				self.flags.vgb_lui_tru_kho = False
				frappe.db._disable_transaction_control += 1
		finally:
			frappe.db._disable_transaction_control -= 1

	def set_missing_values(self, for_validate=False):
		from vagabond.hang_tang_kho import kiem_lo_da_chon
		kiem_lo_da_chon(self)
		ket_qua = super().set_missing_values(for_validate=for_validate)
		from vagabond.hang_tang_kho import chuan_bi
		chuan_bi(self)
		# v542: hoá đơn bán thường từ ngày cắt tự trừ kho điểm bán, giá vốn 632.
		from vagabond.hach_toan_kho import ban_chuan_bi
		ban_chuan_bi(self)
		# v1266: tài khoản doanh thu 5111, 5112, 5113 theo món, từ ngày khai ở Cài đặt.
		from vagabond.hach_toan_ban import dat_doanh_thu
		dat_doanh_thu(self)
		return ket_qua

	def update_packing_list(self):
		# ERPNext v16.28.0 sales_invoice.py xoá packed_items khi update_stock = 0. Tờ chờ trừ bù mà mất
		# thành phần bộ thì trừ bù thấy "không còn thiếu gì" và đóng dấu đã trừ. Giữ thành phần cho tờ đó.
		from vagabond.minvoice_an_toan import la_hang_tang
		if not self.update_stock and (self.get("vgb_chua_tru_kho")
				or (self.get("vgb_tang_kho_moi") and la_hang_tang(self))):
			from erpnext.stock.doctype.packed_item.packed_item import make_packing_list
			return make_packing_list(self)
		return super().update_packing_list()

	def set_taxes_and_charges(self):
		from vagabond.hoa_don_thue_vnd import nap_mau_thue
		nap_mau_thue(self)
		return super().set_taxes_and_charges()

	def calculate_taxes_and_totals(self):
		from vagabond.hoa_don_thue_vnd import ap_dung, tinh
		if self.get('is_return'):
			from vagabond.combo_mon import chuan_bi_tra
			chuan_bi_tra(self)
		if ((self.docstatus == 0 or getattr(self, "_action", None) == "submit")
				and any(d.get("vgb_combo_luong") for d in self.items) and not ap_dung(self)):
			frappe.throw("Combo đã chia tiền cần hoá đơn VND với mẫu VAT bán hàng chuẩn. Nhờ kế toán kiểm mẫu thuế trước khi lưu.")
		if ap_dung(self):
			return tinh(self)
		if self.get("docstatus") == 0 or getattr(self, "_action", None) == "submit":
			self.vgb_thue_vnd = 0
		from vagabond.tinh_thue_ban_ra import tinh_loi
		return tinh_loi(self)

	def get_gl_entries(self, inventory_account_map=None):
		if not self.get("vgb_tang_so_cai"):
			from vagabond.hach_toan_ban import doi_so_cai
			return doi_so_cai(self, super().get_gl_entries(inventory_account_map))
		# accounts/party.py validate_account_party_type: party chỉ được gắn
		# vào Receivable/Payable/Equity. Hai dòng này KHÔNG mang Customer.
		tien = flt(self.vgb_tang_tien_thue)
		dong = []
		if self.get('vgb_tang_kho_moi') and self.update_stock:
			# Chính hàm core mà SalesInvoice.make_item_gl_entries dùng cho
			# phần kho. Lấy theo SLE thực tế, không dùng giá bán làm giá vốn.
			dong = StockController.get_gl_entries(self, inventory_account_map)
		if tien:
			for tk, no, co in ((self.vgb_tang_tk_vat, tien, 0), (self.vgb_tang_tk_thue, 0, tien)):
				dong.append(self.get_gl_dict({"account": tk, "debit": no, "credit": co,
					"debit_in_account_currency": no, "credit_in_account_currency": co,
					"debit_in_transaction_currency": no, "credit_in_transaction_currency": co,
					"cost_center": self.cost_center, "remarks": "VAT hàng tặng không thu tiền"}, "VND"))
		self.set_transaction_currency_and_rate_in_gl_map(dong)
		return dong

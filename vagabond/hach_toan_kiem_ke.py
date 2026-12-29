"""Phiếu điều chỉnh kho của Đếm hôm nay: hàng thiếu ghi Nợ 1381, hàng thừa ghi Có 3381.

Anh Việt chọn 29/12/2026. Lõi ERPNext chỉ có một ô tài khoản chênh lệch cho cả phiếu nên thiếu và thừa đều rơi vào một chỗ.
Ở đây ô `expense_account` là tài khoản hàng thiếu, ô `vgb_tk_thua` là tài khoản hàng thừa. Chọn theo giá trị trên sổ kho của
từng dòng, trong chính hàm lõi dùng để dựng bút toán: tính lại giá vốn (repost) cũng ra đúng cách chia này, và một phiếu đếm
vẫn chỉ có một phiếu điều chỉnh. Phiếu không khai `vgb_tk_thua` (lập tay, lập trước v1191) chạy y như lõi.
"""

SO_THIEU, SO_THUA = "1381", "3381"

TRUONG_MOI = {"Stock Reconciliation": [{
	"fieldname": "vgb_tk_thua",
	"insert_after": "expense_account",
	"label": "Tài khoản hàng thừa",
	"fieldtype": "Link",
	"options": "Account",
	"read_only": 1,
	"depends_on": "eval:doc.vgb_tk_thua",
	"description": "Máy điền cho phiếu Đếm hôm nay. Dòng thừa ghi vào tài khoản này, dòng thiếu ghi vào tài khoản chênh lệch.",
}]}


def chia_dong(chi_tiet, so_kho, tk_thua):
	"""THUẦN: đổi tài khoản đối ứng của các dòng thừa. chi_tiet: các dòng lõi dựng; so_kho: {tên dòng: [dòng sổ kho]}."""
	for d in chi_tiet:
		if sum(float(s.get("stock_value_difference") or 0) for s in so_kho.get(d.get("name")) or []) > 0:
			d["expense_account"] = tk_thua
	return chi_tiet


class ThieuThua:
	"""Phần nối thêm vào lớp Stock Reconciliation của ERPNext (hooks.extend_doctype_class)."""

	def get_voucher_details(self, default_expense_account, default_cost_center, sle_map):
		ds = super().get_voucher_details(default_expense_account, default_cost_center, sle_map)
		return chia_dong(ds, sle_map, self.vgb_tk_thua) if self.get("vgb_tk_thua") else ds


def tai_khoan(cong_ty):
	"""(tài khoản hàng thiếu, tài khoản hàng thừa) của công ty. Thiếu một trong hai thì báo rõ để phiếu chờ kế toán."""
	import frappe

	from vagabond import but_toan

	ra = []
	for so in (SO_THIEU, SO_THUA):
		r = but_toan._tim_tk(so, cong_ty)
		if not r or frappe.db.get_value("Account", r["name"], "disabled"):
			frappe.throw("Chưa có tài khoản %s đang dùng trong hệ thống tài khoản. Kế toán ghi sổ phiếu này, rồi mở tài khoản đó để lần sau máy tự ghi." % so)
		ra.append(r["name"])
	return tuple(ra)

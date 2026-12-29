"""Doanh thu và lãi gộp RÒNG của các hoá đơn một nhóm khách, đã bù phần khách trả lại. Một phép cho mọi chỗ đo hiệu quả quà và lời nhắc.

Phần trả lại tính vào hoá đơn gốc dù trả lúc nào. Hoá đơn trả hết hàng, hoàn hết tiền thì không còn là một lần mua.
Giá vốn lấy cùng nguồn với màn Bốn số lãi; món quà 0 đ cũng nằm trong hoá đơn nên lãi ở đây ĐÃ trừ giá vốn quà."""
import frappe
from frappe.utils import flt


def rong(dong, von):
	"""THUẦN. dong: từng dòng hàng {goc, khach, luc, ngay, item_code, tien, sl}, dòng trả hàng mang số âm và tên hoá đơn gốc.
	Trả [{khach, luc, ngay, lai}] của các hoá đơn còn hiệu lực sau khi bù trả hàng."""
	gop = {}
	for r in dong:
		o = gop.setdefault(r["goc"], {"khach": r["khach"], "luc": r["luc"], "ngay": r["ngay"], "lai": 0.0, "sl": 0.0, "tien": 0.0, "ban": 0.0})
		tien, sl, gv = flt(r["tien"]), flt(r["sl"]), flt((von or {}).get(r["item_code"]))
		o["sl"] += sl
		o["tien"] += tien
		o["ban"] += max(0.0, tien)
		if gv > 0:
			o["lai"] += tien - sl * gv
	return [{k: o[k] for k in ("khach", "luc", "ngay", "lai")} for o in gop.values() if o["sl"] > 0.0001 and (o["tien"] > 0.5 or o["ban"] <= 0.5)]


def hoa_don(khach, tu):
	"""Các hoá đơn ròng của danh sách khách, lập hay ghi ngày từ lúc `tu`. Nơi gọi tự xét cửa sổ của mình theo `luc` hoặc `ngay`."""
	from vagabond import bon_so_lai

	khach, dong = list(khach), []
	if not khach:
		return []
	for i in range(0, len(khach), 200):
		dong += frappe.db.sql("""select s.name goc, s.customer khach, s.creation luc, s.posting_date ngay, i.item_code, i.base_net_amount tien, i.stock_qty sl
				from `tabSales Invoice` s join `tabSales Invoice Item` i on i.parent = s.name
				where s.customer in %(kh)s and s.docstatus = 1 and s.is_return = 0 and ifnull(s.vgb_huy, 0) = 0 and (s.creation >= %(tu)s or s.posting_date >= date(%(tu)s))
			union all select s.name, s.customer, s.creation, s.posting_date, i.item_code, i.base_net_amount, i.stock_qty
				from `tabSales Invoice` s join `tabSales Invoice` tr on tr.return_against = s.name and tr.is_return = 1 and tr.docstatus = 1
				join `tabSales Invoice Item` i on i.parent = tr.name
				where s.customer in %(kh)s and s.docstatus = 1 and s.is_return = 0 and ifnull(s.vgb_huy, 0) = 0 and (s.creation >= %(tu)s or s.posting_date >= date(%(tu)s))""",
			{"kh": tuple(khach[i:i + 200]), "tu": tu}, as_dict=True)
	return rong(dong, bon_so_lai.gia_von() or {})

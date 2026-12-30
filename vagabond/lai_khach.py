"""Doanh thu và lãi gộp RÒNG của các hoá đơn một nhóm khách, đã bù phần khách trả lại. Một phép cho mọi chỗ đo hiệu quả quà và lời nhắc.

Phần trả lại tính vào hoá đơn gốc dù trả lúc nào. Hoá đơn trả hết hàng, hoàn hết tiền thì không còn là một lần mua; hoàn MỘT PHẦN TIỀN
thì khách vẫn giữ bánh nên vẫn là một lần mua, chỉ trừ tiền, giá vốn giữ nguyên. Hoá đơn Hàng tặng không phải là mua.
Giá vốn lấy cùng nguồn với màn Bốn số lãi; món quà 0 đ cũng nằm trong hoá đơn nên lãi ở đây ĐÃ trừ giá vốn quà."""
import frappe
from frappe.utils import flt

from vagabond.ghi_so_dieu_kien import HANG_TANG
from vagabond.so_don_erp_thuan import DT as SO_DON

BANH_O = "BAW"  # đầu mã bánh nguyên ổ


def sql_hoan_tien(tra, goc):
	"""Biểu thức SQL: hoá đơn trả `tra` chỉ hoàn một phần tiền của hoá đơn `goc`, khách giữ hàng (hoan_tien._lap_hoa_don_tra
	để nguyên số lượng âm, chỉ hạ đơn giá)."""
	return ("(%(t)s.is_return = 1 and abs(%(t)s.grand_total) < %(g)s.grand_total - 0.5"
		" and exists (select 1 from `tabVagabond Hoan Tien` ht where ht.hoa_don_tra = %(t)s.name))") % {"t": tra, "g": goc}


def rong(dong, von):
	"""THUẦN. dong: từng dòng hàng {goc, khach, luc, ngay, item_code, tien, sl, hoan_tien}, dòng trả hàng mang số âm và tên hoá đơn gốc,
	hoan_tien là dòng chỉ trả tiền, khách giữ hàng. Trả [{khach, luc, ngay, lai, banh_o}] của các hoá đơn còn hiệu lực sau khi bù;
	banh_o: còn bánh nguyên ổ khách trả tiền mua."""
	gop = {}
	for r in dong:
		o = gop.setdefault(r["goc"], {"khach": r["khach"], "luc": r["luc"], "ngay": r["ngay"], "lai": 0.0, "sl": 0.0, "tien": 0.0, "ban": 0.0, "o": {}})
		tien, sl, gv = flt(r["tien"]), 0.0 if r.get("hoan_tien") else flt(r["sl"]), flt((von or {}).get(r["item_code"]))
		o["sl"] += sl
		o["tien"] += tien
		o["ban"] += max(0.0, tien)
		if tien and str(r["item_code"]).startswith(BANH_O):
			o["o"][r["item_code"]] = o["o"].get(r["item_code"], 0.0) + sl
		if gv > 0:
			o["lai"] += tien - sl * gv
	return [dict({k: o[k] for k in ("khach", "luc", "ngay", "lai")}, banh_o=any(s > 0.0001 for s in o["o"].values()))
		for o in gop.values() if o["sl"] > 0.0001 and (o["tien"] > 0.5 or o["ban"] <= 0.5)]


def hoa_don(khach, tu):
	"""Các hoá đơn ròng của danh sách khách, lập hay ghi ngày từ lúc `tu`. Nơi gọi tự xét cửa sổ của mình theo `luc` hoặc `ngay`.
	luc là lúc khách MUA: đơn ERP đặt trước lấy giờ lập đơn, vì hoá đơn của nó có thể vài ngày sau mới tạo."""
	from vagabond import bon_so_lai

	khach, dong = list(khach), []
	if not khach:
		return []
	loc = """s.customer in %(kh)s and s.docstatus = 1 and s.is_return = 0 and ifnull(s.vgb_huy, 0) = 0 and ifnull(s.vgb_pt_thanh_toan, '') != %(tang)s
		and (s.creation >= %(tu)s or s.posting_date >= date(%(tu)s))"""
	for i in range(0, len(khach), 200):
		dong += frappe.db.sql("""select s.name goc, s.customer khach, ifnull(d.creation, s.creation) luc, s.posting_date ngay, i.item_code, i.base_net_amount tien, i.stock_qty sl, 0 hoan_tien
				from `tabSales Invoice` s join `tabSales Invoice Item` i on i.parent = s.name left join `tab""" + SO_DON + """` d on d.name = s.custom_pancake_id where """ + loc + """
			union all select s.name, s.customer, ifnull(d.creation, s.creation), s.posting_date, i.item_code, i.base_net_amount, i.stock_qty, """ + sql_hoan_tien("tr", "s") + """
				from `tabSales Invoice` s join `tabSales Invoice` tr on tr.return_against = s.name and tr.is_return = 1 and tr.docstatus = 1
				join `tabSales Invoice Item` i on i.parent = tr.name left join `tab""" + SO_DON + """` d on d.name = s.custom_pancake_id where """ + loc, {"kh": tuple(khach[i:i + 200]), "tu": tu, "tang": HANG_TANG}, as_dict=True)
	return rong(dong, bon_so_lai.gia_von() or {})

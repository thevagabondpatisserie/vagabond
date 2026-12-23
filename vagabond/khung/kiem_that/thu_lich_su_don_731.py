"""v731 bench: lịch sử đơn của thành viên đọc hoá đơn bằng câu SQL thật.

Tầng khung dùng bảng hoá đơn giả nên không thấy câu SQL sai cột hay sai cú
pháp MariaDB (các cột vgb_huy, custom_pancake_display_id, custom_pancake_id
là Custom Field của site). Ca này dựng HAI khách thử và các hoá đơn NHÁP của
họ trên ERPNext thật, rồi gọi đúng các hàm đọc của vagabond.lich_su_don:
  - đơn online còn nháp và hoá đơn đã ghi sổ thì hiện; hoá đơn nháp tại cửa
    hàng (bàn đang mở), hoá đơn đã huỷ thì không;
  - chỉ hoá đơn của ĐÚNG khách; dòng hàng đúng món, đúng số lượng;
  - đơn Pancake đã có hoá đơn (kể cả hoá đơn đã huỷ) không hiện hai lần.

Mọi phép đọc lọc theo mã khách của ca nên không đọc hoá đơn thật của site.
Không ghi sổ, không gửi ra ngoài; mọi thứ nằm trong điểm lưu của nen.py.
"""
import frappe

from vagabond import lich_su_don as ls
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon, _nen


def _khach(i):
	kh = frappe.get_doc({
		"doctype": "Customer", "customer_name": "Khách lịch sử 731 %02d %s" % (i, frappe.generate_hash(length=5)),
		"customer_type": "Individual",
		"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name"),
	})
	kh.insert(ignore_permissions=True)
	_DA_TAO.append((kh.doctype, kh.name))
	return kh.name


def _hd(cty, mau, khach, mon, ngay, so_don=""):
	hd = frappe.get_doc({"doctype": "Sales Invoice", "company": cty, "currency": "VND", "conversion_rate": 1,
		"customer": khach, "posting_date": ngay, "set_posting_time": 1, "due_date": ngay,
		"taxes_and_charges": mau.name, "custom_pancake_display_id": so_don or None,
		"items": [{"item_code": mon, "qty": 2, "rate": 450000}]})
	hd.insert(ignore_permissions=True)
	_DA_TAO.append((hd.doctype, hd.name))
	return hd.name


@ca("v731 site: lịch sử đơn đọc đúng hoá đơn của khách bằng SQL thật (đơn online nháp và hoá đơn đã ghi sổ hiện; nháp tại cửa hàng, đã huỷ, của khách khác không hiện)")
def _lich_su():
	dung("đủ cột hoá đơn", all(frappe.db.has_column("Sales Invoice", c) for c in ("vgb_huy", "custom_pancake_display_id", "custom_pancake_id")))
	cty, tk, mau = _nen()
	mon = _mon(tk)
	ten_mon = frappe.db.get_value("Item", mon, "item_name")
	kh1, kh2 = _khach(1), _khach(2)
	duoi = frappe.generate_hash(length=8)
	so_a, so_c, so_k = "KT731A-" + duoi, "KT731C-" + duoi, "KT731K-" + duoi
	ten = {}
	if not khong_nem("dựng hoá đơn nháp", lambda: ten.update(
			a=_hd(cty, mau, kh1, mon, "2026-11-27", so_a), b=_hd(cty, mau, kh1, mon, "2026-11-26"),
			c=_hd(cty, mau, kh1, mon, "2026-11-25", so_c), d=_hd(cty, mau, kh1, mon, "2026-11-20"),
			k=_hd(cty, mau, kh2, mon, "2026-11-28", so_k)) or True):
		return
	# c: đơn đã huỷ. d: coi như hoá đơn tại cửa hàng đã ghi sổ; đổi cờ ngay trong điểm
	# lưu, không đi qua ghi sổ thật (ca này chỉ kiểm câu đọc, không sinh bút toán).
	frappe.db.set_value("Sales Invoice", ten["c"], "vgb_huy", 1, update_modified=False)
	frappe.db.set_value("Sales Invoice", ten["d"], "docstatus", 1, update_modified=False)

	hd = khong_nem("đọc hoá đơn của khách", lambda: ls._doc_hoa_don(kh1, 0, 21))
	if hd is None:
		return
	la("chỉ đơn online nháp và hoá đơn đã ghi sổ, mới nhất trước", [h["name"] for h in hd], [ten["a"], ten["d"]])
	la("số đơn hiển thị", [h["ma_hien"] for h in hd], [so_a, ""])
	la("đếm tổng", khong_nem("đếm hoá đơn", lambda: ls._dem_hoa_don(kh1)), 2)
	la("chia trang: bỏ qua một dòng", [h["name"] for h in ls._doc_hoa_don(kh1, 1, 21)], [ten["d"]])
	mon_hd = khong_nem("đọc dòng hàng", lambda: ls._doc_mon([ten["a"], ten["d"]]))
	la("dòng hàng", (mon_hd or {}).get(ten["a"]), [{"ma": mon, "ten": ten_mon, "sl": 2}])
	la("đơn Pancake đã có hoá đơn, kể cả đã huỷ; không lẫn khách khác",
		khong_nem("tra số đơn đã có", lambda: ls._ma_da_co(kh1, [so_a, so_c, so_k, "KT731-KHONG-CO"])), sorted([so_a, so_c]))

	pk = [{"ma_don": so_a, "ma_hien": so_a, "ngay_dat": "2026-11-26", "trang_thai": "Đang giao", "mau_trang_thai": "vang", "tong": 900000, "mon": []},
		{"ma_don": so_c, "ma_hien": so_c, "ngay_dat": "2026-11-24", "trang_thai": "Đã giao", "mau_trang_thai": "xanh", "tong": 900000, "mon": []},
		{"ma_don": "KT731M-" + duoi, "ma_hien": "KT731M-" + duoi, "ngay_dat": "2026-12-07", "trang_thai": "Đơn mới", "mau_trang_thai": "vang", "tong": 500000,
			"mon": [{"ma": mon, "ten": ten_mon, "sl": 1}]}]
	t = khong_nem("trang đầu lịch sử", lambda: ls.trang(kh1, 0, pk, "2026-12-07"))
	if not t:
		return
	la("ba dòng: đơn vừa đặt, đơn online ghép trạng thái Pancake, đơn tại cửa hàng",
		[(d["ma_don"], d["kenh"], d["trang_thai"]) for d in t["don"]],
		[("KT731M-" + duoi, "online", "Đơn mới"), (so_a, "online", "Đang giao"), ("", "tiem", "Hoàn tất")])
	la("tổng số đơn và hết trang", (t["so_don"], t["con_nua"]), (3, 0))
	la("tiền hoá đơn", t["don"][1]["tong"], 900000)
	dung("không lộ số hoá đơn nội bộ", all(ten[k] not in frappe.as_json(t) for k in ten))
	la("khách kia chỉ thấy đơn của mình", [d["ma_don"] for d in ls.trang(kh2, 0, [], "2026-12-07")["don"]], [so_k])

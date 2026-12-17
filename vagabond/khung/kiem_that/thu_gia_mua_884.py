"""v884 Một nguồn giá mua (#825): ca tích hợp trên ERPNext thật.

Cài đặt mua hàng của ca là bản RIÊNG (singles_rieng), trỏ vào một bảng giá mua
thử tên ngẫu nhiên. Mã hàng thử, không đọc hay ghi giá của mã thật.
  - Khai giá trên màn Bảng giá mua ghi đúng bảng giá trong Cài đặt mua hàng
    (bảng mà đơn mua của ERPNext đọc), không ghi vào Standard Buying;
  - gia_mua.gia_kho, Gom yêu cầu mua và Kế hoạch mua hàng đọc cùng một giá;
  - ERPNext điền đúng giá đó vào dòng đơn mua khi đơn dùng bảng giá này;
  - mã chưa có trong bảng giá thì lấy giá mua lần cuối, có ghi nguồn.
Savepoint của nen.py, không commit.
"""
import frappe
from vagabond import bang_gia, gia_mua, gom_mua, ke_hoach_mua
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu


def _bang_thu():
	ten = "Bảng giá mua kiểm 884 " + frappe.generate_hash(length=8)
	d = frappe.get_doc({"doctype": "Price List", "price_list_name": ten, "buying": 1, "selling": 0,
		"enabled": 1, "currency": frappe.db.get_value("Company", cong_ty(), "default_currency") or "VND"})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Price List", d.name))
	frappe.db.set_single_value("Buying Settings", "buying_price_list", d.name)
	return d.name


@ca("v884 bench #825: khai giá trên Bảng giá mua ghi vào bảng giá của Cài đặt mua hàng; Gom yêu cầu mua, Kế hoạch mua hàng và đơn mua của ERPNext đọc cùng một giá")
def _():
	bang = _bang_thu()
	la("gia_mua đọc bảng giá trong Cài đặt mua hàng", gia_mua.bang_gia_mua(), bang)
	ma = _mon_thu("BASS-KT884-" + frappe.generate_hash(length=8))
	dvt = frappe.db.get_value("Item", ma, "stock_uom")
	bang_gia.dat_gia(ma, 1234)
	la("một dòng giá trong bảng của ca",
		frappe.get_all("Item Price", filters={"item_code": ma, "price_list": bang}, pluck="price_list_rate"), [1234.0])
	la("không ghi vào Standard Buying",
		frappe.get_all("Item Price", filters={"item_code": ma, "price_list": "Standard Buying"}, pluck="name"), [])
	la("gia_kho đọc đúng giá và nguồn", gia_mua.gia_kho([ma])[ma], {"gia": 1234.0, "nguon": gia_mua.NGUON_BANG})
	la("Gom yêu cầu mua cùng giá", gom_mua._gia_anh([ma])[0][ma], 1234.0)
	o = ke_hoach_mua._don_vi([ma])[ma]
	la("Kế hoạch mua hàng cùng giá", (o["gia_mua"], o["nguon_gia"]), (1234.0, gia_mua.NGUON_BANG))
	from erpnext.stock.get_item_details import get_item_details
	ct = get_item_details({"item_code": ma, "company": cong_ty(), "doctype": "Purchase Order",
		"buying_price_list": bang, "price_list_currency": frappe.db.get_value("Price List", bang, "currency"),
		"plc_conversion_rate": 1, "conversion_rate": 1, "qty": 1, "uom": dvt, "conversion_factor": 1,
		"transaction_date": frappe.utils.nowdate()})
	la("ERPNext điền giá đó vào dòng đơn mua", float(ct.get("price_list_rate") or 0), 1234.0)

	bang_gia.dat_gia(ma, 1500)
	la("khai lại: vẫn một dòng, giá mới",
		frappe.get_all("Item Price", filters={"item_code": ma, "price_list": bang}, pluck="price_list_rate"), [1500.0])
	la("gia_kho theo giá mới", gia_mua.gia_kho([ma])[ma]["gia"], 1500.0)


@ca("v884 bench #825: mã chưa có trong bảng giá mua thì lấy giá mua lần cuối, ghi nguồn; chưa có cả hai thì để trống, không về 0 giả")
def _():
	_bang_thu()
	a = _mon_thu("BASS-KT884A-" + frappe.generate_hash(length=8))
	b = _mon_thu("BASS-KT884B-" + frappe.generate_hash(length=8))
	frappe.db.set_value("Item", a, "last_purchase_rate", 777)
	g = gia_mua.gia_kho([a, b])
	la("giá mua lần cuối", g[a], {"gia": 777.0, "nguon": gia_mua.NGUON_LAN_CUOI})
	la("chưa có giá", g[b], {"gia": None, "nguon": ""})
	dung("Bảng giá mua báo nguồn giá mua lần cuối",
		any(r.get("ma") == a and r.get("nguon") == gia_mua.NGUON_LAN_CUOI for r in _hang(a)))


def _hang(ma):
	return bang_gia.danh_sach(tu_khoa=ma).get("rows") or []


def _ip(ma, bang, uom, gia, **kw):
	d = frappe.get_doc(dict({"doctype": "Item Price", "item_code": ma, "price_list": bang, "uom": uom,
		"price_list_rate": gia, "buying": 1}, **kw))
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item Price", d.name))
	return d.name


@ca("v884 bench Codex #838: giá vừa khai là giá đọc lại: cùng ngày hai đơn vị, dòng riêng nhà cung cấp không bị sửa, dòng hết hạn được đưa lại vào hiệu lực")
def _():
	bang = _bang_thu()
	hn = frappe.utils.nowdate()
	ma = _mon_thu("BASS-KT884C-" + frappe.generate_hash(length=8))
	ncc = frappe.get_doc(dict(doctype="Supplier", supplier_name="NCC kiểm 884 " + frappe.generate_hash(length=8),
		supplier_group=frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), supplier_type="Company"))
	ncc.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Supplier", ncc.name))
	dvt = "Kg"
	if not frappe.db.exists("UOM", dvt):
		frappe.get_doc({"doctype": "UOM", "uom_name": dvt}).insert(ignore_permissions=True)
		nen._DA_TAO.append(("UOM", dvt))
	it = frappe.get_doc("Item", ma)  # ERPNext đòi đơn vị của dòng giá có trong quy đổi của mã
	it.append("uoms", {"uom": dvt, "conversion_factor": 1000})
	it.save(ignore_permissions=True)
	# Dòng riêng nhà cung cấp theo Kg, và dòng chung Kg đã hết hạn hôm qua.
	rieng = _ip(ma, bang, dvt, 27000, supplier=ncc.name)
	het = _ip(ma, bang, dvt, 28000, valid_from=frappe.utils.add_days(hn, -30), valid_upto=frappe.utils.add_days(hn, -1))
	bang_gia.dat_gia(ma, 25)  # giá đơn vị kho hôm nay
	la("đơn vị kho: 25", gia_mua.gia_kho([ma])[ma]["gia"], 25.0)
	bang_gia.dat_gia(ma, 30000, dvt, 1000)  # cùng ngày, theo Kg
	la("cùng ngày, khai Kg sau: đọc lại 30 mỗi đơn vị kho", gia_mua.gia_kho([ma])[ma]["gia"], 30.0)
	la("dòng riêng nhà cung cấp giữ giá", frappe.db.get_value("Item Price", rieng, "price_list_rate"), 27000.0)
	la("dòng chung hết hạn được dùng lại, bỏ hạn kết thúc",
		tuple(frappe.db.get_value("Item Price", het, ["price_list_rate", "valid_upto"])), (30000.0, None))
	o = ke_hoach_mua._don_vi([ma])[ma]
	la("Kế hoạch mua hàng cùng giá theo Kg", o["gia_mua"], 30000.0)
	# Codex #838 vòng 2: cùng ngày xác nhận lại giá cũ của đơn vị kia thì giá đó thắng lại.
	bang_gia.dat_gia(ma, 25)
	la("xác nhận lại 25 mỗi đơn vị kho cùng ngày: đọc lại 25", gia_mua.gia_kho([ma])[ma]["gia"], 25.0)
	bang_gia.dat_gia(ma, 30000, dvt, 1000)
	la("xác nhận lại 30.000 mỗi Kg cùng ngày: đọc lại 30", gia_mua.gia_kho([ma])[ma]["gia"], 30.0)
	from vagabond import gia_von_tam
	la("Giá vốn tạm tính đọc cùng giá", gia_von_tam._gia_ap_dung([ma], bang,
		{ma: frappe.db.get_value("Item", ma, "stock_uom")}), {ma: 30.0})


nen.cai_dat_rieng_cho_tep(__name__, "Buying Settings")

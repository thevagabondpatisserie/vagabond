"""v889 Vagabond Atelier Core (#825): ca TÍCH HỢP trên ERPNext thật.

Dữ liệu GIẢ của ca: một mặt hàng thử, hai nhà cung cấp thử, Báo giá nhà cung cấp thử
(đã gửi và nháp), bảng giá mua thử trong Cài đặt mua hàng RIÊNG (singles_rieng), ba
tài khoản thử (hai Thu mua, một Kho). Cài đặt Atelier cũng là bản RIÊNG. Lịch cảnh báo
chỉ chạy app của ca (truyền ds_app, luật #592). Mọi thứ lùi về điểm lưu của nen.py.

Chứng minh theo tiêu chí #825:
  - tạo hai app khác nhau (so giá, theo dõi một mặt hàng) bằng câu, không sửa mã;
  - sửa bằng câu tiếp theo, lưu, mở lại;
  - mất quyền, truy cập chéo, yêu cầu vượt phạm vi, thiếu phí;
  - ngưỡng đúng 5% không báo, trên 5% báo, chạy lặp không báo lại;
  - công tắc tắt, hạn mức lượt, Desk ghi tay bị chặn, bản ghi thật giữ nguyên.
"""
import frappe
from frappe.utils import add_days, nowdate

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la


def _nguoi(email, vai):
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 889",
			"send_welcome_email": 0, "user_type": "System User", "roles": [{"role": r} for r in vai]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	return email


def _uom(ten):
	if not frappe.db.exists("UOM", ten):
		d = frappe.get_doc({"doctype": "UOM", "uom_name": ten})
		d.insert(ignore_permissions=True)
		nen._DA_TAO.append(("UOM", d.name))
	return ten


def _nhom():
	for t in ("Nguyên vật liệu", "All Item Groups"):
		if frappe.db.exists("Item Group", t):
			return t
	return frappe.db.get_value("Item Group", {"is_group": 0}, "name")


def _mon(duoi):
	it = frappe.new_doc("Item")
	it.item_code = "ATL889-" + duoi
	# Tên không mang chữ số: đuôi ngẫu nhiên kiểu "32254d" bị đọc thành giá 32.254 đồng, ca đỏ ngẫu nhiên (bench #953).
	it.item_name = "Bơ kiểm Atelier %s" % duoi.translate(str.maketrans("0123456789", "ghijklmnop"))
	it.item_group = _nhom()
	it.stock_uom = _uom("Gram")
	it.is_stock_item = 1
	it.is_purchase_item = 1
	it.append("uoms", {"uom": _uom("Kg"), "conversion_factor": 1000})
	it.append("uoms", {"uom": _uom("Thùng"), "conversion_factor": 10000})
	it.flags.ignore_permissions = True
	it.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item", it.name))
	return it.name


def _ncc(duoi):
	d = frappe.get_doc({"doctype": "Supplier", "supplier_name": "Nhà cung cấp kiểm 889 " + duoi,
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name")})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Supplier", d.name))
	return d.name


def _tk_phi():
	cty = cong_ty()
	return (frappe.db.get_value("Account", {"company": cty, "is_group": 0, "account_type": "Chargeable"}, "name")
		or frappe.db.get_value("Account", {"company": cty, "is_group": 0, "root_type": "Expense",
			"account_type": ["not in", ["Stock", "Cost of Goods Sold", "Depreciation"]]}, "name"))


def _bao_gia(ncc, ma, gia, uom="Kg", he_so=1000, phi=None, gui=True, han=None):
	d = frappe.get_doc({"doctype": "Supplier Quotation", "supplier": ncc, "company": cong_ty(),
		"transaction_date": nowdate(), "valid_till": han or add_days(nowdate(), 14), "ignore_pricing_rule": 1,
		"items": [{"item_code": ma, "qty": 1, "uom": uom, "conversion_factor": he_so, "rate": gia,
			"price_list_rate": gia}]})
	if phi is not None:
		d.append("taxes", {"charge_type": "Actual", "account_head": _tk_phi(), "description": "Phí giao kiểm 889",
			"tax_amount": phi, "category": "Total", "add_deduct_tax": "Add"})
	d.insert(ignore_permissions=True)
	if gui:
		d.submit()
	nen._DA_TAO.append(("Supplier Quotation", d.name))
	return d.name


def _bang_gia(ma, gia_kho):
	ten = "Bảng giá mua kiểm 889 " + frappe.generate_hash(length=8)
	d = frappe.get_doc({"doctype": "Price List", "price_list_name": ten, "buying": 1, "selling": 0, "enabled": 1,
		"currency": frappe.db.get_value("Company", cong_ty(), "default_currency") or "VND"})
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Price List", d.name))
	frappe.db.set_single_value("Buying Settings", "buying_price_list", d.name)
	p = frappe.get_doc({"doctype": "Item Price", "item_code": ma, "price_list": d.name, "uom": "Gram",
		"price_list_rate": gia_kho, "buying": 1})
	p.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item Price", p.name))


class _La(object):
	"""Chạy dưới tài khoản khác rồi trả lại tài khoản cũ."""

	def __init__(self, email):
		self.email = email

	def __enter__(self):
		self.cu = frappe.session.user
		frappe.set_user(self.email)

	def __exit__(self, *a):
		frappe.set_user(self.cu)


def _loi(ham, *a, **k):
	try:
		ham(*a, **k)
	except Exception as e:  # noqa: BLE001 - ca cần đọc đúng lớp lỗi
		return e
	return None


@ca("v889 bench #825: Thu mua tạo app so giá bằng câu, sửa bằng câu tiếp theo, lưu, mở lại; app theo dõi giá là app thứ hai, không sửa mã; truy cập chéo, mất quyền, ngoài phạm vi bị chặn")
def _luong_app():
	from vagabond import atelier as at

	that = frappe.db.count(at.DT_APP)
	h = frappe.generate_hash(length=6)
	ma = _mon(h)
	ten_mon = frappe.db.get_value("Item", ma, "item_name")
	a, b, c = _ncc("A" + h), _ncc("B" + h), _ncc("C" + h)
	_bao_gia(a, ma, 370000, phi=480000)                              # 48 kg: 18.240.000
	_bao_gia(b, ma, 3900000, uom="Thùng", he_so=10000, phi=0)       # 5 thùng: 19.500.000
	_bao_gia(c, ma, 300000, gui=False)                                # nháp, chưa có phí giao
	_bang_gia(ma, 400)                                                # giá đang mua 400 đ/gram
	tm1 = _nguoi("kiem-889-tm1@example.invalid", ["Purchase User"])
	tm2 = _nguoi("kiem-889-tm2@example.invalid", ["Purchase User"])
	kho = _nguoi("kiem-889-kho@example.invalid", ["Stock User"])

	with _La(tm1):
		x = at.xem_truoc(cau="So giá %s cho 48 kg, tính cả phí giao. Báo tôi khi giá giảm hơn 5%%." % ten_mon)
		la("không hỏi lại", x["hoi_lai"], [])
		la("đọc đúng mặt hàng và loại", (x["cau_hinh"]["mat_hang"], x["cau_hinh"]["loai"]), (ma, "so_gia"))
		kq = x["ket_qua"]
		la("xếp hạng tới kho: A rồi B", [d["ten_ncc"] for d in kq["dong"]],
			[frappe.db.get_value("Supplier", a, "supplier_name"), frappe.db.get_value("Supplier", b, "supplier_name")])
		la("A 18.240.000, B 5 thùng 19.500.000", [(d["tong"], d["so_goi"]) for d in kq["dong"]], [(18240000.0, 48), (19500000.0, 5)])
		la("báo giá nháp chưa có phí giao không xếp", [d["ly_do"] for d in kq["loai"]], ["Báo giá chưa có phí giao"])
		la("mốc giá đang mua, chênh đúng 5%", (kq["moc"], kq["phan_tram"], kq["vuot"]), (19200000.0, 5.0, False))

		y = at.xem_truoc(cau="Đổi thành 60 kg, chỉ lấy báo giá còn hạn", cau_hinh=frappe.as_json(x["cau_hinh"]))
		la("sửa bằng lời: cho xem thay đổi", y["thay_doi"][:2],
			["Số lượng: 48 Kg → 60 Kg", "Hạn báo giá: Gồm cả báo giá hết hạn, có ghi hết hạn → Chỉ báo giá còn hạn"])
		la("60 kg: A 22.680.000, B 6 thùng 23.400.000", [d["tong"] for d in y["ket_qua"]["dong"]], [22680000.0, 23400000.0])
		app1 = at.luu(cau_hinh=frappe.as_json(y["cau_hinh"]), cau_goc="Đổi thành 60 kg")
		m = at.mo(app1["name"])
		la("mở lại đúng cấu hình đã lưu", (m["cau_hinh"]["so_luong"], m["cau_hinh"]["chi_con_han"], m["ket_qua"]["tot_nhat"]["tong"]),
			(60.0, True, 22680000.0))
		gia_cu = m["cau_hinh"]

		z = at.xem_truoc(cau="Theo dõi giá %s, báo khi giá giảm hơn 5%%" % ten_mon)
		la("app thứ hai: theo dõi giá", (z["hoi_lai"], z["cau_hinh"]["loai"], z["cau_hinh"]["moc"]), ([], "theo_doi_gia", "gia_luc_luu"))
		z["cau_hinh"]["moc_gia"] = 1
		app2 = at.luu(cau_hinh=frappe.as_json(z["cau_hinh"]))
		la("mốc lúc lưu do máy chủ chốt, bỏ số máy khách gửi", (app2["cau_hinh"]["moc_gia"], app2["cau_hinh"]["moc_don_vi"]), (370.0, "Gram"))
		la("hai app trong danh sách của mình", sorted(r.name for r in at.cua_toi()["ds"]), sorted([app1["name"], app2["name"]]))
		# v890: trang chủ đọc ô ghim AT: qua ghim.lay, kèm tên app của chính người này (người ca kiểm giả).
		from vagabond import ghim as gh
		gh.luu(frappe.as_json(["AT:" + app1["name"], "AT:ATL-KHONG-CO"]))
		kq_ghim = gh.lay()
		la("ghim.lay giữ khoá AT: đã ghim", kq_ghim["ghim"], ["AT:" + app1["name"], "AT:ATL-KHONG-CO"])
		la("ghim.lay kèm tên đúng app của mình, bỏ app không có", sorted(kq_ghim["atelier"]), ["AT:" + app1["name"]])
		gh.luu("[]")

		r = at.xem_truoc(cau="So giá %s rồi đặt hàng luôn nhà rẻ nhất" % ten_mon)
		dung("ngoài phạm vi bị từ chối, không có kết quả", bool(r.get("tu_choi")) and not r.get("ket_qua"))
		sai = dict(gia_cu, sql="select name from tabUser")
		dung("cấu hình máy khách có khoá lạ bị chặn khi lưu", isinstance(_loi(at.luu, cau_hinh=frappe.as_json(sai)), frappe.ValidationError))

	with _La(tm2):
		dung("người khác mở app: chặn quyền", isinstance(_loi(at.mo, app1["name"]), frappe.PermissionError))
		dung("người khác sửa app: chặn quyền", isinstance(_loi(at.luu, cau_hinh=frappe.as_json(gia_cu), name=app1["name"]), frappe.PermissionError))
		dung("người khác tắt app: chặn quyền", isinstance(_loi(at.tat, app1["name"]), frappe.PermissionError))
		la("danh sách của người khác không có app này", [r.name for r in at.cua_toi()["ds"]], [])
		la("ô ghim của người khác không có app này", at.o_ghim(["AT:" + app1["name"]]), {})
	# Codex #848 P1: quản trị (System Manager) đọc qua Desk hay /api/resource cũng không thấy app, nhật ký của người khác.
	qt = _nguoi("kiem-889-qt@example.invalid", ["System Manager"])
	with _La(qt):
		la("quản trị: danh sách app qua Desk không có app người khác", frappe.get_list(at.DT_APP, filters={"name": app1["name"]}, pluck="name"), [])
		dung("quản trị: đọc từng app bị chặn", not frappe.has_permission(at.DT_APP, "read", doc=frappe.get_doc(at.DT_APP, app1["name"])))
		la("quản trị: nhật ký của người khác không hiện", frappe.get_list(at.DT_NK, filters={"nguoi": tm1}, pluck="name"), [])
		dung("quản trị: đọc từng dòng nhật ký bị chặn", not frappe.has_permission(at.DT_NK, "read",
			doc=frappe.get_doc(at.DT_NK, frappe.db.get_value(at.DT_NK, {"nguoi": tm1}, "name"))))
	with _La(kho):
		la("v941 Kho không có quyền Thu mua: câu so giá đi App AI, không ra So giá dựng sẵn", list(at.xem_truoc(cau="So giá bơ cho 48 kg")), ["app_ai"])
		dung("v941 Kho chọn So giá dựng sẵn: chặn", isinstance(_loi(at.xem_truoc, cau="", loai="so_gia"), frappe.PermissionError))
		la("v941 Kho: được tạo App AI; nhóm app Thu mua vẫn không mở", (at.duoc_tao(), at.cua_toi()["duoc_tao"]), (True, False))

	u = frappe.get_doc("User", tm1)
	u.remove_roles("Purchase User")
	frappe.clear_cache(user=tm1)
	with _La(tm1):
		dung("mất quyền: mở app bị chặn", isinstance(_loi(at.mo, app1["name"]), frappe.PermissionError))
		la("mất quyền: danh sách rỗng", at.cua_toi()["ds"], [])
		la("mất quyền: ô ghim bị bỏ", at.o_ghim(["AT:" + app1["name"]]), {})
	la("mất quyền: lịch cảnh báo không báo", at.chay_canh_bao(ds_app=[app1["name"], app2["name"]]), 0)
	u = frappe.get_doc("User", tm1)
	u.add_roles("Purchase User")
	frappe.clear_cache(user=tm1)

	loi = _loi(frappe.get_doc({"doctype": at.DT_APP, "ten": "Ghi tay", "loai": "so_gia", "cau_hinh": "{}"}).insert,
		ignore_permissions=True)
	dung("Desk ghi tay bị chặn", isinstance(loi, frappe.ValidationError) and "chỉ tạo và sửa trên app" in str(loi))
	dung("nhật ký có từ chối truy cập chéo", frappe.db.exists(at.DT_NK, {"nguoi": tm2, "viec": "Từ chối"}))
	la("app thật giữ nguyên", frappe.db.count(at.DT_APP, {"name": ["not in", [app1["name"], app2["name"]]]}), that)


@ca("v889 bench #825: cảnh báo đúng 5% không báo, trên 5% báo đúng chủ app một lần, chạy lặp không báo lại; công tắc tắt và hạn mức lượt")
def _canh_bao():
	from vagabond import atelier as at

	h = frappe.generate_hash(length=6)
	ma = _mon(h)
	ten_mon = frappe.db.get_value("Item", ma, "item_name")
	a = _ncc("A" + h)
	_bao_gia(a, ma, 380000, phi=0)        # 48 kg: 18.240.000, đúng 5% dưới mốc 19.200.000
	_bang_gia(ma, 400)
	tm1 = _nguoi("kiem-889-cb@example.invalid", ["Purchase User"])
	with _La(tm1):
		x = at.xem_truoc(cau="So giá %s cho 48 kg. Báo tôi khi giá giảm hơn 5%%." % ten_mon)
		app = at.luu(cau_hinh=frappe.as_json(x["cau_hinh"]))["name"]
	tb = lambda: frappe.db.count("Notification Log", {"for_user": tm1, "document_name": app})  # noqa: E731
	la("đúng 5%: không báo", at.chay_canh_bao(ds_app=[app]), 0)
	_bao_gia(a, ma, 379000, phi=0)        # 18.192.000: rẻ hơn 5,25%
	la("trên 5%: báo một lần", at.chay_canh_bao(ds_app=[app]), 1)
	la("thông báo tới đúng chủ app", tb(), 1)
	dung("app ghi câu cảnh báo", "rẻ hơn" in (frappe.db.get_value(at.DT_APP, app, "canh_bao_chu") or ""))
	la("chạy lặp, dữ liệu giữ nguyên: không báo lại", (at.chay_canh_bao(ds_app=[app]), tb()), (0, 1))
	la("danh sách rỗng: không chạy app nào", at.chay_canh_bao(ds_app=[]), 0)

	frappe.db.set_single_value(at.DT_CD, "tat", 1)
	with _La(tm1):
		dung("tắt Atelier: xem trước bị chặn", isinstance(_loi(at.xem_truoc, cau="So giá bơ cho 48 kg"), frappe.ValidationError))
		dung("tắt Atelier: mở bị chặn", isinstance(_loi(at.mo, app), frappe.ValidationError))
		la("tắt Atelier: ô ghim rỗng", at.o_ghim(["AT:" + app]), {})
	_bao_gia(a, ma, 300000, phi=0)
	la("tắt Atelier: lịch không báo", at.chay_canh_bao(ds_app=[app]), 0)
	frappe.db.set_single_value(at.DT_CD, "tat", 0)

	frappe.db.set_single_value(at.DT_CD, "toi_da_luot_ngay", 0)
	with _La(tm1):
		dung("hạn mức 0: chặn xem trước", "hết" in str(_loi(at.xem_truoc, cau="So giá bơ cho 48 kg") or ""))
	frappe.db.set_single_value(at.DT_CD, "toi_da_luot_ngay", 100)
	frappe.db.set_single_value(at.DT_CD, "toi_da_app", 1)
	with _La(tm1):
		x = at.xem_truoc(cau="Theo dõi giá %s" % ten_mon)
		dung("đủ số app: chặn tạo thêm", "tối đa" in str(_loi(at.luu, cau_hinh=frappe.as_json(x["cau_hinh"])) or ""))
		at.tat(app)
		la("tắt app: không còn trong danh sách", [r.name for r in at.cua_toi()["ds"]], [])
	la("app đã tắt: lịch không chạy", at.chay_canh_bao(ds_app=[app]), 0)


@ca("v898 bench: câu không nói loại app vẫn ra app so giá; bấm chip loại hay chọn mặt hàng trong danh mục không bị hỏi lại câu thừa")
def _hoi_it():
	from vagabond import atelier as at

	h = frappe.generate_hash(length=6)
	ma = _mon(h)
	ten_mon = frappe.db.get_value("Item", ma, "item_name")
	tm = _nguoi("kiem-898-tm@example.invalid", ["Purchase User"])
	with _La(tm):
		x = at.xem_truoc(cau="Chỉ tìm %s thôi" % ten_mon)
		la("câu không có chữ so giá: hiểu là so giá, đúng mặt hàng", (x["cau_hinh"].get("loai"), x["cau_hinh"].get("mat_hang")), ("so_gia", ma))
		la("chỉ còn hỏi số lượng, không hỏi loại app", x["hoi_lai"], ["Cần mua bao nhiêu, đơn vị gì? Ví dụ: 48 kg."])
		y = at.xem_truoc(cau="", loai="theo_doi_gia", cau_hinh=frappe.as_json(x["cau_hinh"]))
		la("bấm chip Theo dõi giá: đổi loại, giữ mặt hàng", (y["cau_hinh"].get("loai"), y["cau_hinh"].get("mat_hang")), ("theo_doi_gia", ma))
		dung("bấm chip: không hỏi câu thừa", not [t for t in y["hoi_lai"] if "mô tả app" in t or "chưa hiểu" in t])
		z = at.xem_truoc(cau="", mat_hang=ma)
		la("chọn mặt hàng trong danh mục khi chưa có loại: so giá, chỉ hỏi số lượng", (z["cau_hinh"].get("loai"), z["cau_hinh"].get("mat_hang"), z["hoi_lai"]),
			("so_gia", ma, ["Cần mua bao nhiêu, đơn vị gì? Ví dụ: 48 kg."]))
		k = at.xem_truoc(cau="", mat_hang=ma, cau_hinh=frappe.as_json(dict(z["cau_hinh"], so_luong=48, don_vi="Kg")))
		dung("đủ mặt hàng và số lượng: chạy ra kết quả, không hỏi", k["hoi_lai"] == [] and k["ket_qua"] is not None)
		dung("loại app lạ bị chặn", isinstance(_loi(at.xem_truoc, cau="", loai="dat_hang"), frappe.ValidationError))


@ca("v899 bench: tìm nhà cung cấp sỉ trên mạng (lời gọi AI giả): bấm hai lần không xếp hai việc, bỏ bán lẻ, Thu mua nhận thành báo giá nháp đúng giá và đơn vị, bấm lại không lập thêm, email gắn nhà cung cấp, người khác bị chặn")
def _tim_tren_mang():
	import json as _j
	from unittest import mock

	from vagabond import atelier as at
	from vagabond import lib

	h = frappe.generate_hash(length=6)
	ma = _mon(h)
	ten_mon = frappe.db.get_value("Item", ma, "item_name")
	sq_that = frappe.db.count("Supplier Quotation")
	tm = _nguoi("kiem-899-tm@example.invalid", ["Purchase User"])
	tm2 = _nguoi("kiem-899-tm2@example.invalid", ["Purchase User"])
	xep = []
	gia_lap = mock.patch.object(lib, "key", lambda doc, f: "khoa-gia-899")
	gia_xep = mock.patch.object(frappe, "enqueue", lambda *a, **k: xep.append(k))
	with _La(tm), gia_lap, gia_xep:
		x = at.xem_truoc(cau="So giá %s cho 48 kg" % ten_mon)
		app = at.luu(cau_hinh=frappe.as_json(x["cau_hinh"]))["name"]
		n0 = at.tim_nguon(app)
		la("bấm Tìm: đang tìm, xếp một việc nền đúng app, đúng người", (n0["trang_thai"], len(xep), xep[0]["name"], xep[0]["nguoi"]),
			("dang_tim", 1, app, tm))
		at.tim_nguon(app)
		la("bấm lần nữa khi đang tìm: không xếp thêm", len(xep), 1)
	luc = xep[0]["luc"]
	hoi = []

	def ai_gia(ten, ch):
		hoi.append((ten, ch.get("tim_ben")))
		return "```json\n" + _j.dumps({"ben": [
			{"ten": "Nhập khẩu giả %s" % h, "loai": "nhap_khau", "website": "https://nk-%s.example.vn" % h, "email": "sales@nk-%s.example.vn" % h,
				"gia": 2150000, "don_vi_gia": "thùng 10 kg", "nguon_url": "https://nk-%s.example.vn/bo" % h},
			{"ten": "Phân phối giả %s" % h, "loai": "phan_phoi", "nguon_url": "https://pp-%s.example.vn/bo" % h},
			{"ten": "Shop lẻ giả %s" % h, "loai": "ban_le", "nguon_url": "https://shopee.vn/x"}]}, ensure_ascii=False) + "\n```"

	la("việc nền cũ (lần bấm khác) bỏ qua", at.chay_tim_nguon(app, tm, luc="2000-01-01 00:00:00", goi_ai=ai_gia), "bo-qua")
	la("việc nền chạy xong", at.chay_tim_nguon(app, tm, luc=luc, goi_ai=ai_gia), "xong")
	la("AI chỉ nhận tên mặt hàng và tiêu chí", hoi[-1], (ten_mon, None))
	with _La(tm):
		ng = at.nguon(app)
		la("bỏ bán lẻ, còn hai bên chờ duyệt", ([d["ten"] for d in ng["dong"]], ng["dem"]),
			(["Nhập khẩu giả %s" % h, "Phân phối giả %s" % h], {"cho": 2, "nhan": 0, "bo": 0}))
		dung("ghi chú đã bỏ kết quả bán lẻ", "bán lẻ" in ng["loi"])
		la("đơn vị chọn được là của mặt hàng", [u["uom"] for u in ng["uom"]], ["Gram", "Kg", "Thùng"])
		dong_a = ng["dong"][0]
		ncc = _ncc("W" + h)
		dung("đơn vị không thuộc mặt hàng bị chặn", isinstance(_loi(at.nhan_nguon, app, dong_a["k"], ncc, "Lít"), frappe.ValidationError))
		at.nhan_nguon(app, dong_a["k"], ncc, "Thùng")
		at.nhan_nguon(app, dong_a["k"], ncc, "Thùng")
		ng = at.nguon(app)
		bg = ng["dong"][0]["bao_gia"]
		la("bấm Nhận hai lần: một báo giá", frappe.db.count("Supplier Quotation", {"supplier": ncc}), 1)
		sq = frappe.get_doc("Supplier Quotation", bg)
		it = sq.items[0]
		la("báo giá NHÁP đúng nhà cung cấp, mặt hàng, đơn vị, hệ số, giá", (sq.docstatus, sq.supplier, it.item_code, it.uom, it.conversion_factor, it.rate),
			(0, ncc, ma, "Thùng", 10000.0, 2150000.0))
		dung("báo giá ghi nguồn và chưa phải báo giá chính thức", "nk-%s.example.vn/bo" % h in (sq.terms or "") and "Chưa phải báo giá" in (sq.terms or ""))
		la("không ghi sổ", frappe.db.count("GL Entry", {"voucher_no": bg}), 0)
		m = at.mo(app)
		dung("app so giá có thêm dòng giá tham khảo này", bg in [d["bao_gia"] for d in (m["ket_qua"]["dong"] + m["ket_qua"]["loai"])])
		dung("dòng đã nhận không bỏ qua được", isinstance(_loi(at.bo_nguon, app, dong_a["k"]), frappe.ValidationError))
		at.bo_nguon(app, ng["dong"][1]["k"])
		la("bỏ qua dòng còn lại", at.nguon(app)["dem"], {"cho": 0, "nhan": 1, "bo": 1})
		dung("chưa nhận thì không soạn email", isinstance(_loi(at.soan_email, app, ng["dong"][1]["k"]), frappe.ValidationError))
		ban = at.soan_email(app, dong_a["k"])
		la("bản nháp gửi tới email trên trang", ban["toi"], "sales@nk-%s.example.vn" % h)
		dung("bản nháp không lộ giá", "2150000" not in ban["noi_dung"] and "2.150.000" not in ban["noi_dung"])
		dung("email sai dạng bị chặn", isinstance(_loi(at.gui_email, app, dong_a["k"], "sai", ban["tieu_de"], ban["noi_dung"]), frappe.ValidationError))
		r = at.gui_email(app, dong_a["k"], ban["toi"], ban["tieu_de"], ban["noi_dung"])
		la("đã xếp gửi", r.get("da_xep"), 1)
		cm = frappe.get_all("Communication", filters={"reference_doctype": "Supplier", "reference_name": ncc}, fields=["name", "recipients", "subject"])
		la("thư gắn vào nhà cung cấp, đúng người nhận", [(c.recipients, c.subject) for c in cm], [(ban["toi"], ban["tieu_de"])])
		la("gửi lại trong 24 giờ: hỏi trước, chưa gửi", at.gui_email(app, dong_a["k"], ban["toi"], ban["tieu_de"], ban["noi_dung"]).get("hoi_gui_lai"), 1)
		la("vẫn một thư", frappe.db.count("Communication", {"reference_doctype": "Supplier", "reference_name": ncc}), 1)

		# Sửa bằng lời đổi tiêu chí tìm: lưu xong máy tự tìm lại (xếp việc mới).
		y = at.xem_truoc(cau="Chỉ tìm nhà nhập khẩu", name=app, cau_hinh=frappe.as_json(at.mo(app)["cau_hinh"]))
		la("đọc câu sửa cách tìm", y["cau_hinh"].get("tim_ben"), ["nhap_khau"])
		so = len(xep)
		with gia_lap, gia_xep:
			at.luu(cau_hinh=frappe.as_json(y["cau_hinh"]), name=app)
		la("đổi tiêu chí: tự xếp tìm lại", len(xep), so + 1)

		# Codex #862: lưu tiêu chí mới trong lúc lượt trước còn chạy: thay lượt, lượt cũ trả về bị bỏ qua.
		luc_cu = xep[-1]["luc"]
		ch2 = dict(at.mo(app)["cau_hinh"], tim_khu_vuc="ha_noi")

	def ai_loi(ten, ch):
		# Thu mua lưu tiêu chí mới đúng lúc AI của lượt cũ đang chạy, rồi lượt cũ lỗi.
		with _La(tm), gia_lap, gia_xep:
			at.luu(cau_hinh=frappe.as_json(ch2), name=app)
		raise RuntimeError("AI giả lỗi")

	la("lượt cũ lỗi sau khi lượt mới đã xếp: bỏ qua, không ghi lỗi đè lượt mới",
		(at.chay_tim_nguon(app, tm, luc=luc_cu, goi_ai=ai_loi), len(xep) - so,
			frappe.db.get_value("Vagabond Atelier App", app, "nguon_tim_trang_thai")),
		("bo-qua", 2, "dang_tim"))
	la("lượt theo tiêu chí cũ trả về: bỏ qua", at.chay_tim_nguon(app, tm, luc=luc_cu, goi_ai=ai_gia), "bo-qua")

	def ai_them(ten, ch):
		hoi.append((ten, ch.get("tim_khu_vuc")))
		return _j.dumps({"ben": [{"ten": "Nhập khẩu thêm giả %s" % h, "loai": "nhap_khau", "gia": 1990000, "don_vi_gia": "thùng 10 kg",
			"nguon_url": "https://nkt-%s.example.vn/bo" % h}]}, ensure_ascii=False)

	la("lượt thay chạy xong theo tiêu chí mới", (at.chay_tim_nguon(app, tm, luc=xep[-1]["luc"], goi_ai=ai_them), hoi[-1][1]), ("xong", "ha_noi"))
	with _La(tm):
		# Hết lượt tìm nên lưu tiêu chí mới không xếp được lượt thay: lượt đang chạy không được ghi "xong".
		ch3 = dict(at.mo(app)["cau_hinh"], tim_khu_vuc="da_nang")
		with gia_lap, gia_xep:
			at.tim_nguon(app)
		luc3 = xep[-1]["luc"]
		so3 = len(xep)

	def ai_doi(ten, ch):
		# Thu mua lưu tiêu chí mới (một yêu cầu riêng) đúng lúc AI đang chạy, khi đã hết lượt tìm.
		with _La(tm), gia_lap, gia_xep, mock.patch.object(at, "_dem_viec_hom_nay", lambda n, v: 99):
			at.luu(cau_hinh=frappe.as_json(ch3), name=app)
		return ai_them(ten, ch)

	la("tiêu chí đổi giữa lúc tìm mà chưa xếp lại được: báo lỗi, không ghi kết quả cũ",
		(at.chay_tim_nguon(app, tm, luc=luc3, goi_ai=ai_doi), len(xep) - so3,
			"đã đổi" in (frappe.db.get_value("Vagabond Atelier App", app, "nguon_tim_loi") or "")),
		("loi", 0, True))
	with _La(tm):
		ng = at.nguon(app)
		cho = [d for d in ng["dong"] if d["trang_thai"] == "cho"]
		la("còn một dòng chờ duyệt của mặt hàng hiện tại", [d["ten"] for d in cho], ["Nhập khẩu thêm giả %s" % h])
		# Codex #862: đổi mặt hàng (bơ -> mặt hàng khác cùng đơn vị) thì dòng của bơ không lập được báo giá cho mặt hàng mới.
		ma2 = _mon(h + "b")
		sq_truoc = frappe.db.count("Supplier Quotation")
		ch4 = dict(at.mo(app)["cau_hinh"], mat_hang=ma2, mat_hang_ten=frappe.db.get_value("Item", ma2, "item_name"))
		with gia_lap, gia_xep, mock.patch.object(at, "_dem_viec_hom_nay", lambda n, v: 99):
			at.luu(cau_hinh=frappe.as_json(ch4), name=app)
		ng2 = at.nguon(app)
		la("đổi mặt hàng: không còn dòng nào của mặt hàng cũ trên màn", (ng2["dong"], ng2["dem"]), ([], {"cho": 0, "nhan": 0, "bo": 0}))
		ncc2 = _ncc("X" + h)
		dung("Nhận dòng của mặt hàng cũ: chặn", isinstance(_loi(at.nhan_nguon, app, cho[0]["k"], ncc2, "Thùng"), frappe.ValidationError))
		dung("xin báo giá dòng của mặt hàng cũ: chặn", isinstance(_loi(at.soan_email, app, dong_a["k"]), frappe.ValidationError))
		la("không lập báo giá sai mặt hàng", frappe.db.count("Supplier Quotation"), sq_truoc)
	with _La(tm2):
		dung("người khác xem danh sách: chặn", isinstance(_loi(at.nguon, app), frappe.PermissionError))
		dung("người khác nhận: chặn", isinstance(_loi(at.nhan_nguon, app, dong_a["k"], ncc), frappe.PermissionError))
		dung("người khác gửi email: chặn", isinstance(_loi(at.gui_email, app, dong_a["k"], "a@example.invalid", "t", "x" * 30), frappe.PermissionError))
	la("báo giá thật giữ nguyên", frappe.db.count("Supplier Quotation", {"supplier": ["!=", ncc]}), sq_that)


nen.cai_dat_rieng_cho_tep(__name__, "Buying Settings", "Vagabond Atelier Cai Dat")


@ca("v900 bench: chủ app bấm Chia sẻ thì người cùng bộ phận có quyền Thu mua mở, ghim, thấy trong ô App; không sửa, tắt, chia sẻ, tìm nguồn được; khác bộ phận, mất quyền, thôi chia sẻ, chủ đổi bộ phận, app tắt đều bị chặn")
def _chia_se_bo_phan():
	from unittest import mock

	from vagabond import atelier as at
	from vagabond import ghim as gh

	that = frappe.db.count(at.DT_APP)
	h = frappe.generate_hash(length=6)
	ma = _mon(h)
	ten_mon = frappe.db.get_value("Item", ma, "item_name")
	_bao_gia(_ncc("A" + h), ma, 370000, phi=480000)
	tm1 = _nguoi("kiem-900-tm1@example.invalid", ["Purchase User"])
	tm2 = _nguoi("kiem-900-tm2@example.invalid", ["Purchase User"])
	tm3 = _nguoi("kiem-900-tm3@example.invalid", ["Purchase User"])
	kho = _nguoi("kiem-900-kho@example.invalid", ["Stock User"])
	# Bộ phận đọc từ ô Custom Field trên site (bench cài mới chưa có ô): ca đặt bộ phận giả qua một chỗ đọc duy nhất.
	bp = {tm1: "BP kiểm A", tm2: "BP kiểm A", tm3: "BP kiểm B", kho: "BP kiểm A"}
	with mock.patch.object(at, "bo_phan_cua", lambda n: bp.get(n, "")):
		with _La(tm1):
			x = at.xem_truoc(cau="Tạo app so giá %s cho 48 kg, tính cả phí giao" % ten_mon)
			la("câu có chữ Tạo app vẫn đọc đúng mặt hàng", x["cau_hinh"].get("mat_hang"), ma)
			app = at.luu(cau_hinh=frappe.as_json(x["cau_hinh"]))["name"]
			hc = at.hieu_cau("Tạo app so giá %s cho 48 kg" % ten_mon)
			la("hiểu câu: xin tạo app, tạo được, bỏ chữ Tạo app", (hc["tao_app"], hc["duoc"], hc["cau"].startswith("So giá")), (True, True, True))
			la("trang chủ: người Thu mua có ô App", gh.lay()["atelier_tao"], True)
			la("chưa chia sẻ: ô App của tôi có app, chưa chia sẻ", [(r["name"], r["chia_se"], r["cua_toi"]) for r in at.ds_app()["cua_toi"]],
				[(app, False, True)])
		with _La(tm2):
			dung("chưa chia sẻ: đồng nghiệp mở bị chặn", isinstance(_loi(at.mo, app), frappe.PermissionError))
			la("chưa chia sẻ: ô App của bộ phận rỗng", at.ds_app()["bo_phan_ds"], [])
		with _La(tm1):
			r = at.chia_se(app, 1)
			la("chủ app bấm Chia sẻ", (r["chia_se"], r["bo_phan"]), (True, "BP kiểm A"))
			la("bấm lại không ghi thêm nhật ký", (at.chia_se(app, 1)["chia_se"], frappe.db.count(at.DT_NK, {"app": app, "viec": "Chia sẻ"})), (True, 1))
		with _La(tm2):
			m = at.mo(app)
			la("đồng nghiệp cùng bộ phận mở được, chỉ xem", (m["cua_toi"], m["chia_se"], bool(m["chu_ten"]), m["nguon"], m["ket_qua"]["tot_nhat"]["tong"]),
				(False, True, True, None, 18240000.0))
			ds = at.ds_app()
			la("ô App của bộ phận có app, ghi người tạo", [(r["name"], r["cua_toi"], bool(r["chu_ten"])) for r in ds["bo_phan_ds"]], [(app, False, True)])
			la("ô App của tôi không lẫn app của người khác", ds["cua_toi"], [])
			la("ghim được app bộ phận, không kèm cảnh báo của chủ", at.o_ghim(["AT:" + app]), {"AT:" + app: {"ten": m["ten"], "loai": "so_gia", "canh_bao": "", "chung": 1}})
			for ten, ham, k in (("sửa", at.luu, {"cau_hinh": frappe.as_json(m["cau_hinh"]), "name": app}), ("tắt", at.tat, {"name": app}),
					("chia sẻ", at.chia_se, {"name": app, "bat": 0}), ("tìm nguồn", at.tim_nguon, {"name": app}),
					("xem nguồn", at.nguon, {"name": app}), ("sửa bằng lời", at.xem_truoc, {"cau": "Đổi thành 60 kg", "name": app})):
				dung("đồng nghiệp " + ten + ": chặn quyền", isinstance(_loi(ham, **k), frappe.PermissionError))
		with _La(tm3):
			dung("khác bộ phận: mở bị chặn", isinstance(_loi(at.mo, app), frappe.PermissionError))
			la("khác bộ phận: ô App không có", at.ds_app()["bo_phan_ds"], [])
			la("khác bộ phận: ô ghim không có", at.o_ghim(["AT:" + app]), {})
		with _La(kho):
			dung("cùng bộ phận nhưng không có quyền Thu mua: mở bị chặn", isinstance(_loi(at.mo, app), frappe.PermissionError))
			la("không quyền Thu mua: ô ghim không có", at.o_ghim(["AT:" + app]), {})
			hk = at.hieu_cau("So giá bơ cho 48 kg")
			la("v941 không quyền Thu mua: trợ lý mở App AI", (hk["tao_app"], hk["duoc"], hk["loai"]), (True, True, "app_ai"))
			la("v941 không quyền Thu mua: vẫn có nút tạo app", gh.lay()["atelier_tao"], True)
		bp[tm1] = "BP kiểm C"
		with _La(tm2):
			dung("chủ app đổi bộ phận: đồng nghiệp cũ bị chặn (đọc bộ phận lúc mở)", isinstance(_loi(at.mo, app), frappe.PermissionError))
		bp[tm1] = "BP kiểm A"
		with _La(tm1):
			la("thôi chia sẻ", at.chia_se(app, 0)["chia_se"], False)
		with _La(tm2):
			dung("thôi chia sẻ: đồng nghiệp bị chặn", isinstance(_loi(at.mo, app), frappe.PermissionError))
			la("thôi chia sẻ: ô ghim bỏ", at.o_ghim(["AT:" + app]), {})
		bp[tm1] = ""
		with _La(tm1):
			loi = _loi(at.chia_se, app, 1)
			dung("chủ app chưa có bộ phận: không chia sẻ được, nói rõ", isinstance(loi, frappe.ValidationError) and "bộ phận" in str(loi))
		bp[tm1] = "BP kiểm A"
		with _La(tm1):
			at.chia_se(app, 1)
			at.tat(app)
		with _La(tm2):
			dung("app đã tắt: đồng nghiệp mở bị chặn", isinstance(_loi(at.mo, app), frappe.PermissionError))
			la("app đã tắt: không còn trong ô App, ô ghim", (at.ds_app()["bo_phan_ds"], at.o_ghim(["AT:" + app])), ([], {}))
	dung("nhật ký có chia sẻ và thôi chia sẻ", frappe.db.exists(at.DT_NK, {"app": app, "viec": "Thôi chia sẻ"}))
	la("app thật giữ nguyên", frappe.db.count(at.DT_APP, {"name": ["!=", app]}), that)

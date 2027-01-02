"""v929 In giấy cho bếp: ca tích hợp THẬT trên ERPNext (chỉ đọc, không ghi sổ, không ghi kho).

Tầng khung chốt phép dựng HTML. Tầng này hỏi điều bản giả không trả lời được: câu SQL đọc
danh mục nguyên liệu (Item Group lft/rgt, BOM Item, Purchase Invoice/Receipt) và đọc BOM
thật có chạy trên ERPNext không; mã BTP thử có công thức mặc định thì lên danh mục, phiếu
in sẵn mang đúng dòng, tên đủ khi trùng tên gọn và ghi chú dòng (custom_note).
Mã, tên là dữ liệu GIẢ của ca; mọi bản ghi ca tạo được dọn qua nen._DA_TAO.
"""

import json
import random
import uuid

import frappe

from vagabond import giay_bep
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import _uom, vao_nhom_nl
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu, _nhom_hang


def _ma_btp():
	"""Mã BTPB 5 số chưa có trên site thử (dạng đúng luật la_btp_can)."""
	for _ in range(50):
		ma = "BTPB%05d" % random.randint(90000, 99999)
		if not frappe.db.exists("Item", ma):
			return ma
	raise AssertionError("không tìm được mã BTPB trống cho ca")


def _btp(ma, ten):
	it = frappe.new_doc("Item")
	it.item_code = ma
	it.item_name = ten
	it.item_group = _nhom_hang()
	it.stock_uom = _uom("Gram")
	it.is_stock_item = 1
	it.include_item_in_manufacturing = 1
	it.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item", it.name))
	return it.name


@ca("v929 In giấy cho bếp trên ERPNext thật: danh mục BTP, danh mục nguyên liệu, phiếu cân mẻ in sẵn đọc đúng BOM")
def _in_giay():
	tag = uuid.uuid4().hex[:4].upper()
	nvl = [_mon_thu("KT929-BOT1-" + tag), _mon_thu("KT929-BOT2-" + tag), _mon_thu("KT929-TRUNG-" + tag)]
	ten = ["Bột thử %s, Bao 25 kg, Hãng X" % tag, "Bột thử %s, Bao 1 kg, Hãng Y" % tag, "Trứng thử %s" % tag]
	for m, t in zip(nvl, ten):
		frappe.db.set_value("Item", m, {"item_name": t, "valuation_rate": 100}, update_modified=False)
	vao_nhom_nl(*nvl)
	ma = _btp(_ma_btp(), "BTP Cốt thử " + tag)
	co_note = frappe.get_meta("BOM Item").has_field("custom_note")
	dong = [{"item_code": m, "qty": q, "uom": frappe.db.get_value("Item", m, "stock_uom")} for m, q in zip(nvl, (300, 100, 2))]
	if co_note:
		dong[2]["custom_note"] = "chỉ lấy lòng trắng"
	b = frappe.get_doc({"doctype": "BOM", "item": ma, "company": cong_ty(), "quantity": 400, "is_active": 1,
		"is_default": 1, "rm_cost_as_per": "Valuation Rate", "items": dong})
	b.insert(); nen._DA_TAO.append(("BOM", b.name)); b.submit()

	ds = giay_bep.danh_sach_btp()["ds"]
	dung("BTP thử có trong ô chọn", any(d["ma"] == ma and d["ten"] == "Cốt thử " + tag for d in ds))
	h = giay_bep.tep_in("danh_muc")["html"]
	dung("danh mục BTP có mã thử", ">%s<" % ma in h)
	h = giay_bep.tep_in("danh_muc_nvl")["html"]
	dung("danh mục nguyên liệu có nguyên liệu trong công thức mặc định", all(">%s<" % m in h for m in nvl))
	# v1092: mã theo hãng đã gom thì tờ in chỉ còn mã chung, kể cả khi mã chung chưa nằm trong công thức nào.
	chung = _mon_thu("KT929-CHUNG-" + tag)
	frappe.db.set_value("Item", chung, "item_name", "Bột chung thử " + tag, update_modified=False)
	for m in nvl[:2]:
		frappe.db.set_value("Item", m, "vgb_ma_chung", chung, update_modified=False)
	h = giay_bep.tep_in("danh_muc_nvl")["html"]
	la("hai mã theo hãng gom về một dòng mã chung", (h.count(">%s<" % chung), [m for m in nvl if ">%s<" % m in h]), (1, [nvl[2]]))
	for m in nvl[:2]:
		frappe.db.set_value("Item", m, "vgb_ma_chung", None, update_modified=False)
	r = giay_bep.tep_in("can_me_in_san", ma=json.dumps([ma]), so_to=2)
	la("2 tờ", (r["so_to"], r["html"].count('<div class="trang">')), (2, 2))
	dung("hai bột trùng tên gọn in tên đủ", ">%s<" % ten[0] in r["html"] and ">%s<" % ten[1] in r["html"])
	# Mã thử theo đơn vị kho của bench (không phải Gram) thì số in kèm đơn vị: "300 cái".
	dung("số công thức đúng", '<td class="cu">300' in r["html"] and '<td class="cu">100' in r["html"])
	la("v1048 mỗi tờ có số mẻ ra của công thức trong ô ★", r["html"].count("Công thức một mẻ: <b>400 gram</b>"), 2)
	if co_note:
		dung("ghi chú dòng công thức in sẵn", "chỉ lấy lòng trắng" in r["html"])
	for loai in ("so_lenh", "so_kho", "xuat_event", "can_me"):
		dung(loai + " trả HTML có lệnh in", "window.print()" in giay_bep.tep_in(loai)["html"])
	for sai, kw in (("loai_la", {}), ("can_me_in_san", {"ma": "[]"}), ("can_me_in_san", {"ma": json.dumps([ma]), "so_to": 8}),
			("can_me_in_san", {"ma": json.dumps(["BTPB00000X"])})):
		try:
			giay_bep.tep_in(sai, **kw)
			dung("%s %s phải bị chặn" % (sai, kw), False)
		except frappe.ValidationError:
			pass


@ca("v1036 phiếu cân mẻ thành phẩm trên ERPNext thật: chọn được bánh, mở bánh khuôn hai tầng đúng lượng, món ngưng và nguyên liệu bị chặn")
def _in_thanh_pham():
	tag = uuid.uuid4().hex[:4].upper()

	def _bom(ma, sl, dong):
		b = frappe.get_doc({"doctype": "BOM", "item": ma, "company": cong_ty(), "quantity": sl, "is_active": 1, "is_default": 1,
			"rm_cost_as_per": "Valuation Rate", "items": [{"item_code": m, "qty": q, "uom": frappe.db.get_value("Item", m, "stock_uom")} for m, q in dong]})
		b.insert(); nen._DA_TAO.append(("BOM", b.name)); b.submit()
		return b

	nvl = _mon_thu("KT1036-NVL-" + tag)
	frappe.db.set_value("Item", nvl, {"item_name": "Dâu thử " + tag, "valuation_rate": 100}, update_modified=False)
	vao_nhom_nl(nvl)
	kem = _btp(_ma_btp(), "Cream %s, kem thử" % tag)
	khuon = _btp(_ma_btp(), "Cake %s, bánh khuôn thử" % tag)
	frappe.db.set_value("Item", khuon, "stock_uom", frappe.db.get_value("Item", _mon_thu("KT1036-CAI-" + tag), "stock_uom"), update_modified=False)
	frappe.clear_document_cache("Item", khuon)
	banh = _mon_thu("KT1036-BANH-" + tag)
	frappe.db.set_value("Item", banh, "item_name", "Bánh thử " + tag, update_modified=False)
	dung("đơn vị thử của bánh khuôn là đơn vị đếm", giay_bep.la_dem_cai(frappe.db.get_value("Item", khuon, "stock_uom")))
	_bom(kem, 400, [(nvl, 300)])
	_bom(khuon, 2, [(kem, 500)])
	b = _bom(banh, 1, [(khuon, 1), (nvl, 30)])

	ds = [d["ma"] for d in giay_bep.danh_sach_thanh_pham()["ds"]]
	dung("bánh thử trong ô chọn thành phẩm", banh in ds)
	dung("bán thành phẩm không lẫn vào ô thành phẩm", kem not in ds and khuon not in ds)
	dm = giay_bep.tep_in("danh_muc_tp")["html"]
	dung("danh mục thành phẩm có bánh, không có BTP", ">%s<" % banh in dm and ">%s<" % kem not in dm)
	r = giay_bep.tep_in("can_me_in_san", ma=json.dumps([banh, kem]), so_to=2)
	la("hai món hai tờ, hai tờ thành phẩm", (r["so_to"], r["html"].count('<div class="trang'), r["html"].count('<div class="trang tp">')), (4, 4, 2))
	h = giay_bep.tep_in("can_me_in_san", ma=json.dumps([banh]))["html"]
	dung("mở bánh khuôn: một cái cần 250 gram kem", '<td class="cu">250 gram</td>' in h and h.count('<tr class="cum">') == 1)
	dung("kem tính bằng gram giữ một dòng, không mở tiếp ra 300", '<td class="cu">300' not in h)
	dung("ghi đúng bản công thức", b.name in h)
	for sai in (nvl, khuon):
		try:
			giay_bep.tep_in("can_me_in_san", ma=json.dumps([sai]))
			dung("%s phải bị chặn" % sai, False)
		except frappe.ValidationError:
			pass
	frappe.db.set_value("Item", banh, "disabled", 1, update_modified=False)
	try:
		giay_bep.tep_in("can_me_in_san", ma=json.dumps([banh]))
		dung("bánh ngưng phải bị chặn", False)
	except frappe.ValidationError:
		pass


@ca("v929 phiếu máy soạn từ Yêu cầu sản xuất trên ERPNext thật: cộng món hai phiếu đã gửi, bỏ phiếu nháp, bung BOM ra BTP, món không công thức")
def _ycsx():
	from vagabond.khung.kiem_that.thu_tra_thieu_639 import _kho, _luu

	ct = cong_ty()
	tag = uuid.uuid4().hex[:4].upper()
	# Ngày riêng của ca, xa mọi phiếu thật, để chỉ đọc phiếu của ca.
	ngay = "2097-%02d-%02d" % (random.randint(1, 12), random.randint(1, 28))
	nvl = _mon_thu("KT929Y-NVL-" + tag)
	vao_nhom_nl(nvl)
	btp = _btp(_ma_btp(), "BTP Kem thử " + tag)
	b = frappe.get_doc({"doctype": "BOM", "item": btp, "company": ct, "quantity": 400, "is_active": 1, "is_default": 1,
		"rm_cost_as_per": "Valuation Rate", "items": [{"item_code": nvl, "qty": 300, "uom": frappe.db.get_value("Item", nvl, "stock_uom")}]})
	b.insert(); nen._DA_TAO.append(("BOM", b.name)); b.submit()
	mon = _mon_thu("KT929Y-MON-" + tag)
	mon_trong = _mon_thu("KT929Y-MOI-" + tag)
	frappe.db.set_value("Item", mon_trong, "item_name", "Bánh thử chưa công thức " + tag, update_modified=False)
	# Dòng công thức ghi theo Kg (0,15 kg) trong khi đơn vị kho của BTP là Gram: máy phải quy về 150 g (Codex #909).
	it = frappe.get_doc("Item", btp)
	it.append("uoms", {"uom": _uom("Kg"), "conversion_factor": 1000})
	it.save(ignore_permissions=True)
	bm = frappe.get_doc({"doctype": "BOM", "item": mon, "company": ct, "quantity": 1, "is_active": 1, "is_default": 1,
		"rm_cost_as_per": "Valuation Rate", "items": [{"item_code": btp, "qty": 0.15, "uom": _uom("Kg")}]})
	bm.insert(); nen._DA_TAO.append(("BOM", bm.name)); bm.submit()
	la("dòng Kg đã quy 150 g", float(bm.items[0].stock_qty), 150.0)
	kho = _kho(ct, "YC")

	def _mr(dong, gui=True):
		mr = frappe.get_doc(dict(doctype="Material Request", material_request_type="Manufacture", company=ct,
			transaction_date=frappe.utils.today(), schedule_date=ngay, set_warehouse=kho,
			items=[dict(item_code=m, qty=q, warehouse=kho, schedule_date=ngay) for m, q in dong]))
		_luu(mr)
		if gui:
			mr.submit()
		return mr

	_mr([(mon, 4), (mon_trong, 2)])
	_mr([(mon, 4), (btp, 1000)])
	_mr([(mon, 100)], gui=False)
	t = giay_bep.tom_tat_ycsx(ngay)
	la("tóm tắt: 2 phiếu đã gửi, 2 món, 1 BTP chắc làm, 1 món chưa công thức, 1 tờ trống",
		(t["so_phieu"], t["so_mon"], t["chac"], t["nho"], t["khong"], t["trong"]), (2, 3, 1, 0, 1, 1))
	la("tóm tắt có tên món chưa công thức", t["khong_mon"], [{"ten": "Bánh thử chưa công thức " + tag, "anh": ""}])
	h = giay_bep.tep_ycsx(ngay, "danh_sach")["html"]
	dung("danh sách có BTP thử", ">%s<" % btp in h)
	dung("cần 8 x 0,15 kg = 1.200 g (quy về đơn vị kho) + 1.000 g đặt thẳng BTP (Codex #919), không cộng phiếu nháp",
		'<td class="s">2.200</td>' in h)
	dung("món chưa công thức có tên", "Bánh thử chưa công thức " + tag in h)
	r = giay_bep.tep_ycsx(ngay, "chac")
	la("phiếu chắc làm 1 tờ", (r["so_to"], r["html"].count('<div class="trang">')), (1, 1))
	dung("phiếu in sẵn đúng công thức BTP", '<td class="cu">300' in r["html"])
	la("phiếu trống 1 tờ", giay_bep.tep_ycsx(ngay, "trong")["so_to"], 1)
	# v942: màn có danh sách để chọn; in món đã chọn kèm tờ trống một lần.
	la("tóm tắt có danh sách chọn", [(x["ma"], x["can"], x["chac"]) for x in t["ds"]], [(btp, 2200, 1)])
	dung("dòng chọn có ô ảnh món (Item.image, Codex #921)", "anh" in t["ds"][0])
	dung("danh sách bán thành phẩm có ô ảnh", all("anh" in x for x in giay_bep.danh_sach_btp()["ds"]))
	dung("tờ tồn có ô Tồn trong tủ", "Tồn trong tủ (gram)" in h)
	r2 = giay_bep.tep_can_me_chon(json.dumps([btp]), 2)
	# v1036: bánh trên phiếu hiện để chọn (không tính phiếu nháp), món chưa công thức thì không; in chung với BTP.
	la("thành phẩm trên phiếu", [(x["ma"], x["can"], x["dvt"]) for x in t["tp"]], [(mon, 8.0, giay_bep.don_vi_in(frappe.db.get_value("Item", mon, "stock_uom")))])
	# Sổ lệnh có sẵn: cả món chưa có công thức, không có BTP, không cộng phiếu nháp.
	la("Sổ lệnh đếm mọi thành phẩm trên phiếu", t["lenh"], 2)
	sl = giay_bep.tep_ycsx(ngay, "so_lenh")
	la("số tờ in bằng số tờ màn báo", (sl["so_to"], sl["html"].count('<div class="to">')), (t["lenh_to"], t["lenh_to"]))
	dung("có hai bánh, không có BTP", ">%s<" % mon in sl["html"] and ">%s<" % mon_trong in sl["html"] and btp not in sl["html"])
	dung("Yêu cầu là 8, có nơi nhận", '<td class="">8<span' in sl["html"] and ("<small>Cho " in sl["html"] or 'class="yc"' in sl["html"]))
	la("so với giấy dùng cùng số", {x["ma"]: x["can"] for x in giay_bep.yeu_cau_banh(ngay)}.get(mon), 8.0)
	dung("phiếu thành phẩm in số phiếu cần", "cần 8</span>" in giay_bep.tep_can_me_chon(json.dumps([mon]), 0, ngay)["html"])
	if frappe.get_meta("Item").has_field("custom_bep_phu_trach"):
		frappe.db.set_value("Item", mon, "custom_bep_phu_trach", "Bếp Pastry", update_modified=False)
		dung("món khai Bếp Pastry vào tờ Bếp Pastry", "<div>Bếp Pastry</div>" in giay_bep.tep_ycsx(ngay, "so_lenh")["html"])
	# v1095 bộ theo bánh: bánh và bán thành phẩm đặt thẳng đều có dòng; lượng khớp Sổ kho máy soạn.
	la("danh sách bộ theo bánh", sorted((x["ma"], x["cac_ma"]) for x in t["bo"]), sorted([(btp, [btp]), (mon, [mon])]))
	bo = giay_bep.soan_bo(*giay_bep._du_lieu_bo(giay_bep._ycsx(ngay)))
	la("hai nơi cùng dùng thì một mục Dùng chung, đủ 2.200 g như Sổ kho", [(k["ma"], round(k["can"], 3), len(k["cho"])) for x in bo for k in x["khoi"]], [(btp, 2200.0, 2)])
	frappe.db.set_value("Item", mon, "image", "/files/anh-gia-929.jpg", update_modified=False)
	la("ảnh món ở góc mỗi tờ của bánh và phiếu thành phẩm", [h["html"].count('src="/files/anh-gia-929.jpg"') for h in (
		giay_bep.tep_bo_banh(ngay, json.dumps([mon])), giay_bep.tep_can_me_chon(json.dumps([btp, mon]), 1))],
		[giay_bep.tep_bo_banh(ngay, json.dumps([mon]))["so_to"], 1])
	rb = giay_bep.tep_bo_banh(ngay, json.dumps([mon]))
	dung("chỉ in bánh: cần 1.200 g, dòng ráp ghi theo Kg", "Phiếu này cần: 1.200 gram (3 mẻ)" in rb["html"] and "0,15 kg" in rb["html"])
	dung("tờ ráp chỉ in cho 1 cái, không in lượng nhân sẵn 1,2 kg (anh Việt 27/12/2026)", "Phiếu yêu cầu: 8 cái" in rb["html"] and "1,2 kg" not in rb["html"])
	la("số tờ khớp giấy", rb["so_to"], rb["html"].count('<div class="to">'))
	if frappe.get_meta("Item").has_field("custom_bep_phu_trach"):
		frappe.db.set_value("Item", btp, "custom_bep_phu_trach", "Bếp Baker", update_modified=False)
		hb = giay_bep.tep_bo_banh(ngay, json.dumps([mon]), "Bếp Baker")["html"]
		dung("phần Bếp Baker của bánh Bếp Pastry nằm ở xấp Baker", btp in hb and "PHẦN BẾP BAKER LÀM CHO BÁNH" in hb and "Ráp bánh" not in hb)
	for sai in ((ngay, "[]"), (ngay, json.dumps([mon_trong])), ("2096-01-01", json.dumps([mon])), (ngay, json.dumps([mon]), "Bếp không có")):
		try:
			giay_bep.tep_bo_banh(*sai)
			dung("in bộ %s phải bị chặn" % (sai,), False)
		except frappe.ValidationError:
			pass
	r3 = giay_bep.tep_can_me_chon(json.dumps([btp, mon]), 1)
	la("in chung BTP, thành phẩm, tờ trống", (r3["so_to"], r3["html"].count('<div class="trang tp">')), (3, 1))
	la("in món chọn + 2 tờ trống", (r2["so_to"], r2["html"].count('<div class="trang">'), r2["html"].count("page-break-before:always")), (3, 1, 2))
	la("chỉ tờ trống", giay_bep.tep_can_me_chon("[]", 4)["so_to"], 4)
	for sai in (("[]", 0), (json.dumps([btp]), 31), (json.dumps(["BTPB99999999"]), 0)):
		try:
			giay_bep.tep_can_me_chon(*sai)
			dung("in chọn %s phải bị chặn" % (sai,), False)
		except frappe.ValidationError:
			pass
	for sai in ((ngay, "nho"), (ngay, "la"), ("2096-01-01", "so_lenh"), ("khong-phai-ngay", "danh_sach")):
		try:
			giay_bep.tep_ycsx(*sai)
			dung("%s phải bị chặn" % (sai,), False)
		except frappe.ValidationError:
			pass
	t0 = giay_bep.tom_tat_ycsx("2096-01-01")
	la("ngày không có phiếu", (t0["so_phieu"], t0["so_mon"], t0["chac"]), (0, 0, 0))


@ca("v989 Tờ Hướng dẫn chế biến: in từ BOM thật, nạp theo mẻ lớn, nhập từ tờ giấy KHÔNG đổi hạn trên Món tới khi soát")
def _to_huong_dan():
	from vagabond import an_toan_mon as at
	from vagabond import huong_dan_che_bien as hd

	dung("ô chờ soát có trên doctype", bool(frappe.get_meta(hd.DT).has_field(hd.O_GIAY)))
	tag = uuid.uuid4().hex[:4].upper()
	a, c = _mon_thu("KT989-A-" + tag), _mon_thu("KT989-B-" + tag)
	vao_nhom_nl(a, c)
	for m in (a, c):
		frappe.db.set_value("Item", m, "valuation_rate", 100, update_modified=False)
	ma = _btp(_ma_btp(), "BTP Mousse thử " + tag)
	dv = frappe.db.get_value("Item", a, "stock_uom")
	b = frappe.get_doc({"doctype": "BOM", "item": ma, "company": cong_ty(), "quantity": 400, "is_active": 1, "is_default": 1,
		"rm_cost_as_per": "Valuation Rate", "items": [{"item_code": a, "qty": 300, "uom": dv}, {"item_code": c, "qty": 100, "uom": dv}]})
	b.insert(); nen._DA_TAO.append(("BOM", b.name)); b.submit()

	ds = {x["ma"]: x for x in giay_bep.danh_sach_mon_huong_dan()["ds"]}
	la("món chưa có hướng dẫn", ds[ma]["trang_thai"], "")
	r = giay_bep.tep_in("huong_dan", json.dumps([ma]))
	dung("tờ in mang mã, số công thức", ma in r["html"] and b.name in r["html"] and r["so_to"] == 1)

	ten_moi = "Nguyên liệu đổi tên " + tag
	frappe.db.set_value("Item", a, "item_name", ten_moi, update_modified=False)
	frappe.clear_document_cache("BOM", b.name)
	dung("đổi tên món thì tờ hướng dẫn in tên mới", ten_moi in giay_bep.tep_in("huong_dan", json.dumps([ma]))["html"])
	la("phiếu cân mẻ cũng lấy tên mới", giay_bep._dong_cua(frappe.get_doc("BOM", b.name))[0]["ten"], ten_moi)
	dung("tên lưu trong công thức giữ nguyên", frappe.db.get_value("BOM Item", {"parent": b.name, "item_code": a}, "item_name") != ten_moi)

	n = hd.nap_cong_thuc(ma, 1600, "Gram")
	la("mẻ 1600 trên công thức 400 là 4 lần", [x["so_luong"] for x in n["dong"]], [1200.0, 400.0])
	try:
		hd.nap_cong_thuc(ma, 10, "Cái")
		dung("gram với cái phải báo", False)
	except frappe.ValidationError:
		dung("gram với cái phải báo", True)

	if not at._co_o(at.O_AN_TOAN):
		dung("ô an toàn trên Món đã dựng sau cập nhật", False)
		return
	at.ghi_mon(ma, {"moc": "ra_lo", "bao_quan": "dong", "chang": {"chinh": 72}})
	o_mon = [at.O_AN_TOAN] + [o for o in (at.O_GIO, at.O_BQ_CU) if at._co_o(o)]
	truoc = frappe.db.get_value("Item", ma, o_mon, as_dict=True)
	k = [{"so": 1, "can": 1200}, {"so": 2, "can": 400}]
	to = {"bom": b.name, "nguoi_ghi": "Bếp A", "bep_truong": "Bếp B", "me": {"lay_ra": 1600, "bo_di": 0, "dung_duoc": 1600},
		"nguyen_lieu": k, "moc": "hoan_thien", "bao_quan": "mat",
		"chang": dict({x["ma"]: 0 for x in at.danh_muc()["chang"]}, chinh={"gio": 48, "ngay": 2, "le": 0}),
		"dung": "khong", "khach": "khong", "vet": "khong", "an_kieng": "khong", "ra_dong": "khong", "cap_dong_lai": False,
		"buoc": [{"cho_vao": [1, 2], "lam": "Trộn", "phut": 5, "do": "-", "xong": "mịn"}],
		"tg": {"chuan_bi": 5, "lam": 5, "nghi": 0}, "dung_cu": "-", "do": {}, "nhin": [{"xem": "Bề mặt", "dat": "mịn, bóng"}], "xu_ly": ["Làm lại"]}
	thieu = hd.nhap_tu_giay(ma, json.dumps(dict(to, bao_quan=None)), 1)
	dung("tờ thiếu ô thì không tạo bản", bool(thieu["thieu"]) and not frappe.db.exists(hd.DT, {"ma_mon": ma}))
	kq = hd.nhap_tu_giay(ma, json.dumps(to), 1)
	la("tờ đủ ô", kq["thieu"], [])
	ten = frappe.db.get_value(hd.DT, {"ma_mon": ma})
	la("có bản Nháp", frappe.db.get_value(hd.DT, ten, "trang_thai"), "Nháp")
	la("Món giữ nguyên sau khi nhập tờ giấy", frappe.db.get_value("Item", ma, o_mon, as_dict=True), truoc)
	ct = hd.chi_tiet(ma_mon=ma)
	la("màn thấy số trên giấy", (ct["an_toan"]["tt"]["chang"]["chinh"], ct["an_toan"]["tt"]["bao_quan"]), (48, "mat"))
	dung("màn báo chờ soát", bool(ct["cho_soat"]))
	gui = {k2: ct.get(k2) for k2 in ("name", "ma_mon", "trang_thai", "me_chuan", "dvt_me", "bom_soan_theo", "dinh_luong", "buoc", "tieu_chi")}
	gui["an_toan"] = ct["an_toan"]["tt"]
	try:
		hd.luu(json.dumps(gui, default=str))
		dung("lưu khi chưa soát phải bị chặn", False)
	except frappe.ValidationError:
		dung("lưu khi chưa soát phải bị chặn", True)
	la("bị chặn thì Món vẫn nguyên", frappe.db.get_value("Item", ma, o_mon, as_dict=True), truoc)
	d = frappe.get_doc(hd.DT, ten)
	d.trang_thai = "Đang dùng"
	try:
		d.save(ignore_permissions=True)
		dung("đổi Đang dùng ngoài màn cũng bị chặn", False)
	except frappe.ValidationError:
		dung("đổi Đang dùng ngoài màn cũng bị chặn", True)
	hd.luu(json.dumps(dict(gui, da_soat_giay=1), default=str))
	sau = at.doc_mon(ma)["tt"]
	la("soát rồi mới lên Món", (sau["moc"], sau["bao_quan"]), ("hoan_thien", "mat"))
	# Ô giờ của tem do site tạo trên Desk; bench cài mới có thể chưa có (như ca v928).
	if at._co_o(at.O_GIO):
		la("ô giờ của tem", frappe.db.get_value("Item", ma, at.O_GIO), 48)
	la("hết chờ soát", hd.chi_tiet(ma_mon=ma)["cho_soat"], None)
	try:
		hd.nhap_tu_giay(ma, json.dumps(to), 1)
		dung("không ghi đè bản đã có nội dung", False)
	except frappe.ValidationError:
		dung("không ghi đè bản đã có nội dung", True)

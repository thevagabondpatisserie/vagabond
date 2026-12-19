"""v914: đợt Món mới trong Tặng quà khách VIP, Sales nhắn khách qua Zalo cá nhân của tiệm, trên ERPNext thật.

Chốt trên doctype thật: ô Dịp nhận Món mới (đồng bộ cấu trúc đã chạy), một ngày lập hai đợt Món mới không bị
chặn trùng mã, `danh_sach` trả dịp của đợt, `tin_zalo` soạn câu đúng xưng hô nhóm và CHỈ dùng số của chính
khách (không dùng số người nhận thay), không đổi trạng thái phiếu. Không chạm sổ cái, kho, tiền.

Chạy trong điểm lưu của nen.py. Nhóm, đợt, phiếu đều tạo riêng cho ca, tên và số giả; món chỉ đọc từ danh
mục. Có phép kiểm phiếu thật ngoài đợt thử giữ nguyên.
"""

import frappe
from frappe.utils import random_string

from vagabond import tang_qua
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _mot, ca, la


@ca("v914: đợt Món mới mở hai lần một ngày; tin Zalo đúng xưng hô nhóm, chỉ số của chính khách, không đổi trạng thái")
def _mon_moi():
	that = lambda: frappe.get_all("Vagabond Tang Qua VIP", filters={"ten_khach": ["not like", "Khách Giả V914%"]},
		fields=["name", "modified", "tt_lien_he"], order_by="name asc", limit_page_length=0)
	truoc = that()

	mon = _mot("Item", {"is_sales_item": 1, "disabled": 0, "is_fixed_asset": 0})
	if not mon:
		frappe.throw("Cần một món bán để dựng phiếu thử v914.")
	nhom = frappe.get_doc({"doctype": "Vagabond Nhom Khach VIP", "ten_nhom": "Nhóm giả V914 " + random_string(5),
		"xung_ho": "Cô", "con_dung": 1})
	nhom.insert(ignore_permissions=True)
	nen._DA_TAO.append((nhom.doctype, nhom.name))

	d1 = tang_qua.luu_dot(du_lieu={"dip": "Mon moi", "ten_dot": "Món mới giả V914"})
	d2 = tang_qua.luu_dot(du_lieu={"dip": "Mon moi", "ten_dot": "Món mới giả V914 lần hai"})
	for d in (d1, d2):
		nen._DA_TAO.append(("Vagabond Dot Tang Qua", d["ma"]))
	la("hai đợt Món mới cùng ngày, mã khác nhau, dịp Món mới",
		(d1["ma"] != d2["ma"], d1["ma"].startswith("MONMOI-"), d2["ma"] == d1["ma"] + "-2",
			frappe.db.get_value("Vagabond Dot Tang Qua", d1["ma"], "dip")),
		(True, True, True, "Mon moi"))

	p = frappe.new_doc("Vagabond Tang Qua VIP")
	p.dot = d1["ma"]
	p.phan_loai = nhom.name
	p.ten_khach = "Khách Giả V914"
	p.bo_phan_lam = "Sales"
	p.tt_tang = "Chua tang"
	p.tt_lien_he = "Chua lien he"
	p.sdt_khach_tho = "0900000914"
	p.sdt_nhan_tho = "0900000999"
	p.append("mon", {"mon": mon, "so_luong": 1})
	p.insert(ignore_permissions=True)
	nen._DA_TAO.append((p.doctype, p.name))
	moc = frappe.db.get_value(p.doctype, p.name, "modified")

	ds = tang_qua.danh_sach(dot=d1["ma"])
	la("danh sách trả dịp của đợt để app đổi nút", ((ds.get("dot") or {}).get("dip"), len(ds["ds"])), ("Mon moi", 1))

	t = tang_qua.tin_zalo(ma=p.name)
	ten_mon = frappe.db.get_value("Item", mon, "item_name") or mon
	anh = frappe.db.get_value("Item", mon, "image") or ""
	la("chỉ số của chính khách, link mở đúng khung chat", (t["sdt"], t["link"]),
		("0900000914", "https://zalo.me/0900000914"))
	la("không lộ số người nhận thay", "0900000999" in str(t), False)
	la("câu chào xưng hô theo nhóm, có tên khách và tên món",
		(t["chu"].split("\n")[0] == tang_qua.CAU_MON_MOI_MAU.split("\n")[0] % "Cô Khách Giả V914",
			ten_mon in t["chu"] or mon in t["chu"]), (True, True))
	la("ảnh món đúng danh mục", [a["url"] for a in t["anh"]], [anh] if anh else [])
	la("chỉ đọc: phiếu không đổi trạng thái, không đổi mốc sửa",
		frappe.db.get_value(p.doctype, p.name, ["tt_lien_he", "modified"]), ("Chua lien he", moc))

	r1 = tang_qua.da_nhan_zalo(ma=p.name)
	la("Đã nhắn xong: Chưa liên hệ thành Đã liên hệ", (r1["da_doi"], frappe.db.get_value(p.doctype, p.name, "tt_lien_he")), (1, "Da lien he"))
	tang_qua.doi_trang_thai(p.name, "lien_he", "Khach xac nhan")
	r2 = tang_qua.da_nhan_zalo(ma=p.name)
	la("bấm lại khi khách đã xác nhận: không lùi trạng thái", (r2["da_doi"], frappe.db.get_value(p.doctype, p.name, "tt_lien_he")),
		(0, "Khach xac nhan"))

	# Codex #875 P1: khách đồng ý mua là đơn bán. Ba đường của đơn tặng đều phải từ chối phiếu đợt Món mới,
	# để không đường nào gạt công nợ phải thu của khách mua sang chi phí biếu tặng.
	from vagabond import qua_tang_hoa_don, tang_qua_don
	try:
		tang_qua_don.len_don(ma=p.name)
		loi = ""
	except frappe.ValidationError as e:
		loi = str(e)
	la("Lên đơn tặng bị chặn, chỉ đường lên đơn bán", ("Chat tư vấn khách" in loi,
		tuple(x or "" for x in frappe.db.get_value(p.doctype, p.name, ["don_trang_thai", "don_pancake"]))), (True, ("", "")))
	frappe.db.set_value(p.doctype, p.name, {"don_trang_thai": tang_qua_don.TT_DON_DA_LEN, "don_pancake": "GIA914"},
		update_modified=False)
	goc_get_all, doc_phieu = tang_qua_don.frappe.get_all, []

	def dem_get_all(dt, *a, **k):
		if dt == tang_qua_don.DT:
			doc_phieu.append(dt)
		return goc_get_all(dt, *a, **k)

	tang_qua_don.frappe.get_all = dem_get_all
	try:
		kq = tang_qua_don._cap_nhat_dot(d1["ma"])
	finally:
		tang_qua_don.frappe.get_all = goc_get_all
	la("đồng bộ đơn bỏ qua đợt Món mới: không đọc phiếu, không gắn Hàng tặng", (kq, doc_phieu), ({"doi": 0, "gan_tang": 0}, []))
	ph = qua_tang_hoa_don._nap_phieu(p.name)
	ph.update(don_pancake="", don_trang_thai="")
	la("hoá đơn quà tay chặn phiếu đợt Món mới", (ph["dot_dip"],
		any("Chat tư vấn khách" in x for x in qua_tang_hoa_don.loi_phieu(ph, ph.get("khach")))), ("Mon moi", True))

	# Codex #875 P2: số kèm ghi chú trợ lý bóc ra vẫn vào sdt_khach nhưng không chính chủ: không trả số, không link.
	p2 = frappe.new_doc("Vagabond Tang Qua VIP")
	p2.dot = d1["ma"]
	p2.phan_loai = nhom.name
	p2.ten_khach = "Khách Giả V914 Hai"
	p2.bo_phan_lam = "Sales"
	p2.tt_tang = "Chua tang"
	p2.tt_lien_he = "Chua lien he"
	p2.sdt_khach_tho = "0900000915 - Na (Trợ Lý)"
	p2.append("mon", {"mon": mon, "so_luong": 1})
	p2.insert(ignore_permissions=True)
	nen._DA_TAO.append((p2.doctype, p2.name))
	t2 = tang_qua.tin_zalo(ma=p2.name)
	la("số trợ lý: phiếu đánh dấu không chính chủ, cửa Zalo không trả số, không link, có cảnh báo",
		(frappe.db.get_value(p2.doctype, p2.name, "chinh_chu"), t2["sdt"], t2["link"], t2["canh_bao"], "0900000915" in str(t2)),
		(0, "", "", tang_qua.CANH_BAO_KHONG_CHINH_CHU, False))
	la("số chính chủ không có cảnh báo", t["canh_bao"], "")
	la("phiếu thật ngoài đợt thử giữ nguyên", that(), truoc)

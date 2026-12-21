"""Màn In giấy cho bếp: đọc danh mục bán thành phẩm, công thức đang dùng và
trả HTML mẫu giấy để app mở cửa sổ in. Phép dựng HTML ở giay_bep_thuan.py.

Anh Việt 21/12/2026: bếp ghi giấy, chụp gửi, máy nhập; giấy phải tự in được
từ app, luôn theo dữ liệu mới nhất.
"""
import frappe

from vagabond.giay_bep_thuan import (
	LOAI_MAU, MAU_CAN_ME, MAU_SO_KHO, MAU_SO_LENH, MAU_XUAT_EVENT, TOI_DA_MON, TOI_DA_TO,
	doc_danh_sach_ma, html_can_me_in_san, html_danh_muc, html_danh_muc_nvl, html_tinh, la_btp_can,
	nhom_cua, ten_gon,
)


def _btp_dang_dung():
	"""{mã: {ma, ten, bom}} bán thành phẩm có công thức mặc định đang dùng."""
	boms = frappe.get_all("BOM", filters={"is_default": 1, "is_active": 1, "docstatus": 1,
		"item": ["like", "BTP%"]}, fields=["name", "item", "uom"], limit_page_length=0)
	if not boms:
		return {}
	items = {i.name: i for i in frappe.get_all("Item", filters={"name": ["in", [b.item for b in boms]]},
		fields=["name", "item_name", "disabled"], limit_page_length=0)}
	ra = {}
	for b in boms:
		it = items.get(b.item)
		if it and la_btp_can(b.item, it.item_name, b.uom, it.disabled):
			ra[b.item] = {"ma": b.item, "ten": it.item_name, "bom": b.name}
	return ra


def _nvl_dang_dung():
	"""[{ma, ten}] nguyên liệu còn dùng (thuộc nhóm nguyên liệu của công thức) đang có trong một
	công thức mặc định, hoặc có hoá đơn, phiếu nhập mua trong NGAY_MUA_GAN ngày (cùng luật gợi ý
	của phiếu Đề xuất công thức)."""
	from frappe.utils import add_days, nowdate

	from vagabond.de_xuat_cong_thuc import NGAY_MUA_GAN, NHOM_NVL

	return frappe.db.sql("""select i.name as ma, i.item_name as ten from `tabItem` i
		join `tabItem Group` g on g.name = i.item_group
		where i.disabled = 0 and exists (select 1 from `tabItem Group` r
			where r.name in %(goc)s and g.lft >= r.lft and g.rgt <= r.rgt)
		and (exists (select 1 from `tabBOM Item` bi join `tabBOM` b on b.name = bi.parent
				where bi.item_code = i.name and b.is_default = 1 and b.is_active = 1 and b.docstatus = 1)
			or exists (select 1 from `tabPurchase Invoice Item` c join `tabPurchase Invoice` p on p.name = c.parent
				where c.item_code = i.name and p.docstatus = 1 and p.posting_date >= %(tu)s)
			or exists (select 1 from `tabPurchase Receipt Item` c join `tabPurchase Receipt` p on p.name = c.parent
				where c.item_code = i.name and p.docstatus = 1 and p.posting_date >= %(tu)s))""",
		{"goc": tuple(NHOM_NVL), "tu": add_days(nowdate(), -NGAY_MUA_GAN)}, as_dict=True)


def _kiem_quyen():
	from vagabond import cong_thuc

	cong_thuc._kiem_xem()


@frappe.whitelist()
def danh_sach_btp():
	"""Bán thành phẩm cho ô chọn của màn In giấy cho bếp."""
	_kiem_quyen()
	ds = sorted(_btp_dang_dung().values(), key=lambda d: ten_gon(d["ten"]).lower())
	return {"ds": [{"ma": d["ma"], "ten": ten_gon(d["ten"]), "nhom": nhom_cua(d["ma"], d["ten"])} for d in ds]}


@frappe.whitelist()
def tep_in(loai, ma=None, so_to=1):
	"""HTML một mẫu giấy để app mở cửa sổ in."""
	_kiem_quyen()
	if loai not in LOAI_MAU:
		frappe.throw("Chưa có mẫu giấy này.")
	if loai == "so_lenh":
		return {"html": html_tinh(MAU_SO_LENH)}
	if loai == "so_kho":
		return {"html": html_tinh(MAU_SO_KHO)}
	if loai == "can_me":
		return {"html": html_tinh(MAU_CAN_ME)}
	if loai == "xuat_event":
		return {"html": html_tinh(MAU_XUAT_EVENT)}
	if loai == "danh_muc_nvl":
		ds = _nvl_dang_dung()
		return {"html": html_danh_muc_nvl(ds, frappe.utils.formatdate(frappe.utils.nowdate(), "dd/MM/yyyy")),
			"so": len(ds)}
	co = _btp_dang_dung()
	if loai == "danh_muc":
		return {"html": html_danh_muc(list(co.values()), frappe.utils.formatdate(frappe.utils.nowdate(), "dd/MM/yyyy")),
			"so": len(co)}
	cac_ma = doc_danh_sach_ma(ma)
	if not cac_ma:
		frappe.throw("Chọn ít nhất một bán thành phẩm để in phiếu cân mẻ.")
	if len(cac_ma) > TOI_DA_MON:
		frappe.throw("Mỗi lần in tối đa %d bán thành phẩm. Bỏ bớt rồi in đợt sau." % TOI_DA_MON)
	thieu = [m for m in cac_ma if m not in co]
	if thieu:
		frappe.throw("Không có công thức đang dùng cho: %s. Chọn lại trong danh sách." % ", ".join(thieu[:5]))
	try:
		so_to = int(so_to)
	except (TypeError, ValueError):
		so_to = 1
	if not 1 <= so_to <= TOI_DA_TO:
		frappe.throw("Số tờ mỗi món từ 1 tới %d." % TOI_DA_TO)
	cac_btp = []
	for m in cac_ma:
		b = frappe.get_doc("BOM", co[m]["bom"])
		cac_btp.append({"ma": m, "ten": co[m]["ten"], "dong": [
			{"ma": i.item_code, "ten": i.item_name, "sl": i.qty, "dvt": i.uom, "note": i.get("custom_note") or ""}
			for i in b.items]})
	return {"html": html_can_me_in_san(cac_btp, so_to), "so_to": len(cac_btp) * so_to}

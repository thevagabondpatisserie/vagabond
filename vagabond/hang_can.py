# -*- coding: utf-8 -*-
"""Hàng cân: trái cây tươi đặt, nhận và nhận hoá đơn theo KÍ, không theo thùng.

VÌ SAO CÓ TỆP NÀY, ngày 21/12/2026
--------------------------------------------------------------------
Thu mua lên đơn trái cây theo thùng. Một thùng trái cây không có số kí cố
định: cùng một mã táo, đơn này khai 1 thùng = 9 kg, đơn sau 1 thùng = 18 kg.
Nhà cung cấp giao một thùng nhẹ hơn thì kho vẫn bấm "1 thùng", máy cộng tồn
18 kg. Cam mua theo kí giá 37.500 một kí, mua theo thùng 450.000 tức chỉ
25.000 một kí nếu thùng nặng 18 kg, nghĩa là thùng thật nặng khoảng 12 kg và
kho đang ghi tồn ảo. Hoá đơn thì có tờ ghi "1 Kg" giá hơn hai triệu: một
thùng bị ánh xạ thành một kí.

Anh Việt chọn cách A (21/12/2026): món được đánh dấu "Hàng cân" thì cả ba
chứng từ đều theo kí.

  - Phiếu xin mua: màn Tạo phiếu chỉ cho chọn Kg, Gram. Đơn vị mua mặc
    định của món tự về Kg khi tích Hàng cân.
  - Đơn mua: lập từ phiếu xin theo Kg nên dòng theo Kg. Đơn ghi Thùng (lập
    tay trên Desk, hay từ phiếu xin cũ ghi Thùng) thì máy chặn lưu.
  - Phiếu nhập: chỉ nhận Kg hoặc Gram. Màn Nhận hàng không điền sẵn số
    đặt cho món hàng cân, kho phải cân rồi gõ số kí.
  - Hoá đơn mua: ghi Thùng thì không ghi sổ được; Thu mua yêu cầu nhà cung
    cấp xuất lại hoá đơn theo kí.

Món đóng hộp cân sẵn (dâu, mâm xôi hộp 500 g) KHÔNG đánh dấu: hộp có số gram
cố định nên quy đổi theo hộp vẫn đúng.

Phần thuần nằm trên vạch, phần chạm Frappe nằm dưới, để bộ kiểm chạy được
trên máy CI tay không.
"""

from vagabond import dvt_mua

TRUONG = "vgb_hang_can"

# Đơn vị được dùng cho hàng cân. Kho cả tiệm theo Gram (anh Việt 17/12), Kg
# là đơn vị đặt và hoá đơn quen dùng.
DVT_KG = "Kg"
DVT_CAN = (DVT_KG, "Gram")

TRUONG_MOI = {
	"Item": [
		{
			"fieldname": TRUONG,
			"label": "Hàng cân (mua theo kí)",
			"fieldtype": "Check",
			"default": "0",
			"insert_after": "stock_uom",
			"description": (
				"Tích cho trái cây, rau củ giao theo thùng mà mỗi thùng nặng "
				"khác nhau. Đơn mua, phiếu nhập và hoá đơn của món này chỉ nhận "
				"Kg hoặc Gram; kho cân rồi nhập số kí thực nhận. Không tích cho "
				"hàng đóng hộp cân sẵn."
			),
		},
	],
}

# Gieo MỘT lần khi cài: các món trái cây tươi đã thấy mua theo thùng hoặc
# theo kí trên đơn mua tới 21/12/2026. Mã món là mã danh mục nội bộ, không
# phải dữ liệu cá nhân. Món mua theo hộp cố định cố ý không có ở đây.
MA_GIEO = (
	"NVLT00113",  # táo
	"NVLT00114",  # cam vàng
	"NVLT00115",  # hồng
	"NVLT00210",  # chuối
	"NVLT00271",  # cam canh
	"NVLT00317",  # quýt
	"NVLT00319",  # thanh trà
	"NVLT00358",  # bưởi
)
CO_GIEO = "vgb_hang_can_gieo"


def la_dvt_can(dvt):
	"""Đơn vị này có phải đơn vị cân (Kg, Gram) không. THUẦN."""
	return any(dvt_mua.cung_don_vi(dvt, d) for d in DVT_CAN)


def dong_sai(dong, hang_can):
	"""Các dòng của món hàng cân mà đơn vị không phải Kg hay Gram. THUẦN.

	`dong`: danh sách dict có idx, item_code, item_name, uom.
	`hang_can`: tập mã món đang đánh dấu hàng cân.
	Trả danh sách (idx, ma, ten, dvt) theo thứ tự dòng.
	"""
	ra = []
	for r in dong or []:
		ma = (r.get("item_code") or "").strip()
		if not ma or ma not in hang_can:
			continue
		dvt = r.get("uom") or ""
		if la_dvt_can(dvt):
			continue
		ra.append((r.get("idx") or 0, ma, r.get("item_name") or ma, dvt or "(trống)"))
	return ra


VIEC_THEO_CHUNG_TU = {
	"Material Request": (
		"Chọn đơn vị Kg cho các dòng trên rồi gửi lại. Không biết một thùng "
		"bao nhiêu kí thì ghi số kí ước lượng, Thu mua sẽ đặt theo số đó."
	),
	"Purchase Order": (
		"Đổi đơn vị các dòng trên sang Kg rồi lưu lại. Số kí đặt là số ước "
		"lượng, ví dụ một thùng khoảng 18 kg thì đặt 18 Kg; đơn giá cũng ghi "
		"theo một kí. Đơn lập từ phiếu xin ghi Thùng thì từ chối dòng đó ở màn "
		"Duyệt yêu cầu mua và nhờ bộ phận xin lại theo Kg."
	),
	"Purchase Receipt": (
		"Cân hàng rồi nhập số kí thực nhận theo Kg. Nếu đơn mua của dòng này "
		"còn ghi Thùng thì báo Thu mua đóng phần còn lại của đơn cũ và lên đơn "
		"mới theo Kg."
	),
	"Purchase Invoice": (
		"Hoá đơn ghi theo thùng thì không đối chiếu được với số kí đã cân. "
		"Thu mua yêu cầu nhà cung cấp xuất lại hoá đơn theo kí, rồi ghi sổ "
		"tờ mới."
	),
}


def cau_loi(doctype, sai):
	"""Câu báo lỗi gom mọi dòng sai, nói rõ việc phải làm. THUẦN."""
	dong = [
		'Dòng %s, món %s "%s": đang ghi đơn vị "%s".' % (idx, ma, ten, dvt)
		for idx, ma, ten, dvt in sai
	]
	return (
		"Món hàng cân (trái cây giao theo thùng nặng khác nhau) chỉ được ghi "
		"theo Kg hoặc Gram:<br>" + "<br>".join(dong) + "<br><br>"
		+ VIEC_THEO_CHUNG_TU.get(doctype, "Đổi đơn vị các dòng trên sang Kg.")
	)


def dvt_mua_cho_mon(hang_can, dvt_mua_hien, dvt_kho, cac_dvt):
	"""Đơn vị mua mặc định đúng cho một món. THUẦN.

	Trả (dvt_moi, loi). dvt_moi None là giữ nguyên.
	Món hàng cân mà đơn vị mua mặc định không phải đơn vị cân thì đổi sang
	Kg (nếu món đã khai Kg hoặc kho theo Kg), không thì theo đơn vị kho nếu
	kho là đơn vị cân. Kho không phải đơn vị cân mà món chưa khai Kg thì báo
	lỗi: không có cách nào ghi theo kí.
	"""
	if not hang_can:
		return None, ""
	co_kg = any(dvt_mua.cung_don_vi(d, DVT_KG) for d in cac_dvt or []) or dvt_mua.cung_don_vi(dvt_kho, DVT_KG)
	if not (co_kg or la_dvt_can(dvt_kho)):
		return None, (
			"Món đánh dấu Hàng cân phải có đơn vị Kg trong bảng quy đổi. Thêm "
			"dòng Kg (1 Kg = 1000 Gram, hay số tương ứng với đơn vị kho) rồi lưu lại."
		)
	if dvt_mua_hien and la_dvt_can(dvt_mua_hien):
		return None, ""
	return (DVT_KG if co_kg else dvt_kho), ""


# ------------------------------------------------------- phần cần Frappe

import frappe


def tap_hang_can(ma):
	"""Tập mã món (trong `ma`) đang đánh dấu hàng cân. Ô chưa có thì rỗng."""
	ma = sorted({m for m in ma or [] if m})
	if not ma:
		return set()
	try:
		if not frappe.get_meta("Item").has_field(TRUONG):
			return set()
	except Exception:
		return set()
	return set(frappe.get_all("Item", filters={"name": ["in", ma], TRUONG: 1}, pluck="name",
		limit_page_length=0))


def kiem(doc, method=None):
	"""Chặn phiếu xin mua, đơn mua, phiếu nhập, hoá đơn mua ghi món hàng cân
	theo thùng.

	Không xét:
	  - phiếu trả hàng: giữ đơn vị của chứng từ gốc;
	  - sửa sau ghi sổ (từ chối dòng phiếu xin, cập nhật dòng đơn cũ): chứng
	    từ đã ghi sổ trước khi có luật này phải còn đóng, huỷ được;
	  - phiếu xin không phải loại Mua (điều chuyển nội bộ không qua nhà
	    cung cấp).
	"""
	if doc.get("is_return"):
		return
	if getattr(doc, "_action", None) == "update_after_submit":
		return
	if doc.doctype == "Material Request" and doc.get("material_request_type") != "Purchase":
		return
	dong = [r.as_dict() if hasattr(r, "as_dict") else r for r in doc.get("items") or []]
	hc = tap_hang_can([r.get("item_code") for r in dong])
	if not hc:
		return
	sai = dong_sai(dong, hc)
	if sai:
		frappe.throw(cau_loi(doc.doctype, sai), title="Hàng cân phải ghi theo kí")


def kiem_mon(doc, method=None):
	"""Danh mục Món: tích Hàng cân thì đơn vị mua mặc định về Kg.

	Phiếu xin trên app và đơn mua lập tay trên Desk lấy đơn vị mua mặc định
	của món; để Thùng thì người lập nào cũng bị chặn ngay dòng đầu tiên.
	"""
	if not doc.get(TRUONG):
		return
	moi, loi = dvt_mua_cho_mon(
		1, doc.get("purchase_uom"), doc.get("stock_uom"),
		[r.get("uom") for r in doc.get("uoms") or []],
	)
	if loi:
		frappe.throw(loi, title="Hàng cân chưa khai Kg")
	if moi:
		doc.purchase_uom = moi


def gieo():
	"""after_migrate: đánh dấu hàng cân cho các món trong MA_GIEO MỘT lần.

	Đã gieo rồi thì thôi, để Thu mua bỏ dấu món nào thì máy không tích lại.
	Không ghi sổ, không đụng chứng từ: chỉ đặt ô trên danh mục Món, và đổi
	đơn vị mua mặc định sang Kg như kiem_mon làm khi người tích tay.
	"""
	try:
		if frappe.db.get_global(CO_GIEO):
			return
		if not frappe.get_meta("Item").has_field(TRUONG):
			return
		for ma in MA_GIEO:
			it = frappe.db.get_value("Item", ma, ["purchase_uom", "stock_uom"], as_dict=True)
			if not it:
				continue
			cac = frappe.get_all("UOM Conversion Detail", filters={"parent": ma, "parenttype": "Item"}, pluck="uom",
				limit_page_length=0)
			moi, loi = dvt_mua_cho_mon(1, it.purchase_uom, it.stock_uom, cac)
			if loi:
				continue
			gia_tri = {TRUONG: 1}
			if moi:
				gia_tri["purchase_uom"] = moi
			frappe.db.set_value("Item", ma, gia_tri, update_modified=False)
		frappe.db.set_global(CO_GIEO, "1")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_can: gieo hàng cân")

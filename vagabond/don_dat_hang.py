"""Đơn đặt hàng gửi nhà cung cấp theo khuôn chung `mau_giay` (v1322).

Trước bản này mẫu "Vagabond - Đơn đặt hàng" chỉ nằm trong cơ sở dữ liệu. Nay thân mẫu ở đây, bản ghi Print Format chỉ
còn một dòng gọi `vgb_giay_don_mua(doc)`. Địa chỉ từng kho và người nhận hàng là dữ liệu của The Vagabond, không nằm
trong repo: đọc từ ô "Địa chỉ giao trên đơn đặt hàng" của Vagabond Settings, chép một lần từ mẫu cũ (`chuyen_tu_mau_cu`).

Bấm In trên máy tính ra bản nền trắng; tải PDF, gửi thư ra bản có khối xanh."""

import re

from vagabond import mau_giay as mg
from vagabond.in_don_mua import MAU_IN, TK_THUE_VAO, vgb_kho_giao, vgb_so_in, vgb_thue_in

GOI = "vgb_giay_don_mua(doc)"
O_GIAO = "vgb_dia_chi_giao"
NHAN_NGUOI = "Người nhận"
DIEU_KIEN = "Giao đúng nhãn hiệu, xuất xứ, quy cách. Ghi số đơn đặt hàng trên phiếu giao, hoá đơn."


# ------------------------------------------------------------ phần thuần

def tu_mau_cu(html):
	"""Đọc mẫu in cũ thành ô cài đặt. Không đọc được địa chỉ nào thì rỗng."""
	from vagabond import dat_san

	dong = ["%s: %s" % (k, dat_san.dia_chi_kho(html, k)) for k in re.findall(r"""if\s+["']([^"']+)["']\s+in\s+wh\s*%}""", str(html or ""))]
	dong = [d for d in dong if d.split(": ", 1)[1]]
	nguoi = dat_san.nguoi_nhan(html)
	return "\n".join(dong + (["%s: %s" % (NHAN_NGUOI, nguoi)] if nguoi and dong else []))


def doc_giao(chu, kho):
	"""(địa chỉ, người nhận) của một kho theo ô cài đặt. Kho lạ thì rỗng, không đoán."""
	dc, nguoi = "", ""
	for d in str(chu or "").splitlines():
		k, co, v = d.strip().partition(":")
		if not co or not v.strip():
			continue
		if k.strip() == NHAN_NGUOI:
			nguoi = v.strip()
		elif not dc and k.strip() and k.strip() in str(kho or ""):
			dc = v.strip()
	return dc, nguoi if dc else ""


def dong_tien(doc):
	"""Các dòng cộng: tạm tính, giảm giá, thuế, phí. Cộng lại luôn đúng bằng tổng đơn."""
	so = [vgb_thue_in(doc, r) for r in doc.get("items") or []]
	hang = sum(x["tien"] - x["vat"] for x in so)
	net, tong = float(doc.get("net_total") or 0), float(doc.get("grand_total") or 0)
	ra = []
	if abs(hang - net) > 1:
		ra += [("Tiền hàng", "Goods", mg.tien(hang)), ("Giảm giá", "Discount", "-" + mg.tien(hang - net) if hang > net else mg.tien(net - hang))]
	ra.append(("Tạm tính", "Subtotal", mg.tien(net)))
	# Giảm hết trên tổng thì thuế sau giảm bằng 0 thật: chỉ lui về số trước giảm khi ô sau giảm chưa có.
	sau_giam = lambda t: t.get("tax_amount") if t.get("tax_amount_after_discount_amount") is None else t.get("tax_amount_after_discount_amount")
	thue = sum(float(sau_giam(t) or 0) for t in doc.get("taxes") or []
		if str(t.get("account_head") or "").startswith(TK_THUE_VAO))
	muc = sorted({x["nhan"] for x in so})
	ten = "Thuế GTGT" + ("" if len(muc) != 1 or muc[0] == "-" else " không chịu thuế" if muc[0] == "KCT" else " " + muc[0])
	ra.append((ten, "VAT", mg.tien(thue)))
	khac = tong - net - thue
	if abs(khac) >= 1:
		ra.append(("Phí khác", "Other charges", ("-" if khac < 0 else "") + mg.tien(abs(khac))))
	return ra


def dung(doc, d, ban_in=False, logo=""):
	"""HTML của tờ. doc: Purchase Order (dict hoặc bản ghi); d: phần đã đọc từ hệ (`vgb_giay_don_mua`)."""
	e = mg.e
	hang, cao = [], 0
	for i, r in enumerate(doc.get("items") or [], 1):
		t = vgb_thue_in(doc, r)
		phu = [(n, g) for n, g in d["dac_diem"](r)]
		if vgb_kho_giao(doc, r):
			phu.append(("Giao", vgb_kho_giao(doc, r).split(": ", 1)[-1]))
		if r.get("vgb_giao_cho"):
			phu.append(("Ghi ngoài thùng", "giao %s" % str(r.get("vgb_giao_cho")).replace(" - " + d["viet_tat"], "") if d.get("viet_tat") else r.get("vgb_giao_cho")))
		if r.get("vgb_dan_ncc"):
			phu.append(("Lời dặn", r.get("vgb_dan_ncc")))
		hang.append((["%02d" % i, '<b class="n">%s</b> <i class="c">%s</i>' % (e(r.get("item_name")), e(r.get("item_code"))), e(r.get("uom")), vgb_so_in(r.get("qty"), 3), vgb_so_in(r.get("rate")), t["nhan"],
			mg.tien(t["tien"] - t["vat"])], " ".join("<span%s>%s%s</span>" % (' style="white-space:normal"' if len(str(b)) > 60 else "", "<i>%s:</i> " % e(a) if a else "", e(b)) for a, b in phu if b)))
		cao += mg.cao_hang([("%s %s" % (r.get("item_name"), str(r.get("item_code") or "")[:len(str(r.get("item_code") or "")) * 2 // 3]), 72, 12)], "  ".join("%s: %s" % p for p in phu))
	bang = mg.bang((("#", "", 8, ""), ("Tên hàng", "Item", None, ""), ("ĐVT", "Unit", 15, ""), ("SL", "Qty", 17, "p"), ("Đơn giá", "Price", 23, "p"),
		("Thuế", "VAT", 14, "p"), ("Thành tiền", "Before VAT", 29, "p")), hang)
	ncc = ["<b>%s</b>" % e(doc.get("supplier_name") or doc.get("supplier")), ", ".join('<span style="display:inline;font-size:10pt;white-space:nowrap">%s %s</span>' % (a, e(d[k])) for a, k in (("Mã", "ma_ncc"), ("MST", "mst_ncc")) if d.get(k)),
		e(d.get("dia_chi_ncc"))]
	giao = ["<b>%s</b>" % e(d.get("ten_kho")), e(d.get("dia_chi"))] + [e(x.strip()) for x in str(d.get("nguoi_nhan") or "").split("·")]
	tin = mg.cot_tin([("Số", "No.", ["<b>%s</b>" % e(doc.get("name")), e(d["ngay"])], 46), ("Nhà cung cấp", "Supplier", ncc, None), ("Giao tới", "Deliver to", giao, 50),
		("Cần hàng", "Required by", ["<b>%s</b>" % e(d.get("ngay_can") or "...............")] + ([e(d["thanh_toan"])] if d.get("thanh_toan") else []), 32)])
	cong = dong_tien(doc)
	tt = doc.get("docstatus")
	ghi = {0: "Bản nháp, chưa gửi", 2: "Đơn đã huỷ"}.get(tt, "")
	cuoi = mg.cong(cong) + mg.tong("Tổng cộng", "Total", float(doc.get("grand_total") or 0)) + mg.bang_chu(d.get("bang_chu")) + (
		'<div class="g-chu"><b>Điều kiện giao nhận.</b> %s</div>' % DIEU_KIEN) + mg.ky([
		{"nhan": "Người đặt hàng", "en": "Ordered by", "ten": d.get("nguoi_lap"), "anh": d.get("chu_ky"), "luc": "Ký trên app %s" % d["ngay_ky"] if d.get("chu_ky") else ""},
		{"nhan": "Nhà cung cấp xác nhận", "en": "Confirmed by supplier", "ten": ""}]) + mg.chan(doc.get("name"), ghi)
	cot = max(sum(mg.so_dong(re.sub(r"<[^>]+>", "", x), r, 11) for x in c if x) for c, r in ((ncc, 48), (giao, 42)))
	return mg.to_giay(("đơn đặt", "hàng"), (70, 52), tin, bang, cuoi, ban_in, logo, (14 + cot * 4.9 + 15 + cao, 87 + 6 * len(cong)))


# ------------------------------------------------------------ phần chạm hệ

def cai_dat_giao():
	import frappe

	r = frappe.db.sql("select value from tabSingles where doctype='Vagabond Settings' and field=%s", (O_GIAO,))
	return (r[0][0] if r else "") or ""


def vgb_giay_don_mua(doc):
	"""Hàm jinja của mẫu in Đơn đặt hàng."""
	import frappe
	from frappe.utils import cint, formatdate, get_fullname

	from vagabond import nop_quy
	from vagabond.bo_phan_nguoi import ten_ngan_kho
	from vagabond.chu_ky_nguoi import vgb_chu_ky
	from vagabond.dac_diem_hang import vgb_dac_diem_in

	kho = doc.get("set_warehouse") or (doc.get("items")[0].get("warehouse") if doc.get("items") else "") or ""
	dc, nguoi = doc_giao(cai_dat_giao(), kho)
	# Đọc cả bản ghi vì hai ô iPOS tạo trên site, máy cài mới không có cột.
	n = frappe.get_cached_doc("Supplier", doc.get("supplier")) if doc.get("supplier") else {}
	lap = doc.get("owner") if "@" in str(doc.get("owner") or "") else ""
	return mg.to_safe(dung(doc, {
		"dac_diem": vgb_dac_diem_in, "viet_tat": frappe.db.get_value("Company", doc.get("company"), "abbr") or "",
		"ma_ncc": n.get("custom_ma_ipos"), "dia_chi_ncc": n.get("custom_dia_chi_ipos"), "mst_ncc": n.get("tax_id"),
		"ten_kho": ten_ngan_kho(kho) or kho, "dia_chi": dc, "nguoi_nhan": nguoi,
		"ngay": formatdate(doc.get("transaction_date"), "dd/MM/yyyy"), "ngay_can": formatdate(doc.get("schedule_date"), "dd/MM/yyyy") if doc.get("schedule_date") else "",
		"thanh_toan": doc.get("payment_terms_template") or "", "bang_chu": nop_quy.chu_so_tien(doc.get("grand_total")),
		"nguoi_lap": get_fullname(lap) if lap else "", "chu_ky": vgb_chu_ky(lap, doc.get("creation")) if lap and cint(doc.get("docstatus")) == 1 else "",
		"ngay_ky": formatdate(doc.get("creation"), "dd/MM/yyyy") if doc.get("creation") else "",
	}, ban_in=mg.la_ban_in(), logo=mg.logo_uri()))


def chuyen_tu_mau_cu(mau=MAU_IN):
	"""Chạy một lần trước khi thân mẫu mới đè lên: chép địa chỉ, người nhận sang cài đặt và cất mẫu cũ. True là đè được.
	mau: tên bản ghi mẫu in (ca bench dùng mẫu giả)."""
	import frappe

	cu = frappe.db.get_value("Print Format", mau, "html") or ""
	if GOI in cu or not cu.strip():
		return True
	if not cai_dat_giao():
		chu = tu_mau_cu(cu)
		if not chu:
			frappe.log_error("Chưa đọc được địa chỉ kho trong mẫu in cũ, giữ nguyên mẫu cũ.", "don_dat_hang: đổi mẫu đơn đặt hàng")
			return False
		frappe.db.set_single_value("Vagabond Settings", O_GIAO, chu, update_modified=False)
	from vagabond.mau_in import cat_ban_cu

	cat_ban_cu(mau, cu)
	return True

"""Sổ hoá đơn điện tử bán ra (v536).

Mỗi tờ trên m-invoice một dòng, đúng số, ký hiệu, ngày lập, tên người mua,
mã số thuế, trạng thái, tờ gốc, đơn ERP và MÃ KHÁCH KẾ TOÁN theo luật của
chị Dung: không MST là KL0001, có MST là mã Fast của công ty. Nguồn là bảng
MInvoice Invoice (bản chụp 1:1 của m-invoice), không phải đơn hàng, nên tờ
thay thế, tờ lập tay, tờ tách đều có mặt. Chỉ đọc.
"""
import frappe
from frappe.utils import add_days, cint, getdate

from vagabond import ma_ke_toan, tim_kiem
from vagabond.doi_soat_hddt_ra import kh, ngay_lap_don, so, tach_ghi_thay_the, tach_goc

TOI_DA = 5000


def cot():
	return [
		dict(fieldname="ngay_lap", label="Ngày lập", fieldtype="Date", width=95),
		dict(fieldname="ky_hieu", label="Ký hiệu", fieldtype="Data", width=80),
		dict(fieldname="so_hd", label="Số", fieldtype="Data", width=70),
		dict(fieldname="ma_khach", label="Mã khách KT", fieldtype="Data", width=95),
		dict(fieldname="nguoi_mua_ban", label="Người mua", fieldtype="Data", width=260),
		dict(fieldname="mst_doi_tac", label="MST", fieldtype="Data", width=115),
		dict(fieldname="tien_truoc_thue", label="Trước thuế", fieldtype="Currency", width=110),
		dict(fieldname="tien_thue", label="Thuế", fieldtype="Currency", width=95),
		dict(fieldname="tong_tien", label="Tổng tiền", fieldtype="Currency", width=115),
		dict(fieldname="trang_thai", label="Trạng thái", fieldtype="Data", width=95),
		dict(fieldname="to_goc", label="Thay/điều chỉnh tờ", fieldtype="Data", width=110),
		dict(fieldname="don_erp", label="Đơn ERP", fieldtype="Link", options="Sales Invoice", width=150),
		dict(fieldname="cach_noi", label="Nối", fieldtype="Data", width=80),
		dict(fieldname="ma_cqt", label="Mã CQT", fieldtype="Data", width=130),
		dict(fieldname="ngay_ky", label="Ngày ký", fieldtype="Date", width=95),
		dict(fieldname="to", label="Tờ m-invoice", fieldtype="Link", options="MInvoice Invoice", width=120),
	]


def ma_khach_cua_to(t, ma_theo_mst):
	"""Mã khách kế toán hiện trên sổ cho một tờ. THUẦN, dùng chung cho dòng
	sổ và bộ lọc để hai nơi không bao giờ tính khác nhau."""
	return ma_ke_toan.ma_ke_toan_cua_hoa_don(t.get("mst_doi_tac"),
		lambda m: ma_theo_mst.get(m, "")) or "(chưa có mã)"


def chon_to(to_nhe, tim, ma_khach, ma_theo_mst):
	"""Lọc người mua (tên hoặc MST) và mã khách KT trên TOÀN BỘ tờ của kỳ,
	trước khi cắt TOI_DA. THUẦN. Trả danh sách tờ giữ nguyên thứ tự.

	Codex #389 (P1): bản trước cắt 5.001 tờ đầu kỳ rồi mới lọc, nên tờ cần
	tìm nằm cuối kỳ thì sổ trả rỗng dù tờ có thật, và lời báo "quá nhiều tờ"
	cũng biến mất vì đếm sau khi lọc."""
	tim = str(tim or "").strip().lower()
	mk = str(ma_khach or "").strip().upper()
	so_tim = ma_ke_toan.chuan_mst(tim) if tim else ""
	ra = []
	for t in to_nhe or []:
		# v583: ten tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
		if tim and not (tim_kiem.khop(t.get("nguoi_mua_ban"), tim)
				or (so_tim and ma_ke_toan.chuan_mst(t.get("mst_doi_tac")) == so_tim)):
			continue
		if mk and ma_khach_cua_to(t, ma_theo_mst) != mk:
			continue
		ra.append(t)
	return ra


def dong_so(t, ma_theo_mst, don_cua_to):
	"""Một dòng sổ từ một tờ. THUẦN: ma_theo_mst là {mst_chuan: mã},
	don_cua_to(t) trả (đơn, cách nối)."""
	goc = tach_goc(t.get("hd_goc"))
	don, cach = don_cua_to(t)
	return {
		"to": t.get("name"), "ngay_lap": t.get("ngay_lap"), "ky_hieu": kh(t.get("ky_hieu")),
		"so_hd": so(t.get("so_hd")),
		"ma_khach": ma_khach_cua_to(t, ma_theo_mst),
		"nguoi_mua_ban": t.get("nguoi_mua_ban") or "", "mst_doi_tac": ma_ke_toan.chuan_mst(t.get("mst_doi_tac")) or "",
		"tien_truoc_thue": t.get("tien_truoc_thue"), "tien_thue": t.get("tien_thue"), "tong_tien": t.get("tong_tien"),
		"trang_thai": t.get("trang_thai") or "", "to_goc": goc[1] if goc else "",
		"don_erp": don, "cach_noi": cach, "ma_cqt": t.get("ma_cqt") or "", "ngay_ky": t.get("ngay_ky"),
	}


def _nam(ngay):
	return "nam %s" % (ngay.year if ngay else "")


def _don_cua_to_tren_site(to_ds):
	"""Đơn ERP của từng tờ: ô Đơn ERP đã nối (máy hoặc tay), không có thì tra
	theo mã m-invoice hoặc ký hiệu và số, rồi theo ô Hoá đơn thay thế."""
	ten = [t["name"] for t in to_ds]
	theo_id, theo_so, theo_thay = {}, {}, {}
	if ten:
		for o in ("custom_minvoice_id", "custom_hddt_id"):
			for r in frappe.get_all("Sales Invoice", filters={o: ["in", ten], "docstatus": 1},
					fields=["name", o], limit_page_length=0):
				theo_id.setdefault(r[o], set()).add(r["name"])
	so_ds = sorted({so(t.get("so_hd")) for t in to_ds if so(t.get("so_hd"))})
	if so_ds:
		for r in frappe.get_all("Sales Invoice", filters={"custom_hddt_so": ["in", so_ds], "docstatus": 1},
				fields=["name", "custom_hddt_so", "custom_hddt_ky_hieu", "posting_date", "vgb_hddt_ngay_xuat"], limit_page_length=0):
			k = kh(r.get("custom_hddt_ky_hieu"))
			# v1020: đơn thiếu ký hiệu nhận số theo NĂM lập, vì mỗi năm đánh lại từ 1.
			theo_so.setdefault((k or _nam(ngay_lap_don(r)), so(r.get("custom_hddt_so"))), set()).add(r["name"])
		for r in frappe.get_all("Sales Invoice", filters={"custom_hddt_thay_the": ["is", "set"], "docstatus": 1,
				"posting_date": [">=", add_days(min(getdate(t["ngay_lap"]) for t in to_ds if t.get("ngay_lap")) if any(t.get("ngay_lap") for t in to_ds) else getdate(), -120)]},
				fields=["name", "custom_hddt_thay_the"], limit_page_length=0):
			cap = tach_ghi_thay_the(r.get("custom_hddt_thay_the"))
			if cap:
				theo_thay.setdefault(cap, set()).add(r["name"])

	def tra(t):
		if str(t.get("vgb_don_erp") or "").strip():
			return t["vgb_don_erp"], "đã nối"
		k, n = kh(t.get("ky_hieu")), so(t.get("so_hd"))
		# Giữ tập ứng viên ở cả hai ô ID, số và tờ thay thế. Xung đột ở
		# đường ưu tiên phải còn trong hàng chờ nối tay, không rơi xuống
		# đường yếu hơn để che mất xung đột.
		for ds, cach in ((theo_id.get(t["name"]), "ERP xuất"),
				(theo_so.get((k, n)) or theo_so.get((_nam(getdate(t.get("ngay_lap"))), n)), "ERP xuất"),
				(theo_thay.get((k, n)), "thay thế")):
			if ds:
				return (next(iter(ds)), cach) if len(ds) == 1 else ("", "trùng ứng viên")
		return "", ""
	return tra


def execute(filters=None):
	f = filters or {}
	a, b = getdate(f.get("tu_ngay")), getdate(f.get("den_ngay"))
	if a > b:
		frappe.throw("Từ ngày không được sau Đến ngày.")
	loc = {"loai": "Đầu ra", "ngay_lap": ["between", [a, b]]}
	if f.get("so_hd"):
		loc["so_hd"] = cint(so(f["so_hd"]))
	if f.get("ky_hieu"):
		loc["ky_hieu"] = ["like", "%" + str(f["ky_hieu"]).strip()[-6:] + "%"]
	if f.get("trang_thai"):
		loc["trang_thai"] = f["trang_thai"]
	if f.get("chi_chua_noi"):
		loc["vgb_don_erp"] = ["is", "not set"]
	truong = ["name", "so_hd", "ky_hieu", "ngay_lap", "nguoi_mua_ban", "mst_doi_tac", "tien_truoc_thue",
		"tien_thue", "tong_tien", "trang_thai", "hd_goc", "vgb_don_erp", "ma_cqt", "ngay_ky"]
	thu_tu = "ngay_lap asc, so_hd asc"
	tim = str(f.get("nguoi_mua") or "").strip()
	mk = str(f.get("ma_khach") or "").strip()
	chua_noi = bool(f.get("chi_chua_noi"))
	if tim or mk or chua_noi:
		# Mọi bộ lọc tính ở Python (người mua, mã khách, và "chưa nối" theo CẢ
		# ba đường tra đơn) chạy trên CẢ kỳ bằng các cột nhẹ, rồi mới cắt
		# TOI_DA (Codex #389 P1, hai vòng). Cắt trước thì tờ cần tìm ở cuối kỳ
		# bị che bởi tờ đầu kỳ mà bộ lọc sẽ loại.
		nhe = frappe.get_list("MInvoice Invoice", filters=loc, fields=["name", "so_hd", "ky_hieu", "ngay_lap",
			"nguoi_mua_ban", "mst_doi_tac", "vgb_don_erp"], order_by=thu_tu, limit_page_length=0)
		bang = ma_ke_toan.bang_ma_theo_mst([t.get("mst_doi_tac") for t in nhe]) if mk else {}
		chon = chon_to(nhe, tim, mk, bang)
		if chua_noi and chon:
			tra_nhe = _don_cua_to_tren_site(chon)
			chon = [t for t in chon if not tra_nhe(t)[0]]
		ten = [t["name"] for t in chon]
		qua = len(ten) > TOI_DA
		to_ds = frappe.get_list("MInvoice Invoice", filters={"name": ["in", ten[:TOI_DA + 1]]}, fields=truong,
			order_by=thu_tu, limit_page_length=0) if ten else []
	else:
		to_ds = frappe.get_list("MInvoice Invoice", filters=loc, fields=truong, order_by=thu_tu,
			limit_page_length=TOI_DA + 1)
		qua = len(to_ds) > TOI_DA
	ma_theo_mst = ma_ke_toan.bang_ma_theo_mst([t.get("mst_doi_tac") for t in to_ds])
	tra = _don_cua_to_tren_site(to_ds) if to_ds else (lambda t: ("", ""))
	rows = [dong_so(t, ma_theo_mst, tra) for t in to_ds]
	msg = "%d tờ." % len(rows)
	if qua:
		msg += " Quá %d tờ, thu hẹp khoảng ngày để xem hết." % TOI_DA
	thieu = sum(1 for r in rows if r["ma_khach"] == "(chưa có mã)")
	if thieu:
		msg += " %d tờ có MST nhưng khách chưa có mã kế toán: nạp danh mục Fast hoặc lưu lại hồ sơ khách." % thieu
	return cot(), rows, msg

# -*- coding: utf-8 -*-
"""v829 #760 M06a: lãi GrabFood theo ngày và lãi tăng thêm của quảng cáo, phần chạm hệ.

Mỗi giờ máy đọc lại 45 ngày gần nhất từ dòng đối soát GrabFood (thư doisoat@ đã đọc
sẵn), ghép hoá đơn bán đã nối và giá vốn thực tế trong sổ kho, ghi một dòng số cho
mỗi cửa hàng mỗi ngày (Vagabond Grab Lai Ngay). Thư đến muộn, bản sửa của Grab hay
giá vốn tính lại đều làm dấu nội dung đổi: máy tính lại ngày đó và ghi lịch sử.
Ngày thiếu báo cáo, đơn chưa nối hay giá vốn chưa đủ căn cứ thành MỘT ngoại lệ có
lý do trên dòng ngày, tự hết khi dữ liệu đủ. Không ai phải nhập tay.

Không tạo bút toán, không sửa chứng từ, không gọi Grab, không gửi tin.
"""

import datetime
import json

import frappe
from frappe.utils import now_datetime

from vagabond import grab_lai_thuan as T

DT = "Vagabond Grab Lai Ngay"
DT_NGUON = "Vagabond Doi Soat Nguon"
DT_DONG = "Vagabond Doi Soat Dong"
MAU = "grabfood"
KHOA_QUET = "vgb_grab_lai_quet"
TRANG = 500

XEM = ("Giám đốc", "AP Giám đốc", "Marketing", "System Manager", "Accounts Manager")

TEN_CUA_HANG = {"TCV": "Trần Cao Vân", "SALES": "Delivery Kitchen", "NVHTN": "Nhà Văn Hoá Thanh Niên"}

COT_DONG = ["name", "nguon", "merchant", "diem_ban", "ngay", "gio", "loai", "ma_don", "mo_ta", "tien_hang",
	"giam_gia", "phi", "dieu_chinh", "thue", "thuc_nhan", "trang_thai_khop", "sales_invoice"]
COT_SO = ["so_don", "so_don_giao", "so_don_tai_quan", "doanh_thu", "giam_gia", "phi_san", "dieu_chinh",
	"thuc_nhan_don", "thue_dau_ra", "gia_von", "so_don_du", "thuc_nhan_du", "do_phu", "lai_truoc_qc", "qc_cp",
	"qc_cp_thue", "qc_can_tru"]
COT_MAN = ["name", "merchant", "diem_ban", "ngay", "trang_thai", "ly_do", "ngay_loai", "tinh_luc"] + COT_SO


def _co(vai):
	return bool(set(frappe.get_roles()) & set(vai))


def _kiem(vai, viec):
	if not _co(vai):
		frappe.throw("Bạn chưa có quyền " + viec + ".", frappe.PermissionError)


def _bay_gio():
	return now_datetime()


def _doc_het(doctype, loc, cot, sap="creation asc"):
	"""Đọc theo trang tới hết (không cắt ở trang đầu)."""
	ra, dau = [], 0
	while True:
		trang = frappe.get_all(doctype, filters=loc, fields=cot, order_by=sap, limit_start=dau,
			limit_page_length=TRANG, ignore_permissions=True)
		ra.extend(trang)
		if len(trang) < TRANG:
			return ra
		dau += TRANG


def _gioi_han(loc, ds):
	"""Ca bench truyền danh sách bản ghi của ca: chỉ đọc đúng các bản đó."""
	if ds is not None:
		loc.append(["name", "in", list(ds) or ["__khong__"]])
	return loc


# ---------------------------------------------------------------- đọc nguồn


def _nguon(tu, den, gh):
	"""Báo cáo GrabFood trong cửa sổ: {tên: {merchant, ngay, ok, ly_do}}.
	Nguồn bị giám đốc từ chối không tính; tải tay chờ duyệt là chưa đủ căn cứ."""
	loc = _gioi_han([["mau", "=", MAU], ["den_ngay", ">=", tu], ["tu_ngay", "<=", den]], (gh or {}).get("nguon"))
	ra = {}
	for n in _doc_het(DT_NGUON, loc, ["name", "tai_khoan", "tu_ngay", "trang_thai", "so_loi", "duong_vao", "ly_do"]):
		if n.duong_vao == "Từ chối":
			continue
		mc = str(n.tai_khoan or "").split(":", 1)[-1]
		ly = ""
		if n.duong_vao == "Chờ duyệt":
			ly = "Báo cáo tải tay đang chờ giám đốc duyệt."
		elif n.trang_thai != "Đã nhận" or int(n.so_loi or 0):
			ly = "Báo cáo GrabFood đọc chưa trọn (%s)." % (n.ly_do or n.trang_thai or "có dòng lỗi")
		ra[n.name] = {"merchant": mc, "ngay": n.tu_ngay, "ok": not ly, "ly_do": ly}
	return ra


def _dong(nguon_ds):
	"""Dòng hiệu lực của các nguồn: dòng đã bị bản sửa thay không còn gắn nguồn."""
	ten = list(nguon_ds)
	ra = []
	for i in range(0, len(ten), 200):
		ra += _doc_het(DT_DONG, [["nguon", "in", ten[i:i + 200]], ["thay_bang", "is", "not set"]], COT_DONG)
	return ra


def _tong_sle(loai, ten_ds):
	"""Giá vốn (số dương) theo chứng từ từ Stock Ledger Entry chưa huỷ."""
	if not ten_ds:
		return {}
	r = frappe.db.sql("""select voucher_no, -sum(stock_value_difference) from `tabStock Ledger Entry`
		where voucher_type=%s and voucher_no in %s and is_cancelled=0 group by voucher_no""", (loai, tuple(ten_ds)))
	return {a: float(b or 0) for a, b in r}


def _hoa_don(si_ds):
	"""Thông tin giá vốn thực tế của các hoá đơn bán đã nối."""
	si_ds = sorted(set(x for x in si_ds if x))
	ra = {}
	for i in range(0, len(si_ds), 200):
		phan = si_ds[i:i + 200]
		for h in frappe.get_all("Sales Invoice", filters=[["name", "in", phan]], fields=["name", "docstatus",
				"update_stock", "vgb_tru_kho_ban", "vgb_chua_tru_kho", "vgb_tru_bu", "total_taxes_and_charges"],
				ignore_permissions=True):
			ra[h.name] = dict(h, thue=h.total_taxes_and_charges or 0, co_hang_kho=0, qua_phieu_giao=0,
				gv_hoa_don=0, gv_tru_bu=0, gv_tra_hang=0)
		for it in frappe.db.sql("""select sii.parent, max(ifnull(i.is_stock_item, 0) or ifnull(i.is_fixed_asset, 0)
				or exists(select 1 from `tabProduct Bundle` pb where pb.new_item_code=sii.item_code)),
				max(if(ifnull(sii.delivery_note, '')='', 0, 1))
				from `tabSales Invoice Item` sii left join `tabItem` i on i.name=sii.item_code
				where sii.parent in %s group by sii.parent""", (tuple(phan),)):
			if it[0] in ra:
				ra[it[0]].update(co_hang_kho=int(it[1] or 0), qua_phieu_giao=int(it[2] or 0))
		for k, v in _tong_sle("Sales Invoice", phan).items():
			if k in ra:
				ra[k]["gv_hoa_don"] = v
		bu = frappe.get_all("Stock Entry", filters=[["vgb_hd_tru_bu", "in", phan], ["docstatus", "=", 1]],
			fields=["name", "vgb_hd_tru_bu"], ignore_permissions=True) if frappe.db.has_column("Stock Entry", "vgb_hd_tru_bu") else []
		gv = _tong_sle("Stock Entry", [b.name for b in bu])
		for b in bu:
			ra[b.vgb_hd_tru_bu]["gv_tru_bu"] += gv.get(b.name, 0)
		tra = frappe.get_all("Sales Invoice", filters=[["return_against", "in", phan], ["docstatus", "=", 1], ["is_return", "=", 1]],
			fields=["name", "return_against", "total_taxes_and_charges"], ignore_permissions=True)
		gtra = _tong_sle("Sales Invoice", [t.name for t in tra])
		for t in tra:
			# Hàng trả về kho làm giá vốn âm (gv của chứng từ trả là số âm), thuế trả giảm thuế đầu ra.
			ra[t.return_against]["gv_tra_hang"] += -gtra.get(t.name, 0)
			ra[t.return_against]["thue"] = (ra[t.return_against]["thue"] or 0) + (t.total_taxes_and_charges or 0)
	return ra


def _ngay_le():
	"""Ngày nghỉ lễ của lịch nghỉ mặc định các công ty (không tính ngày nghỉ hằng tuần)."""
	ds = [c.default_holiday_list for c in frappe.get_all("Company", fields=["default_holiday_list"], ignore_permissions=True)
		if c.default_holiday_list]
	if not ds:
		return set()
	return set(T.d(h.holiday_date) for h in frappe.get_all("Holiday", filters=[["parent", "in", ds], ["weekly_off", "=", 0]],
		fields=["holiday_date"], ignore_permissions=True))


# ---------------------------------------------------------------- lượt tính


def quet(gh=None):
	"""Lượt nền mỗi giờ. gh: ca bench truyền {"nguon": [nguồn của ca]} để chỉ đọc và
	chỉ ghi số của các nguồn đó."""
	if not frappe.db.get_value("DocType", DT, "name"):
		return {"bo_qua": "chưa có doctype"}
	if not frappe.db.sql("select get_lock(%s, 0)", KHOA_QUET)[0][0]:
		return {"bo_qua": "lượt khác đang chạy"}
	try:
		return _quet(gh)
	finally:
		frappe.db.sql("select release_lock(%s)", KHOA_QUET)


def _quet(gh):
	bay_gio = _bay_gio()
	den = bay_gio.date()
	tu = den - datetime.timedelta(days=T.CUA_SO_NGAY)
	nguon_ds = _nguon(tu, den, gh)
	dong = _dong(nguon_ds)
	hd = _hoa_don([r.sales_invoice for r in dong if r.sales_invoice])
	le = _ngay_le()
	so = T.tinh_ngay([dict(r) for r in dong], hd, nguon_ds, le)
	# Ngày giữa hai báo cáo mà không có báo cáo: ngoại lệ "Thiếu báo cáo", không phải 0 đơn.
	co = {}
	for x in so:
		if x["co_bao_cao"]:
			co.setdefault(x["merchant"], set()).add(x["ngay"])
	da = {(x["merchant"], x["ngay"]) for x in so}
	for mc, ngay in co.items():
		for t in T.ngay_thieu(ngay, tu, den):
			if (mc, t) not in da:
				so.append(T.ngay_thieu_bao_cao(mc, t, le))
	# Ngày đã lưu mà nguồn nay bị từ chối, gỡ: chuyển thành Thiếu báo cáo, không giữ số cũ.
	da = {(x["merchant"], x["ngay"]) for x in so}
	for mc, t in T.ngay_mat_can_cu(_da_luu(tu, den, gh), da, tu, den):
		so.append(T.ngay_thieu_bao_cao(mc, t, le, T.LY_HET_HIEU_LUC))
	moi = doi = 0
	for x in so:
		if not x["merchant"] or not x["ngay"] or x["ngay"] < tu:
			continue
		r = _ghi(x, bay_gio)
		moi += r == "moi"
		doi += r == "doi"
	return {"ngay": len(so), "moi": moi, "doi": doi}


def _da_luu(tu, den, gh):
	"""Ngày đã lưu trong cửa sổ. Ca bench (gh) chỉ thấy cửa hàng của các nguồn của ca,
	kể cả nguồn đã bị từ chối."""
	loc = [["ngay", ">=", tu], ["ngay", "<=", den]]
	if gh is not None:
		mc = set()
		for n in frappe.get_all(DT_NGUON, filters=[["name", "in", list(gh.get("nguon") or []) or ["__khong__"]]],
				fields=["tai_khoan"], ignore_permissions=True):
			mc.add(str(n.tai_khoan or "").split(":", 1)[-1])
		loc.append(["merchant", "in", sorted(mc) or ["__khong__"]])
	return [(r.merchant, T.d(r.ngay), r.trang_thai) for r in _doc_het(DT, loc, ["merchant", "ngay", "trang_thai"])]


def _ghi(x, luc):
	khoa = "%s|%s" % (x["merchant"], x["ngay"].isoformat())
	gia_tri = {k: x[k] for k in COT_SO}
	gia_tri.update(merchant=x["merchant"], diem_ban=x["diem_ban"] or "", ngay=x["ngay"], trang_thai=x["trang_thai"],
		ly_do="\n".join(x["ly_do"]), ngay_loai=1 if x["ngay_loai"] else 0, nguon=json.dumps(x["nguon"]))
	dau = T.dau_van_tay(gia_tri)
	ten = frappe.db.get_value(DT, {"khoa": khoa}, "name")
	if not ten:
		doc = frappe.get_doc(dict(gia_tri, doctype=DT, khoa=khoa, dau=dau, tinh_luc=luc,
			nhat_ky=T.them_nhat_ky("", luc, T.doi_chu(None, gia_tri))))
		doc.flags.vgb_grab_lai = True
		try:
			doc.insert(ignore_permissions=True)
		except frappe.DuplicateEntryError:
			return ""
		return "moi"
	cu = frappe.db.sql("select * from `tab%s` where name=%%s for update" % DT, ten, as_dict=True)[0]
	if cu.dau == dau:
		return ""
	frappe.db.set_value(DT, ten, dict(gia_tri, dau=dau, tinh_luc=luc,
		nhat_ky=T.them_nhat_ky(cu.nhat_ky, luc, T.doi_chu(cu, gia_tri))), update_modified=True)
	return "doi"


# ---------------------------------------------------------------- API màn Lãi GrabFood


def _theo_ngay(merchant, tu, den, chi=None):
	loc = _gioi_han([["merchant", "=", merchant], ["ngay", ">=", tu], ["ngay", "<=", den]], chi)
	ra = {}
	for r in _doc_het(DT, loc, COT_MAN, sap="ngay asc"):
		r["ngay"] = T.d(r["ngay"])
		ra[r["ngay"]] = r
	return ra


@frappe.whitelist()
def lai_grab(merchant="", khoang=30):
	"""Số theo ngày của một cửa hàng và đánh giá đợt quảng cáo gần nhất."""
	_kiem(XEM, "xem lãi GrabFood")
	return _lai_grab(merchant, khoang)


def _lai_grab(merchant="", khoang=30, chi=None):
	bay_gio = _bay_gio()
	khoang = max(7, min(int(khoang or 30), T.CUA_SO_NGAY))
	cua_hang = [r.merchant for r in frappe.get_all(DT, fields=["merchant"], group_by="merchant", ignore_permissions=True)
		if r.merchant] if chi is None else []
	merchant = merchant or (cua_hang[0] if cua_hang else "")
	den = bay_gio.date()
	tu = den - datetime.timedelta(days=khoang - 1)  # khoảng xem gồm cả hôm nay: đúng khoang ngày
	# Đối chứng cần cả hai tuần trước kỳ xem.
	theo = _theo_ngay(merchant, tu - datetime.timedelta(days=14), den, chi)
	trong = [r for x, r in sorted(theo.items(), reverse=True) if x >= tu]
	dot = T.chuoi_chay([x for x, r in theo.items() if (r.get("qc_cp") or 0) > 0 and x >= tu])
	dg = None
	if dot:
		a, b = dot[0]
		ngay_chay = [a + datetime.timedelta(days=i) for i in range((b - a).days + 1)]
		dg = T.danh_gia(ngay_chay, theo, _ngay_le())
	for r in trong:
		r["chu_tt"] = T.CHU_TT.get(r.get("trang_thai"), "x")
		r["ngay"] = r["ngay"].isoformat()
		r["tinh_luc"] = str(r.get("tinh_luc") or "")
	return {
		"merchant": merchant, "cua_hang": [{"ma": m, "ten": ten_cua_hang(m)} for m in cua_hang],
		"dong": trong, "dem_tt": [{"t": t, "so": sum(1 for r in trong if r.get("trang_thai") == t)} for t in T.TRANG_THAI],
		"danh_gia": dg, "dot": [[a.isoformat(), b.isoformat()] for a, b in dot],
		"tong": {k: sum((r.get(k) or 0) for r in trong) for k in ("so_don", "thuc_nhan_don", "gia_von", "lai_truoc_qc", "qc_cp")},
		"lan_tinh": str(max((r.get("tinh_luc") or "" for r in trong), default="")),
	}


def ten_cua_hang(merchant):
	from vagabond.doi_soat_mau import GRAB_DIEM
	return TEN_CUA_HANG.get(GRAB_DIEM.get(merchant, ""), "Cửa hàng " + str(merchant)[-4:])

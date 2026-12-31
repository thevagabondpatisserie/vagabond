# -*- coding: utf-8 -*-
"""Phiếu hoàn tiền khách đi chung Lô chi MB.

Kế toán 31/12/2026 hỏi phiếu hoàn tiền có chuyển theo lô được không, anh Việt trả lời
"Lô cũng được". Tệp này dựng phiếu hoàn tiền thành đối tượng CÙNG DẠNG hồ sơ để `lo_chi`
kiểm, xuất tệp, đối chiếu bằng đúng các luật đang có (như `lo_chi_tra_truoc`).

CỔNG KẾ TOÁN (H10.5): không có đường ghi sổ mới. Kế toán bấm "Ghi nhận các dòng đã khớp"
thì từng phiếu đi đúng hai nút kế toán đang bấm trên phiếu: Khớp lệnh chi
(`bo_sao_ke_luong.khop`, giữ ĐÚNG phần của phiếu trên dòng gộp cả lô) rồi Hoàn thành
(`hoan_tien.hoan_thanh`, bắt buộc có uỷ nhiệm chi). Chứng từ vẫn do `hoan_tien` sinh.

Khác hồ sơ nhà cung cấp:
- người nhận là khách, không có danh mục tài khoản để so: dùng kết quả máy soát phiếu
  (`soat_hoan_tien`: tiền khách đã trả, chat, tài khoản, hoàn trùng);
- phiếu hoàn không có bước giám đốc duyệt, nên "Chờ chi" là đã đủ để chuyển;
- nội dung chuyển khoản giữ cú pháp đã chốt (THE VAGABOND HOAN TIEN + mã hoá đơn) và thêm
  mã phiếu HT ở cuối, để hai phiếu của cùng một hoá đơn không lẫn nhau.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import re

from vagabond import lo_chi as lc

DT = "Vagabond Hoan Tien"


def la_ma(ten):
	return bool(re.fullmatch(r"HT-\d{6}-\d{6}", str(ten or "")))


def noi_dung(nd, ma):
	"""Nội dung chuyển khoản của phiếu trong lô. THUẦN. Mã phiếu đã có sẵn thì không thêm."""
	return nd if ma in lc.ma_hoan(nd) else ("%s %s" % (str(nd or "").strip(), ma)).strip()


def trang_thai(tt):
	"""Trạng thái kiểu hồ sơ của phiếu hoàn. THUẦN.

	Chỉ "Hoàn thành" mới là đã ghi nhận đủ; đã đối soát hay đã chi mà chưa hoàn thành thì
	vẫn còn việc cho kế toán, và luật "tiền đã ra" chặn chuyển lần hai."""
	return {"Hoan thanh": lc.HS_DA_TRA, "Da huy": "Huy"}.get(tt, lc.HS_DA_DUYET)


def doc_soat(kq):
	"""Kết quả máy soát phiếu thành (ly, nhac) của dòng lô. THUẦN."""
	ly, nhac = [], []
	for d in (kq or {}).get("dong") or []:
		if d.get("muc") == "Can xem":
			ly.append((lc.XEM, "%s: %s" % (d["ten"], d["cau"])))
		elif d.get("muc") == "Nhac":
			nhac.append("%s: %s" % (d["ten"], d["cau"]))
	return ly, nhac


def dong_cua_phieu(ma, ma_do, dong):
	"""Các dòng tiền ra của phiếu chuyển RIÊNG (không phải dòng gộp cả lô). THUẦN.

	Ưu tiên dòng mang đúng mã phiếu; không có thì dòng mang mã hoá đơn mà không mang mã
	phiếu hoàn khác (kế toán chuyển lẻ theo cú pháp cũ). dong: list dict {description, reference_number}."""
	from vagabond.khop_sao_ke import co_ma

	chu = lambda g: "%s | %s" % (g.get("description") or "", g.get("reference_number") or "")  # noqa: E731
	rieng = [g for g in dong if ma in lc.ma_hoan(chu(g))]
	if rieng or not ma_do:
		return rieng
	return [g for g in dong if not lc.ma_hoan(chu(g)) and (co_ma(g.get("description"), ma_do) or co_ma(g.get("reference_number"), ma_do))]


# ================================================================== CHẠM HỆ

import frappe  # noqa: E402
from frappe.utils import cint, flt, getdate, now_datetime  # noqa: E402

from vagabond import ten_ho_so as ths  # noqa: E402

LOAI_UNC = "uy-nhiem-chi"
COT_UNC = ["name", "file_name", "file_url", "file_size", "is_private"]


def la_phieu(ten):
	return la_ma(ten) and bool(frappe.db.exists(DT, ten))


def _ngan_hang(ma):
	return (frappe.db.get_value("Bank", ma, "bank_name") or ma) if ma else ""


def doc(ten):
	"""Phiếu hoàn tiền dưới dạng hồ sơ, cho mọi hàm của lo_chi đọc."""
	from vagabond import hoan_tien as ht

	d = frappe.get_doc(DT, ten)
	cty = (frappe.db.get_value("Sales Invoice", d.hoa_don, "company") if d.hoa_don else "") or ht._cong_ty()
	tk = ht.tk_chi(cty)
	ten_khach = d.ten_tk or (frappe.db.get_value("Customer", d.khach, "customer_name") if d.khach else "") or "Khách"
	return frappe._dict(
		doctype=DT, name=d.name, loai=lc.LOAI_HOAN_TIEN, trang_thai=trang_thai(d.trang_thai), nha_cung_cap=None,
		ten_ncc=ten_khach, email_ncc="", ten_nhan=d.ten_tk or "", stk_nhan=d.so_tk or "", ngan_hang_nhan=_ngan_hang(d.ngan_hang),
		tong_tien=flt(d.so_tien), con_lai=flt(d.so_tien), ngay=getdate(d.creation), tk_chi=tk,
		company=cty, paid_from=frappe.db.get_value("Bank Account", tk, "account") if tk else "", dong=[],
		noi_dung=noi_dung(ht._noi_dung_dung(d, chi_doc=True), d.name))


def soat(ten):
	"""(ly, nhac) từ máy soát phiếu. Phiếu đã khớp tiền ra thì không còn gì để soát."""
	from vagabond import soat_hoan_tien as s
	from vagabond.loi_csdl import chet_giao_dich

	try:
		d = s._cho_chi(ten)
		return doc_soat(s._doc(d)[0]) if d else ([], [])
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "lo_chi: soat phieu hoan %s" % ten)
		return [(lc.XEM, "Máy chưa soát được phiếu này. Mở phiếu hoàn tiền xem bằng chứng trước khi chuyển.")], []


def chan_vao_lo(ten):
	"""Chỉ phiếu còn chờ chi, tiền chưa ra, mới vào lô."""
	d = frappe.db.get_value(DT, ten, ["trang_thai", "da_doi_soat"], as_dict=True)
	if d.trang_thai != "Cho chi" or cint(d.da_doi_soat):
		frappe.throw("Phiếu hoàn %s không còn chờ chi, không đưa vào lô chi." % ten)


def cho_man(ds_ten):
	"""{mã: dòng kiểu hồ sơ} cho các phiếu hoàn trong danh sách mã của lô."""
	from vagabond.hoan_tien import NHAN_TRANG_THAI

	return {r.name: frappe._dict(name=r.name, trang_thai=trang_thai(r.trang_thai), nhan_hoan=NHAN_TRANG_THAI.get(r.trang_thai, r.trang_thai),
		nha_cung_cap="", email_ncc="", email_da_gui=0, email_gui_luc=None)
		for r in frappe.get_all(DT, filters={"name": ["in", list(ds_ten)]}, fields=["name", "trang_thai"], limit_page_length=0)} if ds_ten else {}


def ung_vien():
	"""Phiếu hoàn đang chờ chi, tiền chưa ra. Không giới hạn ngày: phiếu cũ còn treo vẫn phải thấy."""
	from vagabond import hoan_tien as ht

	tk = {}
	ra = []
	for x in frappe.get_all(DT, filters={"trang_thai": "Cho chi", "da_doi_soat": 0, "so_tien": [">", 0]},
			fields=["name", "creation", "hoa_don", "ten_tk", "so_tk", "so_tien"], order_by="creation asc", limit_page_length=0):
		if not la_ma(x.name):
			continue
		cty = (frappe.db.get_value("Sales Invoice", x.hoa_don, "company") if x.hoa_don else "") or ht._cong_ty()
		if cty not in tk:
			tk[cty] = ht.tk_chi(cty)
		ra.append({"ho_so": x.name, "ten_ncc": x.ten_tk or "Khách", "ncc": "", "trang_thai": lc.HS_DA_DUYET, "nhan": "Chờ chi",
			"so_tien": flt(x.so_tien), "ngay": str(getdate(x.creation)), "co_tk": bool((x.so_tk or "").strip()), "co_email": False,
			"loai": lc.LOAI_HOAN_TIEN, "tk_chi": tk[cty]})
	return ra


def sepay(ds_ten, bo_dong=()):
	"""Tiền ra RIÊNG của từng phiếu hoàn, cùng dạng `ho_so_tt._sepay_theo_ma_app`.

	Phiếu đã khớp thì theo đúng bộ sao kê nó giữ. bo_dong: các dòng gộp của lô, để
	`lo_chi.chia_gop` chia, không tính là dòng riêng."""
	from vagabond import bo_sao_ke_db as bs
	from vagabond import hoan_tien as ht

	if not ds_ten:
		return {}
	ra, cho = {}, []
	for d in frappe.get_all(DT, filters={"name": ["in", list(ds_ten)]}, fields=["name", "creation", "so_tien", "ma_gd", "da_doi_soat",
			"hoa_don", "loai_hoan", "ma_don_pancake", bs.O_BO], limit_page_length=0):
		giu = bs.doc_hien_tai(d)["dong"]
		gd = [x["name"] for x in giu] or [x for x in [str(d.ma_gd or "").strip()] if x]
		if gd or cint(d.da_doi_soat):
			if not set(gd) & set(bo_dong):
				ra[d.name] = {"chi": sum(flt(x["phan_bo"]) for x in giu) or flt(d.so_tien), "so_gd": 1, "ma_gd": gd[0] if gd else "", "ds_gd": gd}
			continue
		cho.append(d)
	if not cho:
		return ra
	hang = frappe.db.sql("""select name, description, reference_number, withdrawal, date from `tabBank Transaction`
		where docstatus = 1 and withdrawal > 0 and ifnull(deposit, 0) = 0 and date >= %s""",
		(min(getdate(d.creation) for d in cho),), as_dict=True)
	hang = [g for g in hang if g.name not in set(bo_dong)]
	for d in cho:
		da_co_chu = None
		for g in dong_cua_phieu(d.name, ht.ma_do_soat(d), [g for g in hang if getdate(g.date) >= getdate(d.creation)]):
			if da_co_chu is None:
				da_co_chu = ht._gd_da_chiem(tru_ho_so=d.name)
			con = bs.con_lai(frappe.get_doc("Bank Transaction", g.name), frappe._dict(doctype=DT, name=d.name))
			if con <= 0 or g.name in da_co_chu:
				continue
			o = ra.setdefault(d.name, {"chi": 0.0, "so_gd": 0, "ma_gd": g.name, "ngay": str(g.date or ""), "ds_gd": []})
			o["chi"] += con
			o["so_gd"] += 1
			o["ds_gd"].append(g.name)
	return ra


def noi_dinh(ten):
	"""Chỗ đính uỷ nhiệm chi: phiếu chi nếu đã có, chưa có thì tạm ở phiếu hoàn."""
	pc = frappe.db.get_value(DT, ten, "phieu_chi")
	return ("Payment Entry", pc) if pc and frappe.db.exists("Payment Entry", pc) else (DT, ten)


def unc_tho(ten):
	"""Các tờ uỷ nhiệm chi của phiếu, ở phiếu hoàn hay ở phiếu chi."""
	ra = []
	for dt, ma in dict.fromkeys([(DT, ten), noi_dinh(ten)]):
		ra += frappe.get_all("File", filters={"attached_to_doctype": dt, "attached_to_name": ma, ths.O_LOAI: LOAI_UNC},
			fields=list(dict.fromkeys(COT_UNC + ths.cot())), order_by="creation asc", limit_page_length=0)
	return ra


def ghi_vet_unc(ten):
	frappe.db.set_value(DT, ten, {"nguoi_dinh_unc": frappe.session.user, "ngay_dinh_unc": now_datetime()}, update_modified=False)


def chuyen_unc(ten, phieu_chi):
	"""Tờ uỷ nhiệm chi về trước khi có phiếu chi thì chuyển sang phiếu chi vừa sinh. Gọi trong
	`hoan_tien._sinh_va_ghi_loi`, nên lối nào sinh chứng từ cũng không bỏ sót tờ nào."""
	for f in frappe.get_all("File", filters={"attached_to_doctype": DT, "attached_to_name": ten, ths.O_LOAI: LOAI_UNC}, pluck="name", limit_page_length=0):
		frappe.db.set_value("File", f, {"attached_to_doctype": "Payment Entry", "attached_to_name": phieu_chi}, update_modified=False)


def vet(ten, cau):
	try:
		frappe.get_doc(DT, ten).add_comment("Comment", cau)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "lo_chi: ghi vet phieu hoan")


def ghi_nhan(ten, so_tien, dong_gop=""):
	"""Khớp lệnh chi rồi Hoàn thành một phiếu hoàn. Trả câu lý do khi chưa được, "" khi xong.

	dong_gop: dòng sao kê gộp cả lô đã chia đúng cho phiếu này, "" khi phiếu có dòng riêng.
	Hai bước đều tự commit như nút trên phiếu: dừng sau bước một thì tiền ra đã khớp, lượt sau
	làm tiếp bước hai, không khớp và không ghi sổ lần hai."""
	from vagabond import bo_sao_ke_luong as bl
	from vagabond import hoan_tien as ht

	d = frappe.get_doc(DT, ten)
	if d.trang_thai == "Hoan thanh":
		return ""
	if d.trang_thai == "Da huy":
		return "Phiếu hoàn đã bị từ chối. Tiền đã ra thì lập phiếu thu lại."
	if abs(flt(d.so_tien) - flt(so_tien)) > lc.DUNG_SAI:
		return "Số trên lô %s đ khác số trên phiếu hoàn %s đ. Bấm Kiểm lại." % (lc.tien_vn(so_tien), lc.tien_vn(d.so_tien))
	if not unc_tho(ten):
		return "Chưa có uỷ nhiệm chi. Tải tệp zip UNC của lô từ BIZ MBBank rồi bấm lại."
	if not cint(d.da_doi_soat):
		gd = dong_gop
		if not gd:
			o = sepay([ten]).get(ten) or {}
			if o.get("so_gd") != 1 or abs(flt(o.get("chi")) - flt(d.so_tien)) > lc.DUNG_SAI:
				return "Chưa có đúng một dòng tiền ra đúng số tiền của phiếu trên sao kê."
			gd = o["ma_gd"]
		kq = bl.khop("hoan_tien", ten, [{"name": gd, "phan_bo": flt(d.so_tien)}])
		if kq.get("loi"):
			return kq["loi"]
	elif ht.ket_chung_tu(d):
		ht._sinh_va_ghi_loi(ten)
	d = frappe.get_doc(DT, ten)
	if not d.phieu_chi:
		return d.get("loi_sinh_ct") or "Tiền ra đã khớp nhưng chưa có phiếu chi. Mở phiếu hoàn bấm Sinh lại chứng từ."
	ht.hoan_thanh(ten)
	return ""

# -*- coding: utf-8 -*-
"""v747 Lên đơn chat thẳng vào ERP: đơn ở thẻ Tạo đơn của Chat tư vấn khách thành
Phiếu đặt (Sales Order) mã VGByymmDnnnn (trước v778 là CHTyymmDnnnn), không gửi sang Pancake POS.

Anh Việt chọn 08/12/2026 ("Làm luôn lên thẳng ERP", "đâu có dùng Pancake nữa").
Có công tắc "Lên đơn chat vào ERP" (Vagabond Cai Dat Hop Thu.len_don_erp),
mặc định TẮT: tắt thì hop_thu_don.len_don vẫn gửi Pancake như v729.

DÒNG TIỀN: dùng lại NGUYÊN bộ máy tiền ứng trước của Bánh sỉ trả trước và Bánh
thiết kế riêng (ung_truoc_don.py), không viết bộ khớp thứ hai:
  1. Tạo đơn: Sales Order đã ghi sổ, giá đọc lại ở máy chủ (hop_thu_don._gia_mon),
     phí giao là dòng dịch vụ, giảm giá là chiết khấu trên tổng, mẫu thuế "đã gồm
     trong giá". Chưa bút toán, chưa trừ kho. Bánh ổ giữ chỗ trên Kiểm bánh ngay
     (dat_banh.dem_giu_cho đọc Sales Order).
  2. Gửi QR: anh Việt chọn 08/12 TÀI KHOẢN ẢO như Pancake (khách sửa nội dung
     chuyển khoản vẫn khớp được). SePay "tài khoản ảo theo đơn hàng" trên tài
     khoản Shinhan doanh nghiệp: mỗi lần xin là một số tài khoản ảo riêng, chỉ
     nhận ĐÚNG số tiền (SePay đăng ký điều kiện số tiền với ngân hàng), mã đơn
     SePay = mã đơn (thêm L2, L3... khi xin lại sau hết hạn). MB không có loại
     này trên SePay. Mã QR dựng TẠI MÁY từ số tài khoản ảo (qr_chuyen_khoan),
     nội dung vẫn là mã đơn. Khách nhận LINK trang QR (Vagabond Yeu Cau TT, trang
     /tt đọc qua thanh_toan.xem), không bao giờ nhận số tài khoản trong chat.
  3. Tiền về: SePay gửi giao dịch kèm ô `code` = mã đơn SePay; sepay.webhook ghi
     vào ô vgb_ma_sepay của dòng sao kê. ung_truoc_don.khop đọc mã ở ô đó HOẶC
     trong nội dung, chiếm dòng sao kê (sổ đối soát chung, ô vgb_gd_tkr), lập
     phiếu thu ứng trước NHÁP trỏ đúng phiếu đặt;
     kế toán đính giấy báo Có rồi ghi sổ (luật chị Dung 16/08). Lần đầu phải
     chuyển đủ cả đơn (trả trước toàn bộ), chuyển thiếu thì máy không lập phiếu,
     dòng tiền nằm ở Sao kê chưa có chứng từ cho kế toán xem.
  4. Ngày giao: hoá đơn lập TỪ phiếu đặt, "Trả trước", cấn đúng phiếu thu đã ghi
     sổ (chặng 2, cùng luồng banh_si.giao_hang).

Tiền mặt khi nhận: phiếu đặt mang cách trả "Tiền mặt", không có QR; quầy thu
ở ngày nhận (chặng 2). Thẻ qua link chưa mở cho đơn ERP.

Phần THUẦN nằm trên dòng `import frappe`; kiểm ở
vagabond/khung/kiem_thu/thu_don_chat_erp_747.py.
"""

import re

from vagabond import link_ngan
from vagabond import ma_don_chat as _mdc

# v778 mã mới VGB2612D0123 (anh Việt chọn 10/12/2026); đơn cũ CHT... giữ mã và
# vẫn khớp tiền. Hình dạng mã ở MỘT nơi: ma_don_chat.py.
TIEN_TO_MA = _mdc.TIEN_TO
RE_MA = _mdc.RE_MA
SO = "Sales Order"
YC = "Vagabond Yeu Cau TT"
SEPAY_V2 = "https://userapi.sepay.vn/v2"
BIN_SHINHAN = "970424"
# Hạn một số tài khoản ảo: 3 ngày (Shinhan mặc định 1 ngày, tối đa 30). Hết hạn
# thì nút Gửi QR xin số mới với mã đơn SePay mới (VGB...L2).
HAN_VA_GIAY = 3 * 86400
CD = "Vagabond Cai Dat Hop Thu"
NGUON_TK = "Chat tư vấn khách"
PT_CK = "Chuyển khoản"
PT_TM = "Tiền mặt"
# v751 (anh Việt 08/12 "em chốt luôn cách ghi sổ"): Thẻ qua link đi đúng đường
# OnePay của đơn đặt trước tại quầy anh đã duyệt (v637, onepay_dat): OnePay báo
# thành công thì GHI SỔ NGAY phiếu thu ứng trước của đúng phiếu đặt, phương thức
# OnePay, quầy Sales Online, biên nhận OnePay đính kèm.
PT_THE = "OnePay"
# Cách thanh toán của thẻ Tạo đơn -> cách trả ghi trên phiếu đặt. "the" (thẻ qua
# link) CHƯA mở cho đơn ERP: không có mặt ở đây thì cach_tra trả lỗi.
CACH_TRA = {"chuyen_khoan": PT_CK, "tien_mat": PT_TM, "the": PT_THE}
LECH = 1.0


ma_tiep_theo = _mdc.ma_tiep_theo


def cach_tra(ma_tt):
	"""(tên cách trả trên phiếu đặt, câu lỗi). THUẦN."""
	ten = CACH_TRA.get(ma_tt)
	if ten:
		return ten, ""
	return "", "Chưa chọn cách thanh toán."


def dong_phieu_dat(p, ma_phi_giao):
	"""Các dòng và chiết khấu của phiếu đặt từ bản nháp ĐÃ làm sạch và đã gắn giá
	máy chủ. THUẦN. Tổng lấy từ MỘT nơi tính (hop_thu_thuan.tong_don), phiếu đặt
	phải ra đúng số đó (máy chủ so lại sau khi ERPNext tính).

	v1365: giảm của combo hạ thẳng đơn giá bánh trong combo (combo_don.theo_mon, như đơn trong sổ ERP và Pancake),
	không nằm trong `giam` vì ERPNext rải `giam` sang cả món lẻ và phí giao.

	Trả {dong: [...], giam, tong, phi}."""
	from vagabond import combo_don
	from vagabond import hop_thu_thuan as t

	p = p or {}
	ngay = str(p.get("ngay") or "")[:10]
	tong = t.tong_don(p)
	rieng, da_giam = combo_don.theo_mon(p), 0
	dong = []
	for x in p.get("mon") or []:
		sl = int(x.get("sl") or 0)
		gia = max(0, int(float(x.get("gia") or 0)))
		if sl <= 0:
			continue
		phan = min(rieng.get(x["ma"], 0), gia * sl)
		rieng[x["ma"]] = rieng.get(x["ma"], 0) - phan
		da_giam += phan
		dong += [{"item_code": x["ma"], "qty": n, "rate": g, "price_list_rate": gia, "delivery_date": ngay}
			for n, g in combo_don.chia_dong(sl, gia, phan)]
	if tong["phi_khach"] > 0:
		dong.append({"item_code": ma_phi_giao, "qty": 1, "rate": tong["phi_khach"], "price_list_rate": tong["phi_khach"],
			"delivery_date": ngay})
	return {"dong": dong, "giam": tong["giam"] - da_giam, "tong": tong["tong"], "phi": tong["phi_khach"]}


def ghi_chu(p, ma_nhap, ten_sales, nguon_chu, ten_cua_hang=""):
	"""Ghi chú phiếu đặt: dòng của ghi chú đơn Pancake (một nguồn) cộng người
	nhận, địa chỉ, ngày giờ nhận. THUẦN."""
	from vagabond import hop_thu_thuan as t

	p = p or {}
	dong = [t.ghi_chu_don(p, ma_nhap, ten_sales, nguon_chu, ten_cua_hang)]
	ten = str(p.get("ten") or "").strip()
	sdt = re.sub(r"\D", "", str(p.get("sdt") or ""))
	dong.append("Người đặt: %s %s" % (ten, sdt))
	if not p.get("nguoi_nhan_la_nguoi_dat"):
		dong.append("Người nhận: %s %s" % (str(p.get("ten_nhan") or "").strip(), re.sub(r"\D", "", str(p.get("sdt_nhan") or ""))))
	if not p.get("tai_quay"):
		dong.append("Giao tới: %s" % str(p.get("dia_chi") or "").strip())
	dong.append("Nhận ngày %s, khung %s" % (str(p.get("ngay") or ""), str(p.get("khung_gio") or "")))
	if loi_chuc(p):
		dong.append("Lời chúc in trên cờ: %s" % loi_chuc(p))
	return "\n".join(dong)[:3000]


def loi_chuc(p):
	"""Lời chúc in trên cờ của thẻ Tạo đơn (cùng trần 200 ký tự như bản nháp). THUẦN."""
	return str((p or {}).get("loi_chuc") or "").strip()[:200]


def ma_don_sepay(ma, lan):
	"""Mã đơn gửi SePay: lần 1 là chính mã đơn, lần sau thêm L<lần>. Shinhan nhận
	6-15 ký tự chữ số; chữ L đứng sau mã nên khop_sao_ke.co_ma vẫn thấy mã đơn. THUẦN."""
	ma = str(ma or "")
	return ma if int(lan or 1) <= 1 else "%sL%d" % (ma, int(lan))


def dung_lai_yeu_cau(cu, so_tien, bay_gio):
	"""Trong các yêu cầu đang chờ trả, yêu cầu nào dùng lại được: đúng số tiền và
	tài khoản ảo chưa hết hạn (còn ít nhất 10 phút). Trả tên hoặc "". THUẦN.
	cu: [{name, so_tien, vgb_het_han (datetime hoặc None)}]."""
	import datetime as _dt

	for x in cu or []:
		if int(float(x.get("so_tien") or 0)) != int(so_tien):
			continue
		han = x.get("vgb_het_han")
		if han and han - _dt.timedelta(minutes=10) <= bay_gio:
			continue
		return x.get("name") or ""
	return ""


def doc_tra_loi_sepay(ma_http, j):
	"""Phản hồi tạo đơn SePay -> (dữ liệu, câu lỗi cho Sales). THUẦN. Không bao giờ
	đưa số tài khoản vào câu lỗi."""
	j = j if isinstance(j, dict) else {}
	d = j.get("data") if isinstance(j.get("data"), dict) else {}
	if ma_http in (200, 201) and d.get("va_number") and d.get("order_code"):
		return d, ""
	ma = str(j.get("code") or j.get("error") or "")
	if ma_http == 409:
		return {}, "SePay báo trùng mã đơn nhiều lần. Báo quản trị hệ thống."
	if ma in ("shinhan_connection_error",) or ma_http in (502, 503, 504):
		return {}, "Ngân hàng Shinhan chưa trả lời. Chờ vài phút rồi bấm Gửi QR lại."
	if ma_http in (401, 403):
		return {}, "SePay từ chối khoá API. Báo quản trị hệ thống kiểm khoá API trong SePay Settings."
	if ma_http == 400:
		return {}, "Tài khoản Shinhan chưa được SePay bật tài khoản ảo theo đơn hàng. Báo quản trị hệ thống."
	return {}, "SePay chưa cấp được tài khoản ảo (mã %s%s). Báo quản trị hệ thống." % (ma_http, (", " + ma) if ma else "")


def con_phai_thu(tong, ds_phieu):
	"""Một nguồn: ung_truoc_don.con_phai_thu. THUẦN."""
	from vagabond.ung_truoc_don import con_phai_thu as _c

	return _c(tong, ds_phieu)


def tom_tat_tien(tong, ds_phieu):
	"""Tiền của đơn cho màn hình: đã chuyển (kể cả phiếu nháp đã chiếm sao kê),
	đã ghi sổ, còn phải thu. THUẦN."""
	song = [p for p in ds_phieu or [] if int(p.get("docstatus") or 0) < 2]
	da = sum(float(p.get("so_tien") or 0) for p in song)
	ghi = sum(float(p.get("so_tien") or 0) for p in song if int(p.get("docstatus") or 0) == 1)
	nhap = len([p for p in song if int(p.get("docstatus") or 0) == 0])
	return {"tong": round(float(tong or 0)), "da_chuyen": round(da), "da_ghi_so": round(ghi), "phieu_nhap": nhap,
		"con_lai": con_phai_thu(tong, ds_phieu)}


# ------------------------------------------------------------- chạm Frappe

import frappe  # noqa: E402
from frappe.utils import cint, flt, now_datetime, nowdate  # noqa: E402

TRUONG_MOI = {
	SO: [
		{"fieldname": "vgb_cht_ma", "label": "Mã đơn chat tư vấn", "fieldtype": "Data", "insert_after": "vgb_si_lan",
			"read_only": 1, "no_copy": 1, "in_standard_filter": 1, "search_index": 1,
			"description": "Mã khách ghi khi chuyển khoản. Máy điền khi Sales lên đơn ở Chat tư vấn khách."},
		{"fieldname": "vgb_cht_tt", "label": "Cách trả đơn chat", "fieldtype": "Data", "insert_after": "vgb_cht_ma",
			"read_only": 1, "no_copy": 1, "description": "Chuyển khoản (mã QR của đơn) hoặc Tiền mặt (trả khi nhận)."},
		{"fieldname": "vgb_cht_diem", "label": "Điểm bán làm và giao", "fieldtype": "Data", "insert_after": "vgb_cht_tt",
			"read_only": 1, "no_copy": 1, "in_standard_filter": 1},
		{"fieldname": "vgb_cht_tai_quay", "label": "Khách nhận tại quầy", "fieldtype": "Check", "insert_after": "vgb_cht_diem",
			"read_only": 1, "no_copy": 1},
		{"fieldname": "vgb_cht_khung", "label": "Khung giờ nhận", "fieldtype": "Data", "insert_after": "vgb_cht_tai_quay",
			"read_only": 1, "no_copy": 1},
		# DUY NHẤT: một bản nháp Chat tư vấn ra đúng một phiếu đặt, kể cả khi hai
		# lượt bấm lọt qua khoá hàng của bản nháp.
		{"fieldname": "vgb_cht_nhap", "label": "Mã nháp chat tư vấn", "fieldtype": "Data", "insert_after": "vgb_cht_khung",
			"read_only": 1, "hidden": 1, "no_copy": 1, "unique": 1},
		# Codex #683: đường Pancake đưa lời chúc vào note_print; đơn ERP giữ ở ô riêng
		# cho bộ phận làm bánh đọc và in.
		{"fieldname": "vgb_cht_loi_chuc", "label": "Lời chúc in trên cờ", "fieldtype": "Small Text", "insert_after": "vgb_cht_nhap",
			"read_only": 1, "no_copy": 1, "description": "Sales ghi ở thẻ Tạo đơn của Chat tư vấn khách."},
	],
	YC: [
		{"fieldname": "vgb_ngan_hang", "label": "Ngân hàng nhận (đơn ERP)", "fieldtype": "Data", "insert_after": "ghi_chu",
			"read_only": 1, "description": "Đơn lên thẳng ERP: tên ngân hàng của tài khoản nhận tiền hiện trên trang QR."},
		{"fieldname": "vgb_chu_tk", "label": "Chủ tài khoản (đơn ERP)", "fieldtype": "Data", "insert_after": "vgb_ngan_hang",
			"read_only": 1},
		{"fieldname": "vgb_sepay_don", "label": "Mã đơn SePay (tài khoản ảo)", "fieldtype": "Data", "insert_after": "vgb_chu_tk",
			"read_only": 1},
		{"fieldname": "vgb_het_han", "label": "Tài khoản ảo hết hạn lúc", "fieldtype": "Datetime", "insert_after": "vgb_sepay_don",
			"read_only": 1},
	],
	"Bank Transaction": [
		{"fieldname": "vgb_ma_sepay", "label": "Mã đơn SePay", "fieldtype": "Data", "insert_after": "reference_number",
			"read_only": 1, "allow_on_submit": 1, "no_copy": 1, "search_index": 1,
			"description": "Ô code SePay gửi kèm giao dịch: mã đơn của tài khoản ảo theo đơn hàng (đơn chat VGB, đơn cũ CHT)."},
	],
}


def bat():
	"""Công tắc "Lên đơn chat vào ERP". Chưa từng lưu (None) là tắt. v965: đã bỏ Pancake thì đơn chat
	vào chung sổ đơn ERP với đơn web, đơn tặng (cua_don), không đi đường riêng này."""
	from vagabond import cua_don

	if cua_don.bat():
		return 0
	v = frappe.db.sql("select value from `tabSingles` where doctype=%s and field='len_don_erp'", (CD,))
	return 1 if v and cint(v[0][0]) else 0


def _cong_ty():
	return frappe.db.get_single_value("Global Defaults", "default_company")


def _quay():
	from vagabond import diem_ban
	from vagabond.ung_truoc_don import quay_chuyen_khoan

	return quay_chuyen_khoan(diem_ban.ds(chi_bat=True))


def _ma_moi():
	hom_nay = str(nowdate())
	dau = ma_tiep_theo("", hom_nay)[:-4]
	cuoi = frappe.db.sql("select vgb_cht_ma from `tabSales Order` where vgb_cht_ma like %s order by vgb_cht_ma desc "
		"limit 1 for update", (dau + "%",))
	ma = ma_tiep_theo(cuoi[0][0] if cuoi else "", hom_nay)
	for _ in range(50):
		if not frappe.db.exists(SO, {"vgb_cht_ma": ma}):
			return ma
		ma = ma_tiep_theo(ma, hom_nay)
	frappe.throw("Chưa sinh được mã đơn. Bấm Tạo đơn lại.")


def _kho_mac_dinh(ma, cty):
	if not frappe.db.get_value("Item", ma, "is_stock_item"):
		return None
	return (frappe.db.get_value("Item Default", {"parent": ma, "company": cty}, "default_warehouse")
		or frappe.db.get_single_value("Stock Settings", "default_warehouse"))


def phieu_cua_nhap(ma_nhap, khoa=False):
	return frappe.db.get_value(SO, {"vgb_cht_nhap": ma_nhap, "docstatus": ["<", 2]}, "name", for_update=khoa)


def khach_cua(khach, sdt, ten):
	"""Khách của phiếu đặt: hồ sơ đã nối ở hội thoại, không có thì tìm hay tạo theo
	số điện thoại (một cửa chung nhap_khach.khach_cho_don)."""
	if khach and frappe.db.exists("Customer", khach):
		return khach
	from vagabond.nhap_khach import khach_cho_don

	return khach_cho_don(sdt, ten, NGUON_TK)


def lap_phieu_dat(ma_nhap, p, khach, ten_sales, nguon_chu, cua_hang):
	"""Sales Order đã ghi sổ cho MỘT bản nháp. Bên gọi đã khoá hàng bản nháp và
	soát đủ điều kiện (thieu_de_len_don). Có phiếu của bản nháp rồi thì trả phiếu đó."""
	from vagabond import ban_hang
	from vagabond.hoa_don_thue_vnd import nap_mau_thue
	from vagabond.thu_tien import nang_quyen_lap_phieu

	cu = phieu_cua_nhap(ma_nhap, khoa=True)
	if cu:
		return frappe.get_doc(SO, cu)
	tt, loi = cach_tra(p.get("thanh_toan"))
	if loi:
		frappe.throw(loi)
	cty = _cong_ty()
	with nang_quyen_lap_phieu():
		d = dong_phieu_dat(p, ban_hang._item_phi_giao() if _co_phi(p) else "")
		so = frappe.new_doc(SO)
		so.company = cty
		so.customer = khach
		so.order_type = "Sales"
		so.transaction_date = nowdate()
		so.delivery_date = str(p["ngay"])[:10]
		so.currency = "VND"
		so.conversion_rate = 1
		so.ignore_pricing_rule = 1
		so.vgb_cht_ma = _ma_moi()
		so.vgb_cht_tt = tt
		so.vgb_cht_diem = str(p.get("cua_hang") or "").strip().upper()
		so.vgb_cht_tai_quay = 1 if p.get("tai_quay") else 0
		so.vgb_cht_khung = str(p.get("khung_gio") or "")[:40]
		so.vgb_cht_nhap = ma_nhap
		so.vgb_cht_loi_chuc = loi_chuc(p)
		for x in d["dong"]:
			kho = _kho_mac_dinh(x["item_code"], cty)
			so.append("items", dict(x, warehouse=kho) if kho else x)
		if d["giam"] > 0:
			so.apply_discount_on = "Grand Total"
			so.discount_amount = d["giam"]
		# Giá niêm yết ĐÃ GỒM VAT: cùng mẫu thuế "đã gồm trong giá" với hoá đơn bán
		# của app, để tổng phiếu đặt bằng đúng số khách thấy ở thẻ Tạo đơn.
		nap_mau_thue(so)
		ghi = ghi_chu(p, ma_nhap, ten_sales, nguon_chu, (cua_hang or {}).get("nhan") or "")
		so.flags.ignore_permissions = True
		so.insert(ignore_permissions=True)
		tong = flt(so.rounded_total) or flt(so.grand_total)
		if abs(tong - d["tong"]) > LECH:
			frappe.log_error("Phiếu đặt %s tổng %s khác tổng thẻ Tạo đơn %s" % (so.name, tong, d["tong"]),
				"don_chat_erp: tổng phiếu đặt lệch")
			frappe.throw("Tổng phiếu đặt ERP tính ra %s khác tổng trên thẻ Tạo đơn %s. Chưa lên đơn; báo quản trị hệ thống."
				% (_vnd(tong), _vnd(d["tong"])))
		so.add_comment("Comment", ghi.replace("\n", "<br>"))
		so.submit()
	return so


def _co_phi(p):
	from vagabond import hop_thu_thuan as t

	return t.tong_don(p)["phi_khach"] > 0


def _vnd(x):
	return "{:,.0f}".format(round(flt(x))).replace(",", ".") + " đ"


def tom_tat(so_name, khoa=False):
	"""Tiền của một phiếu đặt chat: đọc phiếu thu chưa huỷ (một nguồn ung_truoc_don)."""
	from vagabond import ung_truoc_don as utd

	# Codex #688 vòng 2: trong khoá phải đọc có khoá (for update), không thì REPEATABLE
	# READ trả ảnh chụp cũ và đơn vừa huỷ ở phiên khác vẫn hiện còn hiệu lực.
	so = frappe.db.get_value(SO, so_name, ["name", "vgb_cht_ma", "vgb_cht_tt", "rounded_total", "grand_total", "docstatus",
		"status"], as_dict=True, for_update=khoa)
	if not so:
		return None
	tong = flt(so.rounded_total) or flt(so.grand_total)
	return dict(tom_tat_tien(tong, utd.ds_phieu(so_name, khoa=khoa)), ma=so.vgb_cht_ma, cach=so.vgb_cht_tt,
		phieu_dat=so.name, huy=1 if int(so.docstatus or 0) == 2 or so.status in ("Closed", "Cancelled") else 0)


def trang_thai_the(tt, da_giao):
	"""Khuôn trạng thái onepay_dat đọc (da_huy, da_giao, cho) từ tom_tat. THUẦN."""
	if not tt or tt.get("huy"):
		return "da_huy"
	return "da_giao" if da_giao else "cho"


def tom_tat_the(so_name, khoa=False):
	"""tom_tat theo khuôn onepay_dat (ma, khach, tong, con_lai, trang_thai) để trang
	/tra-the và ghi nhận OnePay dùng chung cho đơn chat (v751)."""
	tt = tom_tat(so_name, khoa=khoa)
	so = frappe.db.get_value(SO, so_name, ["customer_name", "customer", "per_billed", "status"], as_dict=True,
		for_update=khoa) or {}
	da_giao = flt(so.get("per_billed")) >= 100 or so.get("status") == "Completed"
	return {"ma": (tt or {}).get("ma"), "khach": so.get("customer_name") or so.get("customer") or "",
		"tong": flt((tt or {}).get("tong")), "con_lai": flt((tt or {}).get("con_lai")), "trang_thai": trang_thai_the(tt, da_giao)}


def khoa_phieu(so_name):
	r = frappe.db.sql("select name from `tabSales Order` where name=%s and ifnull(vgb_cht_ma,'')!='' for update", (so_name,))
	if not r:
		frappe.throw("Không có phiếu đặt chat %s." % so_name)


def link_the(so_name):
	"""Link trang trả thẻ OnePay của phiếu đặt chat trả thẻ (gửi khách qua chat)."""
	from vagabond import onepay as op
	from vagabond import onepay_dat

	tt = tom_tat(so_name)
	if not tt or tt["huy"]:
		frappe.throw("Phiếu đặt đã huỷ hoặc đóng, không gửi link thẻ.")
	if tt["cach"] != PT_THE:
		frappe.throw("Đơn này không chọn Thẻ qua link.")
	if int(tt["con_lai"]) <= 0:
		frappe.throw("Đơn %s đã nhận đủ tiền, không cần gửi link nữa." % tt["ma"])
	if not op.dung_duoc():
		frappe.throw("Thanh toán thẻ OnePay đang tắt. Bật ở Cài đặt lõi và API, mục Thanh toán thẻ OnePay.")
	return tt, onepay_dat.link_don(tt["ma"])


def _tk_va():
	v = frappe.db.sql("select value from `tabSingles` where doctype=%s and field='sepay_va_tk'", (CD,))
	return str(v[0][0] or "").strip() if v else ""


def _tao_don_sepay(ba, ma_sepay, so_tien):
	"""POST /v2/bank-accounts/{ba}/orders. Trả (mã http, json). Lỗi mạng: (0, {})."""
	try:
		import requests
	except ImportError:  # CI tay không
		return 0, {}
	tk = frappe.get_doc("SePay Settings").get_password("api_token", raise_exception=False) or ""
	if not tk:
		frappe.throw("SePay Settings chưa có khoá API nên chưa xin được tài khoản ảo. Báo quản trị hệ thống.")
	try:
		r = requests.post("%s/bank-accounts/%s/orders" % (SEPAY_V2, ba), timeout=30,
			headers={"Authorization": "Bearer " + tk, "Content-Type": "application/json"},
			json={"order_code": ma_sepay, "amount": int(so_tien), "duration": HAN_VA_GIAY, "with_qrcode": 0})
		try:
			j = r.json() if r.content else {}
		except ValueError:
			j = {}
		return r.status_code, j
	except Exception:
		frappe.log_error(frappe.get_traceback(), "don_chat_erp: gọi SePay tạo tài khoản ảo")
		return 0, {}


def yeu_cau_qr(so_name, sdt, ten_khach):
	"""Yêu cầu thanh toán (trang QR) cho phần còn phải thu của phiếu đặt, bằng TÀI
	KHOẢN ẢO SePay theo đơn (Shinhan). Cùng số tiền và tài khoản ảo còn hạn thì
	dùng lại yêu cầu cũ; số đổi hay hết hạn thì huỷ yêu cầu cũ, xin số mới."""
	from frappe.utils import add_to_date, get_datetime

	from vagabond import qr_chuyen_khoan
	from vagabond.lib import sdt84

	ba = _tk_va()
	frappe.db.sql("select name from `tabSales Order` where name=%s for update", (so_name,))
	tt = tom_tat(so_name, khoa=True)
	if not tt or tt["huy"]:
		frappe.throw("Phiếu đặt đã huỷ hoặc đóng, không gửi mã QR.")
	if tt["cach"] != PT_CK:
		frappe.throw("Đơn này trả %s, không gửi mã QR." % (tt["cach"] or "cách khác").lower())
	con = int(tt["con_lai"])
	if con <= 0:
		frappe.throw("Đơn %s đã nhận đủ tiền, không cần gửi mã QR nữa." % tt["ma"])
	cu = frappe.get_all(YC, filters={"ma_don": tt["ma"], "tinh_trang": "Cho thanh toan"},
		fields=["name", "so_tien", "vgb_het_han"], order_by="creation desc", limit_page_length=0)
	bay_gio = now_datetime()
	ten = dung_lai_yeu_cau([dict(x, vgb_het_han=get_datetime(x.vgb_het_han) if x.vgb_het_han else None) for x in cu], con, bay_gio)
	if ten:
		return frappe.get_doc(YC, ten)
	if not ba:
		return _yeu_cau_tk_cong_ty(tt, con, cu, sdt, ten_khach, bay_gio)
	lan = 1 + frappe.db.count(YC, {"ma_don": tt["ma"], "vgb_sepay_don": ["is", "set"]})
	# 409 (trùng mã): lượt trước đã xin được ở SePay nhưng chưa lưu được ở đây
	# (lỗi giữa chừng, lùi giao dịch). Đếm lại sẽ ra cùng số lần, nên tự lấy lần
	# kế tiếp, tối đa 5 lần, thay vì bắt Sales bấm lại mãi cùng một mã.
	for _ in range(5):
		ma_http, j = _tao_don_sepay(ba, ma_don_sepay(tt["ma"], lan), con)
		if ma_http != 409:
			break
		lan += 1
	d, loi = doc_tra_loi_sepay(ma_http, j)
	if loi:
		frappe.log_error("%s %s" % (ma_http, str(j)[:800]), "don_chat_erp: SePay chưa cấp tài khoản ảo %s" % tt["ma"])
		frappe.throw(loi, title="Chưa gửi được mã QR")
	for x in cu:
		frappe.db.set_value(YC, x.name, "tinh_trang", "Da huy")
	try:
		chuoi = qr_chuyen_khoan.ma_qr({"bin": BIN_SHINHAN, "stk": d["va_number"]}, int(d.get("amount") or con), tt["ma"])
	except ValueError as e:
		frappe.throw("Chưa dựng được mã QR: %s" % e)
	han = get_datetime(d["expired_at"]) if d.get("expired_at") else add_to_date(bay_gio, seconds=HAN_VA_GIAY)
	doc = frappe.new_doc(YC)
	doc.ma_don = tt["ma"]
	doc.ma_bam = link_ngan.ma_thanh_toan(tt["ma"])
	doc.sdt = sdt84(sdt) or ""
	doc.ten_khach = str(ten_khach or "")[:140]
	doc.so_tien = int(d.get("amount") or con)
	doc.tien_hang = tt["tong"]
	doc.phi_giao = 0
	doc.da_tra = tt["da_chuyen"]
	doc.noi_dung_ck = tt["ma"]
	doc.stk_ao = d["va_number"]
	doc.qr_text = chuoi
	doc.tinh_trang = "Cho thanh toan"
	doc.vgb_ngan_hang = d.get("bank_name") or "Shinhan Bank"
	doc.vgb_chu_tk = d.get("va_holder_name") or d.get("account_holder_name") or ""
	doc.vgb_sepay_don = d["order_code"]
	doc.vgb_het_han = han
	doc.gui_luc = bay_gio
	doc.insert(ignore_permissions=True)
	return doc


def _yeu_cau_tk_cong_ty(tt, con, cu, sdt, ten_khach, bay_gio):
	"""v751: chưa khai tài khoản ảo theo đơn (SePay chưa bật cho Shinhan) thì mã QR
	vào tài khoản nhận tiền của nguồn Chat tư vấn khách, nội dung = mã đơn; bộ khớp
	dò mã trong nội dung sao kê như bánh sỉ, thiết kế riêng. Khách sửa mất mã thì
	kế toán gán tay ở màn Sao kê chưa có chứng từ."""
	from vagabond import qr_chuyen_khoan, tai_khoan
	from vagabond.lib import sdt84

	tk = tai_khoan.tk_cho(NGUON_TK, _quay()) or {}
	try:
		chuoi = qr_chuyen_khoan.ma_qr(tk, con, tt["ma"])
	except ValueError as e:
		frappe.throw("Chưa dựng được mã QR: %s" % e)
	for x in cu:
		frappe.db.set_value(YC, x.name, "tinh_trang", "Da huy")
	doc = frappe.new_doc(YC)
	doc.update({"ma_don": tt["ma"], "ma_bam": link_ngan.ma_thanh_toan(tt["ma"]), "sdt": sdt84(sdt) or "",
		"ten_khach": str(ten_khach or "")[:140], "so_tien": con, "tien_hang": tt["tong"], "phi_giao": 0,
		"da_tra": tt["da_chuyen"], "noi_dung_ck": tt["ma"], "stk_ao": tk.get("stk") or "", "qr_text": chuoi,
		"tinh_trang": "Cho thanh toan", "vgb_ngan_hang": tk.get("bank") or "", "vgb_chu_tk": tk.get("ten") or "",
		"gui_luc": bay_gio})
	doc.insert(ignore_permissions=True)
	return doc


def _khi_tien_ve(so_name, ma):
	"""Lần đầu tiền về: trang QR thành Đã thanh toán, ghi một dòng nội bộ vào hội
	thoại để Sales biết. v757: tin Đã nhận tiền gửi khách khi tin đó đang bật ở Cài
	đặt trợ lý (mặc định tắt), xếp sau commit nên lượt khớp tiền rollback thì không gửi."""
	for x in frappe.get_all(YC, filters={"ma_don": ma, "tinh_trang": "Cho thanh toan"}, pluck="name", limit_page_length=0):
		frappe.db.set_value(YC, x, {"tinh_trang": "Da thanh toan", "tra_luc": now_datetime()})
	nhap = frappe.db.get_value(SO, so_name, "vgb_cht_nhap")
	ht = frappe.db.get_value("Vagabond Don Hop Thu", nhap, "hoi_thoai") if nhap else None
	if ht:
		from vagabond import hop_thu_khach as hop_thu
		import secrets

		frappe.get_doc({"doctype": hop_thu.DT_TIN, "hoi_thoai": ht, "chieu": "Nội bộ", "loai": "Chữ",
			"noi_dung": "Khách đã chuyển khoản đơn %s, máy đã lập phiếu thu chờ kế toán ghi sổ." % ma,
			"ma_tin": "noi:" + secrets.token_hex(10), "luc": now_datetime(), "nguon": "Hệ thống",
			"nguoi": "Administrator", "trang_thai": "Đã nhận"}).insert(ignore_permissions=True)
		# v757: tin Đã nhận tiền (nếu bật) gửi khách trong việc nền.
		from vagabond import tin_tu_dong

		tin_tu_dong.sau_nhan_tien(so_name, ma)


def khop_don(so_name):
	"""Tìm tiền về cho MỘT phiếu đặt chat trả chuyển khoản (bộ máy chung
	ung_truoc_don.khop). Lần đầu phải chuyển đủ cả đơn. Trả số phiếu thu nháp đã lập."""
	from vagabond import ung_truoc_don as utd

	if frappe.db.get_value(SO, so_name, "vgb_cht_tt") != PT_CK:
		return 0
	return utd.khop(so_name, "vgb_cht_ma", RE_MA, lambda so, tong: tong, _quay, _cong_ty,
		lambda ma, g: "Tiền chuyển khoản đơn chat tư vấn %s, dòng sao kê %s." % (ma, g.get("name")),
		_khi_tien_ve, "số tiền đơn", TIEN_TO_MA, "don_chat_erp")


def quet(chi_phieu=None):
	"""Nhịp 5 phút: khớp tiền về cho MỌI phiếu đặt chat chuyển khoản còn phải thu
	(không cắt số lượng). chi_phieu: danh sách phiếu của ca kiểm bench."""
	loc = {"vgb_cht_ma": ["is", "set"], "vgb_cht_tt": PT_CK, "docstatus": 1,
		"status": ["not in", ["Closed", "Cancelled", "Completed"]], "per_billed": ["<", 100]}
	if chi_phieu is not None:
		loc["name"] = ["in", list(chi_phieu) or ["__khong__"]]
	for ten in frappe.get_all(SO, filters=loc, pluck="name", limit_page_length=0):
		try:
			khop_don(ten)
			frappe.db.commit()
		except Exception as e:
			frappe.db.rollback()
			from vagabond.loi_csdl import chet_giao_dich

			if chet_giao_dich(e):
				continue
			frappe.log_error(frappe.get_traceback(), "don_chat_erp: quét %s" % ten)

# -*- coding: utf-8 -*-
"""v609: tin Zalo cho phân hệ kho, thu mua, sản xuất và đơn web mới.

Anh Việt 22/10/2026: "phần kho có thêm mấy tin báo cho bộ phận: đã nhập hàng,
đã xuất hàng, điều chuyển... làm cho triệt để; tin liên quan hàng hoá thì phải
có tên hàng hoá". Mẫu tin đã duyệt cùng ngày.

Luật soạn tin (đã duyệt):
  - Tin về hàng hoá kê TÊN HÀNG, số lượng, đơn vị; tối đa TOI_DA_MON dòng rồi
    "+N món khác". Tên kho bỏ đuôi công ty.
  - Số tiền CHỈ xuất hiện ở tin của Thu mua và Kế toán (mã tm_ và kt_); tin cho
    Kho, Bếp, Bán hàng không có tiền.
  - Tin sự kiện (vừa nhập, vừa xuất, vừa chuyển) gửi ngay lúc ghi sổ. Tin gom
    (lô sắp hết hạn, tồn dưới mức, đơn mua trễ hẹn, hàng về chưa hoá đơn) gửi
    theo lịch sáng, mỗi ngày một lần nhờ khoá chống trùng theo ngày.
  - Mỗi hàm phát đúng MỘT mã tin (ca thu_tin_zalo_604 chốt NOI_PHAT); hai tin
    từ cùng một chứng từ thì tách hai hàm, hàm hook chỉ điều phối.

Phần THUẦN (soạn chữ) tách khỏi phần chạm Frappe để kiểm thử không cần site.
Mọi hàm chạm hệ đều nuốt lỗi và ghi Error Log: tin báo không bao giờ được làm
hỏng chứng từ đang ghi sổ.
"""

import re

import frappe
from frappe.utils import add_days, add_to_date, cint, flt, getdate, now_datetime, nowdate

from vagabond import kenh_zalo

TOI_DA_MON = 5
NGAY_SAP_HET_HAN = 3
NGAY_CHO_HOA_DON = 3
# Tin nhắc hàng về chưa có hoá đơn chỉ xét phiếu nhập từ ngày này (anh Việt chốt
# 23/11/2026, #610): phiếu cũ hơn không nhắc nữa, dữ liệu phiếu giữ nguyên.
NHAC_HOA_DON_TU = "2026-11-01"
# Giờ tin tổng yêu cầu ngày mai, khớp lịch nhac_ycsx_ngay_mai trong hooks.py.
GIO_TONG_YCSX = "20:30"
GIO_CHUA_NHAN_TU = 2
GIO_CHUA_NHAN_DEN = 48
MUC_DICH_PHUC_VU_BAN = "phuc_vu_ban"

# ----------------------------------------------------------------- THUẦN


def khoang_nhac_hoa_don(hom_nay, tu=None):
	"""Khoảng ngày nhập của phiếu cần nhắc hoá đơn: (từ, đến) hoặc None. THUẦN.

	Từ: NHAC_HOA_DON_TU. Đến: hôm nay lùi NGAY_CHO_HOA_DON ngày. Chưa có phiếu nào
	vừa đủ mới vừa đủ quá hạn thì None (không gửi tin)."""
	tu = str(getdate(tu or NHAC_HOA_DON_TU))
	den = str(add_days(getdate(hom_nay), -NGAY_CHO_HOA_DON))
	return None if den < tu else (tu, den)


def tieu_de_nhac_hoa_don(so_phieu, tu=None):
	"""Tiêu đề tin nhắc. THUẦN."""
	return "%d phiếu nhập từ %s quá %d ngày chưa có hoá đơn" % (
		so_phieu, ngay_vn(tu or NHAC_HOA_DON_TU), NGAY_CHO_HOA_DON)


def ten_kho(kho):
	"""Bỏ đuôi công ty: "Kho D1 - TV" thành "Kho D1"."""
	t = str(kho or "").strip()
	return re.sub(r"\s*-\s*[A-Z]{1,4}$", "", t) or t


def so(x):
	"""Số lượng gọn: 12, 1.250, 0,5."""
	x = flt(x)
	if abs(x - round(x)) < 0.0005:
		return "{:,.0f}".format(round(x)).replace(",", ".")
	return ("{:,.3f}".format(x).replace(",", "~").replace(".", ",").replace("~", ".")).rstrip("0").rstrip(",")


def tien(x):
	"""Tiền kiểu Việt: 1.234.567 đ."""
	return "{:,.0f}".format(round(flt(x))).replace(",", ".") + " đ"


def ngay_vn(d):
	"""dd/mm từ ngày (date, datetime hay chuỗi ISO); rỗng thì rỗng."""
	if not d:
		return ""
	try:
		d = getdate(d)
	except Exception:
		return str(d)
	return "%02d/%02d" % (d.day, d.month)


def gio_vn(t):
	"""HH:MM dd/mm từ datetime; rỗng thì rỗng."""
	if not t:
		return ""
	try:
		return "%02d:%02d %02d/%02d" % (t.hour, t.minute, t.day, t.month)
	except Exception:
		return str(t)


def dong_hang(ds, toi_da=TOI_DA_MON, them=None):
	"""Mỗi món một dòng "Tên: số đơn vị", tối đa toi_da rồi "+N món khác".

	ds: [{"ten", "sl", "dvt", "ghi"?}]; "ghi" là phần đuôi thêm (lệch, hạn lô).
	them: hàm(d) trả chuỗi đuôi, dùng khi dòng cần thêm lời (ví dụ còn thiếu)."""
	ra = []
	ds = [d for d in (ds or []) if (d.get("ten") or "").strip()]
	for d in ds[:toi_da]:
		dong = "%s: %s" % ((d.get("ten") or "").strip(), " ".join([x for x in (so(d.get("sl")), (d.get("dvt") or "").strip()) if x]))
		duoi = (them(d) if them else d.get("ghi")) or ""
		if duoi:
			dong += " (%s)" % duoi
		ra.append(dong)
	if len(ds) > toi_da:
		ra.append("+%d món khác" % (len(ds) - toi_da))
	return ra


def hang_tu_items(items):
	"""Rút [{"ten","sl","dvt"}] từ dòng chứng từ (dict hay đối tượng Frappe)."""
	ra = []
	for r in items or []:
		g = r.get if hasattr(r, "get") else (lambda k, _r=r: getattr(_r, k, None))
		ra.append({"ten": g("item_name") or g("item_code") or "", "sl": g("qty"), "dvt": g("uom") or g("stock_uom") or "",
			"ma": g("item_code") or "", "lo": g("batch_no") or "", "goc": g("purchase_order_item") or "",
			"kho_xuat": g("s_warehouse") or "", "kho_nhap": g("t_warehouse") or "", "thanh_pham": cint(g("is_finished_item"))})
	return ra


def cau_lech_don(d, con_thieu):
	"""Đuôi dòng nhập hàng: còn thiếu theo đơn mua, hay đã đủ."""
	if con_thieu is None:
		return ""
	if con_thieu > 0.0005:
		return "còn thiếu %s theo đơn" % so(con_thieu)
	if con_thieu < -0.0005:
		return "dư %s so với đơn" % so(-con_thieu)
	return "đủ theo đơn"


def tom_tat_lech_nhan(cac_dong):
	"""Dòng lệch khi nhận điều chuyển: "Tên: giao 10, nhận 8"."""
	ra = []
	for d in cac_dong or []:
		if abs(flt(d.get("giao")) - flt(d.get("nhan"))) > 0.0005:
			ra.append({"ten": d.get("ten") or d.get("ma") or "", "sl": d.get("nhan"), "dvt": d.get("dvt") or "",
				"ghi": "giao %s, nhận %s" % (so(d.get("giao")), so(d.get("nhan")))})
	return ra


def ten_muc_dich(ma):
	"""Tên có dấu của mục đích xuất nội bộ, hoặc chính mã nếu chưa khai."""
	from vagabond.xuat_noi_bo import MUC_DICH
	for m in MUC_DICH:
		if m.get("ma") == ma:
			return m.get("ten") or ma
	return ma or ""


def phan_loai_phieu_kho(purpose, muc_dich, huy, ly_do_huy=None):
	"""THUẦN: một phiếu kho ghi sổ thuộc tin nào.

	Trả "chuyen", "huy", "noi_bo", "san_xuat" hoặc "" (không báo: phục vụ bán,
	phiếu huỷ mềm, loại khác).

	Codex #495 vòng 4: Material Issue KHÔNG mặc nhiên là xuất huỷ. Trừ kho bù
	(tru_kho_bu), xuất nguyên liệu tiệc (tiec), dọn dữ liệu (don_du_lieu) đều là
	Material Issue để trống mục đích. Xuất huỷ chỉ nhận khi có dấu hiệu DƯƠNG:
	ô Lý do huỷ có giá trị (màn Xuất huỷ bắt buộc chọn lý do)."""
	if huy:
		return ""
	if purpose == "Material Transfer":
		return "chuyen"
	if purpose == "Manufacture":
		return "san_xuat"
	if purpose == "Material Issue":
		md = (muc_dich or "").strip()
		if not md:
			return "huy" if (ly_do_huy or "").strip() else ""
		if md == MUC_DICH_PHUC_VU_BAN:
			return ""
		return "noi_bo"
	return ""


def _loai_phieu(doc):
	return phan_loai_phieu_kho(doc.get("purpose"), doc.get("vgb_muc_dich_xuat"), cint(doc.get("vgb_huy")), doc.get("vgb_ly_do_huy"))


def dong_don_web(mon, toi_da=TOI_DA_MON):
	"""Dòng món của đơn web: "Tên x2"."""
	ds = [{"ten": m.get("ten") or m.get("ma") or "", "sl": m.get("sl"), "dvt": ""} for m in (mon or [])]
	ra = []
	for d in ds[:toi_da]:
		ra.append("%s x%s" % (d["ten"].strip(), so(d["sl"])))
	if len(ds) > toi_da:
		ra.append("+%d món khác" % (len(ds) - toi_da))
	return ra


def dong_tien_don_web(sau_giam, phi):
	"""THUẦN: dòng phí giao của tin đơn web theo bốn trạng thái phí của don_web.quyet_phi_giao.

	Codex #495 P2: phí "chua_ro" (Ahamove không báo được) phải nói rõ để Sales báo
	phí khi gọi khách.
	v613 (anh Việt 27/10/2026): tin đơn hàng KHÔNG hiện tổng tiền nữa, chỉ nói cách
	nhận và phí giao đã chốt hay chưa. sau_giam giữ trong chữ ký cho nơi gọi cũ."""
	phi = phi or {}
	pk = phi.get("phi_khach")
	if (phi.get("trang_thai") or "") == "tu_lay":
		return "Khách tự lấy"
	if phi.get("mien_phi"):
		return "Miễn phí giao"
	if pk is None:
		return "Phí giao CHƯA RÕ (đơn vị giao không báo được), Sales báo phí khi gọi khách"
	return "Có phí giao, đã tính vào đơn"


def soan_don_web_moi(ten, ngay_nhan, tu_lay, diem_lay, dia_chi, mon, sau_giam, phi, ma_pancake):
	"""THUẦN: dòng tin "Đơn web mới" cho Sales. Không in đủ họ tên, số điện thoại.

	sau_giam: tiền bánh sau giảm; phi: dict của don_web.quyet_phi_giao (bốn trạng thái)."""
	from vagabond.don_web import khung_gio, viet_tat_ten
	ngay, gio = khung_gio(ngay_nhan)
	nhan = ("Tự lấy tại %s" % diem_lay) if tu_lay else ("Giao: %s" % (dia_chi or "")[:80])
	khi = (" ".join([x for x in (ngay, gio) if x])).strip()
	dong = ["Khách %s, %s" % (viet_tat_ten(ten), ("nhận " + khi) if khi else "chưa rõ giờ nhận"), nhan]
	dong += dong_don_web(mon)
	dong.append(dong_tien_don_web(sau_giam, phi))
	if ma_pancake:
		dong.append("Đã vào Đơn hàng Madeleine, mã %s" % ma_pancake)
	return dong


# --------------------------------------------------------- chạm Frappe: chung


def _app(duong):
	"""v619: đường màn app cho phiếu xuất (PXD dùng chung cho xuất huỷ và xuất nội
	bộ nên cửa tin không tự phân biệt được; nơi phát biết loại phiếu thì ghi thẳng)."""
	from vagabond import lien_ket_app

	return lien_ket_app.link(duong)


def _url(duong):
	try:
		return frappe.utils.get_url(duong)
	except Exception:
		return duong


def _ghi_loi(ten):
	try:
		frappe.log_error(title="Vagabond: tin kho %s" % ten, message=frappe.get_traceback())
	except Exception:
		pass


def _ten_nguoi(user):
	try:
		return frappe.get_cached_value("User", user, "full_name") or user
	except Exception:
		return user


def _con_thieu_theo_don(goc):
	"""Còn thiếu so với đơn mua của dòng đơn (sau khi phiếu nhập đã ghi sổ)."""
	if not goc:
		return None
	r = frappe.db.get_value("Purchase Order Item", goc, ["qty", "received_qty"], as_dict=True)
	if not r:
		return None
	return flt(r.qty) - flt(r.received_qty)


def _han_lo(lo):
	if not lo:
		return ""
	h = frappe.db.get_value("Batch", lo, "expiry_date")
	return ("hạn %s" % ngay_vn(h)) if h else ""


# ------------------------------------------------------- Thu mua (tm_)


def khi_co_yeu_cau_mua(doc, method=None):
	"""Hook Material Request after_insert và on_submit: tin cho Thu mua, một lần mỗi phiếu."""
	try:
		if (doc.get("material_request_type") or "Purchase") != "Purchase" or cint(doc.get("docstatus")) == 2:
			return
		bp = doc.get("bo_phan_yeu_cau") or doc.get("nguoi_yeu_cau") or doc.get("owner") or ""
		dong = ["Phiếu %s, bộ phận %s%s" % (doc.name, bp, (", cần ngày %s" % ngay_vn(doc.get("schedule_date"))) if doc.get("schedule_date") else "")]
		dong += dong_hang(hang_tu_items(doc.get("items")))
		kenh_zalo.bao("viec", "kho", "Yêu cầu mua hàng mới", dong,
			link=_url("/app/material-request/%s" % doc.name), khoa="ycm:%s" % doc.name, ma_tin="tm_yeu_cau_mua")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("yêu cầu mua")


def khi_ghi_so_don_mua(doc, method=None):
	"""Hook Purchase Order on_submit: Thu mua biết đơn vừa đặt, có tiền."""
	try:
		# v1053: đơn phần giao dư là hàng đã trong kho, Thu mua vừa tự bấm, không phải đơn vừa đặt.
		if cint(doc.get("vgb_huy")) or (doc.get("vgb_du_tu_phieu") or "").strip():
			return
		dong = ["Đơn %s, nhà cung cấp %s" % (doc.name, doc.get("supplier_name") or doc.get("supplier") or "")]
		if doc.get("schedule_date"):
			dong.append("Hẹn về %s" % ngay_vn(doc.get("schedule_date")))
		dong += dong_hang(hang_tu_items(doc.get("items")))
		# v613: tin đơn hàng không hiện tổng tiền (anh Việt 27/10/2026).
		kenh_zalo.bao("thong_bao", "kho", "Đơn mua hàng vừa đặt", dong,
			link=_url("/app/purchase-order/%s" % doc.name), khoa="dmh:%s" % doc.name, ma_tin="tm_don_mua_moi")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("đơn mua mới")


def nhac_don_mua_tre_hen():
	"""Lịch 08:00: đơn mua đã quá ngày hẹn mà chưa về đủ."""
	try:
		hom_nay = nowdate()
		# v930: một nguồn chữ "quá hẹn" với màn Đơn mua hàng (don_mua_cho): đơn Thu mua đã
		# hẹn lại ngày giao thì không nhắc tới ngày đó.
		from vagabond import don_mua_cho

		ds = don_mua_cho.ds_qua_hen(hom_nay)
		if not ds:
			return
		dong = ["%s: %s, hẹn %s, về %s%%%s" % (d.name, d.supplier_name or "", ngay_vn(d.hen),
			so(d.per_received), ", trễ %d ngày chưa về gì, cần chọn Huỷ phần chưa giao hoặc Hẹn lại ngày giao"
			% d.tre_ngay if d.can_chon else (", kho đang nhận, phiếu nhập chưa ghi sổ" if d.get("dang_nhan") else ""))
			for d in ds]
		dong = kenh_zalo.cat_dong(dong, 8, "đơn")
		kenh_zalo.bao_hoac_ghi_loi("viec", "kho", "%d đơn mua trễ hẹn chưa về đủ" % len(ds), dong,
			link=_url("/app/purchase-order?status=To%20Receive%20and%20Bill"), khoa="dmh-tre:%s" % hom_nay,
			ma_tin="tm_don_mua_tre_hen", nguon="Purchase Order")
	except Exception:
		_ghi_loi("đơn mua trễ hẹn")


def nhac_hang_ve_chua_hoa_don():
	"""Lịch 08:25: phiếu nhập từ NHAC_HOA_DON_TU, đã ghi sổ quá NGAY_CHO_HOA_DON ngày mà chưa có hoá đơn mua."""
	try:
		hom_nay = nowdate()
		khoang = khoang_nhac_hoa_don(hom_nay)
		if not khoang:
			return
		ds = frappe.get_all("Purchase Receipt", filters={"docstatus": 1, "is_return": 0, "per_billed": ["<", 99.99],
			"posting_date": ["between", list(khoang)], "status": ["!=", "Closed"]}, fields=["name", "supplier_name", "posting_date"],
			order_by="posting_date asc", limit_page_length=0)
		if not ds:
			return
		dong = ["%s: %s, nhập %s" % (d.name, d.supplier_name or "", ngay_vn(d.posting_date)) for d in ds]
		dong = kenh_zalo.cat_dong(dong, 8, "phiếu")
		kenh_zalo.bao_hoac_ghi_loi("viec", "kho", tieu_de_nhac_hoa_don(len(ds), khoang[0]), dong,
			link=_url("/app/purchase-receipt?status=To%20Bill"), khoa="pnk-chua-hd:%s" % hom_nay,
			ma_tin="tm_hang_ve_chua_hoa_don", nguon="Purchase Receipt")
	except Exception:
		_ghi_loi("hàng về chưa hoá đơn")


def bao_hang_giao_du(po):
	"""v1053: Kho vừa nhận hàng dư quá mức cho phép (nhan_du.soan_don), Thu mua bấm duyệt."""
	try:
		dong = ["%s giao dư, Kho đã nhận phần đặt ở phiếu %s" % (po.get("supplier_name") or po.get("supplier") or "", po.get("vgb_du_tu_phieu"))]
		dong += dong_hang(hang_tu_items(po.get("items")))
		dong.append("Phần dư đang để riêng, chưa vào sổ kho. Mở đơn, chọn Nhập kho phần dư hoặc Trả nhà cung cấp.")
		kenh_zalo.bao_hoac_ghi_loi("viec", "kho", "Nhà cung cấp giao dư, chờ duyệt", dong,
			link=_app("/don-mua-hang?mo=%s" % po.name), khoa="giao-du:%s" % po.name, ma_tin="tm_hang_giao_du",
			nguon="Purchase Order")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("hàng giao dư")


def bao_lech_phieu_giao(ds):
	"""v1053: các hoá đơn mua lệch hàng đã nhận (lech_phieu_giao.tim). Trả True khi tin đã vào sổ gửi."""
	from vagabond.lech_phieu_giao import cau_hoa_don

	try:
		return bool(kenh_zalo.bao_hoac_ghi_loi("viec", "kho", "%d hoá đơn mua lệch hàng đã nhận" % len(ds),
			[cau_hoa_don(o) for o in ds],
			link=_app("/doi-chieu-mua" + ("?mo=%s" % ds[0]["hd"] if len(ds) == 1 else "")),
			khoa="lech-pg:%s:%s" % (nowdate(), ds[0]["hd"]), ma_tin="tm_lech_phieu_giao", nguon="Purchase Invoice"))
	except Exception:
		_ghi_loi("hoá đơn lệch hàng đã nhận")
		return False


# ------------------------------------------------------------ Kho (kho_)


def bao_tra_hang_giao_du(po, ly_do):
	"""v1053: Thu mua không giữ phần giao dư (nhan_du.tra_ncc), Kho để riêng chờ giao trả."""
	try:
		dong = ["%s, giao cùng phiếu %s" % (po.get("supplier_name") or po.get("supplier") or "", po.get("vgb_du_tu_phieu"))]
		dong += dong_hang(hang_tu_items(po.get("items")))
		dong.append("Lý do: %s" % ly_do)
		kenh_zalo.bao("viec", "kho", "Trả nhà cung cấp phần giao dư", dong,
			link=_app("/nhap-kho"), khoa="tra-du:%s" % po.name, ma_tin="kho_tra_hang_du")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("trả hàng giao dư")


def khi_lap_phieu_nhap(doc, method=None):
	"""Hook Purchase Receipt after_insert: phiếu nháp chờ kho đếm.

	Màn Nhận hàng của app ghi sổ ngay lúc tạo (cờ vgb_nhap_ngay): không báo chờ
	kiểm, tin "đã nhập" sẽ đi ở on_submit."""
	try:
		# Codex #495 vòng 4: phiếu trả hàng nhà cung cấp (is_return) là hàng ĐI, không báo nhập.
		if cint(doc.get("docstatus")) != 0 or getattr(doc.flags, "vgb_nhap_ngay", False) or cint(doc.get("is_return")):
			return
		dong = ["Phiếu %s, nhà cung cấp %s, kho %s" % (doc.name, doc.get("supplier_name") or doc.get("supplier") or "",
			ten_kho(doc.get("set_warehouse")))]
		dong += dong_hang(hang_tu_items(doc.get("items")))
		kenh_zalo.bao("viec", "kho", "Phiếu nhập chờ kho đếm và ghi sổ", dong,
			link=_url("/app/purchase-receipt/%s" % doc.name), khoa="pnk-cho:%s" % doc.name, ma_tin="kho_nhap_cho_kiem",
			kiem="pnk_cho_dem", nguon=doc.name)
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("phiếu nhập chờ kiểm")


def con_cho_dem(nguon):
	"""Cho kênh Zalo (DIEU_KIEN "pnk_cho_dem", v1071): tin gom tới 10:00 hay 16:00 mới đi, phiếu đã
	ghi sổ, đã huỷ hoặc đã xoá thì bỏ."""
	tt = frappe.db.get_value("Purchase Receipt", nguon, "docstatus")
	return tt is not None and cint(tt) == 0


def khi_ghi_so_phieu_nhap(doc, method=None):
	"""Hook Purchase Receipt on_submit: hàng đã vào kho, kèm lệch so với đơn và hạn lô gần nhất."""
	try:
		if cint(doc.get("is_return")):
			return
		hang = hang_tu_items(doc.get("items"))

		def duoi(d):
			phan = [cau_lech_don(d, _con_thieu_theo_don(d.get("goc"))), _han_lo(d.get("lo"))]
			return ", ".join([p for p in phan if p])
		dong = ["Phiếu %s, nhà cung cấp %s, vào kho %s" % (doc.name, doc.get("supplier_name") or doc.get("supplier") or "",
			ten_kho(doc.get("set_warehouse")))]
		dong += dong_hang(hang, them=duoi)
		kenh_zalo.bao("thong_bao", "kho", "Đã nhập hàng vào kho", dong,
			link=_url("/app/purchase-receipt/%s" % doc.name), khoa="pnk-xong:%s" % doc.name, ma_tin="kho_da_nhap")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("đã nhập hàng")


def tin_nguoi_dat(dong, con, ncc, van_de="", so_anh=0):
	"""THUẦN, v1308: tin cho người đặt hàng khi Kho ghi sổ phiếu nhập. Trả (tiêu đề, các dòng).

	dong: dòng phiếu nhập thuộc đơn của người đó, [{"goc", "ten", "sl", "dvt", "loai"}].
	con: mọi dòng của các đơn đó SAU khi ghi sổ, [{"goc", "ten", "dvt", "con"}]; con âm là nhận dư.
	Tiêu đề iPhone chỉ hiện khoảng 20 chữ nên thiếu hay đủ đứng đầu, tên nhà cung cấp theo sau."""
	con_theo = {d["goc"]: d for d in con}
	gom = {}
	for d in dong:
		g = gom.setdefault(d["goc"], dict(d, sl=0.0, loai=0.0))
		g["sl"] += flt(d["sl"])
		g["loai"] += flt(d.get("loai"))
	thieu = [d for d in con if flt(d["con"]) > 0.0005]

	def duoi(d):
		c = con_theo.get(d["goc"])
		phan = ["không nhận %s" % so(d["loai"]) if d["loai"] > 0.0005 else "", cau_lech_don(d, flt(c["con"]) if c else None)]
		return ", ".join(p for p in phan if p)
	ds = sorted(gom.values(), key=lambda d: -flt((con_theo.get(d["goc"]) or {}).get("con")))
	ra = dong_hang(ds, them=duoi)
	chua = [d for d in thieu if d["goc"] not in gom]
	if chua:
		ra.append("Chưa giao: " + "; ".join("%s %s" % (d["ten"], " ".join(x for x in (so(d["con"]), d["dvt"]) if x)) for d in chua[:3])
			+ ("; +%d món khác" % (len(chua) - 3) if len(chua) > 3 else ""))
	if van_de:
		ra.append("Kho ghi vấn đề: %s" % van_de)
	ra.append("Có %d ảnh phiếu giao, mở đơn để xem" % so_anh if so_anh else "Kho chưa chụp phiếu giao")
	if thieu:
		dau = "Thiếu %d món" % len(thieu)
	elif van_de or any(d["loai"] > 0.0005 for d in gom.values()):
		dau = "Hàng có vấn đề"
	else:
		dau = "Nhận đủ"
	return "%s: %s" % (dau, ncc), ra


def bao_nguoi_dat_da_nhap(doc, method=None):
	"""Hook Purchase Receipt on_submit, v1308 (anh Việt 31/12/2026): báo NGAY, riêng cho người đặt hàng. Chỉ thông báo
	điện thoại và chuông trong app, không vào nhóm Zalo nào. Tin kho_da_nhap của Kho giữ nguyên lịch 22:00.

	Người đặt tự ghi sổ thì thôi. Đơn phần giao dư do chính Thu mua duyệt nên không báo lại. Người đặt đã nghỉ hoặc đơn
	do máy lập thì tin nằm ở chuông của Thu mua (kenh_zalo._ghi_hop_thu)."""
	try:
		if cint(doc.get("is_return")):
			return
		don = sorted({r.get("purchase_order") for r in doc.get("items") or [] if r.get("purchase_order")})
		if not don:
			return
		from vagabond import bao_bi, nhan_du

		o_du = [nhan_du.O_TU_PHIEU] if nhan_du.co_o("Purchase Order", nhan_du.O_TU_PHIEU) else []
		theo = {}
		for p in frappe.get_all("Purchase Order", filters={"name": ["in", don]}, fields=["name", "owner"] + o_du, order_by="name", limit_page_length=0):
			if p.owner != frappe.session.user and not (o_du and p.get(o_du[0])):
				theo.setdefault(p.owner, []).append(p.name)
		if not theo:
			return
		dat = frappe.get_all("Purchase Order Item", filters={"parent": ["in", [x for ds in theo.values() for x in ds]]},
			fields=["name", "parent", "item_name", "item_code", "uom", "qty", "received_qty"], order_by="parent, idx", limit_page_length=0)
		van_de = "; ".join(str(doc.get(o) or "").strip() for o in (bao_bi.O_VUONG, bao_bi.O_VUONG_GHI) if str(doc.get(o) or "").strip())
		so_anh = len([o for o in nhan_du.O_ANH if doc.get(o)])
		ncc = doc.get("supplier_name") or doc.get("supplier") or ""
		for u, ds in sorted(theo.items()):
			con = [{"don": r.parent, "goc": r.name, "ten": r.item_name or r.item_code, "dvt": r.uom or "", "con": flt(r.qty) - flt(r.received_qty)}
				for r in dat if r.parent in ds]
			dong = [{"goc": r.get("purchase_order_item") or r.get("name"), "ten": r.get("item_name") or r.get("item_code"), "sl": r.get("qty"),
				"dvt": r.get("uom") or r.get("stock_uom") or "", "loai": r.get("rejected_qty")} for r in doc.get("items") if r.get("purchase_order") in ds]
			td, than = tin_nguoi_dat(dong, con, ncc, van_de, so_anh)
			mo = next((r["don"] for r in con if r["con"] > 0.0005), ds[0])
			kenh_zalo.bao("thong_bao", "kho", td, ["Đơn %s, phiếu nhập %s" % (", ".join(ds), doc.name)] + than, link=_app("/don-mua-hang?mo=%s" % mo),
				khoa="pnk-dat:%s:%s" % (doc.name, u), nguon=doc.name, ma_tin="tm_hang_da_nhap", chi_app=1, day=(td, ". ".join(than)),
				nguoi_giu=None if u in ("Administrator", "Guest") else [[u]])
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("báo người đặt hàng đã nhập")


def khi_lap_phieu_kho(doc, method=None):
	"""Hook Stock Entry after_insert: phiếu xuất huỷ còn nháp, chờ ghi sổ."""
	try:
		if cint(doc.get("docstatus")) != 0 or (getattr(doc, "flags", None) or {}).get("vgb_ghi_ngay"):
			return
		if _loai_phieu(doc) != "huy":
			return
		dong = ["Phiếu %s, kho %s%s" % (doc.name, ten_kho(doc.get("from_warehouse")),
			(", lý do: %s" % doc.get("vgb_ly_do_huy")) if doc.get("vgb_ly_do_huy") else "")]
		dong += dong_hang(hang_tu_items(doc.get("items")))
		kenh_zalo.bao("viec", "kho", "Phiếu xuất huỷ chờ ghi sổ", dong,
			link=_app("/xuat-huy"), khoa="xh-cho:%s" % doc.name, ma_tin="kho_huy_cho_ghi_so")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("xuất huỷ chờ ghi sổ")


def khi_ghi_so_phieu_kho(doc, method=None):
	"""Hook Stock Entry on_submit: điều phối theo loại phiếu, mỗi tin một hàm."""
	loai = _loai_phieu(doc)
	if loai == "chuyen":
		_bao_da_chuyen(doc)
	elif loai == "huy":
		_bao_da_huy(doc)
		_bao_ke_toan_gia_von_huy(doc)
	elif loai == "noi_bo":
		_bao_xuat_noi_bo(doc)
	elif loai == "san_xuat" and not frappe.flags.get("vgb_dang_may_ghi_sx"):
		# v1134: lượt máy tự ghi mỗi đêm có hàng chục phiếu, không báo từng phiếu vào nhóm.
		_bao_bep_xuat_nvl(doc)


def _bao_da_chuyen(doc):
	try:
		dong = ["Phiếu %s: %s sang %s" % (doc.name, ten_kho(doc.get("from_warehouse")), ten_kho(doc.get("to_warehouse")))]
		dong += dong_hang(hang_tu_items(doc.get("items")))
		# v648: phiếu máy lập khi bếp hoàn tất lệnh mà kho bếp thiếu (kho_san_xuat
		# NHAN_LAY_BU). Bếp tự lấy và đã nhận đủ, nên không bảo kho nhận xác nhận.
		lenh = (getattr(doc, "flags", None) or {}).get("bep_lay_bu")
		if lenh:
			dong[0] += ", bếp lấy cho lệnh %s" % lenh
			dong.append("Bếp tự sang kho tổng lấy hàng, phiếu đã ghi bếp nhận đủ. Kho tổng kiểm lại kệ khi tiện.")
		else:
			dong.append("Kho nhận vào Hàng chuyển về kho tôi để xác nhận số thực nhận.")
		kenh_zalo.bao("thong_bao", "kho", "Bếp tự lấy nguyên liệu từ kho tổng" if lenh else "Đã chuyển hàng giữa kho", dong,
			link=_url("/app/stock-entry/%s" % doc.name), khoa="dc-xong:%s" % doc.name, ma_tin="kho_da_chuyen")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("đã chuyển hàng")


def _bao_da_huy(doc):
	try:
		dong = ["Phiếu %s, kho %s%s" % (doc.name, ten_kho(doc.get("from_warehouse")),
			(", lý do: %s" % doc.get("vgb_ly_do_huy")) if doc.get("vgb_ly_do_huy") else "")]
		dong += dong_hang(hang_tu_items(doc.get("items")))
		kenh_zalo.bao("thong_bao", "kho", "Đã xuất huỷ", dong,
			link=_app("/xuat-huy"), khoa="xh-xong:%s" % doc.name, ma_tin="kho_da_huy")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("đã xuất huỷ")


def _bao_ke_toan_gia_von_huy(doc):
	try:
		dong = ["Phiếu %s, kho %s, giá vốn xuất huỷ %s" % (doc.name, ten_kho(doc.get("from_warehouse")), tien(doc.get("total_outgoing_value")))]
		if doc.get("vgb_ly_do_huy"):
			dong.append("Lý do: %s" % doc.get("vgb_ly_do_huy"))
		dong += dong_hang(hang_tu_items(doc.get("items")))
		kenh_zalo.bao("thong_bao", "kho", "Xuất huỷ đã ghi sổ, giá vốn", dong,
			link=_app("/xuat-huy"), khoa="xh-gv:%s" % doc.name, ma_tin="kt_xuat_huy_gia_von")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("giá vốn xuất huỷ")


def _bao_xuat_noi_bo(doc):
	try:
		dong = ["Phiếu %s, kho %s, mục đích: %s" % (doc.name, ten_kho(doc.get("from_warehouse")), ten_muc_dich(doc.get("vgb_muc_dich_xuat")))]
		dong += dong_hang(hang_tu_items(doc.get("items")))
		kenh_zalo.bao("thong_bao", "kho", "Đã xuất dùng nội bộ", dong,
			link=_app("/xuat-dung-noi-bo"), khoa="xnb-xong:%s" % doc.name, ma_tin="kho_xuat_noi_bo")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("xuất nội bộ")


def _bao_bep_xuat_nvl(doc):
	try:
		hang = hang_tu_items(doc.get("items"))
		tp = [h for h in hang if h.get("thanh_pham")]
		nvl = [h for h in hang if not h.get("thanh_pham")]
		dong = ["Phiếu %s%s" % (doc.name, (", lệnh %s" % doc.get("work_order")) if doc.get("work_order") else "")]
		if tp:
			dong.append("Thành phẩm: " + "; ".join("%s %s %s" % (h["ten"], so(h["sl"]), h["dvt"]) for h in tp[:3]))
		dong += dong_hang(nvl)
		kenh_zalo.bao("thong_bao", "san_xuat", "Lệnh sản xuất đã xuất nguyên liệu", dong,
			link=_url("/app/stock-entry/%s" % doc.name), khoa="lsx-nvl:%s" % doc.name, ma_tin="bep_lenh_sx_xuat_nvl")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("lệnh sản xuất xuất nguyên liệu")


def bao_da_nhan_chuyen(doc, tt, cac_dong):
	"""Gọi từ nhan_dieu_chuyen.xac_nhan sau khi ghi số thực nhận. Thiếu thì là Cảnh báo."""
	try:
		from vagabond.nhan_dieu_chuyen import THIEU
		thieu = tt == THIEU
		dong = ["Phiếu %s: %s sang %s, %s xác nhận" % (doc.name, ten_kho(doc.get("from_warehouse")),
			ten_kho(doc.get("to_warehouse")), _ten_nguoi(frappe.session.user))]
		if thieu:
			dong += dong_hang(tom_tat_lech_nhan(cac_dong))
		else:
			dong += dong_hang([{"ten": d.get("ten") or d.get("ma"), "sl": d.get("nhan"), "dvt": d.get("dvt") or ""} for d in cac_dong or []])
		kenh_zalo.bao("canh_bao" if thieu else "thong_bao", "kho",
			"Nhận điều chuyển THIẾU hàng" if thieu else "Đã nhận đủ hàng điều chuyển", dong,
			link=_url("/app/stock-entry/%s" % doc.name), khoa="dc-nhan:%s" % doc.name, ma_tin="kho_da_nhan_chuyen")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("nhận điều chuyển")


def bao_bep_tra_thieu(doc, phieu_tra, thieu):
	"""v639: kho nhận khai thiếu, máy đã trả phần thiếu về kho đi; nhóm bếp (kho đi)
	kiểm lại: còn bánh thì sổ đã đúng, hỏng hay mất thì bếp lập phiếu huỷ."""
	try:
		dong = ["Phiếu %s: %s sang %s, %s khai thiếu" % (doc.name, ten_kho(doc.get("from_warehouse")),
			ten_kho(doc.get("to_warehouse")), _ten_nguoi(frappe.session.user))]
		dong += dong_hang([{"ten": d.get("ten") or d.get("ma"), "sl": d.get("sl"), "dvt": d.get("dvt") or ""} for d in thieu or []])
		dong.append("Máy đã lập phiếu %s trả phần thiếu về %s. Bếp kiểm lại: còn hàng thì sổ đã đúng; hỏng hay mất thì lập phiếu xuất huỷ." % (phieu_tra, ten_kho(doc.get("from_warehouse"))))
		kenh_zalo.bao("canh_bao", "san_xuat", "Hàng chuyển đi bị nhận thiếu, đã trả lại kho bếp", dong,
			link=_url("/app/stock-entry/%s" % phieu_tra), khoa="dc-tra-thieu:%s" % doc.name, ma_tin="bep_hang_tra_thieu")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("trả phần nhận thiếu")


MOC_GHI_SO = "modified"


def cua_so_chua_nhan(bay_gio):
	"""THUẦN: (từ, đến) của cửa sổ nhắc: ghi sổ từ GIO_CHUA_NHAN_TU tới GIO_CHUA_NHAN_DEN giờ trước."""
	return add_to_date(bay_gio, hours=-GIO_CHUA_NHAN_DEN), add_to_date(bay_gio, hours=-GIO_CHUA_NHAN_TU)


def kho_nhan_cua(d):
	"""THUẦN: kho nhận của một phiếu điều chuyển (ô đầu phiếu, không có thì kho nhận của dòng đầu)."""
	return d.get("to_warehouse") or d.get("t_warehouse") or ""


def nhom_chua_nhan(ds, da_nhac):
	"""THUẦN (v802): các phiếu chưa nhắc lần nào, nhóm theo kho nhận, mỗi nhóm chia lô tối đa 8 phiếu
	(ô nguon 140 ký tự), xếp theo lúc ghi sổ. Trả [(kho, [phiếu])]."""
	from vagabond import nhac_viec

	theo = {}
	for d in sorted(ds or [], key=lambda x: (str(x.get(MOC_GHI_SO) or ""), x.get("name") or "")):
		if d.get("name") in (da_nhac or set()):
			continue
		theo.setdefault(kho_nhan_cua(d), []).append(d)
	ra = []
	for kho in sorted(theo):
		for lo in nhac_viec.chia_lo(theo[kho]):
			ra.append((kho, lo))
	return ra


def soan_chua_nhan(kho, ds, link):
	"""THUẦN (v802): tin Việc cần làm cho một lô phiếu chuyển tới cùng kho nhận. Không ghi hạn:
	chưa có quy định giờ phải xác nhận, chỉ có mốc nhắc sau 2 giờ."""
	from vagabond import nhac_viec

	if len(ds) == 1:
		d = ds[0]
		cau = "Đếm hàng và xác nhận số thực nhận cho phiếu chuyển %s từ %s, ghi sổ lúc %s" % (
			d.get("name"), ten_kho(d.get("from_warehouse")), gio_vn(d.get(MOC_GHI_SO)))
		mo = "Mở phiếu để đếm hàng"
	else:
		ten = ["%s (từ %s)" % (d.get("name"), ten_kho(d.get("from_warehouse"))) for d in ds]
		cau = "Đếm hàng và xác nhận số thực nhận cho %d phiếu chuyển tới đã quá %d giờ: %s" % (
			len(ds), GIO_CHUA_NHAN_TU, nhac_viec.ke_ten(ten, 8, "phiếu"))
		mo = "Mở danh sách để đếm hàng"
	return nhac_viec.soan(ten_kho(kho), cau, mo, link)


F_CHUA_NHAN = ["name", "from_warehouse", "to_warehouse", MOC_GHI_SO]


def _chat_nhan():
	"""Mã chat các nhóm đang nhận tin kho_chuyen_chua_nhan (kênh tắt hay đọc cài đặt hỏng: rỗng)."""
	try:
		if not kenh_zalo._bat():
			return []
		ra = [str(n.get("chat_id") or "").strip() for n in kenh_zalo.chon_nhom(kenh_zalo._cac_nhom(), "viec", "kho", "kho_chuyen_chua_nhan")]
	except Exception:
		return []
	return sorted({c for c in ra if c})


def _da_nhac_chua_nhan(ten_ds, chat):
	"""Phiếu đã có tin nhắc TỚI NHÓM chat (Codex #755: mỗi nhóm nhận xét riêng, dòng của nhóm A ghi được
	mà nhóm B lỗi thì lượt sau vẫn gửi bù cho B): tin mới (ô nguon) và tin kiểu cũ trước v802 (khoá
	chua-nhan:<phiếu>). Truy vấn lọc ngay theo nhóm và theo đúng các phiếu đang xét (ca bench chỉ đọc
	dòng tin của chính ca)."""
	from vagabond import nhac_viec

	ten_ds = [t for t in (ten_ds or []) if t]
	if not ten_ds or not chat:
		return set()
	moc = add_to_date(now_datetime(), hours=-(GIO_CHUA_NHAN_DEN + 24))
	da = set()
	for i in range(0, len(ten_ds), 50):
		phan = ten_ds[i:i + 50]
		nguon = frappe.get_all("Vagabond Tin Kenh", filters={"ma_tin": "kho_chuyen_chua_nhan", "chat_id": chat,
			"creation": [">", moc]}, or_filters=[["nguon", "like", "%%%s%%" % t] for t in phan], pluck="nguon", limit_page_length=0)
		da |= nhac_viec.da_nhac(nguon) & set(phan)
	cu = {kenh_zalo.khoa_tin("chua-nhan:%s" % t, chat): t for t in ten_ds}
	for r in frappe.get_all("Vagabond Tin Kenh", filters={"name": ["in", list(cu)]}, pluck="name", limit_page_length=0):
		da.add(cu[r])
	return da


def _bao_thieu_nhom_mot_lan():
	"""Thiếu nhóm nhận: Error Log một lần mỗi ngày (nhịp chạy mỗi giờ, phiếu vẫn còn trên app)."""
	try:
		k = "vgb_chua_nhan_thieu_nhom:%s" % nowdate()
		if frappe.cache().get_value(k):
			return
		frappe.cache().set_value(k, 1, expires_in_sec=26 * 3600)
		t, loi = kenh_zalo.chu_chua_nhom("viec", "kho", "Stock Entry", "kho_chuyen_chua_nhan")
		frappe.log_error(title=t, message=loi)
	except Exception:
		pass


def nhac_chuyen_chua_nhan(chi_ma=None, bay_gio=None):
	"""Lịch mỗi giờ: phiếu điều chuyển đã ghi sổ từ 2 tới 48 giờ mà kho nhận chưa xác nhận.

	Codex #495 P2: mốc là lúc GHI SỔ, không phải lúc tạo nháp. Phiếu nháp lập trên
	Desk rồi ghi sổ hai ngày sau mà đo theo creation thì không bao giờ được nhắc.
	Stock Entry không có ô giờ ghi sổ; dùng modified: ghi sổ đổi docstatus nên
	modified bằng giờ ghi sổ, và các lượt ghi ô sau đó của app (xác nhận nhận, vết)
	đều update_modified=False. Một lượt sửa tay sau ghi sổ chỉ làm nhắc trễ, không
	làm mất nhắc.

	Codex #495 P2 (vòng 2): KHÔNG giới hạn số dòng. Giới hạn 30 với thứ tự cố định
	thì 30 phiếu cũ nhất (đã có tin, khoá chặn trùng) chiếm chỗ mỗi giờ, phiếu thứ
	31 không bao giờ tới lượt và trôi khỏi cửa sổ 48 giờ mà không ai nhắc. Cửa sổ
	chỉ 46 giờ phiếu điều chuyển chưa xác nhận nên đọc hết là an toàn.

	v802 (anh Việt 13/12/2026): một tin Việc cần làm cho mỗi kho nhận (tối đa 8 phiếu một tin),
	link mở đúng tập phiếu trên màn Việc được nhắc. Mỗi phiếu nhắc MỘT lần: phiếu đã nằm trong một
	tin nhắc (ô nguon, hay khoá kiểu cũ trước v802) thì không vào tin mới, kể cả khi lúc ghi sổ đổi.
	Hai lượt chạy chồng: khoá get_lock, đọc tin đã nhắc SAU khoá, commit trước khi nhả.
	chi_ma: ca bench truyền đúng các phiếu của ca."""
	from vagabond import nhac_viec
	from vagabond.nhan_dieu_chuyen import phai_bam_nhan

	k = "vgb_nhac_dc_chua_nhan"
	if not frappe.db.sql("select get_lock(%s, 30)", (k,))[0][0]:
		return
	try:
		tu, den = cua_so_chua_nhan(bay_gio or now_datetime())
		loc = {"docstatus": 1, "purpose": "Material Transfer", "vgb_huy": ["!=", 1],
			# Codex #495 vòng 6: ô chưa từng ghi là NULL; ["in", ("", None)] ra SQL IN ('', NULL)
			# không khớp NULL (bẫy đã ghi ở ban_hang.py). "is not set" dịch ra ifnull(ô, '') = ''.
			MOC_GHI_SO: ["between", (tu, den)], "vgb_nhan_tt": ["is", "not set"]}
		if chi_ma is not None:
			loc["name"] = ["in", list(chi_ma) or [""]]
		ds = frappe.get_all("Stock Entry", filters=loc, fields=F_CHUA_NHAN, order_by=MOC_GHI_SO + " asc", limit_page_length=0)
		_kho_dong(ds)
		# v1102: chỉ D1 và NVHTN phải bấm Đã nhận, kho khác không nhắc.
		ds = [d for d in ds if phai_bam_nhan(kho_nhan_cua(d))]
		chat_ds = _chat_nhan()
		if not chat_ds:
			if ds:
				_bao_thieu_nhom_mot_lan()
			return {"tin": 0}
		n = 0
		# Codex #755: mỗi nhóm nhận một lượt riêng (đã nhắc tính theo nhóm), tin chỉ ghi cho nhóm đó.
		for chat in chat_ds:
			for kho, lo in nhom_chua_nhan(ds, _da_nhac_chua_nhan([d.name for d in ds], chat)):
				ma = [d.name for d in lo]
				link = nhac_viec.link("dc", ma)
				if kenh_zalo.bao("viec", "kho", "Hàng chuyển tới chưa được xác nhận nhận", [], link=link,
						khoa=nhac_viec.khoa("dc", "xac_nhan", ma), ma_tin="kho_chuyen_chua_nhan", kiem="dc_chua_nhan",
						nguon=nhac_viec.ghep_nguon(ma), noi_dung=soan_chua_nhan(kho, lo, link), chi_chat=chat):
					n += 1
		frappe.db.commit()
		return {"tin": n}
	except Exception:
		_ghi_loi("chuyển chưa nhận")
	finally:
		frappe.db.sql("select release_lock(%s)", (k,))


def _kho_dong(ds):
	"""Phiếu không ghi kho nhận ở đầu phiếu: lấy kho nhận của dòng đầu (một truy vấn cho cả lô)."""
	thieu = [d.name for d in ds if not d.get("to_warehouse")]
	if not thieu:
		return
	kho = {}
	for r in frappe.get_all("Stock Entry Detail", filters={"parent": ["in", thieu]}, fields=["parent", "t_warehouse", "idx"],
			order_by="idx asc", limit_page_length=0):
		kho.setdefault(r.parent, r.t_warehouse)
	for d in ds:
		if not d.get("to_warehouse"):
			d["t_warehouse"] = kho.get(d.name) or ""


def _con_chua_nhan_ds(nguon):
	from vagabond import nhac_viec
	from vagabond.nhan_dieu_chuyen import phai_bam_nhan

	ma = nhac_viec.tach_nguon(nguon)
	if not ma:
		return []
	ds = frappe.get_all("Stock Entry", filters={"name": ["in", ma], "docstatus": 1, "vgb_huy": ["!=", 1],
		"vgb_nhan_tt": ["is", "not set"]}, fields=F_CHUA_NHAN, order_by=MOC_GHI_SO + " asc", limit_page_length=0)
	_kho_dong(ds)
	return [d for d in ds if phai_bam_nhan(kho_nhan_cua(d))]


def con_chua_nhan(nguon):
	"""Cho kênh Zalo (DIEU_KIEN "dc_chua_nhan"): còn phiếu nào trong tin chưa được xác nhận nhận không."""
	return bool(_con_chua_nhan_ds(nguon))


def soan_lai_chua_nhan(nguon):
	"""Cho kênh Zalo (SOAN_LAI "dc_chua_nhan"): soạn lại chỉ với phiếu còn chưa xác nhận.
	Đường dẫn giữ đúng tập đã báo (màn tự hiện phiếu nào đã xong)."""
	from vagabond import nhac_viec

	ds = _con_chua_nhan_ds(nguon)
	if not ds:
		return None
	return soan_chua_nhan(kho_nhan_cua(ds[0]), ds, nhac_viec.link("dc", nhac_viec.tach_nguon(nguon)))


def trang_thai_nhan(d):
	"""THUẦN: (khoá, chữ, màu) của một phiếu điều chuyển trên màn Việc được nhắc."""
	from vagabond.nhan_dieu_chuyen import DU, THIEU

	if cint(d.get("docstatus")) == 2 or cint(d.get("vgb_huy")):
		return "huy", "Đã huỷ", "x"
	tt = (d.get("vgb_nhan_tt") or "").strip()
	if tt == DU:
		return "xong", "Đã nhận đủ", "g"
	if tt == THIEU:
		return "thieu", "Nhận thiếu", "r"
	if tt:
		return "xong", tt[:16], "g"
	return "cho", "Chờ xác nhận", "y"


def tap_chua_nhan(ma):
	"""Màn Việc được nhắc, loại dc: phiếu trong tập mà kho nhận thuộc kho người đang mở phụ trách
	(cùng luật màn Hàng chuyển về kho tôi). Chỉ đọc; nút mở đúng bước Xác nhận nhận hàng."""
	from vagabond.nhan_dieu_chuyen import phai_bam_nhan
	from vagabond.xuat_kho import _kho_phu_trach

	cua_toi = set(_kho_phu_trach())
	ds = frappe.get_all("Stock Entry", filters={"name": ["in", list(ma) or [""]], "purpose": "Material Transfer"},
		fields=F_CHUA_NHAN + ["docstatus", "vgb_huy", "vgb_nhan_tt"], limit_page_length=0)
	_kho_dong(ds)
	so_mon = {}
	for r in frappe.get_all("Stock Entry Detail", filters={"parent": ["in", [d.name for d in ds] or [""]]}, fields=["parent"],
			limit_page_length=0):
		so_mon[r.parent] = so_mon.get(r.parent, 0) + 1
	ra = []
	for d in sorted(ds, key=lambda x: (str(x.get(MOC_GHI_SO) or ""), x.name)):
		kho = kho_nhan_cua(d)
		if kho not in cua_toi:
			continue
		k, chu, mau = trang_thai_nhan(d)
		if k == "cho" and not phai_bam_nhan(kho):
			k, chu, mau = "xong", "Không cần nhận", "g"
		ra.append({"ma": d.name, "ten": "%s sang %s" % (ten_kho(d.from_warehouse), ten_kho(kho)),
			"phu": "%s · ghi sổ %s · %d món" % (d.name, gio_vn(d.get(MOC_GHI_SO)), so_mon.get(d.name, 0)),
			"nhom": ten_kho(kho), "k": k, "chu": chu, "mau": mau, "mo": "dc_xn" if k == "cho" else "dc_xem"})
	return {"dong": ra, "an": len(ma) - len(ra), "mo_rong": {"khoa": "NHANDC", "chu": "Hàng chuyển về kho tôi"},
		"chua_khai_kho": 0 if cua_toi else 1}


def khi_ghi_so_giao_si(doc, method=None):
	"""Hook Delivery Note on_submit: hàng xuất giao khách sỉ."""
	try:
		# Codex #495 vòng 5: phiếu khách trả hàng (is_return) là hàng VỀ, không báo xuất giao
		if cint(doc.get("is_return")):
			return
		dong = ["Phiếu %s, khách %s, từ kho %s%s" % (doc.name, doc.get("customer_name") or doc.get("customer") or "",
			ten_kho(doc.get("set_warehouse")), (", người nhận %s" % doc.get("vgb_nguoi_nhan")) if doc.get("vgb_nguoi_nhan") else "")]
		dong += dong_hang(hang_tu_items(doc.get("items")))
		kenh_zalo.bao("thong_bao", "kho", "Đã xuất giao khách sỉ", dong,
			link=_url("/app/delivery-note/%s" % doc.name), khoa="dn-xong:%s" % doc.name, ma_tin="kho_giao_si")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("giao sỉ")


def khi_doi_phieu_kiem_ke(doc, method=None):
	"""Hook Phieu Kiem Ke on_update: sang Chờ duyệt thì nhắc người duyệt, một lần mỗi phiếu."""
	try:
		if (doc.get("trang_thai") or "") != "Chờ duyệt":
			return
		# v1085: phiếu Đếm hôm nay vào sổ luôn, không nhắc ai duyệt.
		from vagabond import kiem_ke
		if kiem_ke.tu_ghi_so_duoc(doc):
			return
		ds = _dong_lech_kiem_ke(doc)
		dong = ["Phiếu %s, kho %s, %s kiểm ngày %s, %d dòng lệch" % (doc.name, ten_kho(doc.get("kho")), doc.get("nguoi_kiem") or "",
			ngay_vn(doc.get("ngay_kiem")), len(ds))]
		dong += dong_hang(ds)
		kenh_zalo.bao("viec", "kho", "Phiếu kiểm kê chờ duyệt", dong,
			link=_url("/app/phieu-kiem-ke/%s" % doc.name), khoa="kk-cho-duyet:%s" % doc.name, ma_tin="kho_kiem_ke_cho_duyet")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("kiểm kê chờ duyệt")


def bao_dem_chua_vao_so(doc, ly_do):
	"""Gọi từ kiem_ke._thu_ghi_so: phiếu Đếm hôm nay máy không ghi sổ được, một lần mỗi phiếu."""
	try:
		dong = ["Phiếu %s, kho %s, kiểm ngày %s" % (doc.name, ten_kho(doc.get("kho")), ngay_vn(doc.get("ngay_kiem"))), ly_do]
		kenh_zalo.bao("viec", "kho", "Phiếu Đếm hôm nay chưa vào sổ được", dong,
			link=_url("/app/phieu-kiem-ke/%s" % doc.name), khoa="kk-chua-vao:%s" % doc.name, ma_tin="kho_kiem_ke_cho_duyet")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("đếm hôm nay chưa vào sổ")


def _dong_lech_kiem_ke(doc):
	return [{"ten": r.get("item_name") or r.get("item_code") or "", "sl": r.get("so_luong"), "dvt": r.get("dvt") or "",
		"ghi": "lệch %s" % so(r.get("lech"))} for r in (doc.get("items") or []) if abs(flt(r.get("lech"))) > 0.0005]


def bao_kiem_ke_da_ghi_so(doc, ma_sr):
	"""Gọi từ kiem_ke.ghi_so sau khi điều chỉnh tồn đã ghi sổ."""
	try:
		ds = _dong_lech_kiem_ke(doc)
		dong = ["Phiếu %s, kho %s, %s" % (doc.name, ten_kho(doc.get("kho")),
			("đã điều chỉnh %d dòng lệch" % len(ds)) if ma_sr else "tồn khớp, không phải điều chỉnh")]
		dong += dong_hang(ds)
		kenh_zalo.bao("thong_bao", "kho", "Kiểm kê đã ghi sổ", dong,
			link=_url("/app/phieu-kiem-ke/%s" % doc.name), khoa="kk-ghi-so:%s" % doc.name, ma_tin="kho_kiem_ke_da_ghi_so")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("kiểm kê đã ghi sổ")


def bao_ke_toan_kiem_ke_lech(doc, ma_sr):
	"""Gọi từ kiem_ke.ghi_so: kế toán biết giá trị chênh lệch đã vào sổ."""
	try:
		if not ma_sr:
			return
		gt = frappe.db.get_value("Stock Reconciliation", ma_sr, "difference_amount")
		ds = _dong_lech_kiem_ke(doc)
		dong = ["Phiếu %s, kho %s, %d dòng lệch, chênh lệch giá trị %s" % (doc.name, ten_kho(doc.get("kho")), len(ds), tien(gt))]
		dong += dong_hang(ds)
		kenh_zalo.bao("thong_bao", "kho", "Kiểm kê đã ghi sổ, giá trị chênh lệch", dong,
			link=_url("/app/stock-reconciliation/%s" % ma_sr), khoa="kk-gt:%s" % doc.name, ma_tin="kt_kiem_ke_lech")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("giá trị kiểm kê")


def gom_ton_theo_kho(dong):
	"""THUẦN: {kho: tồn dương} từ các dòng {"warehouse", "qty"} (bỏ dòng không kho, tồn âm hay 0)."""
	ra = {}
	for d in dong or []:
		kho = (d or {}).get("warehouse") if hasattr(d, "get") else None
		if kho:
			ra[kho] = flt(ra.get(kho, 0)) + flt(d.get("qty"))
	return {k: v for k, v in ra.items() if v > 0.0005}


def _ton_lo_theo_kho(lo, ma):
	"""{kho: tồn} của một lô, KỂ CẢ lô đã quá hạn.

	Codex #495 P1: get_batch_qty không có cờ for_stock_levels thì lọc bỏ lô có
	expiry_date trước hôm nay (lo_hang._ton_tung_lo_tai đã ghi đúng bẫy này), nên
	lô hết hạn hôm qua mà còn hàng, thứ cần nhắc nhất, không có dòng nào. Phải
	truyền for_stock_levels=True. ERPNext trả về rỗng hay không có cột kho thì
	cộng thẳng sổ: gói lô (Serial and Batch Entry của gói đã ghi sổ) và sổ kho
	có cột batch_no, cùng cách lo_hang đã đo ngày 03/09/2026."""
	try:
		from erpnext.stock.doctype.batch.batch import get_batch_qty
		ds = get_batch_qty(batch_no=lo, item_code=ma, for_stock_levels=True) or []
		ra = gom_ton_theo_kho(ds if isinstance(ds, (list, tuple)) else [])
		if ra or any(hasattr(d, "get") and d.get("warehouse") for d in (ds if isinstance(ds, (list, tuple)) else [])):
			return ra
	except Exception:
		pass
	try:
		# Codex #495 vòng 3: gói lô chỉ tính khi có DÒNG SỔ KHO còn hiệu lực trỏ tới
		# (Pick List cũng ghi sổ gói mà không vào sổ kho); dòng sổ kho kiểu cũ (cột
		# batch_no) chỉ tính khi không trỏ gói, để không đếm hai lần cùng một lô.
		dong = frappe.db.sql("""select s.warehouse as warehouse, sum(e.qty) as qty
			from `tabSerial and Batch Entry` e join `tabStock Ledger Entry` s on s.serial_and_batch_bundle = e.parent
			where e.batch_no = %s and s.is_cancelled = 0 group by s.warehouse""", (lo,), as_dict=True)
		dong += frappe.db.sql("""select warehouse, sum(actual_qty) as qty from `tabStock Ledger Entry`
			where batch_no = %s and is_cancelled = 0 and ifnull(serial_and_batch_bundle, '') = '' group by warehouse""", (lo,), as_dict=True)
		return gom_ton_theo_kho(dong)
	except Exception:
		_ghi_loi("tồn lô theo kho")
		return {}


def gom_lo_sap_het_han(cac_lo, hom_nay, so_ngay=NGAY_SAP_HET_HAN):
	"""THUẦN: {kho: [{"ten","sl","dvt","ghi"}]} từ [{"lo","ten","dvt","han","ton":{kho: sl}}]."""
	ra = {}
	hom_nay = getdate(hom_nay)
	for b in cac_lo or []:
		han = b.get("han")
		if not han:
			continue
		han = getdate(han)
		con = (han - hom_nay).days
		if con > so_ngay:
			continue
		ghi = ("hết hạn %s" % ngay_vn(han)) if con >= 0 else ("đã quá hạn %s" % ngay_vn(han))
		for kho, sl in (b.get("ton") or {}).items():
			if flt(sl) > 0.0005:
				ra.setdefault(kho, []).append({"ten": b.get("ten") or "", "sl": sl, "dvt": b.get("dvt") or "", "ghi": ghi, "han": han})
	for kho in ra:
		ra[kho].sort(key=lambda d: d["han"])
	return ra


def nhac_lo_sap_het_han():
	"""Lịch 07:00: lô còn tồn mà hết hạn trong NGAY_SAP_HET_HAN ngày, một tin mỗi kho."""
	try:
		hom_nay = nowdate()
		moc = add_days(hom_nay, NGAY_SAP_HET_HAN)
		lo = frappe.get_all("Batch", filters={"expiry_date": ["between", (add_days(hom_nay, -30), moc)], "disabled": 0},
			fields=["name", "item", "item_name", "stock_uom", "expiry_date"], order_by="expiry_date asc", limit_page_length=0)
		cac_lo = [{"lo": b.name, "ten": b.item_name or b.item, "dvt": b.stock_uom or "", "han": b.expiry_date,
			"ton": _ton_lo_theo_kho(b.name, b.item)} for b in lo]
		theo_kho = gom_lo_sap_het_han(cac_lo, hom_nay)
		for kho, ds in sorted(theo_kho.items()):
			dong = ["Kho %s, %d lô" % (ten_kho(kho), len(ds))] + dong_hang(ds, toi_da=8)
			dong.append("Dùng trước, chuyển bớt hay lập phiếu xuất huỷ.")
			kenh_zalo.bao("viec", "kho", "Lô sắp hết hạn trong %d ngày" % NGAY_SAP_HET_HAN, dong,
				link=_url("/app/batch"),
				khoa="lo-het-han:%s:%s" % (kho, hom_nay), ma_tin="kho_lo_sap_het_han")
	except Exception:
		_ghi_loi("lô sắp hết hạn")


def gom_ton_duoi_muc(muc, ton):
	"""THUẦN: {kho: [{"ten","sl","dvt","ghi"}]} từ mức đặt lại và tồn thực.

	muc: [{"ma","ten","dvt","kho","muc"}]; ton: {(ma, kho): tồn}."""
	ra = {}
	for m in muc or []:
		k = (m.get("ma"), m.get("kho"))
		co = flt(ton.get(k, 0))
		if co < flt(m.get("muc")) - 0.0005:
			ra.setdefault(m.get("kho"), []).append({"ten": m.get("ten") or m.get("ma") or "", "sl": co, "dvt": m.get("dvt") or "",
				"ghi": "mức tối thiểu %s" % so(m.get("muc"))})
	return ra


def nhac_ton_duoi_muc():
	"""Lịch 07:00: tồn thực dưới mức đặt lại khai ở Mặt hàng (Item Reorder), một tin mỗi kho."""
	try:
		hom_nay = nowdate()
		muc = frappe.get_all("Item Reorder", filters={"warehouse_reorder_level": [">", 0]},
			fields=["parent", "warehouse", "warehouse_reorder_level"], limit_page_length=0)
		if not muc:
			return
		ma = sorted({m.parent for m in muc})
		ten = {i.name: (i.item_name, i.stock_uom) for i in frappe.get_all("Item", filters={"name": ["in", ma]},
			fields=["name", "item_name", "stock_uom"])}
		ton = {(b.item_code, b.warehouse): flt(b.actual_qty) for b in frappe.get_all("Bin",
			filters={"item_code": ["in", ma]}, fields=["item_code", "warehouse", "actual_qty"])}
		ds_muc = [{"ma": m.parent, "ten": ten.get(m.parent, ("", ""))[0] or m.parent, "dvt": ten.get(m.parent, ("", ""))[1] or "",
			"kho": m.warehouse, "muc": m.warehouse_reorder_level} for m in muc]
		for kho, ds in sorted(gom_ton_duoi_muc(ds_muc, ton).items()):
			dong = ["Kho %s, %d món" % (ten_kho(kho), len(ds))] + dong_hang(ds, toi_da=8)
			dong.append("Lập yêu cầu mua hoặc chuyển hàng từ kho khác.")
			kenh_zalo.bao("viec", "kho", "Tồn kho dưới mức tối thiểu", dong,
				link=_url("/app/material-request/new"), khoa="ton-thap:%s:%s" % (kho, hom_nay), ma_tin="kho_ton_duoi_muc")
	except Exception:
		_ghi_loi("tồn dưới mức")


# -------------------------------------------------------- Bán hàng (bh_)


def bao_don_web_moi(ten_don, ten, ngay_nhan, tu_lay, diem_lay, dia_chi, mon, sau_giam, phi, ma_pancake):
	"""Gọi từ don_hang.tao_don sau khi Pancake đã nhận đơn. Không bao giờ làm hỏng đơn."""
	try:
		from vagabond import bao_du_tien

		dong = soan_don_web_moi(ten, ngay_nhan, tu_lay, diem_lay, dia_chi, mon, sau_giam, phi, ma_pancake)
		kenh_zalo.bao("thong_bao", "don_web", "Đơn web mới", dong,
			link=_url(bao_du_tien.link_don_web(ma_pancake, ngay_nhan, ten_don)), khoa="don-web-moi:%s" % ten_don, ma_tin="bh_don_web_moi")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("đơn web mới")


# ================================================================ v611
# Anh Việt 25/10/2026: tắt thư nội bộ (yêu cầu sản xuất, điều chuyển, đặt mua đang
# gửi qua Notification của Frappe), thay bằng tin Zalo; thêm tin sản xuất, tin yêu
# cầu điều chuyển treo, tin nhận hàng không được vì kho xuất chưa đủ hàng.

NGAY_YCDC_TREO = 2
TT_MR_XONG = ("Stopped", "Cancelled", "Transferred", "Received", "Issued", "Manufactured", "Draft")


def soan_ycsx(d, items, hom_nay):
	"""THUẦN: (tiêu đề, dòng) của tin yêu cầu sản xuất mới.

	d: các ô của phiếu (name, custom_bep_nhan, bo_phan_yeu_cau, nguoi_yeu_cau,
	schedule_date, set_warehouse). Cần trong hôm nay hoặc đã qua ngày thì GẤP."""
	bep = (d.get("custom_bep_nhan") or "").strip() or "bếp"
	can = d.get("schedule_date")
	gap = bool(can) and getdate(can) <= getdate(hom_nay)
	tieu_de = ("GẤP: " if gap else "") + "Yêu cầu sản xuất mới cho %s" % bep
	from vagabond.banh_chup_hinh import la_chup_hinh

	chup = la_chup_hinh(d)
	if chup:
		tieu_de += " (chụp hình, KHÔNG BÁN)"
	ai = ", ".join([x for x in ((d.get("bo_phan_yeu_cau") or "").strip(), (d.get("nguoi_yeu_cau") or "").strip()) if x])
	dau = "Phiếu %s%s" % (d.get("name"), (", " + ai) if ai else "")
	if can:
		dau += ", cần ngày %s" % ngay_vn(can)
	if d.get("set_warehouse"):
		dau += (", để tại %s chờ Marketing nhận" if chup else ", giao %s") % ten_kho(d.get("set_warehouse"))
	return tieu_de, [dau] + dong_hang(items)


def ycsx_bao_nhom(can, bay_gio):
	"""THUẦN (v1071): yêu cầu sản xuất này có báo nhóm Zalo ngay không.

	Chỉ báo ngay khi tin tổng 20:30 (nhac_ycsx_ngay_mai) không kịp nêu: cần hôm nay hoặc đã
	qua ngày (GẤP), chưa ghi ngày cần, hoặc cần ngày mai mà gửi sau GIO_TONG_YCSX."""
	if not can:
		return True
	con = (getdate(can) - bay_gio.date()).days
	return con <= 0 or (con == 1 and bay_gio.strftime("%H:%M") >= GIO_TONG_YCSX)


def gom_ycsx_theo_bep(dong):
	"""THUẦN: {bếp: [{"ten","sl","dvt","ghi"}]} cộng số lượng cùng món, kèm số phiếu.

	dong: [{"bep","ma","ten","sl","dvt","phieu"}]; bếp trống gom vào "Chưa chọn bếp"."""
	ra = {}
	for r in dong or []:
		bep = (r.get("bep") or "").strip() or "Chưa chọn bếp"
		khoa = (r.get("ma") or r.get("ten"), r.get("dvt") or "")
		o = ra.setdefault(bep, {}).setdefault(khoa, {"ten": r.get("ten") or r.get("ma") or "", "sl": 0.0,
			"dvt": r.get("dvt") or "", "phieu": set()})
		o["sl"] += flt(r.get("sl"))
		if r.get("phieu"):
			o["phieu"].add(r.get("phieu"))
	kq = {}
	for bep, mon in ra.items():
		ds = sorted(mon.values(), key=lambda x: (-x["sl"], x["ten"]))
		kq[bep] = [{"ten": x["ten"], "sl": x["sl"], "dvt": x["dvt"], "so_phieu": len(x["phieu"])} for x in ds]
	return kq


def gom_ycdc_treo(rows, hom_nay, so_ngay=NGAY_YCDC_TREO):
	"""THUẦN: các yêu cầu điều chuyển đã gửi từ so_ngay ngày trở lên mà chưa xong, cũ nhất trước.

	rows: [{"name","status","transaction_date","set_from_warehouse","set_warehouse","so_mon"}]."""
	hom_nay = getdate(hom_nay)
	ra = []
	for r in rows or []:
		if (r.get("status") or "") in TT_MR_XONG or not r.get("transaction_date"):
			continue
		tre = (hom_nay - getdate(r.get("transaction_date"))).days
		if tre >= so_ngay:
			ra.append(dict(r, tre=tre))
	ra.sort(key=lambda r: (-r["tre"], r.get("name") or ""))
	return ra


def dong_ycdc_treo(ds, toi_da=8):
	"""THUẦN: mỗi phiếu một dòng "YCDC-...: Kho A sang Kho B, gửi dd/mm (N ngày), K món"."""
	ra = ["%s: %s sang %s, gửi %s (%d ngày), %d món" % (r.get("name"), ten_kho(r.get("set_from_warehouse")) or "?",
		ten_kho(r.get("set_warehouse")) or "?", ngay_vn(r.get("transaction_date")), r.get("tre", 0), int(r.get("so_mon") or 0))
		for r in (ds or [])[:toi_da]]
	if len(ds or []) > toi_da:
		ra.append("+%d phiếu khác" % (len(ds) - toi_da))
	return ra


def gom_thieu_ton(items, ton, gia=None):
	"""THUẦN: dòng hàng mà kho xuất không đủ tồn (hoặc có tồn nhưng chưa có giá vốn).

	items: [{"ma","ten","can","dvt","kho"}] theo đơn vị kho; ton: {(ma, kho): tồn};
	gia: {(ma, kho): giá vốn}. Trả [{"ten","sl","dvt","ghi","kho"}] cho dong_hang (v1023 thêm "kho"
	để câu báo nêu đúng kho thiếu khi một phiếu lấy từ hai kho)."""
	gia = gia or {}
	can = {}
	for r in items or []:
		k = (r.get("ma"), r.get("kho"))
		o = can.setdefault(k, {"ten": r.get("ten") or r.get("ma") or "", "can": 0.0, "dvt": r.get("dvt") or ""})
		o["can"] += flt(r.get("can"))
	ra = []
	for k, o in can.items():
		co = flt(ton.get(k, 0))
		if co < o["can"] - 0.0005:
			ra.append({"ten": o["ten"], "sl": o["can"], "dvt": o["dvt"], "ghi": "kho đang có %s" % so(max(co, 0)), "kho": k[1]})
		elif flt(gia.get(k, 0)) <= 0:
			ra.append({"ten": o["ten"], "sl": o["can"], "dvt": o["dvt"], "ghi": "có hàng nhưng máy chưa có giá nhập, báo kế toán",
				"kho": k[1]})
	return ra


# Lỗi của lõi ERPNext khi kho xuất chưa đủ hàng hoặc chưa có giá (bản tiếng Anh
# và bản dịch máy tiếng Việt trên site). Câu báo đã dễ hiểu của chính app (ví
# dụ lo_hang "Kho ... không đủ ... còn thiếu ...") KHÔNG thuộc nhóm này, giữ nguyên.
LOP_LOI_TON = ("NegativeStockError",)
CHU_LOI_TON = ("valuation rate", "tỷ giá định giá", "is required to do accounting entries",
	"to complete this transaction", "để hoàn tất giao dịch này")


def la_loi_ton_loi(e):
	"""THUẦN: lỗi này là câu lõi ERPNext về thiếu tồn hoặc thiếu giá xuất kho không."""
	if type(e).__name__ in LOP_LOI_TON:
		return True
	chu = str(e or "").lower()
	return any(c in chu for c in CHU_LOI_TON)


def cau_thieu_ton(kho_xuat, thieu):
	"""THUẦN: câu báo trên màn hình cho người bấm nhận, thay câu lỗi thô của ERPNext."""
	return ("%s chưa đủ hàng để chuyển: %s. Bếp hoặc kho cần ghi nhận sản xuất hoặc nhập kho "
		"các món này vào %s trước, rồi bấm nhận lại." % (ten_kho(kho_xuat), "; ".join(dong_hang(thieu, toi_da=8)),
		ten_kho(kho_xuat)))


def khi_co_yeu_cau_sx(doc, method=None):
	"""Hook Material Request on_submit: yêu cầu sản xuất mới gửi bếp (thay thư Notification)."""
	try:
		if (doc.get("material_request_type") or "") != "Manufacture":
			return
		tieu_de, dong = soan_ycsx(doc.as_dict() if hasattr(doc, "as_dict") else doc, hang_tu_items(doc.get("items")), nowdate())
		kenh_zalo.bao("viec", "san_xuat", tieu_de, dong,
			link=_url("/app/material-request/%s" % doc.name), khoa="ycsx:%s" % doc.name, ma_tin="bep_ycsx_moi",
			vao_nhom=1 if ycsx_bao_nhom(doc.get("schedule_date"), now_datetime()) else 0)
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("yêu cầu sản xuất mới")


def khi_huy_yeu_cau_sx(doc, method=None):
	"""Hook Material Request on_cancel: yêu cầu sản xuất bị huỷ, bếp bỏ khỏi kế hoạch."""
	try:
		if (doc.get("material_request_type") or "") != "Manufacture":
			return
		dong = ["Phiếu %s cho %s, cần ngày %s, %s huỷ" % (doc.name, doc.get("custom_bep_nhan") or "bếp",
			ngay_vn(doc.get("schedule_date")) or "?", _ten_nguoi(frappe.session.user))]
		dong += dong_hang(hang_tu_items(doc.get("items")))
		kenh_zalo.bao("thong_bao", "san_xuat", "Yêu cầu sản xuất đã huỷ", dong,
			link=_url("/app/material-request/%s" % doc.name), khoa="ycsx-huy:%s" % doc.name, ma_tin="bep_ycsx_huy")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("huỷ yêu cầu sản xuất")


def nhac_ycsx_ngay_mai():
	"""Lịch 20:30: cộng các yêu cầu sản xuất cần ngày mai, một tin mỗi bếp."""
	try:
		mai = add_days(nowdate(), 1)
		phieu = frappe.get_all("Material Request", filters={"material_request_type": "Manufacture", "docstatus": 1,
			"schedule_date": mai, "status": ["not in", list(TT_MR_XONG)]},
			fields=["name", "custom_bep_nhan"], limit_page_length=0)
		if not phieu:
			return
		bep = {p.name: p.custom_bep_nhan for p in phieu}
		dong = [{"bep": bep.get(i.parent), "ma": i.item_code, "ten": i.item_name, "sl": i.qty, "dvt": i.uom, "phieu": i.parent}
			for i in frappe.get_all("Material Request Item", filters={"parent": ["in", list(bep)]},
				fields=["parent", "item_code", "item_name", "qty", "uom"], limit_page_length=0)]
		for ten_bep, ds in sorted(gom_ycsx_theo_bep(dong).items()):
			so_phieu = len({p for p, b in bep.items() if ((b or "").strip() or "Chưa chọn bếp") == ten_bep})
			noi = ["%s, ngày %s: %d phiếu, %d món" % (ten_bep, ngay_vn(mai), so_phieu, len(ds))] + dong_hang(ds, toi_da=12)
			kenh_zalo.bao("viec", "san_xuat", "Yêu cầu sản xuất cho ngày mai", noi,
				link=_url("/app/material-request?material_request_type=Manufacture"),
				khoa="ycsx-mai:%s:%s" % (ten_bep, mai), ma_tin="bep_ycsx_ngay_mai")
	except Exception:
		_ghi_loi("yêu cầu sản xuất ngày mai")


def khi_co_yeu_cau_chuyen(doc, method=None):
	"""Hook Material Request on_submit: yêu cầu điều chuyển mới (thay thư Notification)."""
	try:
		if (doc.get("material_request_type") or "") != "Material Transfer":
			return
		ai = ", ".join([x for x in ((doc.get("bo_phan_yeu_cau") or "").strip(), (doc.get("nguoi_yeu_cau") or "").strip()) if x])
		dau = "Phiếu %s: %s sang %s%s%s" % (doc.name, ten_kho(doc.get("set_from_warehouse")) or "?",
			ten_kho(doc.get("set_warehouse")) or "?", (", " + ai) if ai else "",
			(", cần ngày %s" % ngay_vn(doc.get("schedule_date"))) if doc.get("schedule_date") else "")
		kenh_zalo.bao("viec", "kho", "Yêu cầu điều chuyển mới", [dau] + dong_hang(hang_tu_items(doc.get("items"))),
			link=_url("/app/material-request/%s" % doc.name), khoa="ycdc:%s" % doc.name, ma_tin="kho_ycdc_moi")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("yêu cầu điều chuyển mới")


def nhac_ycdc_treo():
	"""Lịch 08:00: yêu cầu điều chuyển gửi từ NGAY_YCDC_TREO ngày trở lên mà chưa chuyển xong."""
	try:
		hom_nay = nowdate()
		rows = frappe.get_all("Material Request", filters={"material_request_type": "Material Transfer", "docstatus": 1,
			"transaction_date": ["<=", add_days(hom_nay, -NGAY_YCDC_TREO)], "status": ["not in", list(TT_MR_XONG)]},
			fields=["name", "status", "transaction_date", "set_from_warehouse", "set_warehouse"], limit_page_length=0)
		if not rows:
			return
		dem = {}
		for i in frappe.get_all("Material Request Item", filters={"parent": ["in", [r.name for r in rows]]},
				fields=["parent"], limit_page_length=0):
			dem[i.parent] = dem.get(i.parent, 0) + 1
		ds = gom_ycdc_treo([dict(r, so_mon=dem.get(r.name, 0)) for r in rows], hom_nay)
		if not ds:
			return
		dong = ["%d phiếu chờ quá %d ngày" % (len(ds), NGAY_YCDC_TREO)] + dong_ycdc_treo(ds)
		dong.append("Kho xuất soạn hàng; không giao được thì bấm Không giao, người xin không cần nữa thì bấm Thu lại.")
		kenh_zalo.bao("viec", "kho", "Yêu cầu điều chuyển treo", dong,
			link=_url("/app/material-request?material_request_type=Material%20Transfer"),
			khoa="ycdc-treo:%s" % hom_nay, ma_tin="kho_ycdc_treo")
	except Exception:
		_ghi_loi("yêu cầu điều chuyển treo")


def kiem_thieu_ton(doc):
	"""Dòng hàng mà kho xuất của phiếu chuyển không đủ tồn hoặc chưa có giá vốn. Chỉ đọc."""
	items = [{"ma": r.item_code, "ten": r.item_name or r.item_code, "can": flt(r.transfer_qty) or flt(r.qty),
		"dvt": r.stock_uom or r.uom or "", "kho": r.s_warehouse} for r in doc.get("items") or [] if r.get("s_warehouse")]
	if not items:
		return []
	bins = frappe.get_all("Bin", filters={"item_code": ["in", sorted({i["ma"] for i in items})],
		"warehouse": ["in", sorted({i["kho"] for i in items})]}, fields=["item_code", "warehouse", "actual_qty", "valuation_rate"])
	ton = {(b.item_code, b.warehouse): flt(b.actual_qty) for b in bins}
	gia = {(b.item_code, b.warehouse): flt(b.valuation_rate) for b in bins}
	from vagabond import lo_hang
	luc = lo_hang.luc_cua_phieu(doc)
	if luc:
		# Phiếu ghi lùi: kho thiếu là thiếu TẠI lúc đó, tồn hôm nay có thể đã đủ.
		ton = {(i["ma"], i["kho"]): lo_hang._ton_khong_lo(i["ma"], i["kho"], luc) for i in items}
	return gom_thieu_ton(items, ton, gia)


def bao_nhan_thieu_ton(phieu, kho_xuat, kho_nhan, thieu):
	"""Tin cho Kho khi người bấm nhận không ghi sổ được vì kho xuất chưa đủ hàng.
	Gọi SAU khi đã rollback phiếu hỏng; người gọi commit để tin còn lại."""
	try:
		dong = ["Phiếu %s: %s sang %s, %s bấm nhận" % (phieu or "(nhận tay)", ten_kho(kho_xuat), ten_kho(kho_nhan),
			_ten_nguoi(frappe.session.user))]
		dong += dong_hang(thieu, toi_da=8)
		dong.append("Bếp hoặc kho ghi nhận sản xuất, nhập kho vào %s trước, rồi nhận lại." % ten_kho(kho_xuat))
		kenh_zalo.bao("canh_bao", "kho", "Nhận hàng không được: kho xuất chưa đủ hàng", dong,
			link=_url("/app/material-request/%s" % phieu) if phieu else None,
			khoa="thieu-ton:%s:%s:%s" % (phieu or kho_nhan, kho_xuat, nowdate()), ma_tin="kho_nhan_thieu_ton")
	except Exception as e:
		if kenh_zalo.chet_giao_dich(e):
			raise
		_ghi_loi("nhận hàng thiếu tồn")

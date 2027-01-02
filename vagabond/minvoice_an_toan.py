"""#227: một người mua, một đơn; chặn email lạc ở cửa ra M-Invoice.

Kịch bản trên site từng lấy kết quả tìm Pancake đầu tiên và gắn email
vào cả hoá đơn người tiêu dùng. Hàm thuần dùng chung cho Python và script
để dữ liệu cũ chưa phát hành cũng được kiểm ở cửa cuối.
"""

import copy
import re
import unicodedata

from vagabond import hoa_don_vat, xuat_khong_chan


def chuoi(gia_tri):
	return str(gia_tri or "").strip()


def ten_mac_dinh(ten):
	t = unicodedata.normalize("NFD", chuoi(ten).lower())
	t = "".join(c for c in t if unicodedata.category(c) != "Mn").replace("đ", "d")
	return t in ("", "ban cho nguoi tieu dung", "nguoi mua khong lay hoa don", "khach le")


def la_hang_tang(si):
	return chuoi(si.get("vgb_pt_thanh_toan")) == "Hàng tặng" or bool(si.get("vgb_phieu_qua"))


def da_gui(si):
	return bool(si.get("vgb_hddt_cho_doi_chieu")) or any(chuoi(si.get(o)) for o in (
		"custom_hddt_so", "custom_hddt_id", "custom_minvoice_id",
	)) or chuoi(si.get("custom_hddt_trang_thai")) in ("Chờ ký", "Đã ký", "Đã phát hành")


def nguoi_mua(si):
	"""Không bổ sung email từ danh mục khách hoặc kết quả tìm kiếm khác đơn.

	v1401: tờ đã ghi sổ theo đường không chặn mà thông tin người mua sai (mã nguoi_mua ở ô vgb_thieu_khi_ghi) thì BỎ đúng
	phần sai rồi xuất, không giữ tờ lại. Người sửa lại thông tin cho đúng thì phép kiểm qua, tờ mang đủ thông tin."""
	mst, dia_chi, mail = chuoi(si.get("vgb_xhd_mst")), si.get("vgb_xhd_dia_chi"), chuoi(si.get("vgb_xhd_email"))
	bo_sai = "nguoi_mua" in chuoi(si.get("vgb_thieu_khi_ghi")).split(",")
	if bo_sai and xuat_khong_chan.mst_sai_so_kiem(mst):
		mst = ""  # m-invoice chắc chắn từ chối mã này, gửi lên là tờ nằm kẹt
	try:
		return _nguoi_mua(si, mst, dia_chi, mail)
	except ValueError:
		if not bo_sai:
			raise
	# Giữ được phần nào đúng thì giữ: thử bỏ email, rồi địa chỉ, cuối cùng mới tới mã số thuế.
	for m, d, e in ((mst, dia_chi, ""), (mst, "", mail), (mst, "", ""), ("", dia_chi, mail), ("", dia_chi, ""), ("", "", mail)):
		try:
			return _nguoi_mua(si, m, d, e)
		except ValueError:
			continue
	return _nguoi_mua(si, "", "", "")


def nguoi_mua_dung(si):
	"""Thông tin người mua trên tờ đúng nguyên vẹn, không phải bỏ phần nào. Cùng phép với lúc xuất (v1415)."""
	mst = chuoi(si.get("vgb_xhd_mst"))
	if xuat_khong_chan.mst_sai_so_kiem(mst):
		return False
	try:
		_nguoi_mua(si, mst, si.get("vgb_xhd_dia_chi"), chuoi(si.get("vgb_xhd_email")))
	except ValueError:
		return False
	return True


def _nguoi_mua(si, mst, dia_chi, mail):
	ten = chuoi(si.get("vgb_xhd_ten"))
	if mst:
		so = re.sub(r"[\s-]", "", mst)
		if not so.isascii() or not so.isdigit() or len(so) not in (10, 12, 13):
			raise ValueError("Mã số thuế chưa đúng định dạng. Xác nhận lại mã số thuế người mua trước khi xuất.")
		mst = so[:10] + "-" + so[10:] if len(so) == 13 else so
	if ten_mac_dinh(ten):
		if mst:
			raise ValueError("Có mã số thuế nhưng chưa có tên người mua. Mở khối Hoá đơn điện tử để sửa tên trước khi xuất.")
		return {"inv_buyerDisplayName": "Bán cho người tiêu dùng", "inv_buyerLegalName": "",
			"inv_buyerTaxCode": "", "inv_buyerAddressLine": "", "inv_buyerEmail": ""}
	if mst and hoa_don_vat.thieu_ten_rieng(ten):
		raise ValueError(hoa_don_vat.LOI_TEN_CUT)
	# v839: ô địa chỉ là nguyên dòng ghi chú hoá đơn thì không cho tờ ra khỏi hệ (tờ 30908, 16/12/2026).
	if hoa_don_vat.dia_chi_lan_ghi_chu(dia_chi):
		raise ValueError(hoa_don_vat.LOI_DIA_CHI_LAN)
	if mail and not re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", mail):
		raise ValueError("Email nhận hoá đơn chưa hợp lệ. Mở khối Hoá đơn điện tử, xác nhận lại đúng email người mua.")
	return {"inv_buyerDisplayName": "" if mst else ten, "inv_buyerLegalName": ten if mst else "",
		"inv_buyerTaxCode": mst, "inv_buyerAddressLine": hoa_don_vat.sach_dia_chi_xhd(dia_chi),
		"inv_buyerEmail": mail}


def chuan_goi(si, goi, ma_gop=None):
	"""Phiếu VND mới đọc tiền đã lưu; phiếu cũ giữ nguyên cách xuất.

	ma_gop là danh sách mã hàng khai trong MInvoice Phat Hanh Settings.ma_hang_gop,
	nơi kịch bản cố ý gửi số lượng 1. Không truyền thì không có ngoại lệ nào (#266).
	"""
	ra = copy.deepcopy(goi)
	if len(ra.get("data") or []) != 1:
		raise ValueError("Mỗi lần xuất phải chỉ có một hoá đơn để kiểm đúng người mua.")
	dd = ra["data"][0]
	dd.update(nguoi_mua(si))
	from vagabond.thue_vnd import chuan_tien
	chuan_tien(si, dd, ma_gop)
	# v1020: phiếu không đi luồng VND từng dòng được dựng gói bằng một mức cố
	# định trong Cài đặt; đổi theo đúng mức chứng từ đã ghi sổ.
	from vagabond import thue_ban_ra
	if not si.get("vgb_thue_vnd"):
		thue_ban_ra.tinh_lai_goi(dd, bool(si.get(thue_ban_ra.TRUONG_CO)))
	# #266: tờ đã ghi sổ ngày cũ được kéo ngày lập HĐĐT sang hôm nay thì
	# ngày lập gửi đi là ngày kéo; sổ vẫn giữ ngày bán. Một nguồn duy nhất
	# cho ngày lập, không để kịch bản tự ghép từ posting_date nữa.
	from vagabond.hddt_cho_xuat import ngay_lap
	ngay = ngay_lap(si)
	if ngay is not None:
		dd["inv_invoiceIssuedDate"] = str(ngay)
	# v1020: hai số năm trong ký hiệu theo năm của ngày lập, không theo Cài đặt.
	if dd.get("inv_invoiceSeries"):
		dd["inv_invoiceSeries"] = thue_ban_ra.ky_hieu_theo_ngay(
			dd["inv_invoiceSeries"], dd.get("inv_invoiceIssuedDate"))
	# Hai cửa dùng chung mã SI, tránh đơn quầy trống mã hoặc mã Pancake trùng.
	dd["key_api"] = si.get("name")
	if la_hang_tang(si):
		if chuoi(si.get("vgb_pt_thanh_toan")) == "Hàng tặng" and si.get("vgb_tang_duyet") != "Đã duyệt":
			raise ValueError("Đơn hàng tặng chưa được Giám đốc duyệt, chưa xuất hoá đơn điện tử được.")
		for nhom in dd.get("details") or []:
			for dong in nhom.get("data") or []:
				ten = chuoi(dong.get("inv_itemName"))
				if "không thu tiền" not in ten.lower():
					dong["inv_itemName"] = ten + " (Hàng biếu tặng không thu tiền)"
		# Giữ tổng giá tính thuế, nói rõ khách không phải trả ngay trên tờ VAT.
		dd["inv_paymentMethodName"] = "Hàng tặng không thu tiền"
		from vagabond.hang_tang_so_cai import kiem_thue_gui
		kiem_thue_gui(si, dd, ma_gop)
	return ra


# ---------------------------------------------------------------- phân loại phản hồi Save
#
# Bằng chứng thật đã ghi trong project doc (m-invoice-xuat-hoa-don-tu-dong,
# ma-so-thue-chi-nhanh-va-tu-ghi-so-23h30):
#   - tạo được:  {"code": "00", "ok": true, "data": {"inv_invoiceAuth_id": ...}}
#   - từ chối:   code "296" "Create invoice fail" (12/08/2026, MST thiếu gạch ngang);
#                gọi lại cùng dữ liệu vẫn 296, không có tờ nào sinh ra bên M-Invoice.
# Chưa có bảng mã lỗi đầy đủ của M-Invoice trong tay, nên chỉ mã đã thấy thật
# mới được coi là "chắc chắn chưa tạo". Mọi mã khác, phản hồi thiếu dữ liệu,
# phản hồi nói trùng/đã tồn tại, hay timeout đều GIỮ cờ đối chiếu.
MA_TAO = "00"
MA_TU_CHOI_RO = {"296"}
DAU_HIEU_TRUNG = ("tồn tại", "ton tai", "trùng", "trung", "exist", "duplicate", "đã có", "da co")
# Khoá chỉ được phép có trong một phản hồi từ chối đã xác minh. Thêm khoá lạ,
# hay data mang bất kỳ nội dung nào, là ngoài mẫu và phải giữ đối chiếu.
KHOA_TU_CHOI = {"code", "message", "ok", "data"}
# Dấu vết chứng từ: xuất hiện ở bất kỳ tầng nào của phản hồi thì không mở khoá.
DAU_VET_CHUNG_TU = ("inv_invoiceauth_id", "inv_invoicenumber", "sobaomat", "key_api", "inv_invoiceseries", "tthai", "trang_thai")


def _co_dau_vet(o, sau=0):
	"""Tìm khoá chứng từ trong dict/list lồng nhau (tối đa 6 tầng)."""
	if sau > 6:
		return True
	if isinstance(o, dict):
		for k, v in o.items():
			if str(k).strip().lower() in DAU_VET_CHUNG_TU and v not in (None, "", 0):
				return True
			if _co_dau_vet(v, sau + 1):
				return True
	elif isinstance(o, (list, tuple)):
		for v in o:
			if _co_dau_vet(v, sau + 1):
				return True
	return False


def _dung_mau_tu_choi(phan_hoi):
	"""Toàn bộ cấu trúc phải khớp mẫu từ chối đã thấy thật (12/08/2026, mã 296):
	chỉ các khoá code/message/ok/data; ok là False hoặc vắng; data vắng hoặc
	null; không có dấu vết chứng từ ở bất kỳ đâu; message là chuỗi và không
	nói trùng/đã tồn tại. Không thêm mã vào MA_TU_CHOI_RO khi chưa có phản
	hồi thật kèm bằng chứng bên M-Invoice không sinh tờ."""
	if set(phan_hoi) - KHOA_TU_CHOI:
		return False
	if chuoi(phan_hoi.get("code")) not in MA_TU_CHOI_RO:
		return False
	if phan_hoi.get("ok") not in (None, False):
		return False
	# Mẫu thật 12/08/2026 chỉ có code và message; data phải vắng hoặc null.
	# Rỗng kiểu [] hay {} cũng là "có data", tức khác mẫu, giữ đối chiếu.
	if phan_hoi.get("data") is not None:
		return False
	thong_diep = phan_hoi.get("message")
	if thong_diep is not None and not isinstance(thong_diep, str):
		return False
	if any(d in chuoi(thong_diep).lower() for d in DAU_HIEU_TRUNG):
		return False
	if _co_dau_vet(phan_hoi):
		return False
	return True


def phan_loai_phan_hoi_thuan(phan_hoi, loi=None):
	"""Một nguồn duy nhất cho Python và Server Script.

	Trả {"loai": "tao" | "tu_choi" | "khong_ro", "cau": ..., "id": ...}.
	  tao      : mã 00 và data là dict có inv_invoiceAuth_id, ghi ID và gỡ cờ.
	  tu_choi  : toàn bộ phản hồi khớp mẫu từ chối đã xác minh (_dung_mau_tu_choi).
	             Gỡ cờ để kế toán sửa rồi gửi lại.
	  khong_ro : mọi trường hợp còn lại, kể cả data sai cấu trúc hay có dấu vết
	             số/ID hoá đơn ở bất kỳ tầng nào. Giữ cờ, kế toán đối chiếu.
	"""
	if loi is not None:
		return {"loai": "khong_ro", "cau": "Không rõ kết quả gửi (" + chuoi(loi)[:150] + ")", "id": ""}
	if not isinstance(phan_hoi, dict):
		return {"loai": "khong_ro", "cau": "Phản hồi không đọc được: " + chuoi(phan_hoi)[:150], "id": ""}
	ma = chuoi(phan_hoi.get("code"))
	du_lieu = phan_hoi.get("data")
	ma_hd = chuoi(du_lieu.get("inv_invoiceAuth_id")) if isinstance(du_lieu, dict) else ""
	thong_diep = chuoi(phan_hoi.get("message")) if isinstance(phan_hoi.get("message"), str) else chuoi(phan_hoi.get("message"))[:150]
	tom = (ma + " " + thong_diep).strip()[:150]
	if ma == MA_TAO and ma_hd:
		return {"loai": "tao", "cau": "Đã tạo hoá đơn " + ma_hd, "id": ma_hd}
	if _co_dau_vet(phan_hoi):
		return {"loai": "khong_ro", "cau": "Mã " + (ma or "?") + " nhưng phản hồi mang dấu vết chứng từ" + (" " + ma_hd if ma_hd else "") + ", giữ đối chiếu", "id": ma_hd}
	if ma == MA_TAO:
		return {"loai": "khong_ro", "cau": "Mã 00 nhưng thiếu dữ liệu hoá đơn, giữ đối chiếu", "id": ""}
	if any(d in thong_diep.lower() for d in DAU_HIEU_TRUNG):
		return {"loai": "khong_ro", "cau": "M-Invoice báo trùng/đã tồn tại: " + tom, "id": ""}
	if _dung_mau_tu_choi(phan_hoi):
		return {"loai": "tu_choi", "cau": "M-Invoice từ chối: " + tom, "id": ""}
	if ma in MA_TU_CHOI_RO:
		return {"loai": "khong_ro", "cau": "Mã " + ma + " nhưng phản hồi khác mẫu từ chối đã xác minh, giữ đối chiếu", "id": ""}
	if not ma:
		return {"loai": "khong_ro", "cau": "Phản hồi không có mã: " + chuoi(phan_hoi)[:150], "id": ""}
	return {"loai": "khong_ro", "cau": "Mã chưa rõ " + tom + ", giữ đối chiếu", "id": ""}


import frappe


@frappe.whitelist()
def phan_loai_phan_hoi(phan_hoi=None, loi=None):
	"""Cửa cho Server Script gọi cùng quy tắc; thuần, không ghi gì."""
	if isinstance(phan_hoi, str):
		import json
		try:
			phan_hoi = json.loads(phan_hoi)
		except Exception:
			pass
	return phan_loai_phan_hoi_thuan(phan_hoi, loi)


def go_co_sau_tu_choi(phieu, cau):
	"""Từ chối rõ: gỡ cờ và ghi vết, rồi COMMIT ngay.

	Bên gọi sẽ frappe.throw để báo kế toán; throw làm Frappe rollback cả
	request, nên nếu không commit ở đây thì việc gỡ cờ bị cuốn theo và
	phiếu kẹt lại như chưa sửa gì. Cờ đã được commit lúc giữ chỗ (kiem_goi),
	nên gỡ cũng phải commit thì DB đọc lại sau request mới đúng.
	"""
	if frappe.flags.vagabond_kiem_that:
		frappe.throw("Bộ kiểm tích hợp không được gỡ cờ HĐĐT thật.")
	si = frappe.get_doc("Sales Invoice", phieu, for_update=True)
	if any(chuoi(si.get(o)) for o in ("custom_minvoice_id", "custom_hddt_id", "custom_hddt_so")):
		frappe.db.commit()
		return
	si.add_comment("Comment", "M-Invoice từ chối lần gửi HĐĐT, mở lại để kế toán sửa và gửi lại: " + chuoi(cau)[:300])
	frappe.db.set_value("Sales Invoice", phieu, "vgb_hddt_cho_doi_chieu", 0, update_modified=False)
	frappe.db.commit()

TRUONG_MOI = {"Sales Invoice": [{
	"fieldname": "vgb_hddt_cho_doi_chieu", "label": "HĐĐT cần đối chiếu kết quả gửi",
	"fieldtype": "Check", "read_only": 1, "no_copy": 1,
	"insert_after": "custom_hddt_trang_thai",
	"description": "Lần gửi chưa có kết quả chắc chắn. Kế toán kiểm M-Invoice theo mã phiếu trước khi cho gửi lại.",
}]}


def nguoi_mua_theo_don(si, don):
	"""Bốn ô người mua lấy từ khối Xuất hoá đơn của đơn ERP. THUẦN. None là không phải điền gì.

	v1122: tờ nháp lập trước khi máy biết đọc khối này còn trống người mua; ghi sổ xong thì thành
	"Bán cho người tiêu dùng" dù khách xin hoá đơn công ty. Hoá đơn điện tử đã ra thì không sửa lại
	được, nên điền ở cửa cuối, trước khi gửi. Tên thật người ta đã điền thì giữ nguyên."""
	if not ten_mac_dinh(si.get("vgb_xhd_ten")) or not (don or {}).get("invoice_info_list"):
		return None
	mst, ten, dia_chi, mail = hoa_don_vat.nguoi_mua_cua_don(don)
	if ten_mac_dinh(ten) or hoa_don_vat.thieu_ten_rieng(ten):
		raise ValueError("Khách xin hoá đơn công ty nhưng thông tin trên đơn chưa đủ. Mở khối Hoá đơn điện tử, "
			"điền tên và mã số thuế người mua rồi xuất lại.")
	return {"vgb_xhd_ten": ten[:140], "vgb_xhd_mst": mst, "vgb_xhd_dia_chi": dia_chi,
		"vgb_xhd_email": mail or chuoi(si.get("vgb_xhd_email"))}


def _dien_nguoi_mua_tu_don(si, luu=0):
	from vagabond import cua_don

	ma = chuoi(si.get("custom_pancake_id"))
	if not cua_don.la_ma(ma) or not ten_mac_dinh(si.get("vgb_xhd_ten")):
		return
	try:
		moi = nguoi_mua_theo_don(si, cua_don.doc(ma))
	except ValueError as loi:
		frappe.throw(str(loi))
	if not moi:
		return
	si.update(moi)
	if luu:
		frappe.db.set_value("Sales Invoice", si.name, moi, update_modified=False)


@frappe.whitelist()
def kiem_goi(phieu, goi, giu_cho=0):
	"""Kiểm payload; khi gửi thật lưu dấu trước HTTP để timeout không gửi đúp.

	Frappe database/database.py: commit nhả khoá giao dịch. Bởi vậy giữ
	FOR UPDATE tới khi dấu chờ đã lưu; lượt thứ hai đọc lại sẽ gặp dấu này.
	Chế độ thử không lưu dấu, bộ kiểm tích hợp không được dùng gửi thật.
	"""
	from vagabond.ban_hang import _kiem_quyen
	_kiem_quyen()
	giu_cho = int(giu_cho or 0)
	if giu_cho and frappe.flags.vagabond_kiem_that:
		frappe.throw("Bộ kiểm tích hợp không được phát hành HĐĐT ra ngoài.")
	si = frappe.get_doc("Sales Invoice", phieu, for_update=True)
	si.check_permission("read")
	if si.docstatus != 1 or si.get("vgb_huy") or si.get("vgb_tam_tinh"):
		frappe.throw("Đơn chưa ghi sổ hoặc đã huỷ/tạm tính, không xuất hoá đơn điện tử.")
	from vagabond import noi_bo
	noi_bo.chan_hoa_don_dien_tu(si)
	if da_gui(si):
		frappe.throw("Đơn đã gửi hoặc đang chờ đối chiếu kết quả gửi. Kế toán kiểm M-Invoice theo mã phiếu trước khi làm tiếp.")
	# HÀNG RÀO THỨ TỰ (#266 vòng 2). Đây là cửa chung của MỌI đường phát
	# hành, kể cả chốt đơn tay và chốt cả loạt, nên đặt ở đây thay vì đi
	# thêm lời gọi vào từng nơi nhớ ra (điều 18).
	from vagabond import hddt_cho_xuat
	try:
		hddt_cho_xuat.chan_neu_con_ngay_cu(si)
	except ValueError as loi:
		frappe.throw(str(loi))
	_dien_nguoi_mua_tu_don(si, luu=giu_cho)
	try:
		ma_gop = [x.strip() for x in str(
			frappe.db.get_single_value("MInvoice Phat Hanh Settings", "ma_hang_gop") or ""
		).replace(",", "\n").splitlines() if x.strip()]
	except Exception:
		ma_gop = []
	try:
		ra = chuan_goi(si, frappe.parse_json(goi) if isinstance(goi, str) else goi, ma_gop)
	except ValueError as loi:
		frappe.throw(str(loi))
	if giu_cho:
		frappe.db.set_value("Sales Invoice", phieu, "vgb_hddt_cho_doi_chieu", 1, update_modified=False)
		frappe.db.commit()
	return ra


@frappe.whitelist()
def mo_lai(phieu, ly_do, da_doi_chieu=0):
	"""Kế toán xác nhận không có bản trên M-Invoice rồi mới mở lại, có vết."""
	if not set(frappe.get_roles()) & {"System Manager", "Accounts Manager", "Giám đốc", "AP Giám đốc"}:
		frappe.throw("Chỉ Giám đốc hoặc kế toán trưởng được mở lại lần gửi HĐĐT sau đối chiếu.")
	if int(da_doi_chieu or 0) != 1 or len(chuoi(ly_do)) < 15:
		frappe.throw("Kiểm M-Invoice theo mã phiếu, xác nhận chưa có hoá đơn và ghi rõ kết quả đối chiếu (ít nhất 15 ký tự).")
	si = frappe.get_doc("Sales Invoice", phieu, for_update=True)
	if not si.get("vgb_hddt_cho_doi_chieu"):
		return {"ok": 1}
	if any(si.get(o) for o in ("custom_minvoice_id", "custom_hddt_id", "custom_hddt_so")):
		frappe.throw("Phiếu đã có mã hoá đơn M-Invoice, không được mở lại để gửi lần nữa.")
	si.add_comment("Comment", "Mở lại gửi HĐĐT sau đối chiếu không có hoá đơn trên M-Invoice: " + chuoi(ly_do))
	frappe.db.set_value("Sales Invoice", phieu, "vgb_hddt_cho_doi_chieu", 0, update_modified=False)
	return {"ok": 1}

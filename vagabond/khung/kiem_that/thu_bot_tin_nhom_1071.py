"""v1071 ca TÍCH HỢP: rút 6 loại tin máy khỏi nhóm Zalo nội bộ (anh Việt chọn 26/12/2026).

Bản giả không trả lời được: trạng thái "Trong app" và ô an_chuong có thật trên doctype không, chuông
đọc bằng SQL thật có ra đúng một tin không, và bản vá có chạy được không. Luật #592: nhóm Zalo và dòng
tin do chính ca dựng, bản vá chỉ thấy các nhóm đó; không đọc, không ghi nhóm thật. Mọi thứ lùi về điểm lưu.
"""

from unittest.mock import patch

import frappe

from vagabond import chuong, kenh_zalo
from vagabond.khung.kiem_that.nen import ca, dung, la

DT_TIN = "Vagabond Tin Kenh"


@ca("v1071 thật: bản vá execute() rút đúng tin khỏi nhóm giả, chạy lại không đổi, nhóm ngoài phạm vi giữ nguyên")
def _ban_va_1071():
	from vagabond.patches import v1071_rut_tin_nhom as vp

	def nhom(tin_nhan, bat=0, chat=""):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="zalo_nhom", idx=950, ten_nhom="Nhóm kiểm 1071", tin_nhan=tin_nhan, bat=bat, chat_id=chat))
		d.name = "KIEM1071-" + frappe.generate_hash(length=8)
		d.db_insert()
		return d.name

	ten = [nhom("hd_ket_ghi_so, hd_don_chua_ghi_so, hd_hddt_sot, v6_bh, v8_bh"), nhom("c1_kt, v1_kt", 1, "kt-1071"), nhom("")]
	ngoai = nhom("bh_dat_ban_huy, bh_dat_ban")
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		la("lần đầu đổi một nhóm", vp.execute(), 1)
		la("chạy lại không đổi", vp.execute(), 0)
	doc = lambda n: frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") or ""  # noqa: E731
	la("nhóm quầy", doc(ten[0]), "hd_hddt_sot, bh_dat_ban, bh_dat_ban_sap_toi, bh_tiec, "
		"bh_goi_mon_tai_ban, bh_khach_can_tro_giup, bh_tang_cho_ql, bh_tang_can_khai")
	la("nhóm Kế toán, nhóm để trống, nhóm ngoài phạm vi giữ nguyên", (doc(ten[1]), doc(ten[2]), doc(ngoai)),
		("c1_kt, v1_kt", "", "bh_dat_ban_huy, bh_dat_ban"))


@ca("v1071 thật: tin không nhóm nào nhận vẫn hiện ở chuông đúng một lần, dòng Zalo riêng gửi xong không hiện lại")
def _chuong_1071():
	dau = frappe.generate_hash(length=10)
	rieng = [{"bat": 1, "chat_id": "u-" + dau, "ten_nhom": "Riêng: Người Mẫu", "tin_nhan": "v8_bh", "rieng": 1}]
	tin = {"loai": "thong_bao", "chu_de": "ban_hang", "tieu_de": "Bàn kiểm " + dau, "khoa": "kt1071:" + dau,
		"ma_tin": "bh_ban_da_chuyen_khoan"}
	with patch.object(kenh_zalo, "_cac_nhom", lambda: rieng):
		ra = kenh_zalo._ghi_hop_thu(tin)
		la("chỉ dòng riêng chờ gửi", len(ra), 1)
		la("gọi lại cùng khoá không thêm dòng", kenh_zalo._ghi_hop_thu(tin), [])
	ds = frappe.get_all(DT_TIN, filters={"noi_dung": ["like", "%" + dau + "%"]}, fields=["trang_thai", "an_chuong", "luc_gui"], limit_page_length=0)
	la("hai dòng sổ", sorted((d.trang_thai, d.an_chuong) for d in ds), [("Chờ gửi", 1), ("Trong app", 0)])
	hien = lambda: [d for d in chuong._doc_tin(["bh_ban_da_chuyen_khoan"]) if dau in d.noi_dung]  # noqa: E731
	la("chuông có đúng một tin", len(hien()), 1)
	frappe.db.set_value(DT_TIN, ra[0], {"trang_thai": "Đã gửi", "luc_gui": frappe.utils.now_datetime()})
	la("dòng riêng gửi xong vẫn một tin", len(hien()), 1)
	dung("tin chuông có giờ", bool(hien()[0].luc))


@ca("v1071 thật: phiếu nhập nháp còn chờ đếm, tên không có thật thì bỏ tin")
def _cho_dem_1071():
	from vagabond import tin_kho

	la("phiếu không còn", tin_kho.con_cho_dem("PNK-KIEM-" + frappe.generate_hash(length=8)), False)

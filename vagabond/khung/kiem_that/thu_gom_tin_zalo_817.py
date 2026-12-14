"""v817 ca TÍCH HỢP cho việc gom 138 loại tin Zalo nội bộ thành 34 loại.

Bản vá v817_gom_tin_zalo đổi ô Tin nhận của nhóm Zalo từ mã tin cũ sang mã gom
(kenh_zalo.doi_sang_tin_gop). Ca dựng ba nhóm GIẢ trong bảng con zalo_nhom của Vagabond
Settings, cho bản vá chỉ thấy các nhóm đó (không đọc, không sửa nhóm thật, luật #592),
gọi thật execute() hai lần, đọc lại cột tin_nhan từ cơ sở dữ liệu. Codex #779 P1: ca KHÔNG
đọc dòng thật nào; để chứng minh bản vá không ra ngoài phạm vi, ca dựng thêm dòng giả "ngoài
phạm vi" (mã tin cũ, han2 48) mà bộ lọc không cho bản vá thấy, và chốt các dòng đó giữ
nguyên. Mọi thứ lùi về điểm lưu, xem nen.py.
"""

from unittest.mock import patch

import frappe

from vagabond.khung.kiem_that.nen import ca, la


def _dung_nhom(cac_tin):
	ten = []
	for i, tn in enumerate(cac_tin):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="zalo_nhom", idx=900 + i, ten_nhom="Nhóm kiểm 817 số %d" % i, tin_nhan=tn, bat=0))
		d.name = "KIEM817-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	return ten


def _dung_viec(cac_han2):
	ten = []
	for i, h2 in enumerate(cac_han2):
		d = frappe.get_doc(dict(doctype="Vagabond Viec Tu Dong", parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="viec_tu_dong", idx=900 + i, ma="duyet_kiem_ke", han="24", han2=h2))
		d.name = "KIEM817V-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	return ten


@ca("v817 thật: bản vá execute() đổi Tin nhận sang loại gom (nhóm kế toán, nhóm kho, nhóm giám đốc), nhóm trống giữ nguyên, bậc hai kiểm kê 48 lên 72, chạy lại không đổi; dòng thật không bị đụng")
def _ban_va_817():
	from vagabond.patches import v817_gom_tin_zalo as vp

	ten = _dung_nhom(("kt_ds_bill_lech, hd_trung, kt_app_da_duyet", "kho_da_nhap, kho_ton_am, kho_da_huy", "",
		"bgd_kiem_ke_qua_han"))
	viec = _dung_viec(("48", "60"))
	# Dòng giả NGOÀI phạm vi: đứng chỗ dòng thật, bản vá không được thấy nên phải giữ nguyên.
	ngoai = _dung_nhom(("kho_da_nhap, kt_ds_bill_lech",))
	ngoai_viec = _dung_viec(("48",))
	goc = frappe.get_all

	def chi_dong_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		if dt == "Vagabond Viec Tu Dong":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", viec]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_dong_ca):
		la("lần đầu đổi ba nhóm có tích", vp.execute(), 3)
		la("chạy lại không đổi", vp.execute(), 0)
		# Codex #779 P1: bước dọn after_migrate chạy ngay sau bản vá không được gỡ mã gom.
		from vagabond import kenh_zalo
		la("bước dọn sau migrate không gỡ mã gom", kenh_zalo.don_tin_da_bo(), [])
	la("bậc hai kiểm kê: 48 lên 72, 60 giữ", [frappe.db.get_value("Vagabond Viec Tu Dong", n, "han2") for n in viec], ["72", "60"])
	doc = {n: frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten}
	la("nhóm kế toán: phiếu chi, buổi sáng, cuối ngày", doc[ten[0]], "v1_kt, v15_kt, c1_kt")
	la("nhóm kho: đầu ngày, nhật ký kho", doc[ten[1]], "v11_kho, b2_kho")
	la("nhóm để trống giữ nguyên", doc[ten[2]] or "", "")
	la("nhóm giám đốc nhận thêm bậc giám đốc của ứng viên", doc[ten[3]], "v13_bgd, v18_bgd")
	la("nhóm ngoài phạm vi giữ nguyên mã tin cũ", frappe.db.get_value("Vagabond Kenh Zalo", ngoai[0], "tin_nhan"),
		"kho_da_nhap, kt_ds_bill_lech")
	la("việc tự động ngoài phạm vi giữ 48", frappe.db.get_value("Vagabond Viec Tu Dong", ngoai_viec[0], "han2"), "48")

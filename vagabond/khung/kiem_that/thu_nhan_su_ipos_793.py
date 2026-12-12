"""Ca bench v793: nhập ngày chính thức, kỳ thử việc từ iPOS và đổi ảnh đại diện trên ERPNext thật.

Chỉ dùng người giả của ca (chuyển từ tệp iPOS giả, phạm vi chi_hs của ca) và tài khoản giả
@example.com. Không đọc, không sửa hồ sơ thật trên site.
"""

import base64
import io
import uuid

import frappe

from vagabond import anh_dai_dien as ad
from vagabond import chuyen_ho_so as ch
from vagabond import ho_so_nhan_su as hs_m
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi


def _tep_tv(dong):
	from openpyxl import Workbook
	wb = Workbook()
	ws = wb.active
	ws.append(["Mã", "Nhân viên", "Email", "Trạng thái thử việc", "Bắt đầu thử việc", "Kết thúc thử việc"])
	for d in dong:
		ws.append(d)
	b = io.BytesIO()
	wb.save(b)
	return "data:application/xlsx;base64," + base64.b64encode(b.getvalue()).decode()


@ca("v793 nhập kỳ thử việc trên ERPNext thật: người Đạt có ngày chính thức trên hồ sơ Nhân viên và chip Chính thức; người đang thử việc có ngày hết; người Đã nghỉ giữ trạng thái; chạy lại KHÔNG ghi lần hai; ngày đã có không bị ghi đè; chỉ đụng người của ca")
def _nhap_tv():
	tag = uuid.uuid4().hex[:5]
	hs, nv, _bp, ho = _nguoi("TV" + tag, 3)
	em = [frappe.db.get_value(hs_m.DT, x, "email") for x in hs]
	frappe.db.set_value("Employee", nv[0], "date_of_joining", "2024-05-01")
	frappe.db.set_value("Employee", nv[2], "date_of_joining", "2024-05-01")
	frappe.db.set_value(hs_m.DT, hs[0], "tv_ipos", ch.TV_CHUA_RO)
	frappe.db.set_value(hs_m.DT, hs[1], "tv_ipos", ch.TV_DANG)
	frappe.db.set_value(hs_m.DT, hs[2], "tv_ipos", "Đã nghỉ")
	tep = _tep_tv([["A", "", em[0].upper(), "Đạt", "14/05/2024", "13/07/2024"],
		["B", "", em[1], "Đang thử việc", "10/12/2026", "07/02/2027"],
		["C", "", em[2], "Đạt", "14/05/2024", "13/07/2024"],
		["D", "", "khong-co-%s@example.com" % tag, "Đạt", "14/05/2024", "13/07/2024"]])
	kh = ch._ke_hoach_tv(tep, hs)
	la("chạy thử", [d["kq"] for d in kh["dong"]], [ch.TV_SE_CHINH, ch.TV_SE_HET, ch.TV_SE_CHINH, ch.TV_KHONG_THAY])
	la("chạy thử không ghi gì", frappe.db.get_value("Employee", nv[0], "final_confirmation_date"), None)
	kq = ch.lam_nhap_tv(tep, chi_hs=hs)
	la("đã ghi 3 người", kq["da_ghi"], 3)
	la("ngày chính thức người Đạt", str(frappe.db.get_value("Employee", nv[0], "final_confirmation_date")), "2024-07-14")
	d0 = frappe.db.get_value(hs_m.DT, hs[0], ["tv_ipos", "tv_ipos_xong", "het_thu_viec"], as_dict=True)
	la("hồ sơ người Đạt", (d0.tv_ipos, str(d0.tv_ipos_xong), str(d0.het_thu_viec)), ("Chính thức", "2024-07-14", "2024-07-13"))
	d1 = frappe.db.get_value(hs_m.DT, hs[1], ["tv_ipos", "het_thu_viec"], as_dict=True)
	la("người đang thử việc", (d1.tv_ipos, str(d1.het_thu_viec)), (ch.TV_DANG, "2027-02-07"))
	la("người Đã nghỉ giữ trạng thái", frappe.db.get_value(hs_m.DT, hs[2], "tv_ipos"), "Đã nghỉ")
	la("người Đã nghỉ vẫn có ngày chính thức", str(frappe.db.get_value("Employee", nv[2], "final_confirmation_date")), "2024-07-14")
	dung("có nhật ký", "Nhập kỳ thử việc từ iPOS" in (frappe.db.get_value(hs_m.DT, hs[0], "nhat_ky") or ""))
	kq2 = ch.lam_nhap_tv(tep, chi_hs=hs)
	la("chạy lại không ghi", (kq2["da_ghi"], [d["kq"] for d in kq2["dong"]][:3]), (0, [ch.TV_GIU] * 3))
	tep2 = _tep_tv([["A", "", em[0], "Đạt", "14/05/2024", "20/07/2024"]])
	kq3 = ch.lam_nhap_tv(tep2, chi_hs=hs)
	la("ngày khác không ghi đè", (kq3["da_ghi"], str(frappe.db.get_value("Employee", nv[0], "final_confirmation_date"))), (0, "2024-07-14"))
	tep4 = _tep_tv([["B", "", em[1], "Đạt", "10/12/2026", "07/02/2099"]])
	kq4 = ch.lam_nhap_tv(tep4, chi_hs=hs)
	la("Codex #741: ngày chính thức chưa tới thì Cần sửa, không ghi", (kq4["da_ghi"], kq4["dong"][0]["kq"],
		frappe.db.get_value("Employee", nv[1], "final_confirmation_date")), (0, ch.TV_LOI, None))
	dung("không đụng hồ sơ ngoài ca", all(d["ho_so"] in hs or not d["ho_so"] for d in kq["dong"]))
	_ = ho


def _anh_png(rong, cao):
	from PIL import Image
	b = io.BytesIO()
	Image.new("RGB", (rong, cao), (200, 120, 60)).save(b, "PNG")
	return b.getvalue()


@ca("v793 đổi ảnh đại diện trên ERPNext thật: ảnh cắt vuông 400, ghi ô ảnh tài khoản và hồ sơ Nhân viên; đổi lần hai xoá ảnh cũ; tệp không phải ảnh bị chặn; Khách không đổi được")
def _doi_anh():
	tag = uuid.uuid4().hex[:5]
	hs, nv, _bp, _ho = _nguoi("AD" + tag, 1)
	email = "anh-%s@example.com" % tag
	u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Người thử ảnh", "send_welcome_email": 0})
	u.flags.ignore_permissions = True
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	frappe.db.set_value(hs_m.DT, hs[0], "nguoi_dung", email)
	r1 = ad.doi_cho(email, _anh_png(1200, 800))
	f1 = frappe.db.get_value("File", {"file_url": r1["anh"]}, ["name", "is_private", "attached_to_name"], as_dict=True)
	nen._DA_TAO.append(("File", f1.name))
	la("ô ảnh tài khoản", frappe.db.get_value("User", email, "user_image"), r1["anh"])
	la("ô ảnh hồ sơ Nhân viên", frappe.db.get_value("Employee", nv[0], "image"), r1["anh"])
	la("tệp công khai gắn đúng tài khoản", (int(f1.is_private), f1.attached_to_name), (0, email))
	from PIL import Image
	anh = Image.open(io.BytesIO(frappe.get_doc("File", f1.name).get_content()))
	la("ảnh vuông 400", anh.size, (400, 400))
	r2 = ad.doi_cho(email, _anh_png(300, 500))
	f2 = frappe.db.get_value("File", {"file_url": r2["anh"]}, "name")
	nen._DA_TAO.append(("File", f2))
	dung("tên tệp mới", r2["anh"] != r1["anh"])
	la("ảnh cũ đã xoá", frappe.db.exists("File", f1.name), None)
	la("tài khoản đổi sang ảnh mới", frappe.db.get_value("User", email, "user_image"), r2["anh"])
	try:
		ad.doi_cho(email, b"%PDF-1.4 khong phai anh")
		dung("tệp không phải ảnh phải bị chặn", False)
	except frappe.ValidationError:
		pass
	try:
		ad.doi_cho("Guest", _anh_png(10, 10))
		dung("Khách phải bị chặn", False)
	except frappe.PermissionError:
		pass
	la("ảnh giữ nguyên sau lượt bị chặn", frappe.db.get_value("User", email, "user_image"), r2["anh"])

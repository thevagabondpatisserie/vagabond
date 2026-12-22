"""Ca bench v793: nhập ngày chính thức, kỳ thử việc từ iPOS và đổi ảnh đại diện trên ERPNext thật.

Chỉ dùng người giả của ca (chuyển từ tệp iPOS giả, phạm vi chi_hs của ca) và tài khoản giả
@example.com. Không đọc, không sửa hồ sơ thật trên site.
"""

import base64
import json
import io
import uuid

import frappe

from vagabond import anh_dai_dien as ad
from vagabond import chuyen_ho_so as ch
from vagabond import ho_so_nhan_su as hs_m
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_ho_so_nhan_su_701 import _anh as _anh_jpg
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


@ca("v793 duyệt hồ sơ chuyển từ iPOS trên ERPNext thật: Chưa gửi, Trả lại có Nhân viên đang làm thì Đã duyệt; Chờ duyệt, Nhân viên tắt để nguyên; không ghi lời đồng ý thay; chạy lại không duyệt lần hai; chỉ đụng người của ca")
def _duyet_ipos():
	tag = uuid.uuid4().hex[:5]
	hs, nv, _bp, _ho = _nguoi("DI" + tag, 4)
	frappe.db.set_value(hs_m.DT, hs[1], "trang_thai", hs_m.CHO_DUYET)
	frappe.db.set_value("Employee", nv[2], "status", "Inactive")
	frappe.db.set_value(hs_m.DT, hs[3], {"trang_thai": hs_m.TRA_LAI, "phan_tra_lai": '["cccd"]', "ly_do_tra_lai": "Ảnh mờ"})
	kh = ch._ke_hoach_duyet(hs)
	la("chạy thử", [d["kq"] for d in sorted(kh["dong"], key=lambda d: hs.index(d["ma"]))],
		[ch.DI_SE_DUYET, ch.DI_CHO_DUYET, ch.DI_NGHI, ch.DI_SE_DUYET])
	la("chạy thử không ghi", frappe.db.get_value(hs_m.DT, hs[0], "trang_thai"), hs_m.CHUA_GUI)
	kq = ch.lam_duyet_ipos(hs)
	la("đã duyệt 2", kq["da_duyet"], 2)
	tt = [frappe.db.get_value(hs_m.DT, x, ["trang_thai", "nguoi_duyet", "dong_y_luc", "phan_tra_lai", "nhat_ky"], as_dict=True) for x in hs]
	la("trạng thái", [t.trang_thai for t in tt], [hs_m.DA_DUYET, hs_m.CHO_DUYET, hs_m.CHUA_GUI, hs_m.DA_DUYET])
	la("người duyệt", tt[0].nguoi_duyet, frappe.session.user)
	la("không ghi lời đồng ý thay", [t.dong_y_luc for t in tt], [None] * 4)
	la("bỏ phần trả lại", tt[3].phan_tra_lai, "[]")
	dung("nhật ký duyệt theo iPOS", "Duyệt theo iPOS HRM" in (tt[0].nhat_ky or "") and "chưa tự gửi" in (tt[0].nhat_ky or ""))
	dung("đếm giấy tờ thiếu", any("căn cước" in t["muc"].lower() for t in kq["thieu"]))
	la("Nhân viên vẫn đang làm", frappe.db.get_value("Employee", nv[0], "status"), "Active")
	kq2 = ch.lam_duyet_ipos(hs)
	la("chạy lại không duyệt lần hai", kq2["da_duyet"], 0)
	dung("không đụng hồ sơ ngoài ca", all(d["ma"] in hs for d in kq["dong"]))


@ca("v793 Codex #741: hồ sơ duyệt thay theo iPOS còn thiếu thì chính chủ đồng ý, bổ sung ô và tệp còn trống; ô đã có giữ nguyên, tệp đã có, xoá tệp vẫn khoá; đủ rồi thì khoá hẳn")
def _bo_sung_sau_duyet():
	tag = uuid.uuid4().hex[:5]
	hs, _nv, _bp, _ho = _nguoi("BS" + tag, 1)
	ma = hs[0]
	email = "bs%s@example.com" % tag
	frappe.get_doc({"doctype": "User", "email": email, "first_name": "Người thử bổ sung", "send_welcome_email": 0}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	frappe.db.set_value(hs_m.DT, ma, {"nguoi_dung": email, "noi_o": "Nhà  cũ thử", "thuong_tru": ""})
	ch.lam_duyet_ipos([ma])
	goc = frappe.session.user
	try:
		frappe.set_user(email)
		k = hs_m.cua_toi()
		la("đã duyệt, còn đường bổ sung", (k["trang_thai"], k["bo_sung"], k["quyen"]["luu"], k["quyen"]["gui"]), (hs_m.DA_DUYET, 1, 1, 0))
		la("Việc cần làm: bổ sung", [x["nhom"] for x in hs_m.viec(email, set(frappe.get_roles(email)), chi_ma=[ma])], ["Hồ sơ của bạn còn thiếu"])  # v839: nhãn mới của thẻ (Thu mua báo 16/12/2026)
		try:
			hs_m._tai(ma, "cccd_1", _anh_jpg(400, 300), k["ban_luu"])
			dung("chưa đồng ý thì chưa tải", False)
		except frappe.ValidationError:
			pass
		k = hs_m.dong_y(ma, k["ban_luu"])
		la("chính chủ tự đồng ý", k["da_dong_y"], 1)
		cu = frappe.db.get_value(hs_m.DT, ma, ["ngay_sinh", "gioi_tinh"], as_dict=True)
		co = {"ngay_sinh": str(cu.ngay_sinh or "")[:10], "gioi_tinh": cu.gioi_tinh or ""}
		k = hs_m.luu_phan(ma, "co_ban", json.dumps(dict(co, noi_o="Nhà mới thử", thuong_tru="Quê thử")), k["ban_luu"])
		la("ô đã có giữ nguyên (địa chỉ gốc hai khoảng trắng), ô trống được điền", frappe.db.get_value(hs_m.DT, ma, ["noi_o", "thuong_tru"]),
			("Nhà  cũ thử", "Quê thử"))
		k = hs_m._tai(ma, "cccd_1", _anh_jpg(400, 300), k["ban_luu"])
		dung("tải tệp còn thiếu", "cccd_1" in json.loads(frappe.db.get_value(hs_m.DT, ma, "tep") or "{}"))
		# v943 (anh Việt 22/12/2026): tệp vừa tự tải thay được trong 24 giờ; quá giờ thì khoá như cũ.
		t = json.loads(frappe.db.get_value(hs_m.DT, ma, "tep"))
		t["cccd_1"]["luc"] = str(frappe.utils.add_to_date(frappe.utils.now_datetime(), hours=-25))[:16]
		frappe.db.set_value(hs_m.DT, ma, "tep", json.dumps(t), update_modified=False)
		for ten, goi in (("tải lại tệp đã có quá 24 giờ", lambda: hs_m._tai(ma, "cccd_1", _anh_jpg(400, 300), None)),
				("xoá tệp", lambda: hs_m.xoa_tep(ma, "cccd_1", None))):
			try:
				goi()
				dung("%s phải bị chặn" % ten, False)
			except frappe.ValidationError:
				pass
		la("vẫn Đã duyệt", frappe.db.get_value(hs_m.DT, ma, "trang_thai"), hs_m.DA_DUYET)
		dung("nhật ký bổ sung", "Bổ sung phần" in (frappe.db.get_value(hs_m.DT, ma, "nhat_ky") or ""))
	finally:
		frappe.set_user(goc)
	# Đủ mục (giả lập: tắt mọi mục bắt buộc) thì hết đường bổ sung, khoá hẳn.
	frappe.set_user(email)
	try:
		import unittest.mock as um
		with um.patch.object(hs_m, "_cd", lambda: dict(hs_m.lay_cai_dat({}), muc={m[0]: "khong" for m in hs_m.MUC})):
			la("đủ rồi thì khoá", hs_m.cua_toi()["bo_sung"], 0)
			try:
				hs_m.luu_phan(ma, "them", json.dumps({"ma_so_thue": "0312345678"}), None)
				dung("đủ rồi thì không sửa", False)
			except frappe.ValidationError:
				pass
	finally:
		frappe.set_user(goc)


@ca("v945 hồ sơ iPOS đã duyệt ghi TPBank: chính chủ chọn đúng dòng danh mục, lưu tài khoản nhận lương được trên ERPNext thật")
def _tk_luong_ten_ipos():
	from vagabond import ngan_hang as nh
	tag = uuid.uuid4().hex[:5]
	hs, _nv, _bp, _ho = _nguoi("NH" + tag, 1)
	ma, email = hs[0], "nh%s@example.com" % tag
	frappe.get_doc({"doctype": "User", "email": email, "first_name": "Người thử ngân hàng", "send_welcome_email": 0}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", email))
	chuan = nh.ten_chac("TPBank")
	if not frappe.db.exists("Bank", chuan):
		nen._DA_TAO.append(("Bank", frappe.get_doc({"doctype": "Bank", "bank_name": chuan}).insert(ignore_permissions=True).name))
	frappe.db.set_value(hs_m.DT, ma, {"nguoi_dung": email, "ngan_hang": "TPBank", "so_tai_khoan": "0000001234", "chu_tai_khoan": ""})
	ch.lam_duyet_ipos([ma])
	goc = frappe.session.user
	try:
		frappe.set_user(email)
		k = hs_m.cua_toi()
		la("màn hiện đúng tên danh mục", k["ho_so"]["ngan_hang"], chuan)
		dung("ô chọn có đúng dòng đó", chuan in hs_m.ngan_hang_chon())
		k = hs_m.luu_phan(ma, "ngan_hang", json.dumps({"ngan_hang": chuan, "so_tai_khoan": "0000001234", "chu_tai_khoan": "Nguyễn Văn Giả"}), k["ban_luu"])
		la("đã lưu", frappe.db.get_value(hs_m.DT, ma, ["ngan_hang", "so_tai_khoan", "chu_tai_khoan"]), (chuan, "0000001234", "NGUYEN VAN GIA"))
		la("không ô nào bị giữ lại", k["giu_nguyen"], [])
		la("vẫn Đã duyệt", frappe.db.get_value(hs_m.DT, ma, "trang_thai"), hs_m.DA_DUYET)
	finally:
		frappe.set_user(goc)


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

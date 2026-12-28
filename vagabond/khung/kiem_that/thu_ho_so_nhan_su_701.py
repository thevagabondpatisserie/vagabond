"""v701 Hồ sơ nhân sự người mới tự hoàn thiện (nhân sự đợt 1b): ca tích hợp THẬT trên ERPNext.

Tầng khung chốt phép thuần (đủ hay thiếu, chuẩn hoá, tên tệp, bước, quyền). Tầng này hỏi
điều bản giả không trả lời được: Phòng Nhân sự duyệt onboard có tạo đúng một hồ sơ và một
tài khoản app; tệp riêng tư có lưu được qua File của Frappe, ảnh to có nén thật xuống dưới
giới hạn; người khác có bị chặn xem giấy tờ; duyệt hồ sơ có tạo được Employee qua đủ
validation của ERPNext (ngày sinh, giới tính, công ty) và chỉ một lần; xoá giấy tờ sau khi
nghỉ việc có xoá thật tệp.

Dữ liệu giả, mã ngẫu nhiên, điểm lưu của nen.py. Email mời không gửi (cờ vagabond_kiem_that).
Ca chỉ đọc, sửa hồ sơ, tài khoản, Employee do chính ca tạo; Việc cần làm và việc xoá giấy tờ
nhận đúng danh sách hồ sơ của ca (chi_ma). Tệp trên đĩa do ca tạo được xoá ở cuối ca (điểm
lưu chỉ lùi dòng cơ sở dữ liệu, không lùi tệp).
"""

import io
import json
import unittest.mock as um
import uuid

import frappe

from vagabond import ho_so_nhan_su as hs
from vagabond import onboard as ob
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_onboard_699 import _bo_phan, _du, _ung_vien


def _anh(rong, cao):
	"""Ảnh JPEG giả to, có chi tiết để không nén quá dễ."""
	from PIL import Image, ImageDraw
	a = Image.new("RGB", (rong, cao), (240, 236, 228))
	v = ImageDraw.Draw(a)
	for i in range(0, rong, 7):
		v.line([(i, 0), (rong - i, cao)], fill=((i * 13) % 255, (i * 7) % 255, (i * 3) % 255), width=2)
	b = io.BytesIO()
	a.save(b, "JPEG", quality=97)
	return b.getvalue()


def _onboard_duyet(tag):
	"""Ứng viên, phiếu onboard giả của ca, đi tới Phòng Nhân sự đã duyệt (ghi nhận thay)."""
	bp = _bo_phan()
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com", "tai_khoan_phong_nhan_su": None}))
	uv = _ung_vien(bp)
	email = "moi%s@example.com" % tag
	r = ob.luu(uv, _du(bp, ho_ten="Kiểm Thử Hồ Sơ %s" % tag, email=email), 0, 1)
	r = ob.duyet(r["ma"], r["ban_luu"])
	r = ob.gui(r["ma"], r["ban_luu"])
	r = ob.pns_duyet(r["ma"], r["ban_luu"])
	return bp, uv, r, email


def _pdf():
	"""PDF giả hợp lệ (một trang trắng) dựng bằng PIL, để Frappe đọc được như tệp thật."""
	from PIL import Image
	b = io.BytesIO()
	Image.new("RGB", (200, 280), (255, 255, 255)).save(b, "PDF")
	return b.getvalue()


def _xoa_tep_cua(ma):
	for f in frappe.get_all("File", filters={"attached_to_doctype": hs.DT, "attached_to_name": ma}, pluck="name"):
		frappe.delete_doc("File", f, ignore_permissions=True, force=True)


@ca("v701 hồ sơ nhân sự trên ERPNext thật: duyệt onboard tạo một hồ sơ và một tài khoản; người mới điền, tải ảnh nén, gửi; trả lại một phần; giám đốc duyệt tạo Employee một lần")
def _chuoi():
	# Codex #737 (loại 15): so trùng số căn cước chỉ trong hồ sơ của ca, kể cả lời gọi gián tiếp.
	pv = []
	with um.patch.object(hs, "_PHAM_VI_TRUNG", pv):
		_chuoi_lam(pv)


def _chuoi_lam(pv):
	goc = frappe.session.user
	tag = uuid.uuid4().hex[:8]
	ma = None
	try:
		bp, uv, r, email = _onboard_duyet(tag)
		la("onboard đã duyệt", r["trang_thai"], ob.PNS_DUYET)
		ma = frappe.db.get_value(hs.DT, {"onboard": r["ma"]}, "name")
		dung("tạo hồ sơ", bool(ma))
		nen._DA_TAO.append((hs.DT, ma))
		pv.append(ma)
		la("tạo tài khoản app đúng email", tuple(frappe.db.get_value(hs.DT, ma, ["nguoi_dung", "tai_khoan_moi", "trang_thai"])), (email, 1, hs.CHUA_GUI))
		u = frappe.db.get_value("User", email, ["enabled", "user_type"], as_dict=True)
		dung("tài khoản đang bật", u and int(u.enabled) == 1)
		nen._DA_TAO.append(("User", email))
		la("tài khoản không có chức vụ nào", frappe.get_roles(email) and sorted(set(frappe.get_roles(email)) - {"All", "Guest"}), [])
		la("phiếu onboard có tóm tắt hồ sơ", (r.get("ho_so") or {}).get("tt"), hs.CHUA_GUI)
		# Đề xuất lại và duyệt lại onboard: không tạo hồ sơ thứ hai.
		r2 = ob.luu(uv, _du(bp, ho_ten="Kiểm Thử Hồ Sơ %s" % tag, email=email, ngay_bat_dau="2026-12-02"), r["ban_luu"], 1)
		r2 = ob.duyet(r2["ma"], r2["ban_luu"])
		r2 = ob.gui(r2["ma"], r2["ban_luu"])
		ob.pns_duyet(r2["ma"], r2["ban_luu"])
		la("duyệt lại onboard: vẫn một hồ sơ", frappe.db.count(hs.DT, {"onboard": r["ma"]}), 1)
		la("duyệt lại onboard: cập nhật ngày đi làm", str(frappe.db.get_value(hs.DT, ma, "ngay_bat_dau")), "2026-12-02")

		# Người lạ (không chức vụ) không mở được hồ sơ, không xem được tệp.
		la_ai = "la%s@example.com" % tag
		frappe.get_doc({"doctype": "User", "email": la_ai, "first_name": "Người lạ thử", "send_welcome_email": 0}).insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", la_ai))
		frappe.set_user(la_ai)
		for ten, goi in (("xem", lambda: hs.xem(ma)), ("xem_tep", lambda: hs.xem_tep(ma, "cccd_1")), ("luu_phan", lambda: hs.luu_phan(ma, "co_ban", "{}", None))):
			try:
				goi()
				dung("người lạ gọi %s phải bị chặn" % ten, False)
			except frappe.PermissionError:
				pass
		la("người lạ: hồ sơ của tôi rỗng", hs.cua_toi().get("khong_co"), 1)

		# Người mới điền hồ sơ.
		frappe.set_user(email)
		k = hs.cua_toi()
		la("người mới thấy hồ sơ của mình", (k["ma"], k["la_chu"], k["duyet_duoc"]), (ma, 1, 0))
		viec = hs.viec(email, set(frappe.get_roles(email)), chi_ma=[ma])
		la("Việc cần làm của người mới", [x["nhom"] for x in viec], ["Hoàn thiện hồ sơ nhân sự"])
		try:
			hs._tai(ma, "cccd_1", _anh(400, 300), k["ban_luu"])
			dung("chưa đồng ý thì không tải giấy tờ", False)
		except frappe.ValidationError:
			pass
		k = hs.dong_y(ma, k["ban_luu"])
		la("ghi phiên bản lời đồng ý", frappe.db.get_value(hs.DT, ma, "dong_y_phien_ban"), hs.PHIEN_BAN_DONG_Y)
		k = hs.luu_phan(ma, "co_ban", json.dumps({"ngay_sinh": "2001-03-14", "gioi_tinh": "Nữ", "thuong_tru": "12 Đường Giả", "noi_o": "12 Đường Giả"}), k["ban_luu"])
		cu = hs.luu_phan(ma, "co_ban", json.dumps({"ngay_sinh": "2001-03-15"}), 0)
		la("bản lưu cũ: báo xung đột, không ghi", (cu.get("xung_dot"), str(frappe.db.get_value(hs.DT, ma, "ngay_sinh"))), (1, "2001-03-14"))
		k = hs.luu_phan(ma, "cccd", json.dumps({"so_cccd": "0793 0100 0412", "ngay_cap": "2022-05-12"}), k["ban_luu"])
		la("số căn cước bỏ khoảng trắng", frappe.db.get_value(hs.DT, ma, "so_cccd"), "079301000412")
		to = _anh(3600, 2400)
		k = hs._tai(ma, "cccd_1", to, k["ban_luu"])
		t1 = json.loads(frappe.db.get_value(hs.DT, ma, "tep"))["cccd_1"]
		f1 = frappe.get_doc("File", t1["file"])
		nd = f1.get_content()
		from PIL import Image
		a = Image.open(io.BytesIO(nd))
		dung("ảnh to đã nén dưới 500 KB (gốc %d KB)" % (len(to) // 1024), len(nd) <= 500 * 1024 and len(to) > 500 * 1024)
		la("cạnh dài 1600", max(a.size), 1600)
		la("tên tệp theo luật", f1.file_name, "kiem-thu-ho-so-%s-cccd-1.jpg" % tag)
		la("tệp riêng tư, gắn đúng hồ sơ", (f1.is_private, f1.attached_to_doctype, f1.attached_to_name), (1, hs.DT, ma))
		k = hs._tai(ma, "cccd_1", _anh(800, 600), k["ban_luu"])
		la("tải lại thay tệp cũ, không để bản thừa", frappe.db.count("File", {"attached_to_doctype": hs.DT, "attached_to_name": ma}), 1)
		dung("tệp cũ đã xoá", not frappe.db.exists("File", t1["file"]))
		try:
			hs._tai(ma, "cccd_2", b"%PDF-1.4 thu", k["ban_luu"])
			dung("căn cước không nhận PDF", False)
		except frappe.ValidationError:
			pass
		k = hs._tai(ma, "cccd_2", _anh(800, 600), k["ban_luu"])
		x = hs.xem_tep(ma, "cccd_2")
		la("chính người đó xem được tệp", x["mime"], "image/jpeg")
		try:
			hs.gui(ma, k["ban_luu"])
			dung("còn thiếu phần thì không gửi được", False)
		except frappe.ValidationError:
			pass
		# Ngân hàng giả của ca (không đọc danh mục ngân hàng thật).
		b = frappe.get_doc({"doctype": "Bank", "bank_name": "KT700 Ngân hàng Giả %s" % tag}).insert(ignore_permissions=True)
		nen._DA_TAO.append(("Bank", b.name))
		nh = b.name
		try:
			hs.luu_phan(ma, "ngan_hang", json.dumps({"ngan_hang": "Không có ngân hàng này %s" % tag}), k["ban_luu"])
			dung("ngân hàng ngoài danh mục phải bị chặn", False)
		except frappe.ValidationError:
			pass
		k = hs.luu_phan(ma, "ngan_hang", json.dumps({"ngan_hang": nh, "so_tai_khoan": "0000004417", "chu_tai_khoan": "Kiểm Thử"}), k["ban_luu"])
		la("tên chủ tài khoản in hoa không dấu", frappe.db.get_value(hs.DT, ma, "chu_tai_khoan"), "KIEM THU")
		k = hs.luu_phan(ma, "hoc_van", json.dumps({"trinh_do": "Cao đẳng", "bang_cap": [{"truong": "Trường Giả", "nganh": "Nấu ăn", "nam": "2023"}]}), k["ban_luu"])
		bc = json.loads(frappe.db.get_value(hs.DT, ma, "bang_cap"))
		la("bằng sau THPT có khe tệp", bc[0]["khe"], "bang_1")
		try:
			hs._tai(ma, "bang_thpt", b"%PDF-1.4\n% tep hong\n", k["ban_luu"])
			dung("PDF hỏng phải báo lỗi dễ hiểu", False)
		except frappe.ValidationError as e:
			dung("PDF hỏng báo chụp ảnh thay", "Chụp ảnh giấy tờ thay" in str(e))
		k = hs._tai(ma, "bang_thpt", _pdf(), k["ban_luu"])
		tb = json.loads(frappe.db.get_value(hs.DT, ma, "tep"))["bang_thpt"]
		try:
			hs._tai(ma, "bang_thpt", b"%PDF-1.4\n% tep hong lan hai\n", k["ban_luu"])
		except frappe.ValidationError:
			pass
		dung("tải lại hỏng thì tệp cũ còn nguyên", frappe.db.exists("File", tb["file"]) and bool(frappe.get_doc("File", tb["file"]).get_content()))
		k = hs._tai(ma, "bang_1", _anh(600, 400), k["ban_luu"])
		k = hs._tai(ma, "syll", _pdf(), k["ban_luu"])
		k = hs.luu_phan(ma, "hoc_van", json.dumps({"trinh_do": "Cao đẳng", "bang_cap": []}), k["ban_luu"])
		la("bỏ dòng bằng thì xoá tệp của dòng đó", "bang_1" in json.loads(frappe.db.get_value(hs.DT, ma, "tep")), False)
		la("còn đúng 4 tệp", frappe.db.count("File", {"attached_to_doctype": hs.DT, "attached_to_name": ma}), 4)
		la("đủ 5 phần", (k["xong"], k["tong"], k["thieu"]), (5, 5, []))
		# v787: số căn cước lệch năm sinh (nữ 2001 mà số ghi nam 1900) thì máy kiểm chặn Gửi duyệt.
		k = hs.luu_phan(ma, "cccd", json.dumps({"so_cccd": "079001000412", "ngay_cap": "2022-05-12"}), k["ban_luu"])
		try:
			hs.gui(ma, k["ban_luu"])
			dung("số căn cước lệch giới tính phải bị chặn gửi", False)
		except frappe.ValidationError as e:
			dung("câu chặn nói máy kiểm", "Máy kiểm" in str(e))
		la("bị chặn thì vẫn Chưa gửi", frappe.db.get_value(hs.DT, ma, "trang_thai"), hs.CHUA_GUI)
		k = hs.luu_phan(ma, "cccd", json.dumps({"so_cccd": "079301000412", "ngay_cap": "2022-05-12"}), k["ban_luu"])
		la("máy kiểm hết lỗi", hs._tu_kiem(frappe.get_doc(hs.DT, ma))["loi"], [])
		k = hs.gui(ma, k["ban_luu"])
		la("gửi duyệt", k["trang_thai"], hs.CHO_DUYET)
		la("bấm gửi lần hai: báo đã xử lý", hs.gui(ma, k["ban_luu"]).get("da_xu_ly"), 1)
		try:
			hs.luu_phan(ma, "them", json.dumps({"ma_so_thue": "0312345678"}), k["ban_luu"])
			dung("đang chờ duyệt thì không sửa được", False)
		except frappe.ValidationError:
			pass
		try:
			hs.duyet(ma, k["ban_luu"])
			dung("người mới không tự duyệt hồ sơ của mình", False)
		except frappe.ValidationError:
			pass

		# Giám đốc (chưa có tài khoản Phòng Nhân sự): trả lại phần Căn cước.
		frappe.set_user(goc)
		viec = hs.viec(goc, set(frappe.get_roles(goc)), chi_ma=[ma])
		dung("người duyệt thấy hồ sơ chờ duyệt", any(x["nhom"] == "Hồ sơ nhân sự chờ duyệt" for x in viec))
		k = hs.tra_lai(ma, json.dumps(["cccd"]), "Ảnh mặt sau bị loá", k["ban_luu"])
		la("trả lại đúng phần", (k["trang_thai"], k["phan_tra_lai"]), (hs.TRA_LAI, ["cccd"]))
		frappe.set_user(email)
		try:
			hs.luu_phan(ma, "co_ban", json.dumps({"ngay_sinh": "2001-03-14", "gioi_tinh": "Nam", "thuong_tru": "x", "noi_o": "x"}), k["ban_luu"])
			dung("phần không bị trả thì không sửa được", False)
		except frappe.ValidationError:
			pass
		k = hs._tai(ma, "cccd_2", _anh(700, 500), k["ban_luu"])
		k = hs.gui(ma, k["ban_luu"])
		la("gửi lại", k["trang_thai"], hs.CHO_DUYET)

		# Giám đốc duyệt: tạo Employee một lần, không gắn tài khoản, không chép giấy tờ.
		frappe.set_user(goc)
		k = hs.duyet(ma, k["ban_luu"])
		la("đã duyệt", k["trang_thai"], hs.DA_DUYET)
		nv = frappe.db.get_value(hs.DT, ma, "nhan_vien")
		dung("có Employee", bool(nv) and frappe.db.exists("Employee", nv))
		nen._DA_TAO.append(("Employee", nv))
		e = frappe.db.get_value("Employee", nv, ["first_name", "gender", "date_of_birth", "date_of_joining", "department", "user_id", "status"], as_dict=True)
		la("Employee đúng ô", (e.first_name, e.gender, str(e.date_of_birth), str(e.date_of_joining), e.department, e.user_id or "", e.status),
			("Kiểm Thử Hồ Sơ %s" % tag, "Female", "2001-03-14", "2026-12-02", bp, "", "Active"))
		la("bấm duyệt lần hai: báo đã xử lý", hs.duyet(ma, k["ban_luu"]).get("da_xu_ly"), 1)
		la("chỉ một Employee", frappe.db.count("Employee", {"first_name": "Kiểm Thử Hồ Sơ %s" % tag}), 1)
		dung("tài khoản người mới không thêm vai Employee", "Employee" not in frappe.get_roles(email))
		frappe.set_user(email)
		try:
			hs.luu_phan(ma, "them", json.dumps({"ma_so_thue": "0312345678"}), None)
			dung("đã duyệt thì khoá", False)
		except frappe.ValidationError:
			pass
		frappe.set_user(goc)

		# Nghỉ việc quá 30 ngày: xoá ảnh và tệp giấy tờ (dữ liệu giả của ca, ghi thẳng ô).
		frappe.db.set_value("Employee", nv, {"status": "Left", "relieving_date": frappe.utils.add_days(frappe.utils.nowdate(), -29)},
			update_modified=False)
		la("mới 29 ngày: chưa xoá", hs.xoa_giay_to_nghi_viec(chi_ma=[ma]), [])
		frappe.db.set_value("Employee", nv, "relieving_date", frappe.utils.add_days(frappe.utils.nowdate(), -30), update_modified=False)
		la("đủ 30 ngày: xoá", hs.xoa_giay_to_nghi_viec(chi_ma=[ma]), [ma])
		la("không còn tệp", frappe.db.count("File", {"attached_to_doctype": hs.DT, "attached_to_name": ma}), 0)
		la("đánh dấu đã xoá", (frappe.db.get_value(hs.DT, ma, "da_xoa_giay_to"), frappe.db.get_value(hs.DT, ma, "tep")), (1, "{}"))
		la("chạy lại không xoá lần hai", hs.xoa_giay_to_nghi_viec(chi_ma=[ma]), [])

		# Nghiệm thu #737: nhận lại người đã nghỉ. Hồ sơ mới cùng số căn cước với hồ sơ cũ (Nhân viên
		# Left, đã xoá giấy tờ) chỉ có lưu ý nêu mã hồ sơ cũ, không chặn gửi; người cũ còn đang làm
		# thì chặn. Hồ sơ mới là dữ liệu giả của ca, gắn khoá riêng của ca.
		moi = frappe.new_doc(hs.DT)
		moi.update({"ho_ten": "Kiểm Thử Nhận Lại %s" % tag, "email": "nhan-lai-%s@example.com" % tag, "so_cccd": "079301000412",
			"ngay_sinh": "2001-03-14", "gioi_tinh": "Nữ", "trang_thai": hs.CHUA_GUI, "ban_luu": 0})
		moi.flags.vgb_ho_so = True
		moi.insert(ignore_permissions=True)
		nen._DA_TAO.append((hs.DT, moi.name))
		pv.append(moi.name)
		# Hồ sơ giả NGOÀI phạm vi của ca, cùng số, chưa có Nhân viên (nếu đọc tới sẽ thành lỗi trùng):
		# chứng minh phép so trùng không đọc hồ sơ ngoài danh sách của ca.
		ngoai = frappe.new_doc(hs.DT)
		ngoai.update({"ho_ten": "Kiểm Thử Ngoài Ca %s" % tag, "email": "ngoai-ca-%s@example.com" % tag, "so_cccd": "079301000412",
			"trang_thai": hs.CHUA_GUI, "ban_luu": 0})
		ngoai.flags.vgb_ho_so = True
		ngoai.insert(ignore_permissions=True)
		nen._DA_TAO.append((hs.DT, ngoai.name))
		kq = hs._tu_kiem(frappe.get_doc(hs.DT, moi.name))
		la("hồ sơ ngoài phạm vi ca không được đọc (nếu đọc sẽ ra một hồ sơ còn hiệu lực trùng số)",
			hs._so_trung(frappe.get_doc(hs.DT, moi.name)), (0, [ma]))
		la("người cũ đã nghỉ: không lỗi trùng", [x for x in kq["loi"] if "hồ sơ khác" in x], [])
		dung("người cũ đã nghỉ: lưu ý nêu mã hồ sơ cũ", any(ma in x for x in kq["canh_bao"]))
		# Màn theo hai vai: người nộp không nhận mã, trạng thái hồ sơ cũ trong bất kỳ ô nào; Kế toán nhận đủ.
		dmoi = frappe.get_doc(hs.DT, moi.name)
		with um.patch.object(hs, "_vai", lambda: set()), um.patch.object(hs, "_la_chu", lambda d: True):
			nop = json.dumps(hs._cho_man(dmoi), ensure_ascii=False, default=str)
		with um.patch.object(hs, "_vai", lambda: {"Accounts Manager"}), um.patch.object(hs, "_la_chu", lambda d: False):
			kt = json.dumps(hs._cho_man(dmoi), ensure_ascii=False, default=str)
		dung("người nộp: không có mã hồ sơ cũ trong kết quả màn", ma not in nop)
		dung("người nộp: câu chung", hs.tk.CAU_NGUOI_NOP_DOI_CHIEU in nop)
		dung("Kế toán: có mã hồ sơ cũ", ma in kt)
		frappe.db.set_value("Employee", nv, "status", "Active", update_modified=False)
		kq = hs._tu_kiem(frappe.get_doc(hs.DT, moi.name))
		dung("người cũ còn đang làm: chặn gửi", bool(hs.tk.chan_gui(kq)))
		frappe.db.set_value("Employee", nv, "status", "Left", update_modified=False)

		# Đường ghi Desk không qua app bị chặn.
		d = frappe.get_doc(hs.DT, ma)
		d.so_tai_khoan = "1"
		try:
			d.save(ignore_permissions=True)
			dung("Desk sửa thẳng hồ sơ phải bị chặn", False)
		except frappe.ValidationError:
			pass
	finally:
		frappe.set_user(goc)
		if ma:
			_xoa_tep_cua(ma)


@ca("v701 cài đặt nhóm Hồ sơ trên tabSingles thật: trống là mặc định, 0 là 0, mục Ẩn đọc lại đúng, ngày sinh không ẩn được")
def _cai_dat():
	ob.cai_dat_luu(json.dumps({"nhac_truoc_ngay": "0", "giu_giay_to_ngay": "", "nen_kb": "400",
		"muc_ho_so": json.dumps({"dan_toc": "khong", "anh_cccd": "an"})}))
	cd = hs._cd()
	la("0 ngày nhắc đọc lại là 0", cd["nhac_truoc_ngay"], 0)
	la("giữ giấy tờ trống là mặc định", cd["giu_giay_to_ngay"], hs.MAC_DINH["giu_giay_to_ngay"])
	la("dung lượng 400", cd["nen_kb"], 400)
	la("mục đọc lại", (cd["muc"]["dan_toc"], cd["muc"]["anh_cccd"], cd["muc"]["syll"]), ("khong", "an", "bb"))
	man = ob.cai_dat_xem()
	la("màn Cài đặt có nhóm Hồ sơ", len(man["ho_so"]["muc"]), len(hs.MUC))
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com"}))
	la("lưu nhóm Onboard không xoá cài đặt nhóm Hồ sơ", hs._cd()["nen_kb"], 400)
	try:
		ob.cai_dat_luu(json.dumps({"muc_ho_so": json.dumps({"ngay_sinh": "an"})}))
		dung("ẩn ngày sinh phải bị chặn", False)
	except frappe.ValidationError:
		pass


@ca("v701 Codex #635 trên ERPNext thật: sửa email người mới rồi duyệt lại onboard thì hồ sơ sang tài khoản đúng, xoá thông tin tài khoản cũ đã điền, tắt tài khoản tạo nhầm; đã gửi duyệt thì không đổi được email")
def _doi_email():
	goc = frappe.session.user
	tag = uuid.uuid4().hex[:8]
	ma = None
	try:
		bp, uv, r, email = _onboard_duyet(tag)
		ma = frappe.db.get_value(hs.DT, {"onboard": r["ma"]}, "name")
		nen._DA_TAO.append((hs.DT, ma))
		nen._DA_TAO.append(("User", email))
		frappe.set_user(email)
		k = hs.cua_toi()
		k = hs.dong_y(ma, k["ban_luu"])
		k = hs.luu_phan(ma, "co_ban", json.dumps({"ngay_sinh": "2001-03-14", "gioi_tinh": "Nam", "thuong_tru": "Giả", "noi_o": "Giả"}), k["ban_luu"])
		k = hs._tai(ma, "cccd_1", _anh(500, 400), k["ban_luu"])
		frappe.set_user(goc)
		dung_email = "dung%s@example.com" % tag
		r2 = ob.luu(uv, _du(bp, ho_ten="Kiểm Thử Hồ Sơ %s" % tag, email=dung_email), r["ban_luu"], 1)
		r2 = ob.duyet(r2["ma"], r2["ban_luu"])
		r2 = ob.gui(r2["ma"], r2["ban_luu"])
		r2 = ob.pns_duyet(r2["ma"], r2["ban_luu"])
		nen._DA_TAO.append(("User", dung_email))
		la("vẫn một hồ sơ", frappe.db.count(hs.DT, {"onboard": r["ma"]}), 1)
		d = frappe.db.get_value(hs.DT, ma, ["email", "nguoi_dung", "ngay_sinh", "tep", "dong_y_luc", "trang_thai"], as_dict=True)
		la("hồ sơ sang email và tài khoản đúng", (d.email, d.nguoi_dung), (dung_email, dung_email))
		la("xoá thông tin và lời đồng ý của tài khoản cũ", (d.ngay_sinh, d.tep, d.dong_y_luc, d.trang_thai), (None, "{}", None, hs.CHUA_GUI))
		la("không còn tệp", frappe.db.count("File", {"attached_to_doctype": hs.DT, "attached_to_name": ma}), 0)
		la("tài khoản tạo nhầm đã tắt", frappe.db.get_value("User", email, "enabled"), 0)
		frappe.set_user(email)
		try:
			hs.xem(ma)
			dung("tài khoản cũ không mở được hồ sơ nữa", False)
		except frappe.PermissionError:
			pass
		frappe.set_user(dung_email)
		k = hs.cua_toi()
		la("tài khoản đúng thấy hồ sơ", k["ma"], ma)
		k = hs.dong_y(ma, k["ban_luu"])
		k = hs.luu_phan(ma, "co_ban", json.dumps({"ngay_sinh": "2001-03-14", "gioi_tinh": "Nam", "thuong_tru": "Giả", "noi_o": "Giả"}), k["ban_luu"])
		frappe.db.set_value(hs.DT, ma, "trang_thai", hs.CHO_DUYET, update_modified=False)
		frappe.set_user(goc)
		try:
			ob.luu(uv, _du(bp, ho_ten="Kiểm Thử Hồ Sơ %s" % tag, email="khac%s@example.com" % tag), r2["ban_luu"], 1)
			dung("hồ sơ đã gửi duyệt thì không đổi email ở phiếu onboard", False)
		except frappe.ValidationError:
			pass
		la("email giữ nguyên", frappe.db.get_value(hs.DT, ma, "email"), dung_email)
	finally:
		frappe.set_user(goc)
		if ma:
			_xoa_tep_cua(ma)



@ca("PR 1125 trên ERPNext thật: đã từng áp dụng quyền theo bộ phận, sửa lời mời sai email vẫn thu gói và tắt tài khoản mời nhầm; tài khoản có sẵn và tài khoản còn hồ sơ khác giữ nguyên")
def _doi_email_da_ap_dung():
	from vagabond import nguoi_dung as nd, quyen_hieu_luc as h
	from vagabond.quyen_cap_ban_dau import TRUONG
	goc = frappe.session.user
	try:
		frappe.set_user("Administrator")
		bp = _bo_phan()
		vai = "Sales User"
		la("bench có vai của gói thử", bool(frappe.db.exists("Role", vai)) and vai in nd.GOI_THEO_KEY["sales"]["vai"], True)

		def tk(ten):
			u = frappe.get_doc({"doctype": "User", "email": "%s-%s@example.com" % (ten, uuid.uuid4().hex[:8]), "first_name": "KT1125",
				"user_type": "System User", "enabled": 1, "send_welcome_email": 0}).insert(ignore_permissions=True)
			nen._DA_TAO.append(("User", u.name))
			return u.name

		def goi_may(email):
			nd._dat_vai(email, set(nd.GOI_THEO_KEY["sales"]["vai"]), nd.VAI_QUAN_LY)
			nd._luu_goi(email, [nd.GOI_THEO_KEY["sales"]], tu_dong=True)

		def doi(cu, cu_moi, moi):
			d = frappe.new_doc(hs.DT)
			d.name = "KT1125-" + uuid.uuid4().hex[:8]
			d.bo_phan = bp
			hs._chuyen_tai_khoan(d, cu, cu_moi, moi, {"bo_phan": bp})
			frappe.clear_cache(user=cu)
			return frappe.db.get_value("User", cu, "enabled"), vai in frappe.get_roles(cu)

		with um.patch.object(h, "da_ngung_cap_bu", return_value=True), \
				um.patch.object(nd, "goi_goi_y", return_value=("sales", "ten_bo_phan")):
			nham, dung_tk = tk("nham"), tk("dung")
			goi_may(nham)
			frappe.db.set_value("User", dung_tk, TRUONG, 1, update_modified=False)
			la("trước khi sửa: tài khoản nhầm có vai", vai in frappe.get_roles(nham), True)
			la("mời nhầm: đã tắt, hết vai của gói", doi(nham, 1, dung_tk), (0, False))
			frappe.clear_cache(user=dung_tk)
			la("tài khoản đúng được xếp gói một lần", nd._goi_da_luu(dung_tk), ["sales"])

			san = tk("san")
			nd._dat_vai(san, {vai}, {vai})
			la("tài khoản có sẵn, vai cấp tay: vẫn bật, giữ vai", doi(san, 0, tk("dung2")), (1, True))

			nhieu = tk("nhieu")
			goi_may(nhieu)
			con = frappe.db.exists

			def exists(dt, *a, **k):
				if dt == hs.DT and a and isinstance(a[0], dict) and a[0].get("nguoi_dung") == nhieu:
					return "HO-SO-KHAC"
				return con(dt, *a, **k)
			with um.patch.object(frappe.db, "exists", exists):
				la("còn hồ sơ khác: vẫn bật", doi(nhieu, 1, tk("dung3"))[0], 1)
	finally:
		frappe.set_user(goc)


# #793 P0 (loại 15): mọi ca của tệp này đọc, ghi Cài đặt nhân sự RIÊNG của ca, không chạm dòng thật.
nen.cai_dat_rieng_cho_tep(__name__, ob.DT_CD)

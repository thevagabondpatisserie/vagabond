"""v702 Đánh giá thử việc và ô Nhân viên (nhân sự đợt 1c): ca tích hợp THẬT trên ERPNext.

Tầng khung chốt phép thuần (bước, quyền, chuẩn hoá phiếu, email). Tầng này hỏi điều bản giả
không trả lời được: lịch tạo phiếu có tạo đúng một phiếu khi tới hạn; người lạ có bị chặn xem
phiếu có lương; Phòng Nhân sự xác nhận có ghi được ngày chính thức (Đạt) hoặc nghỉ việc (Không
đạt) vào Employee qua đủ validation của ERPNext; hồ sơ Nhân viên tạo muộn có nhận kết quả;
cài đặt nhóm Thử việc đọc lại đúng trên tabSingles thật.

Dữ liệu giả, mã ngẫu nhiên, điểm lưu của nen.py. Email không gửi (cờ vagabond_kiem_that). Ca chỉ
đọc, sửa phiếu, hồ sơ, Employee do chính ca tạo; lịch tạo phiếu, Việc cần làm và ô Nhân viên
nhận đúng danh sách bản ghi của ca (chi_ma, chi_hs, chi_nv).
"""

import json
import uuid

import frappe

from vagabond import ho_so_nhan_su as hs
from vagabond import onboard as ob
from vagabond import thu_viec as tv
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_onboard_699 import _bo_phan, _du, _ung_vien

TC = list(tv.TIEU_CHI_MAC_DINH)


def _onboard(tag, ngay_bat_dau):
	"""Phiếu onboard giả của ca đi tới Phòng Nhân sự đã duyệt (ghi nhận thay), tạo hồ sơ nhân sự."""
	bp = _bo_phan()
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com", "tai_khoan_phong_nhan_su": None}))
	uv = _ung_vien(bp)
	email = "tv%s@example.com" % tag
	r = ob.luu(uv, _du(bp, ho_ten="Kiểm Thử Thử Việc %s" % tag, email=email, ngay_bat_dau=ngay_bat_dau, luong_chinh_thuc=7500000), 0, 1)
	r = ob.duyet(r["ma"], r["ban_luu"])
	r = ob.gui(r["ma"], r["ban_luu"])
	r = ob.pns_duyet(r["ma"], r["ban_luu"])
	ma_hs = frappe.db.get_value(hs.DT, {"onboard": r["ma"]}, "name")
	nen._DA_TAO.append((hs.DT, ma_hs))
	nen._DA_TAO.append(("User", email))
	return bp, r["ma"], ma_hs


def _tao_nv(ma_hs):
	"""Hồ sơ Nhân viên của ca qua đúng hàm thật (cần ngày sinh, giới tính: ghi thẳng dữ liệu giả)."""
	frappe.db.set_value(hs.DT, ma_hs, {"ngay_sinh": "2001-03-14", "gioi_tinh": "Nam"}, update_modified=False)
	d = frappe.get_doc(hs.DT, ma_hs)
	nv = hs._tao_nhan_vien(d)
	frappe.db.set_value(hs.DT, ma_hs, "nhan_vien", nv, update_modified=False)
	nen._DA_TAO.append(("Employee", nv))
	return nv


def _diem(*so):
	return [{"ten": t, "diem": d} for t, d in zip(TC, so)]


@ca("v702 thử việc Đạt trên ERPNext thật: lịch tạo một phiếu khi tới hạn; người chấm gửi, người lạ bị chặn; duyệt, gửi Phòng Nhân sự, ghi nhận đã ký; Employee tạo muộn nhận ngày chính thức")
def _dat():
	goc = frappe.session.user
	tag = uuid.uuid4().hex[:8]
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	# Bắt đầu 2 tháng trước cộng 3 ngày: hết thử việc 2 ngày nữa, nằm trong 7 ngày nhắc.
	nbd = str(frappe.utils.add_days(frappe.utils.add_months(hn, -2), 3))
	bp, ma_ob, ma_hs = _onboard(tag, nbd)
	het = str(frappe.db.get_value(ob.DT, ma_ob, "het_thu_viec"))
	la("hết thử việc trong 7 ngày", 0 <= (frappe.utils.getdate(het) - hn).days <= 7, True)
	# Phiếu đối chứng chưa tới hạn (bắt đầu hôm nay): lịch không tạo.
	_bp2, ma_ob2, _hs2 = _onboard(tag + "b", str(hn))
	# Phiếu đối chứng GIẢ đã tới hạn nhưng nằm ngoài danh sách của ca: lịch không được đụng tới
	# (thay cho bản ghi thật, Codex #633, luật bench #592).
	_bp3, ma_ob3, _hs3 = _onboard(tag + "c", nbd)
	moi = tv.tao_phieu_den_han(chi_ma=[ma_ob, ma_ob2])
	la("lịch tạo đúng một phiếu", len(moi), 1)
	la("phiếu ngoài danh sách của ca không bị tạo", frappe.db.count(tv.DT, {"onboard": ma_ob3}), 0)
	ma = moi[0]
	nen._DA_TAO.append((tv.DT, ma))
	la("phiếu gắn đúng onboard", frappe.db.get_value(tv.DT, ma, "onboard"), ma_ob)
	la("chạy lại không tạo thêm", tv.tao_phieu_den_han(chi_ma=[ma_ob, ma_ob2]), [])
	d = frappe.db.get_value(tv.DT, ma, ["trang_thai", "luong_chinh_thuc", "ngay_chinh_thuc", "het_thu_viec", "nguoi_danh_gia"], as_dict=True)
	la("điền sẵn từ onboard", (d.trang_thai, float(d.luong_chinh_thuc), str(d.ngay_chinh_thuc), str(d.het_thu_viec)),
		(tv.CHO_DG, 7500000.0, tv.ngay_sau(het), het))
	la("người chấm là người đề xuất onboard", d.nguoi_danh_gia, goc)
	# v824: thời hạn hợp đồng đã ghi trên onboard (12 tháng, _du của thu_onboard_699) đi sang phiếu đánh giá.
	la("thời hạn hợp đồng điền sẵn từ onboard", frappe.db.get_value(tv.DT, ma, "thoi_han_hd"), "12 tháng")

	bep = "bep%s@example.com" % tag
	frappe.get_doc({"doctype": "User", "email": bep, "first_name": "Bếp thử", "send_welcome_email": 0}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", bep))
	la_ai = "la%s@example.com" % tag
	frappe.get_doc({"doctype": "User", "email": la_ai, "first_name": "Người lạ thử", "send_welcome_email": 0}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", la_ai))
	frappe.db.set_value(tv.DT, ma, "nguoi_danh_gia", bep, update_modified=False)
	try:
		frappe.set_user(la_ai)
		for ten, goi in (("xem", lambda: tv.xem(ma)), ("luu", lambda: tv.luu(ma, "{}", None, 0)), ("nhan_vien", lambda: tv.nhan_vien())):
			try:
				goi()
				dung("người lạ gọi %s phải bị chặn" % ten, False)
			except frappe.PermissionError:
				pass
		frappe.set_user(bep)
		v = tv.viec(bep, set(frappe.get_roles(bep)), chi_ma=[ma])
		la("Việc cần làm của người chấm", [(x["nhom"], x["tt"]) for x in v], [("Đánh giá thử việc", "sap_han")])
		dung("người chấm không vai bán hàng vẫn có việc", tv.co_viec(bep, set(frappe.get_roles(bep))))
		k = tv.xem(ma)
		la("năm tiêu chí", [x["ten"] for x in k["phieu"]["diem"]], TC)
		try:
			tv.luu(ma, json.dumps({"diem": _diem(4, 4)}), k["ban_luu"], 1)
			dung("thiếu điểm thì không gửi", False)
		except frappe.ValidationError:
			pass
		k = tv.luu(ma, json.dumps({"diem": _diem(4, 4)}), k["ban_luu"], 0)
		la("lưu nháp giữ điểm", [x["diem"] for x in k["phieu"]["diem"]], [4, 4, None, None, None])
		cu = tv.luu(ma, json.dumps({"diem": _diem(1)}), 0, 0)
		la("bản lưu cũ: báo xung đột, không ghi", (cu.get("xung_dot"), json.loads(frappe.db.get_value(tv.DT, ma, "diem"))[0]["diem"]), (1, 4))
		k = tv.luu(ma, json.dumps({"diem": _diem(4, 4, 3, 5, 4), "ket_qua": "Đạt", "ngay_chinh_thuc": tv.ngay_sau(het),
			"luong_chinh_thuc": 8000000, "thoi_han_hd": "12 tháng", "nhan_xet": "Làm nhanh, cẩn thận"}), k["ban_luu"], 1)
		la("gửi duyệt", (k["trang_thai"], k["diem_tb"]), (tv.CHO_DUYET, 4.0))
		try:
			tv.duyet(ma, k["ban_luu"])
			dung("người chấm không tự duyệt", False)
		except frappe.ValidationError:
			pass
		frappe.set_user(goc)
		v = tv.viec(goc, set(frappe.get_roles(goc)), chi_ma=[ma])
		dung("Kế toán, giám đốc thấy phiếu chờ duyệt", any(x["nhom"] == "Đánh giá thử việc chờ duyệt" for x in v))
		k = tv.duyet(ma, k["ban_luu"])
		la("đã duyệt", k["trang_thai"], tv.DA_DUYET)
		la("bấm duyệt lần hai: báo đã xử lý", tv.duyet(ma, k["ban_luu"]).get("da_xu_ly"), 1)
		dung("email xem trước đúng ngày và lương", "8.000.000 đ/tháng" in k["xem_truoc"]["than"] and "12 tháng" in k["xem_truoc"]["than"])
		dung("email không có nhận xét", "Làm nhanh" not in k["xem_truoc"]["than"])
		k = tv.gui(ma, k["ban_luu"])
		la("đã gửi Phòng Nhân sự", (k["trang_thai"], k["gui_lan"]), (tv.DA_GUI, 1))
		la("bấm gửi lần hai: không gửi thêm", (tv.gui(ma, k["ban_luu"]).get("da_xu_ly"), frappe.db.get_value(tv.DT, ma, "gui_lan")), (1, 1))
		la("người mới thấy kết quả trên hồ sơ của mình", (tv.ket_qua_cua(ma_ob) or {}).get("ket_qua"), "Đạt")
		k = tv.pns_xong(ma, k["ban_luu"])
		la("ghi nhận đã ký", (k["trang_thai"], frappe.db.get_value(tv.DT, ma, "pns_ghi_nhan_thay")), (tv.HOAN_TAT, 1))
		dung("chưa có Employee thì ghi chờ", any("Chưa có hồ sơ Nhân viên" in x["viec"] for x in k["nhat_ky"]))
		# Hồ sơ người mới duyệt muộn: Employee tạo sau vẫn nhận ngày chính thức.
		nv = _tao_nv(ma_hs)
		la("Employee nhận ngày chính thức", str(frappe.db.get_value("Employee", nv, "final_confirmation_date")), tv.ngay_sau(het))
		la("phiếu gắn Employee", frappe.db.get_value(tv.DT, ma, "nhan_vien"), nv)
		ds = tv.danh_sach_nv(set(frappe.get_roles(goc)), chi_hs=[ma_hs], chi_nv=[nv])
		la("ô Nhân viên: một dòng, chính thức", [(r["k"], r["nhom"], r["danh_gia"]) for r in ds["dong"]], [(ma_hs, "chinh_thuc", ma)])
		dung("ô Nhân viên không có lương", "7500000" not in json.dumps(ds) and "8000000" not in json.dumps(ds))
		d = frappe.get_doc(tv.DT, ma)
		d.luong_chinh_thuc = 1
		try:
			d.save(ignore_permissions=True)
			dung("Desk sửa thẳng phiếu phải bị chặn", False)
		except frappe.ValidationError:
			pass
	finally:
		frappe.set_user(goc)


@ca("v702 thử việc Không đạt trên ERPNext thật: quản lý mở sớm, nhận xét bắt buộc; Phòng Nhân sự trả lại về người chấm; ghi nhận xong thì Employee nghỉ việc từ ngày làm cuối")
def _khong_dat():
	goc = frappe.session.user
	tag = uuid.uuid4().hex[:8]
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	_bp, ma_ob, ma_hs = _onboard(tag, str(frappe.utils.add_days(hn, -10)))
	nv = _tao_nv(ma_hs)
	la("chưa tới hạn: lịch không tạo", tv.tao_phieu_den_han(chi_ma=[ma_ob]), [])
	k = tv.mo(ma_ob)
	ma = k["ma"]
	nen._DA_TAO.append((tv.DT, ma))
	la("mở sớm tạo một phiếu", frappe.db.count(tv.DT, {"onboard": ma_ob}), 1)
	la("mở lần hai không tạo thêm", (tv.mo(ma_ob)["ma"], frappe.db.count(tv.DT, {"onboard": ma_ob})), (ma, 1))
	het = k["phieu"]["het_thu_viec"]
	cuoi = str(frappe.utils.add_days(hn, -1))
	try:
		tv.luu(ma, json.dumps({"diem": _diem(2, 2, 3, 3, 2), "ket_qua": "Không đạt", "ngay_lam_cuoi": cuoi}), k["ban_luu"], 1)
		dung("Không đạt phải có nhận xét", False)
	except frappe.ValidationError:
		pass
	k = tv.luu(ma, json.dumps({"diem": _diem(2, 2, 3, 3, 2), "ket_qua": "Không đạt", "ngay_lam_cuoi": cuoi,
		"ngay_chinh_thuc": tv.ngay_sau(het), "nhan_xet": "Chưa theo kịp quy trình bếp"}), k["ban_luu"], 1)
	la("Không đạt không giữ ngày chính thức", frappe.db.get_value(tv.DT, ma, "ngay_chinh_thuc"), None)
	k = tv.duyet(ma, k["ban_luu"])
	k = tv.gui(ma, k["ban_luu"])
	dung("email kết thúc thử việc", k["xem_truoc"]["tieu_de"].startswith("Kết thúc thử việc"))
	k = tv.pns_tra_lai(ma, "Sai ngày làm cuối", k["ban_luu"])
	la("trả lại về người chấm", (k["trang_thai"], k["tra_lai_boi"]), (tv.TRA_LAI, "Phòng Nhân sự"))
	la("Employee chưa đổi", frappe.db.get_value("Employee", nv, "status"), "Active")
	k = tv.luu(ma, json.dumps({"diem": _diem(2, 2, 3, 3, 2), "ket_qua": "Không đạt", "ngay_lam_cuoi": str(hn),
		"nhan_xet": "Chưa theo kịp quy trình bếp"}), k["ban_luu"], 1)
	k = tv.duyet(ma, k["ban_luu"])
	k = tv.gui(ma, k["ban_luu"])
	k = tv.pns_xong(ma, k["ban_luu"])
	la("hoàn tất", (k["trang_thai"], k["nhan"][0]), (tv.HOAN_TAT, "Kết thúc thử việc"))
	e = frappe.db.get_value("Employee", nv, ["status", "relieving_date"], as_dict=True)
	la("Employee nghỉ việc từ ngày làm cuối", (e.status, str(e.relieving_date)), ("Left", str(hn)))
	la("bấm xác nhận lần hai: báo đã xử lý", tv.pns_xong(ma, k["ban_luu"]).get("da_xu_ly"), 1)
	ds = tv.danh_sach_nv(set(frappe.get_roles(goc)), chi_hs=[ma_hs], chi_nv=[nv])
	la("ô Nhân viên: đã nghỉ", [r["nhom"] for r in ds["dong"]], ["nghi"])
	la("người mới thấy kết quả", (tv.ket_qua_cua(ma_ob) or {}).get("ket_qua"), "Không đạt")


@ca("v702 cài đặt nhóm Thử việc trên tabSingles thật: 0 ngày đọc lại là 0, trống là mặc định, tiêu chí riêng áp cho phiếu mới; lưu nhóm khác không xoá")
def _cai_dat():
	ob.cai_dat_luu(json.dumps({"nhac_danh_gia_tv": "0", "tieu_chi_tv": "Tay nghề\nĐúng giờ"}))
	cd = tv._cd()
	la("0 ngày đọc lại là 0", cd["nhac_danh_gia_tv"], 0)
	la("tiêu chí riêng", cd["tieu_chi"], ["Tay nghề", "Đúng giờ"])
	man = ob.cai_dat_xem()
	la("màn Cài đặt có nhóm Thử việc", (man["thu_viec"]["tho"]["nhac_danh_gia_tv"], man["thu_viec"]["tho"]["tieu_chi_tv"]), (0, "Tay nghề\nĐúng giờ"))
	ob.cai_dat_luu(json.dumps({"email_phong_nhan_su": "nhansu-thu@example.com"}))
	la("lưu nhóm Onboard không xoá nhóm Thử việc", tv._cd()["nhac_danh_gia_tv"], 0)
	ob.cai_dat_luu(json.dumps({"nhac_danh_gia_tv": "", "tieu_chi_tv": ""}))
	la("trống là mặc định", (tv._cd()["nhac_danh_gia_tv"], tv._cd()["tieu_chi"]), (7, TC))
	try:
		ob.cai_dat_luu(json.dumps({"nhac_danh_gia_tv": "45"}))
		dung("ngoài khoảng phải bị chặn", False)
	except frappe.ValidationError:
		pass


# #793 P0 (loại 15): mọi ca của tệp này đọc, ghi Cài đặt nhân sự RIÊNG của ca, không chạm dòng thật.
nen.cai_dat_rieng_cho_tep(__name__, ob.DT_CD)

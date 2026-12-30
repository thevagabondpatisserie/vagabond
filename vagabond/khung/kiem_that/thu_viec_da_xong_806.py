"""v806 (#763) xem lại việc Đã hoàn thành trên ERPNext THẬT: người bấm, giờ thật, qua đêm, chấm lại, quyền.

Tầng khung chốt phép thuần và đường danh_sach, chi_tiet trên bảng giả. Tầng này hỏi điều bản giả không trả
lời được: doctype Vagabond Viec Ca ghi và đọc lại đúng ô luc_xong, ho_ten_xong (Datetime, Data) qua _danh_dau
thật; bấm lặp, chấm lại điểm không đè người và giờ hoàn thành; get_all thật với bộ lọc lich_ca, nhom, nv_xong
trả đúng việc của ca; quyền chặn ở máy chủ cho danh sách, chi tiết, bằng chứng.

Luật bench #592: dữ liệu giả, mã ngẫu nhiên, điểm lưu của nen.py. Cài đặt chấm công, công việc là khối giả truyền
qua patch; người, lịch, việc do chính ca tạo; điểm làm giả "d-kt"; mọi lời gọi danh_sach nhận chi_lich là dòng lịch
của ca nên không dựng, không đọc việc thật.
"""

import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import cong_viec as cv
from vagabond import ho_so_nhan_su as hs_m
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_cong_703 import _cd_ca, _chuyen
from vagabond.khung.kiem_that.thu_cong_viec_752 import _gui, _nhap_that, _viec


def _cv_dem():
	"""Ca đêm kiểm thử 22:00 tới 02:00 hôm sau: một việc chung, cho xong muộn; không báo Zalo, không nhắc."""
	q = {"ma": "q-dem", "ten": "Đóng ca đêm kiểm thử", "viec": [{"ma": "v-den", "ten": "Tắt đèn kiểm thử", "bang_chung": ""},
		{"ma": "v-lo", "ten": "Đóng lò kiểm thử", "bang_chung": ""}, {"ma": "v-rac", "ten": "Đổ rác kiểm thử", "bang_chung": ""}],
		"doi_tuong": "ca", "gia_tri": ["dem-kt"], "cach": "chung", "diem": [], "lap": "ngay", "thu": [], "ngay": "", "tu": "", "den": "",
		"chan_ra": 1, "cho_muon": 1, "phat_muon": 0, "tien_muon": 0, "phat_khong": 0, "tien_khong": 0, "chi_khi_vao": 0, "nhac_phut": 0,
		"hoat_dong": 1, "tu_ngay": "", "tu_luc": ""}
	return cv.lay_cai_dat({"cai_dat": {"chan_ra": 1, "bao_khong": 0}, "quy_tac": [q], "mau": []})


def _ho(hs):
	return frappe._dict(frappe.db.get_value(hs_m.DT, hs, ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True))


def _chan(f):
	try:
		f()
	except frappe.PermissionError:
		frappe.clear_messages()
		return True
	return False


@ca("v806 Đã hoàn thành trên ERPNext thật: ca qua đêm hai người, người bấm khác người được giao, bấm lặp không đè, xong muộn, Không làm được, chấm lại không đổi người và giờ bấm, mới nhất trước; tài khoản cửa hàng thấy, ngoài phạm vi bị chặn")
def _da_xong():
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag, 2)
	ip = "203.0.113.%d" % (int(tag[:2], 16) % 200 + 1)
	cd = _cd_ca(ip)
	cd["ca"].append({"ma": "dem-kt", "ten": "Đêm Kiểm Thử", "vao": "22:00", "ra": "02:00", "nghi_giua": 0, "cho_muon": 0, "cho_som": 0,
		"can_ra": 1, "he_so": 1, "so_nguoi": 2, "diem": [], "bo_phan": [], "hoat_dong": 1})
	cvc = _cv_dem()
	a_ho, b_ho = _ho(hs[0]), _ho(hs[1])
	hn = frappe.utils.getdate(frappe.utils.nowdate())
	nay, mai = str(hn), str(frappe.utils.add_days(hn, 1))
	tat = (True, set(), set())
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "toi", lambda: None), patch.object(cc, "quan_ly_cua", lambda *a, **k: tat), \
			patch.object(cc, "la_ke_toan_gd", lambda *a, **k: False), patch.object(cv, "cai_dat", lambda: cvc):
		la_ = cc._xep_them(nay, "dem-kt", nv[0], "d-kt")["ma"]
		lb = cc._xep_them(nay, "dem-kt", nv[1], "d-kt")["ma"]
		lich = [la_, lb]
		nen._DA_TAO += [(cc.DT_LICH, la_), (cc.DT_LICH, lb)]
		nhap = _nhap_that(lich)
		_gui(nay, bp, lich)
		la("lịch Nháp thật giữ nguyên", _nhap_that(lich), nhap)
		cv.dam_bao(cc.dong_lich({"name": ["in", lich]}), cvc)
		v = _viec(lich)
		la("ba việc chung của ca đêm", sorted(v), ["v-den", "v-lo", "v-rac"])
		# B bấm Tắt đèn lúc 01:30 hôm sau (trong hạn 02:00), bấm lặp 01:40 không đè.
		cv._danh_dau(b_ho, v["v-den"].name, "xong", None, None, None, bay_gio="%s 01:30:00" % mai)
		r = cv._danh_dau(b_ho, v["v-den"].name, "xong", None, None, None, bay_gio="%s 01:40:00" % mai)
		la("bấm lặp trả đang có", r.get("da_co"), 1)
		x = frappe.db.get_value(cv.DT, v["v-den"].name, ["trang_thai", "ho_ten_xong", "nv_xong", "luc_xong"], as_dict=True)
		la("giờ và người lần đầu giữ nguyên", (x.trang_thai, x.ho_ten_xong, x.nv_xong, str(x.luc_xong)), (cv.XONG, b_ho.ho_ten, nv[1], "%s 01:30:00" % mai))
		# A bấm Đóng lò lúc 02:20 (quá hạn rồi xong) và báo Không làm được việc Đổ rác lúc 01:50.
		cv._danh_dau(a_ho, v["v-lo"].name, "xong", None, None, None, bay_gio="%s 02:20:00" % mai)
		cv._danh_dau(a_ho, v["v-rac"].name, "khong", "Xe rác chưa tới", None, None, bay_gio="%s 01:50:00" % mai)
		la("quá hạn rồi xong là Xong muộn", frappe.db.get_value(cv.DT, v["v-lo"].name, "trang_thai"), cv.XONG_MUON)
		# Quản lý chấm lại Tắt đèn 8 điểm: người, giờ bấm không đổi; người chấm ghi riêng.
		khac = frappe._dict(name="HS-KHAC", nhan_vien="EMP-KHAC-%s" % tag, ho_ten="Quản lý Mẫu")
		with patch.object(cc, "toi", lambda: khac):
			cv.cham_diem(v["v-den"].name, 8, "Còn đèn kho")
		x = frappe.db.get_value(cv.DT, v["v-den"].name, ["ho_ten_xong", "luc_xong", "nguoi_cham", "diem_qly"], as_dict=True)
		la("chấm lại không đổi người và giờ bấm", (x.ho_ten_xong, str(x.luc_xong), x.nguoi_cham, int(x.diem_qly)),
			(b_ho.ho_ten, "%s 01:30:00" % mai, frappe.session.user, 8))

		kq = cv.danh_sach("chon", None, "da_xong", lich, nay)
		la("Đã hoàn thành: hai việc, mới nhất trước", [d["ten"] for d in kq["dong"]], ["Đóng lò kiểm thử", "Tắt đèn kiểm thử"])
		d0, d1 = kq["dong"]
		m = frappe.utils.getdate(mai)  # ngày 31/12 thì hôm sau khác năm, nhãn giờ có thêm năm
		la("Đóng lò: A bấm 02:20 sau nửa đêm, ca đêm ngày ca", (d0["nguoi_xong"], d0["xong"]["luc"], d0["ten_ca"], d0["ngay"]),
			(a_ho.ho_ten, "02:20 ngày %s (sau nửa đêm)" % m.strftime("%d/%m" if m.year == hn.year else "%d/%m/%Y"), "Đêm Kiểm Thử", nay))
		la("Tắt đèn: B bấm, đã chấm lại 8", (d1["nguoi_xong"], d1["diem_so"], d1["cham_lai"]), (b_ho.ho_ten, 8, 1))
		la("đếm", (kq["dem"]["da_xong"], kq["dem"]["khong"], kq["dem"][""]), (2, 1, 3))
		ct = cv.chi_tiet(v["v-den"].name)
		la("chi tiết tách ba người", (ct["giao"], ct["xong"]["nguoi"], ct["cham"]["diem"]), ("Cả ca Đêm Kiểm Thử", b_ho.ho_ten, 8))
		ct = cv.chi_tiet(v["v-rac"].name)
		la("Không làm được: người báo, lý do", (ct["xong"]["nguoi"], ct["ly_do"]), (a_ho.ho_ten, "Xe rác chưa tới"))

		# Tài khoản cửa hàng: phụ trách điểm d-kt, không hồ sơ.
		with patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, set(), {"d-kt"})):
			la("cửa hàng thấy hai việc đã hoàn thành", len(cv.danh_sach("chon", None, "da_xong", lich, nay)["dong"]), 2)
		# Quản lý điểm khác: danh sách trống, chi tiết và bằng chứng bị chặn.
		with patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, set(), {"d-khac-%s" % tag})), \
				patch.object(cc, "la_quan_ly", lambda *a, **k: True):
			la("điểm khác: không thấy việc", cv.danh_sach("chon", None, "", lich, nay)["dong"], [])
			dung("điểm khác: chi tiết bị chặn", _chan(lambda: cv.chi_tiet(v["v-den"].name)))
		# Không quản lý, không hồ sơ: bị chặn ở danh sách (cả số đếm).
		with patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, set(), set())):
			dung("không phải ai: danh sách bị chặn", _chan(lambda: cv.danh_sach("chon", None, "da_xong", lich, nay)))
			# Nhân viên A: thấy việc chung của ca mình, chi tiết chỉ xem.
			with patch.object(cc, "toi", lambda: a_ho):
				kq = cv.danh_sach("chon", None, "", lich, nay)
				la("nhân viên A thấy ba việc của ca mình", sorted(d["ten"] for d in kq["dong"]), ["Tắt đèn kiểm thử", "Đóng lò kiểm thử", "Đổ rác kiểm thử"])
				ct = cv.chi_tiet(v["v-den"].name)
				la("nhân viên chỉ xem", (ct["cham_duoc"], ct["xet_duoc"], ct["ql"]), (0, 0, 0))
				dung("nhân viên không chấm được", _chan(lambda: cv.cham_diem(v["v-den"].name, 5, "")))
	# Chỉ đọc việc của chính ca (lọc theo dòng lịch ca tạo), không đếm hay đọc việc thật trên site (Codex PR 765).
	cua_ca = frappe.get_all(cv.DT, filters={"lich_ca": ["in", lich]}, fields=["diem", "lich_ca"])
	la("việc ca tạo đều ở điểm giả, đúng dòng lịch của ca", (len(cua_ca), sorted({r.diem for r in cua_ca}), set(r.lich_ca for r in cua_ca) <= set(lich)),
		(3, ["d-kt"], True))

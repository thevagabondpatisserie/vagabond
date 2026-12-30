"""Ca kiểm v955: chỗ còn thiếu người và xếp người vào (Lịch tự chạy đã bỏ ở v1234, xem thu_de_xuat_lich_1234).

Phần thuần và các bước với bản giả; màn chạy trong hanh_vi/xep_lich_ca_tuan_950.js và cham_cong_703.js; ghi thật,
chạy lại, xếp vào chỗ thiếu trên ERPNext ở kiem_that/thu_lich_tu_chay_955.py. Dữ liệu giả.
"""

import datetime
from unittest.mock import patch

from vagabond import cham_cong as cc
from vagabond import de_xuat_lich as dx
from vagabond import lich_tu_chay as lt
from vagabond import tu_lo_lich as tl
from vagabond.khung.kiem_thu.nen import ca, dung, la

D = cc.frappe._dict
T = datetime.date(2026, 12, 28)


@ca("v955 Xếp vào: hai người cùng lấp một chỗ thì người sau bị chặn dù màn còn thấy trống; ngày đã qua thì không xếp")
def _xep():
	cho = [{"ngay": "2026-12-28", "ca": "fs", "diem": "d1", "ten_ca": "Full Sáng", "ten_ngay": "Thứ Hai 28/12", "gio_vao": "06:00", "gio_ra": "14:30", "nghi_giua": 30, "thieu": 1}]
	xep, dem = [], []

	def chay(co, hn):
		with patch.object(cc, "_kiem_quan_ly", lambda *a: None), patch.object(cc, "_kiem_pham_vi_xep", lambda *a: None), patch.object(cc, "_cd", _cd), patch.object(lt, "cho_trong", lambda *a: cho), \
				patch.object(lt.bo_phan_chung, "khoa", lambda b: dem.append("khoa")), patch.object(tl, "so_dung_ca", lambda *a: dem.append(a) or co, create=True), patch.object(cc, "_hom_nay", lambda: hn), \
				patch.object(cc, "_nhan_vien_bp", lambda b: NV), patch.object(tl, "_lich_khoa", lambda *a: []), patch.object(tl, "_nghi", lambda *a: {}), patch.object(tl, "_tai_khoan", list), \
				patch.object(tl, "_bao", lambda *a: None), patch.object(cc, "_xep_them", lambda *a: xep.append(a) or {"ma": "M1"}), patch.object(cc, "gui_dong", lambda ds: 1):
			try:
				return lt.xep_vao("BP1", "2026-12-28", "fs", "d1", "E3")
			except Exception as e:
				return str(e)
	dung("đã có người lấp", "đã đủ người" in str(chay(1, T)) and not xep)
	la("khoá rồi mới đếm đúng ca", dem, ["khoa", (T, "BP1", "fs", "d1")])
	dung("ngày đã qua", "đã đủ người" in str(chay(0, T + datetime.timedelta(days=1))) and not xep)
	la("còn chỗ", (chay(0, T), len(xep)), ({"ma": "M1"}, 1))


def _cd():
	cd = cc.lay_cai_dat({})
	c = {"nghi_giua": 30, "cho_muon": 0, "cho_som": 0, "can_ra": 1, "he_so": 1, "so_nguoi": 1, "diem": [], "bo_phan": [], "hoat_dong": 1}
	cd.update({"dang_ky_ca": 1, "dang_ky_truoc_ngay": 1, "bo_phan": {"BP1": {"tu_lo": 1, "gio_tuan": 48, "phu_trach": ["ql@example.com"]}},
		"diem": [{"ma": "d1", "ten": "Điểm Một", "hoat_dong": 1}, {"ma": "d2", "ten": "Điểm Hai", "hoat_dong": 1}],
		"ca": [dict(c, ma="fs", ten="Full Sáng", vao="06:00", ra="14:30"), dict(c, ma="ft", ten="Full Tối", vao="14:30", ra="23:00"), dict(c, ma="cu", ten="Ca cũ", vao="08:00", ra="12:00", hoat_dong=0)]})
	return cd


def _r(ten, ngay, nv, ma="fs", tt=cc.DA_GUI, diem="d1", **k):
	c = {"fs": ("06:00", "14:30"), "ft": ("14:30", "23:00"), "cu": ("08:00", "12:00")}[ma]
	return D(dict({"name": ten, "ngay": ngay, "nhan_vien": nv, "ho_ten": nv, "bo_phan": "BP1", "ca": ma, "ten_ca": ma, "diem": diem, "trang_thai": tt, "gio_vao": c[0], "gio_ra": c[1],
		"nghi_giua": 30, "phat_sinh": 0, "nhuong_tu": None, "chu_ca": None}, **k))


NV = [{"nhan_vien": n, "ho_ten": n, "loai_nv": dx.TOAN_TG if n in ("E1", "E2") else "Bán thời gian", "bo_phan": "BP1"} for n in ("E1", "E2", "E3")]


@ca("v955 chỗ thiếu: chỉ ca và điểm bộ phận đang dùng, người đã duyệt nghỉ để lại chỗ trống; người ít giờ đứng trước")
def _thieu():
	cd = _cd()
	ds = [_r("L1", "2026-12-21", "E1")] + [_r("N%d" % i, str(T + datetime.timedelta(days=i)), "E1" if i < 6 else "E2", tt=cc.NHAP) for i in range(7)]
	nghi = {}

	def dong(loc, chi=None):
		nv = loc.get("nhan_vien")
		return [r for r in ds if (not nv or r.nhan_vien in nv[1]) and str(cc.ngay(loc["ngay"][1][0])) <= r.ngay <= str(cc.ngay(loc["ngay"][1][1]))]
	with patch.object(cc, "_nhan_vien_bp", lambda b, chi_nv=None: NV), patch.object(cc, "dong_lich", dong), patch.object(tl, "_nghi", lambda *a: {}), patch.object(cc, "_nghi_va_xin", lambda m: nghi):
		la("Full Tối và Điểm Hai không ai làm nên không báo thiếu", lt.cho_trong(cd, "BP1", T), [])
		nghi["N2"] = {"nghi": "Phép năm"}
		cho = lt.cho_trong(cd, "BP1", T)
		la("người nghỉ để lại một chỗ", [(x["ngay"], x["ca"], x["diem"], x["thieu"]) for x in cho], [("2026-12-30", "fs", "d1", 1)])
		la("ai nhận được, ít giờ trước", [x["nhan_vien"] for x in lt.nguoi_ranh(cd, "BP1", T, cho) if x["nhan_duoc"]], ["E3", "E2"])

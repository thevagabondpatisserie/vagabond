"""Ca kiểm v955: lịch tự chạy mỗi tuần (lặp, nhắc, mời, gửi, báo khi thiếu).

Phần thuần và các bước với bản giả; màn chạy trong hanh_vi/xep_lich_ca_tuan_950.js và cham_cong_703.js; ghi thật,
chạy lại, xếp vào chỗ thiếu trên ERPNext ở kiem_that/thu_lich_tu_chay_955.py. Dữ liệu giả.
"""

import datetime
from unittest.mock import patch

from vagabond import cham_cong as cc
from vagabond import lich_tu_chay as lt
from vagabond import tu_lo_lich as tl
from vagabond.khung.kiem_thu.nen import ca, dung, la

D = cc.frappe._dict
T = datetime.date(2026, 12, 28)


def _g(chu):
	return datetime.datetime.strptime(chu, "%Y-%m-%d %H:%M")


@ca("v955 mốc giờ tính lùi từ giờ gửi, qua năm mới vẫn đúng; mỗi bước đúng một lần; bật muộn không dồn tin; bật sau giờ gửi thì để tuần sau")
def _moc():
	m = lt.moc_gio(T, 5, "09:00")
	la("thứ Bảy 09:00", [m[b] for b in lt.BUOC], [_g("2026-12-23 09:00"), _g("2026-12-24 09:00"), _g("2026-12-25 18:00"), _g("2026-12-26 09:00")])
	la("Chủ Nhật 20:30, tuần đầu năm", lt.moc_gio(datetime.date(2027, 1, 4), 6, "20:30")["gui"], _g("2027-01-03 20:30"))

	def can(da, luc):
		return lt.buoc_can(m, da, _g(luc))
	la("trước giờ một phút", can([], "2026-12-23 08:59"), [])
	la("đúng giờ", can([], "2026-12-23 09:00"), ["lap"])
	la("chạy lại", can(["lap"], "2026-12-23 09:15"), [])
	la("nhắc", can(["lap"], "2026-12-24 09:00"), ["nhac"])
	la("bật muộn: lặp rồi mời, bỏ nhắc", can([], "2026-12-25 18:00"), ["lap", "moi"])
	la("đã mời thì không quay lại nhắc", can(["lap", "moi"], "2026-12-25 19:00"), [])
	la("lỡ mời thì gửi luôn", can(["lap", "nhac"], "2026-12-26 09:00"), ["gui"])
	la("gửi rồi là hết", can(["lap", "gui"], "2026-12-26 10:00"), [])
	la("bật sau giờ gửi", can([], "2026-12-26 09:00"), [])


@ca("v955 cài đặt: mặc định tắt; phải bật tự lo lịch trước; màn cũ không gửi ô mới thì giữ; ngày giờ lạ về Thứ Bảy 09:00; bật mà chưa có người phụ trách thì chặn, đang bật sẵn thì không khoá cả màn cài đặt")
def _cai():
	la("chưa khai", lt.cai_dat_chay({}, "BP1"), None)
	la("tự lo lịch tắt thì tắt theo", lt.cai_dat_chay({"bo_phan": {"BP1": {"tu_chay": 1}}}, "BP1"), None)
	la("mặc định", lt.cai_dat_chay({"bo_phan": {"BP1": {"tu_lo": 1, "tu_chay": 1}}}, "BP1"), (5, "09:00"))

	def luu(v, cu=None):
		loi, r = cc.kiem_cai_dat({"bo_phan": {"BP1": v}}, {"bo_phan": {"BP1": cu or {}}})
		return loi or [r["bo_phan"]["BP1"][k] for k in ("tu_chay", "gui_thu", "gui_gio")]
	bat = {"phu_trach": ["a@example.com"], "tu_lo": 1, "tu_chay": 1}
	la("lưu", luu(dict(bat, gui_thu=3, gui_gio="7:30")), [1, 3, "07:30"])
	la("màn cũ", luu({"phu_trach": ["a@example.com"]}, dict(bat, gui_thu=6, gui_gio="20:00")), [1, 6, "20:00"])
	la("số lạ", [luu(dict(bat, gui_thu=t, gui_gio=g)) for t, g in ((0, "06:59"), (9, "21:01"), ("", "abc"))], [[1, 5, "09:00"]] * 3)
	dung("thiếu người phụ trách", "Chọn người phụ trách" in luu(dict(bat, phu_trach=[])))
	la("đang bật sẵn", luu(dict(bat, phu_trach=[]), dict(bat))[0], 1)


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
	cd.update({"dang_ky_ca": 1, "dang_ky_truoc_ngay": 1, "bo_phan": {"BP1": {"tu_lo": 1, "tu_chay": 1, "gio_tuan": 48, "phu_trach": ["ql@example.com"]}},
		"diem": [{"ma": "d1", "ten": "Điểm Một", "hoat_dong": 1}, {"ma": "d2", "ten": "Điểm Hai", "hoat_dong": 1}],
		"ca": [dict(c, ma="fs", ten="Full Sáng", vao="06:00", ra="14:30"), dict(c, ma="ft", ten="Full Tối", vao="14:30", ra="23:00"), dict(c, ma="cu", ten="Ca cũ", vao="08:00", ra="12:00", hoat_dong=0)]})
	return cd


def _r(ten, ngay, nv, ma="fs", tt=cc.DA_GUI, diem="d1", **k):
	c = {"fs": ("06:00", "14:30"), "ft": ("14:30", "23:00"), "cu": ("08:00", "12:00")}[ma]
	return D(dict({"name": ten, "ngay": ngay, "nhan_vien": nv, "ho_ten": nv, "bo_phan": "BP1", "ca": ma, "ten_ca": ma, "diem": diem, "trang_thai": tt, "gio_vao": c[0], "gio_ra": c[1],
		"nghi_giua": 30, "phat_sinh": 0, "nhuong_tu": None, "chu_ca": None}, **k))


NV = [{"nhan_vien": n, "ho_ten": n, "loai_nv": lt.TOAN_TG if n in ("E1", "E2") else "Bán thời gian", "bo_phan": "BP1"} for n in ("E1", "E2", "E3")]


@ca("v955 lặp lịch: chỉ người toàn thời gian; ca đã nhường, kể cả nhường tiếp, lặp cho người chủ ca đầu tiên; bỏ ca đã đủ người, ngày đã duyệt nghỉ, ngày đã có ca, ca ngừng dùng, quá giờ tuần")
def _lap():
	truoc = [_r("L1", "2026-12-21", "E1"), _r("L2", "2026-12-22", "E1"), _r("L3", "2026-12-23", "E1", "cu"), _r("L4", "2026-12-24", "E3"),
		_r("L5", "2026-12-25", "E3", nhuong_tu="E1", chu_ca="E2"), _r("L6", "2026-12-26", "E2", "ft"), _r("L7", "2026-12-27", "E1", "ft")]
	co = {"E1": [dict(_r("N1", "2027-01-03", "E1"), ma="N1")], "E2": []}

	def chay(gio, xep_tay=(), can=1):
		them = []
		cd = _cd()
		cd["bo_phan"]["BP1"]["gio_tuan"] = gio
		cd["ca"] = [dict(c, so_nguoi=can) for c in cd["ca"]]

		def moi(d, hs, c, diem, tt):
			them.append((str(d), hs.nhan_vien, c["ma"], diem, tt))
			return D(name="M%d" % len(them))
		with patch.object(cc, "_nhan_vien_bp", lambda b, chi_nv=None: NV), patch.object(cc, "dong_lich", lambda *a, **k: truoc), patch.object(cc, "dong_moi", moi), \
				patch.object(tl, "so_dung_ca", lambda d, b, c, diem: sum(1 for t in list(xep_tay) + them if (t[0], t[2], t[3]) == (str(d), c, diem))), \
				patch.object(tl, "_nghi", lambda *a: {"E1": ["2026-12-29"]}), \
				patch.object(tl, "_lich_khoa", lambda nv, d: co[nv] + [dict(_r("x", t[0], nv, t[2]), ma="x" + t[0]) for t in them if t[1] == nv]):
			n, tin = lt._lap(cd, "BP1", T)
		la("đếm đúng số đã ghi, không báo ai", (n, tin), (len(them), []))
		return them
	la("48 giờ", chay(48), [("2026-12-28", "E1", "fs", "d1", cc.NHAP), ("2027-01-01", "E2", "fs", "d1", cc.NHAP), ("2027-01-02", "E2", "ft", "d1", cc.NHAP)])
	la("tối đa 8 giờ: E1 đã có một ca, E2 được một ca", chay(8), [("2027-01-01", "E2", "fs", "d1", cc.NHAP)])
	tay = [("2026-12-28", "E3", "fs", "d1"), ("2027-01-02", "E3", "ft", "d2")]
	la("đã có người khác đứng đủ ca thì không lặp thêm; điểm khác không tính", chay(48, tay), [("2027-01-01", "E2", "fs", "d1", cc.NHAP), ("2027-01-02", "E2", "ft", "d1", cc.NHAP)])
	la("ca cần hai người thì vẫn lặp", len(chay(48, tay, 2)), 3)
	la("ca chưa khai số người thì lặp như cũ", len(chay(48, tay, 0)), 3)


@ca("v955 chỗ thiếu: chỉ ca và điểm bộ phận đang dùng, người đã duyệt nghỉ không tính; nhắc người chưa có ca, mời người còn nhận được; đủ người thì gửi mà không báo người phụ trách")
def _thieu():
	cd = _cd()
	ds = [_r("L1", "2026-12-21", "E1")] + [_r("N%d" % i, str(T + datetime.timedelta(days=i)), "E1" if i < 6 else "E2", tt=cc.NHAP) for i in range(7)]
	nghi, gui = {}, []

	def dong(loc, chi=None):
		nv = loc.get("nhan_vien")
		return [r for r in ds if (not nv or r.nhan_vien in nv[1]) and str(cc.ngay(loc["ngay"][1][0])) <= r.ngay <= str(cc.ngay(loc["ngay"][1][1]))]
	with patch.object(cc, "_nhan_vien_bp", lambda b, chi_nv=None: NV), patch.object(cc, "dong_lich", dong), patch.object(tl, "_nghi", lambda *a: {}), \
			patch.object(cc, "_nghi_va_xin", lambda m: nghi), patch.object(cc, "gui_dong", lambda x: gui.append(len(x)) or len(x)), patch.object(cc, "_hom_nay", lambda: datetime.date(2026, 12, 24)):
		la("Full Tối và Điểm Hai không ai làm nên không báo thiếu", lt.cho_trong(cd, "BP1", T), [])
		n, tin = lt._gui(cd, "BP1", T)
		la("đủ: gửi 7, chỉ báo người có ca", (n, [t[0] for t in tin]), (7, [["E1", "E2"]]))
		nghi["N2"] = {"nghi": "Phép năm"}
		cho = lt.cho_trong(cd, "BP1", T)
		la("người nghỉ để lại một chỗ", [(x["ngay"], x["ca"], x["diem"], x["thieu"]) for x in cho], [("2026-12-30", "fs", "d1", 1)])
		la("nhắc: chỉ người chưa có ca", [t[0] for t in lt._nhac(cd, "BP1", T)[1]], [["E3"]])
		la("mời: ít giờ trước", [t[0] for t in lt._moi(cd, "BP1", T)[1]], [["E3"], ["E2"]])
		cd["dang_ky_ca"] = 0
		la("đang tắt đăng ký ca thì không mời vào màn không nhận được", lt._moi(cd, "BP1", T), (0, []))
		tin = lt._gui(cd, "BP1", T)[1]
		la("báo người phụ trách", (tin[1][4], tin[1][1], tin[1][2]), (["ql@example.com"], "Tuần 28/12 - 03/01 còn 1 chỗ chưa ai nhận", "Full Sáng Thứ Tư 30/12 thiếu 1. Mở Xếp lịch để chọn người."))
	la("gọn", lt.chu_cho([{"ten_ca": "A", "ten_ngay": str(i), "thieu": 2} for i in range(5)]), "A 0 thiếu 2; A 1 thiếu 2; A 2 thiếu 2; và 4 chỗ nữa")

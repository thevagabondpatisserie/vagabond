"""Ca kiểm v953: nhân viên tự nhận ca, tự nhường ca.

Phần thuần và cửa vào với bản giả; màn chạy trong hanh_vi/cham_cong_703.js; khoá, ghi, đọc lại thật trên
ERPNext ở kiem_that/thu_tu_lo_lich_953.py. Dữ liệu giả.
"""

import datetime
from unittest.mock import patch

from vagabond import cham_cong as cc
from vagabond import tu_lo_lich as tl
from vagabond.khung.kiem_thu.nen import ca, dung, la

D = cc.frappe._dict


def _r(ngay, vao="06:00", ra="14:30", nghi=30, **k):
	return D(dict({"ma": "L-" + ngay, "ngay": ngay, "gio_vao": vao, "gio_ra": ra, "nghi_giua": nghi, "phat_sinh": 0}, **k))


@ca("v953 luật nhận ca: hôm đó đã có ca, đã nghỉ, trùng ca đêm thì không; người tự nhận không bị chặn theo giờ tuần, máy tự lặp thì chặn (v1008); vừa đủ giờ thì được; ca tuần khác và ca của chính dòng đó không tính")
def _nhan():
	moi = _r("2026-12-09")

	def ly(ds, nghi=(), gio=48, m=moi):
		return tl.ly_do_khong_nhan(m, ds, nghi, gio)
	la("trống lịch", ly([]), "")
	la("đã có ca khác giờ cùng ngày vẫn không nhận: nhường ca không thành tăng ca", ly([_r("2026-12-09", "15:00", "21:00", ma="LX")]), "Hôm đó bạn đã có ca.")
	la("đã nghỉ", ly([], ["2026-12-09"]), "Bạn đã được duyệt nghỉ hoặc đã báo không làm được ngày này.")
	dung("ca đêm hôm trước tới 07:00", "qua đêm" in ly([_r("2026-12-08", "22:00", "07:00")]))
	la("ca đêm hôm trước tới 06:00 thì được", ly([_r("2026-12-08", "22:00", "06:00")]), "")
	nam = [_r("2026-12-%02d" % n) for n in (7, 8, 10, 11, 12)]
	la("vừa đủ 48 giờ", ly(nam), "")
	la("đủ 48 giờ vẫn tự nhận thêm (v1008)", tl.ly_do_khong_nhan(_r("2026-12-13"), nam + [moi], []), "")
	la("quá", ly(nam, gio=47), "Nhận thêm là 48 giờ tuần này, quá 47 giờ.")
	la("thiếu nửa giờ nghỉ là 48,5", ly(nam, m=dict(moi, nghi_giua=0)), "Nhận thêm là 48,5 giờ tuần này, quá 48 giờ.")
	la("Chủ Nhật trước, thứ Hai sau thuộc tuần khác", ly([_r("2026-12-06"), _r("2026-12-14")], gio=8), "")
	la("chính dòng đó không tự cản", ly([moi], gio=8), "")
	la("ca qua đêm đủ giờ", tl.phut_lam(_r("2026-12-09", "22:00", "06:00", 0)), 480)
	la("ca phát sinh không đoán giờ", tl.phut_lam(_r("2026-12-09", phat_sinh=1)), 0)


@ca("v953 luật nhường ca: chỉ ca Đã gửi, chưa bắt đầu, chưa chấm, không có đơn đang chờ")
def _nhuong():
	bg = datetime.datetime(2026, 12, 9, 5, 59)
	r = _r("2026-12-09", trang_thai=cc.DA_GUI)
	la("còn một phút", tl.ly_do_khong_nhuong(r, bg, False), "")
	dung("đúng giờ vào là hết", "đã bắt đầu" in tl.ly_do_khong_nhuong(r, bg + datetime.timedelta(minutes=1), False))
	dung("nháp", tl.ly_do_khong_nhuong(D(r, trang_thai=cc.NHAP), bg, False))
	dung("phát sinh", tl.ly_do_khong_nhuong(D(r, phat_sinh=1), bg, False))
	dung("đã chấm", "giờ chấm" in tl.ly_do_khong_nhuong(D(r, vao_luc="2026-12-09 05:50:00"), bg, False))
	dung("có đơn", "Huỷ đơn" in tl.ly_do_khong_nhuong(r, bg, True))


@ca("v953 cài đặt: mặc định tắt; bật theo bộ phận; màn cũ không gửi hai ô mới thì giữ giá trị đang lưu; tắt thật thì tắt; người phụ trách nhận tin lấy bộ phận trước, điểm làm sau")
def _cai():
	la("chưa khai", tl.cai_dat_bp({}, "BP1"), (False, 48))
	cu = {"bo_phan": {"BP1": {"phu_trach": ["a@example.com"], "toi_da": 1, "tu_lo": 1, "gio_tuan": 40}}}

	def luu(v):
		loi, r = cc.kiem_cai_dat({"bo_phan": {"BP1": v}}, cu)
		la("không lỗi", loi, "")
		return r["bo_phan"]["BP1"]["tu_lo"], r["bo_phan"]["BP1"]["gio_tuan"]
	la("màn cũ", luu({"phu_trach": [], "toi_da": 1}), (1, 40))
	la("tắt", luu({"tu_lo": 0, "gio_tuan": 40}), (0, 40))
	la("số ngoài 1 tới 48 về mặc định, không thành 0", (luu({"tu_lo": 1, "gio_tuan": 60})[1], luu({"tu_lo": 1, "gio_tuan": 0})[1]), (48, 48))
	la("đọc", tl.cai_dat_bp(cu, "BP1"), (True, 40))
	cd = dict(cu, diem=[{"ma": "d1", "phu_trach": "b@example.com"}])
	la("bộ phận trước", tl.phu_trach_cua(cd, {"bo_phan": "BP1", "diem": "d1"}), ["a@example.com"])
	la("rồi tới điểm", tl.phu_trach_cua(cd, {"bo_phan": "BP2", "diem": "d1"}), ["b@example.com"])


@ca("v953 cửa vào: bộ phận chưa bật thì không tự nhận, không nhường, không nhận nhường được; bật rồi thì đường đăng ký cũ bị chặn; nhận ca khoá bộ phận trước khi đếm chỗ")
def _cua():
	hs = D(name="H1", nhan_vien="E1", ho_ten="Người Một", bo_phan="BP1", loai_nv="", ten_bo_phan="Bộ Phận Một")
	cd = cc.lay_cai_dat({})
	cd.update({"dang_ky_ca": 1, "dang_ky_truoc_ngay": 1, "bo_phan": {}, "diem": [],
		"ca": [{"ma": "fs", "ten": "Full Sáng", "vao": "06:00", "ra": "14:30", "nghi_giua": 30, "cho_muon": 0, "cho_som": 0, "can_ra": 1, "he_so": 1, "so_nguoi": 1, "diem": [], "bo_phan": [], "hoat_dong": 1}]})
	nk = []

	def sql(q, *a, **k):
		nk.append(q)
		return [D(name="L1")] if "tab" + cc.DT_LICH in q and "bo_phan=%s" in q else []

	def loi(f, *a):
		try:
			f(*a)
		except cc.frappe.ValidationError as e:
			return str(e)
		return ""
	dong = D(_r("2026-12-09"), name="L2", nhan_vien="E2", ho_ten="Người Hai", bo_phan="BP1", diem="", trang_thai=cc.DA_GUI, nhuong_luc="2026-12-01 08:00:00")
	with patch.object(cc, "toi", lambda: hs), patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_hom_nay", lambda: cc.ngay("2026-12-01")), \
			patch.object(cc, "_bay_gio", lambda: datetime.datetime(2026, 12, 1, 9, 0)), patch.object(cc.frappe.db, "sql", sql), patch.object(tl, "_doc_khoa", lambda ma: dong):
		dung("nhận ca", "chưa mở" in loi(tl.nhan_ca, "2026-12-09", "fs|"))
		dung("nhường ca", "chưa mở" in loi(tl.nhuong_ca, "L2"))
		dung("nhận nhường", "cùng bộ phận" in loi(tl.nhan_nhuong, "L2"))
		cd["bo_phan"] = {"BP1": {"tu_lo": 1}}
		dung("đăng ký cũ", "Nhận ca" in loi(cc.dang_ky_gui, "2026-12-07", "[]"))
		k = cc.lua_chon_dang_ky(cd, "BP1")[0]["k"]
		la("quá hạn", loi(tl.nhan_ca, "2026-12-01", k), "Đã quá hạn nhận ca này.")
		nk.clear()
		la("đủ người", loi(tl.nhan_ca, "2026-12-09", k), "Ca này đã đủ người. Chọn ca khác.")
		with patch.object(cc, "_nghi_va_xin", lambda ds_ma: {m: {"nghi": "Phép năm"} for m in ds_ma}), patch.object(tl, "_lich_khoa", lambda *a: [_r("2026-12-09", ma="LX")]), patch.object(tl, "_nghi", lambda *a: {}):
			la("người duy nhất đã duyệt nghỉ thì ca còn chỗ (Codex #938)", loi(tl.nhan_ca, "2026-12-09", k), "Hôm đó bạn đã có ca.")
		dung("khoá bộ phận trước, đếm bằng phép đọc có khoá", "tabDepartment" in nk[0] and all("for update" in q for q in nk[:2]) and "tab" + cc.DT_LICH in nk[1])


@ca("v953 người đã duyệt nghỉ không tính là đứng ca (Codex #938): màn tự nhận hiện còn thiếu, bảng Xếp lịch gắn cờ nghỉ, giờ tuần không cộng ca nghỉ")
def _nghi_khong_dem():
	hs = D(name="H1", nhan_vien="E1", ho_ten="Người Một", bo_phan="BP1")
	cd = {"bo_phan": {"BP1": {"tu_lo": 1}}, "ca": [{"ma": "fs", "so_nguoi": 2, "nghi_giua": 30}]}
	ds = [D(_r("2026-12-09"), name=m, nhan_vien=n, ho_ten=n, bo_phan="BP1", ten_ca="Full Sáng", ca="fs", diem="", trang_thai=cc.DA_GUI, vao_luc=None, ra_luc=None) for m, n in (("L2", "E2"), ("L3", "E3"))]
	lc = [{"k": "fs|", "ca": "fs", "vao": "06:00", "ra": "14:30"}]
	with patch.object(cc, "dong_lich", lambda *a, **k: ds), patch.object(cc, "_bay_gio", lambda: datetime.datetime(2026, 12, 1, 9, 0)), \
			patch.object(cc, "_nghi_va_xin", lambda ds_ma: {"L2": {"nghi": "Phép năm"}, "L3": {"di_muon": 15}}):
		o = tl.cho_dang_ky(hs, cd, cc.ngay("2026-12-07"), lc, [], [], cc.ngay("2026-12-02"))["cho"]["2026-12-09#fs|"]
		la("cần hai, một người nghỉ, người đi muộn vẫn tính", (o["thieu"], o["ly_do"]), (1, ""))
		la("cờ nghỉ trên Xếp lịch", [cc._dong_xep(r, cc.ma_nghi(ds))["nghi_ca"] for r in ds], [1, 0])
		la("giờ tuần chỉ còn ca đi làm", tl.phut_tuan(tl._lich(["E2", "E3"], cc.ngay("2026-12-09"), cc.ngay("2026-12-09"))["E2"], "2026-12-09"), 0)


@ca("v953 màn Đăng ký ca và đường ghi tính giờ tuần như nhau (Codex #938): sáu ca 8 giờ, một ca đã duyệt nghỉ, thì giờ tuần còn 40; đủ 48 giờ vẫn nhận được ca Chủ Nhật (v1008)")
def _gio_man_va_ghi():
	hs = D(name="H1", nhan_vien="E1", ho_ten="Người Một", bo_phan="BP1", loai_nv="", ten_bo_phan="Bộ Phận Một")
	cd = cc.lay_cai_dat({})
	cd.update({"dang_ky_ca": 1, "dang_ky_truoc_ngay": 1, "bo_phan": {"BP1": {"tu_lo": 1, "gio_tuan": 48}}, "diem": [],
		"ca": [{"ma": "fs", "ten": "Full Sáng", "vao": "06:00", "ra": "14:30", "nghi_giua": 30, "so_nguoi": 1, "diem": [], "bo_phan": [], "hoat_dong": 1}]})
	ds = [D(_r("2026-12-%02d" % n), name="L%d" % n, nhan_vien="E1", ho_ten="Người Một", bo_phan="BP1", ten_ca="Full Sáng", ca="fs", diem="", trang_thai=cc.DA_GUI, nhuong_luc=None) for n in range(7, 13)]
	from vagabond import yeu_cau_ns as yc
	kq = []
	for nghi in ({}, {"L9": {"nghi": "Phép năm"}}):
		with patch.object(cc, "toi", lambda: hs), patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_hom_nay", lambda: cc.ngay("2026-12-01")), \
				patch.object(cc, "_bay_gio", lambda: datetime.datetime(2026, 12, 1, 9, 0)), patch.object(cc, "_dong_dk", lambda *a: []), patch.object(yc, "nghi_trong", lambda *a: {}), \
				patch.object(cc, "dong_lich", lambda *a, **k: ds), patch.object(cc, "_nghi_va_xin", lambda ds_ma, n=nghi: n), patch.object(cc.frappe.db, "sql", lambda q, *a, **k: ds if cc.DT_LICH in q else []):
			x = cc.dang_ky_xem("2026-12-07")
			o = next(v for k, v in x["cho"].items() if k.startswith("2026-12-13#"))
			ghi = tl.ly_do_khong_nhan(_r("2026-12-13"), tl._lich_khoa("E1", cc.ngay("2026-12-13")), [])
			kq.append((x["gio_tuan"], o["ly_do"], ghi))
	la("(giờ trên màn, lý do trên màn, lý do khi ghi)", kq, [("48", "", ""), ("40", "", "")])

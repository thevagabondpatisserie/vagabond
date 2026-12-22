"""Ca kiểm v823, v869: Ca phát sinh tính theo giờ tháng, ghi nhận ngay không chờ duyệt, nhật ký sửa giờ.

v869 (anh Việt 16/12/2026): bỏ chuẩn 8 tiếng mỗi ngày; ngày chỉ ghi giờ, tháng cộng giờ so chuẩn
(số ngày của tháng - 4) x 8, thiếu trừ theo tỉ lệ, dư không cộng.

Anh Việt chốt 15/12/2026: Ca phát sinh đủ chuẩn (mặc định 8 tiếng, tính từ giờ vào) là 1 công, thiếu
theo tỉ lệ, làm quá không cộng, không tính đi muộn, về sớm (trước đây máy lấy khung tới 23:59 nên 8,45
giờ chỉ được 0,55 công và bị về sớm 414 phút). Ca phát sinh tự chấm không cần duyệt. Quản lý sửa thẳng
giờ chấm công nhưng mỗi lần sửa thêm một dòng nhật ký, nhân viên được báo. Dữ liệu giả.
"""

import json

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import cham_cong as cc


def _cd(**k):
	cd = cc.lay_cai_dat({})
	cd.update(k)
	return cd


def _ps(vao, ra=None, **k):
	"""Dòng Ca phát sinh giả như _tao_phat_sinh dựng: giờ vào là giờ bấm, giờ ra tạm 23:59."""
	r = {"ngay": "2026-12-15", "gio_vao": vao, "gio_ra": "23:59", "nghi_giua": 0, "can_ra": 1, "he_so": 1,
		"loai_nv": "Toàn thời gian", "trang_thai": cc.DA_GUI, "phat_sinh": 1,
		"vao_luc": "2026-12-15 %s:00" % vao, "ra_luc": ("2026-12-15 %s:00" % ra) if ra else None}
	r.update(k)
	return r


TOI = "2026-12-15 23:30:00"


@ca("v869 Ca phát sinh ngày chỉ ghi giờ thực làm, không chuẩn 8 tiếng/ngày: làm quá không bị cắt, làm ít không bị ghi về sớm; công tạm = giờ / 8 (anh Việt 16/12/2026)")
def _ngay_chi_ghi_gio():
	t = cc.tinh_ca(_ps("08:38", "17:05"), _cd(), TOI)
	la("8,45 giờ, công tạm 1,056, không muộn, không sớm", (t["gio"], t["cong"], t["muon"], t["som"], t["ps"]), (8.45, 1.056, 0, 0, 1))
	la("chip ghi Ca phát sinh, màu xanh", (t["chu"], t["mau"]), ("Ca phát sinh", "g"))
	t = cc.tinh_ca(_ps("08:00", "18:00"), _cd(), TOI)
	la("10 tiếng giữ đủ 10 giờ (làm bù), không cắt ở 8", (t["gio"], t["cong"]), (10.0, 1.25))
	t = cc.tinh_ca(_ps("14:00", "17:00"), _cd(), TOI)
	la("về sớm: 3 giờ, không ghi về sớm", (t["gio"], t["cong"], t["som"], t["k"]), (3.0, 0.375, 0, "dung_gio"))
	t = cc.tinh_ca(_ps("08:00", "12:00", he_so=1.5), _cd(), TOI)
	la("hệ số 1,5", t["cong"], 0.75)
	t = cc.tinh_ca(_ps("08:00", "14:00"), _cd(gio_chuan_phat_sinh=6), TOI)
	la("Cài đặt 6 giờ một công: 6 giờ là 1 công", t["cong"], 1.0)
	t = cc.tinh_ca(_ps("08:00", "16:00", nghi_giua=30), _cd(), TOI)
	la("nghỉ giữa trừ vào giờ làm", (t["gio"], t["cong"]), (7.5, 0.938))


@ca("v869 chuẩn tháng Ca phát sinh = (số ngày của tháng - 4) x 8: 30 ngày 208, 31 ngày 216, tháng 2 192, năm nhuận 200; Cài đặt 6 giờ một công thì 31 ngày 162")
def _chuan_thang():
	la("tháng 11 (30 ngày)", (cc.chuan_thang_ps("2026-11", _cd())["ngay_cong"], cc.chuan_thang_ps("2026-11", _cd())["gio_thang"]), (26, 208))
	la("tháng 12 (31 ngày), nhận cả một ngày trong tháng", cc.chuan_thang_ps("2026-12-31", _cd())["gio_thang"], 216)
	la("tháng 2/2027 (28 ngày)", cc.chuan_thang_ps("2027-02", _cd())["gio_thang"], 192)
	la("tháng 2/2028 (nhuận 29 ngày)", cc.chuan_thang_ps("2028-02", _cd())["gio_thang"], 200)
	la("6 giờ một công", cc.chuan_thang_ps("2026-12", _cd(gio_chuan_phat_sinh=6))["gio_thang"], 162)


def _ps_ngay(ngay, vao, ra):
	return cc.tinh_ca(_ps(vao, ra, ngay=ngay, vao_luc="%s %s:00" % (ngay, vao), ra_luc="%s %s:00" % (ngay, ra)), _cd(), "2026-12-31 23:59:00")


@ca("v869 tổng tháng Ca phát sinh: về sớm ngày này làm bù ngày sau thì đủ; đủ chuẩn đủ công; thiếu trừ theo tỉ lệ; dư không cộng; ca có lịch tính như cũ và công phát sinh chỉ lấp phần còn lại")
def _tong_thang():
	chuan = cc.chuan_thang_ps("2026-11", _cd())
	bu = [_ps_ngay("2026-11-02", "08:00", "13:00"), _ps_ngay("2026-11-03", "08:00", "19:00")]
	t = cc.tong_hop(bu, chuan)
	la("5 giờ rồi 11 giờ: 16 giờ, 2 công, chỉ là Ca phát sinh, không về sớm", (t["gio_ps"], t["cong"], t["ve_som"]), (16.0, 2.0, 0))
	du = [_ps_ngay("2026-11-%02d" % d, "08:00", "16:00") for d in range(1, 27)]
	t = cc.tong_hop(du, chuan)
	la("26 ngày x 8 giờ = 208/208: đủ 26 công, không thiếu", (t["gio_ps"], t["can_ps_gio"], t["thieu_ps_gio"], t["cong"]), (208.0, 208.0, 0.0, 26.0))
	thieu = [_ps_ngay("2026-11-%02d" % d, "08:00", "16:00") for d in range(1, 21)]
	t = cc.tong_hop(thieu, chuan)
	la("160/208 giờ: 20 công, thiếu 48", (t["gio_ps"], t["thieu_ps_gio"], t["cong"]), (160.0, 48.0, 20.0))
	t = cc.tong_hop(du + [_ps_ngay("2026-11-28", "08:00", "18:00")], chuan)
	la("dư 10 giờ: vẫn 26 công, giờ ghi đủ 218", (t["gio_ps"], t["cong"], t["thieu_ps_gio"]), (218.0, 26.0, 0.0))
	lich = [{"k": "dung_gio", "muon": 0, "som": 0, "gio": 8, "cong": 1}] * 20
	t = cc.tong_hop(lich + du, chuan)
	la("20 ca lịch + 208 giờ phát sinh: tổng 26 công, phát sinh cần 48 giờ", (t["cong"], t["can_ps_gio"], t["thieu_ps_gio"]), (26.0, 48.0, 0.0))
	t = cc.tong_hop(lich + thieu[:4], chuan)
	la("20 ca lịch + 32 giờ phát sinh: 24 công, thiếu 16 giờ", (t["cong"], t["thieu_ps_gio"]), (24.0, 16.0))
	lich28 = [{"k": "dung_gio", "muon": 0, "som": 0, "gio": 8, "cong": 1}] * 28
	t = cc.tong_hop(lich28 + thieu[:1], chuan)
	la("ca lịch đã vượt chuẩn: ca lịch giữ nguyên 28 công, phát sinh không cộng", (t["cong"], t["can_ps_gio"]), (28.0, 0.0))
	t = cc.tong_hop(lich)
	dung("không có Ca phát sinh: không có ô giờ phát sinh", "gio_ps" not in t and t["cong"] == 20.0)
	le = [_ps_ngay("2026-11-%02d" % d, "08:00", "16:03") for d in range(1, 25)] + [_ps_ngay("2026-11-%02d" % d, "08:00", "15:24") for d in (25, 26)]
	t = cc.tong_hop(le, chuan)
	la("Codex #820: 24 ca 8,05 giờ + 2 ca 7,4 giờ = 208 giờ: đủ 26 công (cộng công chưa làm tròn từng ca)", (t["gio_ps"], t["thieu_ps_gio"], t["cong"]), (208.0, 0.0, 26.0))
	le2 = [_ps_ngay("2026-11-%02d" % d, "08:00", "16:02") for d in range(1, 25)] + [_ps_ngay("2026-11-%02d" % d, "08:00", "15:36") for d in (25, 26)]
	t = cc.tong_hop(le2, chuan)
	la("Codex #820 vòng 2: 24 ca 8 giờ 2 phút + 2 ca 7 giờ 36 phút = 208 giờ thực: đủ 208, thiếu 0, 26 công (cộng giờ chưa làm tròn từng ca)", (t["gio_ps"], t["thieu_ps_gio"], t["cong"], t["gio"]), (208.0, 0.0, 26.0, 208.0))
	la("từng ca vẫn hiện giờ làm tròn 2 số", le2[0]["gio"], 8.03)
	t = cc.tong_hop(bu)
	la("xem tuần (không chuẩn tháng): công tạm, không trần", (t["gio_ps"], t["cong"], "can_ps_gio" in t), (16.0, 2.0, False))


@ca("v823 Ca phát sinh chưa ra: đang làm tới hết hạn chấm ra (23:59 cộng phút ra muộn), không báo quên ra lúc tròn 8 tiếng; quá hạn là Quên chấm ra; không cần chấm ra thì tính 8 giờ (một công)")
def _chua_ra():
	la("10 tiếng sau giờ vào vẫn Đang làm", cc.tinh_ca(_ps("08:00"), _cd(), "2026-12-15 18:00:00")["k"], "dang_lam")
	la("qua nửa đêm cộng 60 phút: Quên chấm ra", cc.tinh_ca(_ps("08:00"), _cd(), "2026-12-16 01:05:00")["k"], "quen_ra")
	t = cc.tinh_ca(_ps("08:00", can_ra=0), _cd(), "2026-12-16 01:05:00")
	la("không cần chấm ra: 8 giờ, 1 công", (t["k"], t["gio"], t["cong"]), ("dung_gio", 8.0, 1.0))
	la("chỉ có giờ ra: Quên chấm vào", cc.tinh_ca(_ps("08:00", vao_luc=None, ra_luc="2026-12-15 16:00:00"), _cd(), TOI)["k"], "quen_vao")


@ca("v823 giờ quản lý sửa dùng để tính Ca phát sinh; Ca phát sinh chờ duyệt (tạo trước v823) chưa tính công; tổng tháng không đếm về sớm, đếm Ca phát sinh")
def _sua_va_tong():
	t = cc.tinh_ca(_ps("08:00", "12:00", sua_ra="2026-12-15 16:00:00"), _cd(), TOI)
	la("giờ ra sửa 16:00: 8 giờ, 1 công", (t["gio"], t["cong"]), (8.0, 1.0))
	t = cc.tinh_ca(_ps("08:00", "12:00", sua_ra="2026-12-15 16:00:00"), _cd(dung_gio_sua=0), TOI)
	la("tắt dùng giờ sửa: giờ máy 4 tiếng", t["cong"], 0.5)
	la("chờ duyệt: 0 công", cc.tinh_ca(_ps("08:00", "16:00", trang_thai=cc.CHO_DUYET), _cd(), TOI)["cong"], 0)
	t1 = dict(cc.tinh_ca(_ps("08:00", "16:00"), _cd(), TOI), phat_sinh_da_duyet=1)
	tong = cc.tong_hop([t1], cc.chuan_thang_ps("2026-12", _cd()))
	la("tổng: 1 công, 0 về sớm, 1 Ca phát sinh", (tong["cong"], tong["ve_som"], tong["phut_som"], tong["phat_sinh"]), (1.0, 0, 0, 1))
	la("cần xem: Có ca phát sinh, không phải Về sớm", cc.can_xem(tong)[0], "Có ca phát sinh")
	la("tệp xuất có cột giờ Ca phát sinh và giờ cần", [c for c, _k in cc.COT_XUAT][-5:-3], ["Giờ Ca phát sinh", "Giờ Ca phát sinh cần"])


@ca("v823 Cài đặt: chuẩn giờ Ca phát sinh mặc định 8, từ 1 tới 12, ô sai bị chặn; công tắc Tự duyệt ca phát sinh không còn (giá trị cũ bị bỏ qua)")
def _cai_dat():
	la("mặc định 8", cc.lay_cai_dat({})["gio_chuan_phat_sinh"], 8)
	la("lưu 6", cc.lay_cai_dat({"gio_chuan_phat_sinh": 6})["gio_chuan_phat_sinh"], 6)
	dung("0 bị chặn", "khoảng" in cc.kiem_cai_dat({"gio_chuan_phat_sinh": "0"}, {})[0])
	dung("13 bị chặn", "khoảng" in cc.kiem_cai_dat({"gio_chuan_phat_sinh": "13"}, {})[0])
	la("giá trị lạ trong khối cũ về mặc định", cc.lay_cai_dat({"gio_chuan_phat_sinh": 40})["gio_chuan_phat_sinh"], 8)
	dung("không còn công tắc tự duyệt", "tu_duyet_phat_sinh" not in cc.CONG_TAC and "tu_duyet_phat_sinh" not in cc.lay_cai_dat({"tu_duyet_phat_sinh": 0}))


@ca("v823 nhật ký sửa giờ: mỗi lần thêm một dòng, không đè; dòng sửa trước v823 giữ thành dòng đầu; giữ 60 dòng mới nhất; hiện mới nhất trước; ô hỏng không làm vỡ")
def _nhat_ky():
	r = {"vao_luc": "2026-12-15 08:38:00", "ra_luc": "2026-12-15 17:05:00", "sua_vao": None, "sua_ra": None}
	la("giờ đang dùng là giờ máy", cc.gio_dang_dung(r), ("08:38", "17:05"))
	la("giờ sửa thắng giờ máy", cc.gio_dang_dung(dict(r, sua_ra="2026-12-15 16:30:00")), ("08:38", "16:30"))
	m1 = cc.muc_nhat_ky("2026-12-15 17:20:11", "ql@example.com", "Quản Lý Thử", ("08:38", "17:05"), ("08:38", "16:30"), "Quên chấm: về 16:30")
	tho = cc.them_nhat_ky("", m1)
	m2 = cc.muc_nhat_ky("2026-12-15 18:00", "kt@example.com", "Kế Toán Thử", ("08:38", "16:30"), ("08:30", "16:30"), "Máy chấm lỗi")
	tho = cc.them_nhat_ky(tho, m2)
	ds = cc.doc_nhat_ky(tho)
	la("hai dòng, dòng đầu giữ nguyên", (len(ds), ds[0]["ly_do"], ds[0]["luc"]), (2, "Quên chấm: về 16:30", "2026-12-15 17:20"))
	la("hiện mới nhất trước", [x["ten"] for x in cc.nhat_ky_cho_man({"nhat_ky_sua": tho})], ["Kế Toán Thử", "Quản Lý Thử"])
	cu = {"ly_do_sua": "sửa trước bản 823", "nguoi_sua": "ql@example.com", "sua_vao": None, "sua_ra": "2026-12-14 16:00:00"}
	la("dòng sửa cũ hiện một dòng, không đoán giờ cũ", [(x["nguon"], x["ra_moi"], x["vao_cu"]) for x in cc.nhat_ky_cho_man(cu)], [("cu", "16:00", "")])
	moi = cc.them_nhat_ky(cc.nhat_ky_goc(cu), m1)
	la("sửa lần đầu sau v823 giữ dòng cũ", [x["nguon"] for x in cc.doc_nhat_ky(moi)], ["cu", "sua"])
	nhieu = ""
	for i in range(65):
		nhieu = cc.them_nhat_ky(nhieu, dict(m1, ly_do="lần %d" % i))
	ds = cc.doc_nhat_ky(nhieu)
	la("giữ 60 dòng mới nhất", (len(ds), ds[0]["ly_do"], ds[-1]["ly_do"]), (60, "lần 5", "lần 64"))
	la("ô hỏng", (cc.doc_nhat_ky("{không phải json"), cc.doc_nhat_ky(json.dumps({"a": 1}))), ([], []))
	la("chưa sửa lần nào", cc.nhat_ky_cho_man({}), [])


@ca("v823 tin báo nhân viên khi quản lý sửa giờ: ngày ca, giờ cũ thành giờ mới, lý do; chỉ nói ô đã đổi")
def _tin():
	td, than = cc.tin_sua_gio({"ngay": "2026-12-15", "ten_ca": "Ca phát sinh"}, ("08:38", "17:05"), ("08:38", "16:30"), "Quên chấm")
	la("tiêu đề", td, "Giờ chấm công của bạn vừa được sửa")
	la("nội dung", than, "Ca Ca phát sinh ngày 15/12: giờ ra 17:05 thành 16:30. Lý do: Quên chấm")
	dung("thêm giờ khi trống", "giờ vào trống thành 06:00" in cc.tin_sua_gio({"ngay": "2026-12-15", "ten_ca": "A"}, ("", ""), ("06:00", ""), "x")[1])

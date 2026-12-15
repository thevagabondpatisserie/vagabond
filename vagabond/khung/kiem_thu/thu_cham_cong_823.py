"""Ca kiểm v823: Ca phát sinh chuẩn 8 tiếng, ghi nhận ngay không chờ duyệt, nhật ký sửa giờ.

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


@ca("v823 Ca phát sinh: đủ 8 tiếng là 1 công, không về sớm (ca thật anh gửi: vào 08:38 ra 17:05 trước đây 0,55 công, về sớm 414 phút)")
def _du_chuan():
	t = cc.tinh_ca(_ps("08:38", "17:05"), _cd(), TOI)
	la("8 giờ, 1 công, không muộn, không sớm", (t["gio"], t["cong"], t["muon"], t["som"]), (8.0, 1.0, 0, 0))
	la("chip ghi Ca phát sinh, màu xanh", (t["chu"], t["mau"]), ("Ca phát sinh", "g"))
	t = cc.tinh_ca(_ps("06:54", "15:31"), _cd(), TOI)
	la("8 giờ 37 phút vẫn 1 công, làm quá không cộng", (t["gio"], t["cong"], t["som"]), (8.0, 1.0, 0))
	t = cc.tinh_ca(_ps("08:00", "15:59:59"[:5]), _cd(), TOI)
	la("thiếu 1 phút là chưa đủ, không làm tròn lên", t["cong"] < 1, True)


@ca("v823 Ca phát sinh thiếu chuẩn: công theo tỉ lệ; hệ số nhân vào; chuẩn đổi được ở Cài đặt (6 tiếng)")
def _thieu_chuan():
	t = cc.tinh_ca(_ps("14:11", "17:08"), _cd(), TOI)
	la("2,95 giờ là 0,369 công (trước đây 0,301)", (t["gio"], t["cong"], t["som"]), (2.95, 0.369, 0))
	t = cc.tinh_ca(_ps("08:00", "12:00", he_so=1.5), _cd(), TOI)
	la("hệ số 1,5", t["cong"], 0.75)
	t = cc.tinh_ca(_ps("08:00", "14:00"), _cd(gio_chuan_phat_sinh=6), TOI)
	la("chuẩn 6 tiếng: làm 6 tiếng là 1 công", t["cong"], 1.0)
	t = cc.tinh_ca(_ps("08:00", "16:00", nghi_giua=30), _cd(), TOI)
	la("nghỉ giữa trừ cả giờ làm lẫn chuẩn", (t["gio"], t["cong"]), (7.5, 1.0))


@ca("v823 Ca phát sinh chưa ra: đang làm tới hết hạn chấm ra (23:59 cộng phút ra muộn), không báo quên ra lúc tròn 8 tiếng; quá hạn là Quên chấm ra; không cần chấm ra thì tính đủ chuẩn")
def _chua_ra():
	la("10 tiếng sau giờ vào vẫn Đang làm", cc.tinh_ca(_ps("08:00"), _cd(), "2026-12-15 18:00:00")["k"], "dang_lam")
	la("qua nửa đêm cộng 60 phút: Quên chấm ra", cc.tinh_ca(_ps("08:00"), _cd(), "2026-12-16 01:05:00")["k"], "quen_ra")
	t = cc.tinh_ca(_ps("08:00", can_ra=0), _cd(), "2026-12-16 01:05:00")
	la("không cần chấm ra: đủ chuẩn", (t["k"], t["cong"]), ("dung_gio", 1.0))
	la("chỉ có giờ ra: Quên chấm vào", cc.tinh_ca(_ps("08:00", vao_luc=None, ra_luc="2026-12-15 16:00:00"), _cd(), TOI)["k"], "quen_vao")


@ca("v823 giờ quản lý sửa dùng để tính Ca phát sinh; Ca phát sinh chờ duyệt (tạo trước v823) chưa tính công; tổng tháng không đếm về sớm, đếm Ca phát sinh")
def _sua_va_tong():
	t = cc.tinh_ca(_ps("08:00", "12:00", sua_ra="2026-12-15 16:00:00"), _cd(), TOI)
	la("giờ ra sửa 16:00: 1 công", t["cong"], 1.0)
	t = cc.tinh_ca(_ps("08:00", "12:00", sua_ra="2026-12-15 16:00:00"), _cd(dung_gio_sua=0), TOI)
	la("tắt dùng giờ sửa: giờ máy 4 tiếng", t["cong"], 0.5)
	la("chờ duyệt: 0 công", cc.tinh_ca(_ps("08:00", "16:00", trang_thai=cc.CHO_DUYET), _cd(), TOI)["cong"], 0)
	t1 = dict(cc.tinh_ca(_ps("08:38", "17:05"), _cd(), TOI), phat_sinh_da_duyet=1)
	tong = cc.tong_hop([t1])
	la("tổng: 1 công, 0 về sớm, 1 Ca phát sinh", (tong["cong"], tong["ve_som"], tong["phut_som"], tong["phat_sinh"]), (1.0, 0, 0, 1))
	la("cần xem: Có ca phát sinh, không phải Về sớm", cc.can_xem(tong)[0], "Có ca phát sinh")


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

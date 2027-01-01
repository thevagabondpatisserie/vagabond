"""Ca kiểm v712: Nhân sự bổ sung (anh Việt chốt 03/12/2026, docs/nhan-su mục 10).

Đổi tên ô Duyệt, gom Cài đặt nhân sự, Xuất Excel, mẫu lịch, Báo cáo nhân sự, phép còn, nhắc quên
chấm công. Tầng này chốt phép thuần và hành vi app (node); phần chạm ERPNext thật (xếp theo mẫu
không tạo ca trùng, nhắc một lần, tệp theo phạm vi) ở khung/kiem_that/thu_nhan_su_them_712.py.
Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import bao_cao_ns as bc
from vagabond import cham_cong as cc
from vagabond import yeu_cau_ns as yc

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _doc(*duong):
	with open(os.path.join(GOI, *duong), encoding="utf-8") as f:
		return f.read()


def _r(**k):
	r = {"ngay": "2026-12-01", "gio_vao": "06:00", "gio_ra": "14:30", "can_ra": 1, "trang_thai": cc.DA_GUI, "phat_sinh": 0,
		"ca": "sang", "nhan_vien": "NV1"}
	r.update(k)
	return r


@ca("v712 mẫu lịch (thuần): mẫu chỉ nhớ thứ, ca, người của dòng Nháp và Đã gửi; bỏ ca phát sinh, dòng huỷ, đăng ký; áp vào tuần khác ra đúng ngày; tên trống, tên dài, tuần rỗng bị chặn")
def _mau_thuan():
	tuan = "2026-11-30"
	dong = [_r(ngay="2026-11-30"), _r(ngay="2026-12-02", ca="toi", nhan_vien="NV2", trang_thai=cc.NHAP),
		_r(ngay="2026-12-06", nhan_vien="NV3"), _r(ngay="2026-12-01", phat_sinh=1), _r(ngay="2026-12-01", nhan_vien="NV4", trang_thai=cc.HUY),
		_r(ngay="2026-12-01", nhan_vien="NV5", trang_thai=cc.DANG_KY), _r(ngay="2026-11-30"), _r(ngay="2026-12-07", nhan_vien="NV6")]
	loi, mau = cc.lam_mau("  Tuần   thường ", dong, tuan)
	la("không lỗi", loi, "")
	la("tên gọn khoảng trắng", mau["ten"], "Tuần thường")
	la("ba dòng, không trùng, không lấy ngày ngoài tuần", mau["dong"], [[0, "sang", "NV1"], [2, "toi", "NV2"], [6, "sang", "NV3"]])
	la("áp sang tuần 14/12", cc.dong_tu_mau(mau, "2026-12-14"), [(datetime.date(2026, 12, 14), "sang", "NV1"),
		(datetime.date(2026, 12, 16), "toi", "NV2"), (datetime.date(2026, 12, 20), "sang", "NV3")])
	dung("tên trống", cc.lam_mau("  ", dong, tuan)[0])
	dung("tên quá dài", cc.lam_mau("x" * 41, dong, tuan)[0])
	dung("tuần chưa có ca", "chưa có ca" in cc.lam_mau("Tuần lễ", [_r(ngay="2026-12-01", phat_sinh=1)], tuan)[0])
	la("mẫu hỏng không làm đổ", cc.dong_tu_mau({"dong": [["x", "sang", "NV1"], [9, "sang", "NV1"], [1], None, [1, "", "NV1"]]}, tuan), [])


@ca("v712 mẫu lịch theo từng điểm làm và bộ phận (anh Việt chọn 3A): trùng tên cùng phạm vi thì THAY, khác phạm vi thì đứng riêng; quá 12 mẫu một phạm vi bị chặn nhưng thay trùng tên vẫn được; màn chỉ thấy mẫu của đúng phạm vi")
def _mau_pham_vi():
	m = {"ten": "Tuần thường", "dong": [[0, "sang", "NV1"]], "ma": "m1", "luu_luc": "2026-12-03 10:00:00"}
	loi, ds, thay = cc.them_mau([], m, "tcv", "BEP")
	la("thêm mới", (loi, len(ds), thay), ("", 1, 0))
	loi, ds, thay = cc.them_mau(ds, dict(m, ma="m2", ten="tuần THƯỜNG", dong=[[1, "toi", "NV2"]]), "tcv", "BEP")
	la("trùng tên (không kể hoa thường): thay, giữ mã cũ", (loi, len(ds), thay, ds[0]["ma"], ds[0]["dong"]), ("", 1, 1, "m1", [[1, "toi", "NV2"]]))
	loi, ds, thay = cc.them_mau(ds, dict(m, ma="m3"), "tcv", "QUAY")
	loi, ds, thay = cc.them_mau(ds, dict(m, ma="m4"), "nvt", "BEP")
	la("khác bộ phận, khác điểm: ba mẫu riêng", (len(ds), thay), (3, 0))
	la("màn Bếp ở điểm một chỉ thấy mẫu của mình", [(x["ma"], x["so_ca"], x["ngay_luu"]) for x in cc.mau_cho_man(ds, "tcv", "BEP")], [("m1", 1, "2026-12-03")])
	la("phạm vi chưa có mẫu", cc.mau_cho_man(ds, "tcv", "KHO"), [])
	day = []
	for i in range(cc.MAU_TOI_DA):
		_l, day, _t = cc.them_mau(day, dict(m, ma="d%d" % i, ten="Mẫu %d" % i), "tcv", "BEP")
	la("đủ 12 mẫu", len(day), 12)
	dung("mẫu thứ 13 bị chặn", "12 mẫu" in cc.them_mau(day, dict(m, ma="d13", ten="Mẫu mới"), "tcv", "BEP")[0])
	la("đủ 12 vẫn thay được mẫu trùng tên", cc.them_mau(day, dict(m, ma="dx", ten="Mẫu 3"), "tcv", "BEP")[2], 1)
	la("đủ 12 ở Bếp không chặn Quầy", cc.them_mau(day, dict(m, ma="q1"), "tcv", "QUAY")[0], "")
	la("dòng rác trong kho mẫu bị bỏ", len(cc.them_mau([None, "x", {"ten": "thiếu mã"}], dict(m), "tcv", "BEP")[1]), 1)


def _co_get_url():
	import sys
	# Bản Frappe giả chung chưa có get_url khi chạy lẻ tệp này (cùng cách thu_tin_zalo_604).
	if not hasattr(sys.modules["frappe"].utils, "get_url"):
		sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"


@ca("v712 nhắc quên chấm công (thuần): mặc định TẮT; chỉ nhắc sau số phút chờ và trong khoảng nhắc; mỗi đầu một lần; không nhắc người được duyệt nghỉ, ca nháp, ca phát sinh; giờ quản lý đã sửa tính là đã chấm; ca qua đêm đúng mốc")
def _nhac_thuan():
	tat = cc.lay_cai_dat({})
	la("mặc định tắt, chờ 15 phút", (tat["nhac_quen_cham"], tat["nhac_sau_phut"]), (0, 15))
	la("tắt thì không nhắc", cc.can_nhac(_r(), tat, "2026-12-01 06:20:00"), [])
	cd = cc.lay_cai_dat({"nhac_quen_cham": 1, "nhac_sau_phut": 15})
	la("0 là 0 chứ không thành mặc định", cc.lay_cai_dat({"nhac_quen_cham": 0})["nhac_quen_cham"], 0)
	la("06:14 chưa tới giờ nhắc", cc.can_nhac(_r(), cd, "2026-12-01 06:14:00"), [])
	la("06:15 nhắc vào", cc.can_nhac(_r(), cd, "2026-12-01 06:15:00"), ["vao"])
	la("07:14 còn nhắc", cc.can_nhac(_r(), cd, "2026-12-01 07:14:00"), ["vao"])
	la("07:15 quá muộn, thôi", cc.can_nhac(_r(), cd, "2026-12-01 07:15:00"), [])
	la("đã nhắc vào thì không nhắc lại", cc.can_nhac(_r(nhac_vao=1), cd, "2026-12-01 06:20:00"), [])
	la("đã chấm vào", cc.can_nhac(_r(vao_luc="2026-12-01 06:01:00"), cd, "2026-12-01 06:20:00"), [])
	la("quản lý đã sửa giờ vào", cc.can_nhac(_r(sua_vao="2026-12-01 06:00:00"), cd, "2026-12-01 06:20:00"), [])
	la("đã duyệt nghỉ ca này", cc.can_nhac(_r(), cd, "2026-12-01 06:20:00", nghi="Phép năm"), [])
	la("ca nháp", cc.can_nhac(_r(trang_thai=cc.NHAP), cd, "2026-12-01 06:20:00"), [])
	la("ca phát sinh", cc.can_nhac(_r(phat_sinh=1), cd, "2026-12-01 06:20:00"), [])
	vao = _r(vao_luc="2026-12-01 06:01:00")
	la("14:44 chưa nhắc ra", cc.can_nhac(vao, cd, "2026-12-01 14:44:00"), [])
	la("14:45 nhắc ra", cc.can_nhac(vao, cd, "2026-12-01 14:45:00"), ["ra"])
	la("15:30 còn nhắc (hết cửa sổ chấm ra 60 phút)", cc.can_nhac(vao, cd, "2026-12-01 15:30:00"), ["ra"])
	la("15:31 quá cửa sổ chấm ra, thôi", cc.can_nhac(vao, cd, "2026-12-01 15:31:00"), [])
	la("đã nhắc ra", cc.can_nhac(dict(vao, nhac_ra=1), cd, "2026-12-01 14:50:00"), [])
	la("đã chấm ra", cc.can_nhac(dict(vao, ra_luc="2026-12-01 14:31:00"), cd, "2026-12-01 14:50:00"), [])
	la("ca không cần chấm ra", cc.can_nhac(dict(vao, can_ra=0), cd, "2026-12-01 14:50:00"), [])
	la("chưa vào thì hết ca không nhắc ra (bảng công đã báo Chưa chấm)", cc.can_nhac(_r(), cd, "2026-12-01 14:50:00"), [])
	dem = _r(gio_vao="22:00", gio_ra="06:00", vao_luc="2026-12-01 22:00:00")
	la("ca qua đêm: nhắc ra sáng hôm sau", cc.can_nhac(dem, cd, "2026-12-02 06:20:00"), ["ra"])
	la("ca qua đêm: tối cùng ngày chưa nhắc ra", cc.can_nhac(dem, cd, "2026-12-01 23:00:00"), [])
	# Tin đã soạn bị giữ qua giờ im: trước khi gửi hỏi lại; bấm nút không còn làm đúng việc đó thì bỏ.
	def con(dau, r, gio):
		return cc.con_can_nhac(dau, r, [r], cd, gio)

	la("còn chưa vào, ca chưa hết: vẫn gửi", con("vao", _r(nhac_vao=1), "2026-12-01 08:00:00"), True)
	la("đã chấm vào trong lúc chờ: bỏ", con("vao", _r(vao_luc="2026-12-01 06:40:00"), "2026-12-01 08:00:00"), False)
	la("quản lý đã sửa giờ vào trong lúc chờ: bỏ", con("vao", _r(sua_vao="2026-12-01 06:00:00"), "2026-12-01 08:00:00"), False)
	la("ca đã hết: bỏ tin nhắc vào", con("vao", _r(), "2026-12-01 14:31:00"), False)
	la("ca bị huỷ khỏi lịch: bỏ", con("vao", _r(trang_thai=cc.HUY), "2026-12-01 08:00:00"), False)
	la("chưa chấm ra, còn trong cửa sổ chấm ra (60 phút sau hết ca): vẫn gửi", con("ra", vao, "2026-12-01 15:29:00"), True)
	la("quá cửa sổ chấm ra (bấm nút sẽ thành Ca phát sinh): bỏ", con("ra", vao, "2026-12-01 15:31:00"), False)
	la("đã chấm ra: bỏ", con("ra", dict(vao, ra_luc="2026-12-01 15:00:00"), "2026-12-01 15:10:00"), False)
	_co_get_url()
	from vagabond import kenh_zalo as kz
	la("kênh Zalo hỏi lại đúng hàm", kz.DIEU_KIEN.get("quen_cham"), "vagabond.cham_cong.con_quen_cham")
	loi, _m = cc.kiem_cai_dat({"nhac_sau_phut": 3}, {})
	dung("số phút chờ dưới 5 bị chặn", loi)
	la("lưu được 30 phút và công tắc", cc.kiem_cai_dat({"nhac_sau_phut": "30", "nhac_quen_cham": 1}, {})[1], {"nhac_sau_phut": 30, "nhac_quen_cham": 1})


@ca("v712 Codex #649 ca nối tiếp: nhắc quên chấm dùng ĐÚNG luật của nút Chấm công (một nguồn chon_ca_cham). Hai ca liền nhau: ở điểm nối không nhắc gì, hết ca sau chưa chấm ra thì nhắc ra ca sau. Ba ca liền: chỉ nối thêm một ca như đường chấm, ca thứ ba nhắc vào. Mọi tin nhắc đều đối chiếu được: bấm nút lúc đó làm đúng việc đó cho đúng ca đó")
def _nhac_noi_tiep():
	cd = cc.lay_cai_dat({"nhac_quen_cham": 1, "nhac_sau_phut": 15})
	c1 = _r(name="L1", vao_luc="2026-12-01 06:00:00")
	c2 = _r(name="L2", gio_vao="14:30", gio_ra="21:00", ca="toi")
	c3 = _r(name="L3", gio_vao="21:00", gio_ra="23:00", ca="dem")

	def nhac(ds, gio, cd_=cd, nghi=None):
		kq = cc.nhac_theo_nut(ds, cd_, gio, nghi)
		# Đối chiếu đường chấm thật: bấm nút lúc này phải ghi đúng việc và đúng ca mà tin nhắc nói.
		for r, dau in kq:
			viec, x, x2 = cc.chon_ca_cham([y for y in ds if not (nghi or {}).get(y["name"])], gio, cd_)
			la("bấm nút lúc %s" % gio[11:16], (viec, (x2 or x)["name"]), (dau, r["name"]))
		return [(r["name"], dau) for r, dau in kq]

	la("14:50 điểm nối: không nhắc gì", nhac([c1, c2], "2026-12-01 14:50:00"), [])
	la("21:14 chưa tới giờ nhắc ra ca sau", nhac([c1, c2], "2026-12-01 21:14:00"), [])
	la("21:20 hết ca sau chưa chấm ra: nhắc ra ca sau", nhac([c2, c1], "2026-12-01 21:20:00"), [("L2", "ra")])
	xong = [dict(c1, ra_luc="2026-12-01 14:30:00"), dict(c2, vao_luc="2026-12-01 14:30:00", ra_luc="2026-12-01 21:02:00")]
	la("đã chấm ra cuối ca sau (hệ thống tự đóng ca đầu): không nhắc", nhac(xong, "2026-12-01 21:20:00"), [])
	chua = [_r(name="L1"), c2]
	la("không vào ca đầu: 06:20 nhắc vào ca đầu", nhac(chua, "2026-12-01 06:20:00"), [("L1", "vao")])
	la("không vào ca đầu: 14:50 vẫn nhắc vào ca sau", nhac(chua, "2026-12-01 14:50:00"), [("L2", "vao")])
	tat = cc.lay_cai_dat({"nhac_quen_cham": 1, "nhac_sau_phut": 15, "noi_tiep": 0})
	la("tắt nối tiếp, 14:50: nút đang chờ chấm ra ca đầu", nhac([c1, c2], "2026-12-01 14:50:00", tat), [("L1", "ra")])
	la("tắt nối tiếp, 15:35 (hết cửa sổ ra ca đầu): nút chờ vào ca sau", nhac([c1, c2], "2026-12-01 15:35:00", tat), [("L2", "vao")])
	la("ca sau đã duyệt nghỉ: nhắc ra ca đầu", nhac([c1, c2], "2026-12-01 14:50:00", cd, {"L2": "Phép năm"}), [("L1", "ra")])
	la("hai ca cách nhau một giờ: nhắc ra ca đầu như thường", nhac([c1, dict(c2, gio_vao="15:30")], "2026-12-01 14:50:00"), [("L1", "ra")])
	la("ca sau bị huỷ khỏi lịch: nhắc ra ca đầu", nhac([c1, dict(c2, trang_thai=cc.HUY)], "2026-12-01 14:50:00"), [("L1", "ra")])
	# Ba ca liền, chỉ chấm vào ca đầu (Codex vòng 3): đường chấm chỉ nối thêm MỘT ca.
	ba = [c1, c2, c3]
	la("ba ca, 21:20: nhắc ra ca thứ hai (bấm nút đóng ca đầu, ghi ra cho ca hai)", nhac(ba, "2026-12-01 21:20:00"), [("L2", "ra")])
	la("ba ca, 22:05 (hết cửa sổ ra ca hai): nút chờ vào ca ba, nhắc vào ca ba", nhac(ba, "2026-12-01 22:05:00"), [("L3", "vao")])
	la("ba ca, 23:20: không nhắc ra ca ba (bấm nút sẽ thành Ca phát sinh)", nhac(ba, "2026-12-01 23:20:00"), [])
	la("ba ca, đã nhắc ra ca hai rồi: 21:25 không nhắc lại", nhac([c1, dict(c2, nhac_ra=1), c3], "2026-12-01 21:25:00"), [])
	la("can_nhac của một dòng nhận cả lịch của người đó", (cc.can_nhac(c1, cd, "2026-12-01 14:50:00", dong=[c1, c2]),
		cc.can_nhac(c2, cd, "2026-12-01 21:20:00", dong=[c1, c2])), ([], ["ra"]))
	# Tin bị giữ qua giờ im dùng cùng luật.
	la("tin nhắc ra ca sau của người làm nối: 21:30 còn gửi", cc.con_can_nhac("ra", c2, [c1, c2], cd, "2026-12-01 21:30:00"), True)
	la("tin nhắc ra ca đầu khi nút đã chuyển sang ca sau: bỏ", cc.con_can_nhac("ra", c1, [c1, c2], cd, "2026-12-01 15:00:00"), False)
	la("tin nhắc vào ca sau khi nút đang chờ chấm ra ca nối: bỏ", cc.con_can_nhac("vao", c2, [c1, c2], cd, "2026-12-01 15:00:00"), False)
	la("tin nhắc ra ca hai, quá 22:00: bỏ", cc.con_can_nhac("ra", c2, ba, cd, "2026-12-01 22:05:00"), False)
	py = _doc("cham_cong.py")
	la("chỉ một chỗ gọi luật chọn ca cho phần nhắc (viec_cua_nut)", py.count("chon_ca_cham(ds, bay_gio, cd)"), 1)


@ca("v712 tin nhắc quên chấm: một tin cho cả nhóm cùng ca và cùng đầu, có số người, tên ca, giờ, tên từng người kèm bộ phận, việc cần làm; hơn 20 người thì gộp phần còn lại; tin có trong danh mục Tin nhận của nhóm Zalo và trùng bản trên Cài đặt")
def _tin_nhac():
	ds = [{"ho_ten": "Nhân Viên Mẫu %d" % i, "ten_bo_phan": "Bếp", "ten_ca": "Ca sáng", "gio_vao": "06:00", "gio_ra": "14:30"} for i in range(3)]
	td, dong = cc.soan_nhac("vao", ds)
	la("tiêu đề vào", td, "3 người chưa chấm vào Ca sáng (vào ca 06:00)")
	la("dòng", dong[:3], ["Nhân Viên Mẫu 0 · Bếp", "Nhân Viên Mẫu 1 · Bếp", "Nhân Viên Mẫu 2 · Bếp"])
	dung("có việc cần làm", "sẽ hỏi giờ" in dong[-1])
	la("tiêu đề ra", cc.soan_nhac("ra", ds[:1])[0], "1 người chưa chấm ra Ca sáng (hết ca 14:30)")
	nhieu = [dict(ds[0], ho_ten="Người %d" % i) for i in range(25)]
	la("25 người: 20 dòng tên, một dòng gộp, một dòng việc", (len(cc.soan_nhac("vao", nhieu)[1]), cc.soan_nhac("vao", nhieu)[1][20]), (22, "và 5 người nữa"))
	_co_get_url()
	from vagabond import kenh_zalo
	t = kenh_zalo.TIN["ns_quen_cham"]
	la("danh mục tin", (t[0], t[1], t[3], t[4]), ("Nhân sự", "Nhắc quên chấm công", "viec", "tuyen_dung"))
	js = _doc("public", "js", "cai_dat_loi_chung.js")
	dung("bản trên Cài đặt trùng từng chữ", "ns_quen_cham: ['Nhân sự', '%s', '%s']" % (t[1], t[2]) in js)
	dung("việc nền chạy 5 phút một lần", '"*/5 * * * *", []).append("vagabond.cham_cong.nhac_quen_cham")' in _doc("hooks.py"))


@ca("v712 phép còn: chỉ trừ ngày ĐÃ DUYỆT, ngày chờ duyệt đứng riêng; hết phép năm hoặc vượt mức tháng thì KHÔNG cho nộp (anh Việt chốt 03/12 chiều), hai công tắc trong Cài đặt mặc định bật, tắt thì vẫn gửi và người duyệt thấy câu vượt mức; không giới hạn thì không chặn; 0 là tắt; một nguồn phep_loai")
def _phep():
	ln = {"ma": "pn", "ngay_nam": 12, "toi_da_thang": 3}
	p = yc.con_phep(ln, 10, 1, 4)
	la("còn 2 ngày năm, 2 ngày tháng, chờ 4 ngày không trừ", (p["con_nam"], p["con_thang"], p["cho_duyet"]), (2, 2, 4))
	la("dòng cho người duyệt", yc.chu_phep(p), "còn 2/12 ngày trong năm, đang chờ duyệt 4 ngày")
	la("không chờ thì không nhắc", yc.chu_phep(yc.con_phep(ln, 10, 1)), "còn 2/12 ngày trong năm")
	la("xin 3 ngày khi còn 2", yc.canh_bao_phep(p, 3), "Xin 3 ngày, loại nghỉ này chỉ còn 2 ngày trong năm.")
	la("xin 2 ngày khi còn 2: không cảnh báo", yc.canh_bao_phep(p, 2), "")
	la("hết phép năm", yc.canh_bao_phep(yc.con_phep(ln, 14, 0), 1), "Xin 1 ngày, loại nghỉ này chỉ còn 0 ngày trong năm.")
	la("vượt mức tháng", yc.canh_bao_phep(yc.con_phep(ln, 2, 3), 1), "Xin 1 ngày, loại nghỉ này chỉ còn 0 ngày trong tháng.")
	tu_do = yc.con_phep({"ma": "kl", "ngay_nam": None, "toi_da_thang": None}, 40, 9, 2)
	la("không giới hạn: không dòng, không cảnh báo", (yc.chu_phep(tu_do), yc.canh_bao_phep(tu_do, 30)), ("", ""))
	cd = cc.lay_cai_dat({})
	la("mặc định hai công tắc bật", (cd["chan_het_phep"], cd["chan_vuot_thang"]), (1, 1))
	xin = {"ly_do": "việc nhà", "loai_nghi": "pn", "tu_ngay": "2026-12-10", "den_ngay": "2026-12-12"}
	mot = dict(xin, den_ngay="2026-12-10")

	def gui(cd_, phep_, du=xin):
		return yc.kiem_gui("nghi", du, None, cd_, 0, "2026-12-03 09:00", phep_)

	la("hết phép năm: không cho nộp", gui(cd, yc.con_phep(ln, 12, 0)), "Đã hết phép năm của loại nghỉ này. Chọn loại nghỉ khác.")
	la("còn 2 ngày xin 3 ngày: không cho nộp", gui(cd, yc.con_phep(ln, 10, 0)), "Loại nghỉ này còn 2 ngày trong năm, xin 3 ngày. Chọn loại nghỉ khác.")
	la("còn 2 ngày xin 1 ngày: được", gui(cd, yc.con_phep(ln, 10, 0), mot), "")
	la("vượt mức tháng: không cho nộp", gui(cd, yc.con_phep(ln, 0, 3), mot), "Loại nghỉ này còn 0 ngày trong tháng, xin 1 ngày.")
	la("ngày đang chờ duyệt không làm chặn sớm", gui(cd, yc.con_phep(ln, 10, 0, 5), mot), "")
	tat_nam = cc.lay_cai_dat({"chan_het_phep": 0})
	la("tắt chặn năm: hết phép vẫn gửi", gui(tat_nam, yc.con_phep(ln, 12, 0), mot), "")
	la("tắt chặn năm, vẫn chặn tháng", dung_chu(gui(tat_nam, yc.con_phep(ln, 12, 3), mot)), "tháng")
	tat_thang = cc.lay_cai_dat({"chan_vuot_thang": 0})
	la("tắt chặn tháng: vượt tháng vẫn gửi", gui(tat_thang, yc.con_phep(ln, 0, 3), mot), "")
	la("tắt chặn tháng, vẫn chặn năm", dung_chu(gui(tat_thang, yc.con_phep(ln, 12, 3), mot)), "năm")
	la("lưu công tắc: 0 là 0", cc.kiem_cai_dat({"chan_het_phep": 0, "chan_vuot_thang": 0}, {})[1], {"chan_het_phep": 0, "chan_vuot_thang": 0})
	la("không giới hạn thì không chặn", gui(cd, tu_do), "")
	py = _doc("yeu_cau_ns.py")
	la("màn gửi, kiểm lúc gửi và màn duyệt cùng gọi phep_loai", py.count("phep_loai("), 4)
	la("không còn chỗ nào tự tính số còn", py.count("_da_nghi("), 5)  # v944: thêm một chỗ đếm ngày chờ duyệt của cách cộng mỗi tháng, vẫn trong phep_loai
	dung("Cài đặt có hai công tắc và lưu cả hai", all(x in _doc("public", "js", "bep", "91-cai-dat-cham-cong.js") for x in (
		"cdcBat('chan_het_phep'", "cdcBat('chan_vuot_thang'", "chan_het_phep: st.chan_het_phep", "chan_vuot_thang: st.chan_vuot_thang")))


def dung_chu(loi):
	"""Rút loi chặn về 'năm', 'tháng' hoặc '' để ca đọc gọn."""
	return "năm" if "trong năm" in loi or "phép năm" in loi else ("tháng" if "trong tháng" in loi else "")


def _nv(bp, nhom="chinh_thuc", vao="2025-01-01", het="", ten="Người Mẫu"):
	return {"bo_phan": bp, "ten_bo_phan": {"BEP": "Bếp", "QUAY": "Quầy"}.get(bp, ""), "nhom": nhom, "ngay_vao": vao, "het_thu_viec": het,
		"ho_ten": ten, "chu": "", "mau": "g"}


def _t(k, muon=0, gio=8.0):
	return {"k": k, "muon": muon, "som": 0, "gio": gio, "cong": 1}


@ca("v712 báo cáo nhân sự (thuần): quân số không tính người đã nghỉ; người mới và nghỉ việc đúng tháng (kể cả 01 và ngày cuối tháng, 28/02); giờ công, đi muộn, phép cộng theo bộ phận; nhãn bộ phận; thử việc trong 30 ngày và quá hạn; tổng khớp từng dòng")
def _bao_cao():
	d0, d1, hn = datetime.date(2026, 12, 1), datetime.date(2026, 12, 31), datetime.date(2026, 12, 3)
	nv = [_nv("BEP"), _nv("BEP", vao="2026-12-01"), _nv("BEP", vao="2026-11-30"), _nv("BEP", "nghi"), _nv("QUAY", vao="2026-12-31"),
		_nv("QUAY", "thu_viec", vao="2026-11-01", het="2026-12-20", ten="Thử Việc Một"), _nv("QUAY", "thu_viec", het="2026-12-01", ten="Thử Việc Hai"),
		_nv("QUAY", "thu_viec", het="2027-02-01", ten="Thử Việc Xa"), _nv("")]
	nghi = [{"bo_phan": "BEP", "ngay": "2026-12-31"}, {"bo_phan": "BEP", "ngay": "2026-11-30"}, {"bo_phan": "KHO", "ngay": "2026-12-01"}]
	ca_tinh = [("BEP", _t("du")), ("BEP", _t("quen_ra", gio=0)), ("QUAY", _t("di_muon", 10)), ("QUAY", _t("du")), ("QUAY", _t("sap_toi"))]
	kq = bc.tinh_bao_cao(nv, nghi, ca_tinh, [("BEP", 2), ("BEP", 1), ("QUAY", 0)], d0, d1, hn, {"KHO": "Kho"})
	theo = {x["ma"]: x for x in kq["bo_phan"]}
	la("Bếp", [theo["BEP"][k] for k in ("quan_so", "moi", "nghi", "gio_cong", "di_muon", "phep", "chu", "mau")], [3, 1, 1, 8.0, 0, 3, "Cần sửa công", "r"])
	la("Quầy", [theo["QUAY"][k] for k in ("quan_so", "moi", "nghi", "gio_cong", "di_muon", "phep", "chu")], [4, 1, 0, 16.0, 1, 0, "Ổn"])
	la("Kho chỉ có người nghỉ việc vẫn hiện", (theo["KHO"]["ten"], theo["KHO"]["quan_so"], theo["KHO"]["nghi"]), ("Kho", 0, 1))
	la("người chưa có bộ phận", theo[""]["ten"], "Chưa có bộ phận")
	la("đỏ đứng trước", kq["bo_phan"][0]["ma"], "BEP")
	la("tổng", kq["tong"], {"quan_so": 8, "moi": 2, "nghi": 2, "gio_cong": 24.0, "di_muon": 1, "phep": 3})
	la("thử việc: quá hạn trước, bỏ người còn xa", [(x["ho_ten"], x["ngay"], x["chu"], x["mau"]) for x in kq["thu_viec"]],
		[("Thử Việc Hai", "01/12", "Quá hạn", "r"), ("Thử Việc Một", "20/12", "Còn 17 ngày", "y")])
	k2 = bc.tinh_bao_cao([_nv("BEP", vao="2026-02-28"), _nv("BEP", vao="2026-03-01")], [{"bo_phan": "BEP", "ngay": "2026-02-28"}], [], [],
		datetime.date(2026, 2, 1), datetime.date(2026, 2, 28), datetime.date(2026, 2, 28))
	la("28/02 là ngày cuối tháng 2", (k2["tong"]["moi"], k2["tong"]["nghi"]), (1, 1))
	la("đi muộn nhiều", bc.nhan_bo_phan(cc.tong_hop([_t("di_muon", 5)] * 3 + [_t("du")] * 10)), ("Đi muộn nhiều", "y"))
	la("đi muộn 3 trên 40 ca là ổn", bc.nhan_bo_phan(cc.tong_hop([_t("di_muon", 5)] * 3 + [_t("du")] * 37))[0], "Ổn")
	la("sáu tháng chọn được, qua năm", [x["k"] for x in bc.ds_thang(datetime.date(2027, 2, 10))],
		["2027-02", "2027-01", "2026-12", "2026-11", "2026-10", "2026-09"])
	# Codex #649: tệp lọc chip Cần xem thì dòng Cộng chỉ cộng các dòng đó.
	can = bc.loc_bo_phan(kq["bo_phan"], "can")
	la("dòng Cộng sau khi lọc khớp các dòng còn lại", bc.tong_cua(can), {"quan_so": 3, "moi": 1, "nghi": 1, "gio_cong": 8.0, "di_muon": 0, "phep": 3})
	tep = bc.bao_cao_xuat(dict(kq, bo_phan=can, tong=bc.tong_cua(can), ten_thang="t", tinh_toi="t"))
	la("tệp: dòng Cộng bằng cột cộng các dòng", [r for r in tep if r and r[0] == "Cộng"][0][1:5], [3, 1, 1, 8.0])
	# Chạy cửa xuat_excel thật (thay phần đọc sổ và phần dựng tệp bằng bản ghi lại).
	from unittest.mock import patch
	bat = {}
	with patch.object(bc, "_kiem_kt_gd", lambda: None), patch.object(bc, "lam_bao_cao", lambda *a, **k: dict(kq, thang="2026-12",
			ten_thang="tháng 12/2026", tinh_toi="t", bo_phan=[dict(x) for x in kq["bo_phan"]])), \
			patch.object(bc, "_tep", lambda dong, ten, trang: bat.update(dong=dong) or {"ten": ten}):
		bc.xuat_excel("bao_cao", json.dumps({"thang": "2026-12", "loc": "can"}))
	la("cửa xuất: tệp chip Cần xem có dòng Cộng của đúng các dòng trong tệp", [r for r in bat["dong"] if r and r[0] == "Cộng"][0][1:5], [3, 1, 1, 8.0])
	la("không còn chỗ nào tự cộng tổng ngoài tong_cua", _doc("bao_cao_ns.py").count('t["gio_cong"] = round('), 1)
	la("lọc như chip", ([x["ma"] for x in bc.loc_bo_phan(kq["bo_phan"], "can")], len(bc.loc_bo_phan(kq["bo_phan"], "on")), len(bc.loc_bo_phan(kq["bo_phan"], ""))),
		(["BEP"], 3, 4))


@ca("v712 tệp Xuất Excel (thuần): không bảng nào có cột lương, ảnh, vị trí, giấy tờ, tài khoản, liên lạc; bảng công tháng chưa khoá kỳ thì dòng đầu ghi rõ; đơn đã duyệt có cột Lý do; báo cáo có dòng Cộng")
def _xuat():
	bang = {
		"ngay": bc.bang_ngay_xuat([{"ho_ten": "Người Mẫu", "ten_bo_phan": "Bếp", "ten_ca": "Ca sáng", "gio": "06:00 - 14:30", "vao": "06:01", "ra": "",
			"chu": "Quên chấm ra", "gio_cong": 0, "cong": 0, "diem": "tcv", "nhan_vien": "E1"}], "2026-12-03"),
		"nv": bc.nhan_vien_xuat([{"ho_ten": "Người Mẫu", "ten_bo_phan": "Bếp", "ngay_vao": "2026-11-01", "het_thu_viec": "2026-12-31", "chu": "Thử việc",
			"phu": "Hết thử việc 31/12", "ho_so": "HS-1", "nhan_vien": "E1", "chuc_danh": "Pha chế"}], "2026-12-03"),
		"lich": bc.lich_tuan_xuat([{"ngay": "2026-12-02", "ca": "sang", "gio_vao": "06:00", "gio_ra": "14:30", "ho_ten": "B", "trang_thai": "Nháp"},
			{"ngay": "2026-11-30", "ca": "sang", "gio_vao": "06:00", "gio_ra": "14:30", "ho_ten": "A", "trang_thai": "Đã gửi"}], "2026-11-30", "Điểm mẫu", "Bếp", {"sang": "Ca sáng"}),
		"don": bc.don_xuat([{"ngay": "2026-12-02", "ho_ten": "Người Mẫu", "bo_phan": "BEP", "ten_loai": "Xin nghỉ", "tom_tat": "Phép năm",
			"ly_do": "chuyện riêng của người gửi", "creation": "2026-12-01 08:00"}], "2026-12-01", "2026-12-03", {"BEP": "Bếp"}),
		"bao_cao": bc.bao_cao_xuat({"ten_thang": "tháng 12/2026", "tinh_toi": "09:00 ngày 03/12/2026", "ten_diem": "", "bo_phan": [{"ten": "Bếp", "quan_so": 3,
			"moi": 1, "nghi": 0, "gio_cong": 8.0, "di_muon": 0, "quen_cham": 1, "phep": 2, "chu": "Cần sửa công"}], "tong": {"quan_so": 3, "moi": 1,
			"nghi": 0, "gio_cong": 8.0, "di_muon": 0, "phep": 2}, "thu_viec": [{"ho_ten": "Thử Việc", "ten_bo_phan": "Bếp", "het": "2026-12-20", "chu": "Còn 17 ngày"}]}),
		"thang": cc.bang_xuat([], {}, cc.ghi_chu_ky("2026-12", {})),
	}
	for ten, b in bang.items():
		chu = " ".join(str(o) for d in b for o in d if isinstance(o, str)).lower()
		la("%s: không có chữ cấm" % ten, [c for c in bc.COT_CAM if c in chu], [])
		dung("%s: dòng đầu là tiêu đề một ô" % ten, len(b[0]) == 1 and b[0][0])
	la("ngày: dòng dữ liệu không lọt mã điểm, mã nhân viên", bang["ngay"][2], ["Người Mẫu", "Bếp", "Ca sáng", "06:00 - 14:30", "06:01", "", "", "", "Quên chấm ra", 0, 0])
	la("nhân viên", bang["nv"][2], ["Người Mẫu", "Bếp", "Pha chế", "01/11/2026", "31/12/2026", "Thử việc", "Hết thử việc 31/12"])
	la("lịch xếp theo ngày", [d[5] for d in bang["lich"][2:]], ["A", "B"])
	la("lịch có thứ và tên ca", bang["lich"][2][:3], ["30/11/2026", "Thứ Hai", "Ca sáng"])
	la("đơn: có cột Lý do (anh Việt chốt 03/12 chiều)", bang["don"][1][5], "Lý do")
	la("đơn", bang["don"][2], ["02/12/2026", "Người Mẫu", "Bếp", "Xin nghỉ", "Phép năm", "chuyện riêng của người gửi", "2026-12-01 08:00"])
	la("báo cáo có dòng Cộng", bang["bao_cao"][3][:2], ["Cộng", 3])
	dung("chưa khoá kỳ ghi ở dòng đầu", "Chưa khoá kỳ" in bang["thang"][0][0] and "12/2026" in bang["thang"][0][0])
	dung("đã khoá kỳ", "Đã khoá kỳ" in cc.ghi_chu_ky("2026-11", {"khoa": 1}) and "Chưa" not in cc.ghi_chu_ky("2026-11", {"khoa": 1}))
	la("khoá 0 là chưa khoá", "Chưa khoá kỳ" in cc.ghi_chu_ky("2026-11", {"khoa": 0}), True)
	la("gọi kiểu cũ (không ghi chú) giữ nguyên dạng", cc.bang_xuat([], {})[0][0], "Mã nhân viên")
	# Codex #649: tệp gồm đúng các dòng màn đang hiện; app chỉ thu hẹp được, không thêm được dòng ngoài quyền.
	ds = [{"k": "A"}, {"k": "B"}, {"k": 3}]
	la("không gửi danh sách: đủ dòng", bc.loc_theo_chi(ds, None, "k"), ("", ds))
	la("giữ đúng dòng đang hiện, theo thứ tự máy chủ", bc.loc_theo_chi(ds, ["3", "A"], "k"), ("", [{"k": "A"}, {"k": 3}]))
	la("màn đang rỗng: tệp rỗng", bc.loc_theo_chi(ds, [], "k"), ("", []))
	la("khoá lạ (ngoài phạm vi máy chủ đã lọc) không thêm được dòng", bc.loc_theo_chi(ds, ["Z", "B"], "k"), ("", [{"k": "B"}]))
	dung("gửi sai dạng bị chặn", bc.loc_theo_chi(ds, "A", "k")[0] and bc.loc_theo_chi(ds, ["x"] * 5001, "k")[0])


@ca("v712 Cài đặt nhân sự gom: đủ 11 nhóm (v752 thêm Công việc) có nhãn và màu; thiếu email Phòng Nhân sự là đỏ; chưa gán quyền là xám; có mẫu lịch thì nhóm Ca và lịch nói số mẫu; nhắc quên chấm bật hay tắt đều hiện")
def _gom():
	cd = cc.lay_cai_dat({})
	t = bc.tinh_trang_gom(cd, {})
	la("đủ 11 nhóm", sorted(t), sorted(bc.NHOM_CD))
	dung("mỗi nhóm có chữ và màu", all(len(v) == 2 and v[0] and v[1] in "grx" for v in t.values()))
	la("chưa khai gì", (t["chung"], t["diem"][1], t["quyen"], t["cham"], t["hh"]),
		(("Thiếu email nhận", "r"), "x", ("Chưa gán ai", "x"), ("Nhắc quên chấm: tắt", "g"), ("Chưa khai", "x")))
	cd2 = cc.lay_cai_dat({"nhac_quen_cham": 1, "ca": [{"ma": "sang", "ten": "Ca sáng", "hoat_dong": 1}],
		"quyen": {"quanly@example.com": {"duyet": 1, "xep_lich": 1, "bang_cong": 0, "nhan_vien": 0, "bo_phan": []}}})
	t2 = bc.tinh_trang_gom(cd2, {"email_phong_nhan_su": "nhansu@example.com", "muc_ho_so": "{}"}, 2, ("Đã khai bậc", "g"))
	la("đã khai", (t2["chung"], t2["ho_so"], t2["ca"], t2["cham"], t2["quyen"], t2["hh"]), (("Đã khai", "g"), ("Đã chỉnh", "g"),
		("Đã khai 1 ca, 2 mẫu lịch", "g"), ("Nhắc quên chấm: bật", "g"), ("Đã gán 1 tài khoản", "g"), ("Đã khai bậc", "g")))
	la("v752 nhóm Công việc", (t["viec"], bc.nhan_cong_viec({"quy_tac": [{"hoat_dong": 1, "chan_ra": 1}, {"hoat_dong": 0}], "he_thong": {"a": {"che_do": 2}, "b": {"che_do": 1}}})),
		(("Chưa khai", "x"), ("1 việc tự thêm, 2 việc khoá Ra ca", "g")))
	la("v898 nhóm Pâtisserie University", (t["dt"], bc.nhan_dao_tao({"dung": 12, "bo": 1}), bc.nhan_dao_tao({"dung": 12, "cho_duyet": 3})),
		(("Chưa có câu hỏi", "x"), ("12 câu đang dùng", "g"), ("3 câu chờ duyệt", "y")))


@ca("v712 hành vi app (node chạy hàm thật): ô tìm Cài đặt nhân sự khớp không dấu, có dấu, tên nhóm, chữ đ; lọc bộ phận trên báo cáo; nút Xuất Excel gọi đúng cửa, bấm hai lần chỉ chạy một, máy chủ lỗi hoặc không trả tệp thì báo đúng câu; Phiếu hoa hồng của tôi và các mức hoa hồng KHÔNG nằm trong bản này")
def _hanh_vi():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "nhan_su_them_712.js")], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	la("11 nhóm đúng thứ tự máy chủ trả nhãn", tuple(k["nhom"]), bc.NHOM_CD)
	la("dòng nào cũng có tên, giải thích, hàm mở", k["thieu_chu"], 0)
	la("không có dòng hoa hồng chưa làm", k["co_hoa_hong_moi"], False)
	la("không gõ gì: đủ 13 nhóm (v898 thêm Pâtisserie University, v1329 thêm Phiếu phạt)", k["tat_ca"], 13)
	la("gõ không dấu", k["tim_khong_dau"], ["cham:1"])
	la("gõ có dấu", k["tim_co_dau"], ["cham:1"])
	la("gõ tên nhóm: giữ cả nhóm", k["tim_ten_nhom"], ["quyen:2"])
	la("chữ đ", k["tim_d"], ["diem:1"])
	la("không khớp", k["tim_rong"], [])
	la("lọc cần xem, ổn, tất cả", (k["loc_can"], k["loc_on"], k["loc_het"]), (["A", "B"], ["C"], 3))
	la("thử việc: thu gọn còn hai dòng, mở thì đủ 60", (k["tv_gon"], k["tv_mo"]), (2, 60))
	la("Codex #649: chip tình trạng đếm đúng mã máy chủ (8 đã khai, 2 thiếu đỏ, nhóm không có nhãn là chưa khai)", k["dem"], {"da": 7, "thieu": 2, "chua": 4})  # v898: nhóm Pâtisserie University không có nhãn trong dữ liệu ca nên là chưa khai
	cua = "api:vagabond.bao_cao_ns.xuat_excel:"
	la("xuất được: lần bấm thứ hai bị bỏ, tải đúng tệp, báo số dòng", k["xuat_duoc"][:4], ["bao:Đang tạo tệp Excel...",
		cua + 'bao_cao:{"thang":"2026-12","diem":"","loc":"can"}', "tai:bao-cao-nhan-su-2026-12.xlsx:QUJD", "bao:Đã tải bao-cao-nhan-su-2026-12.xlsx (4 dòng)."])
	la("sau khi xong bấm lại được", k["xuat_duoc"][5], cua + 'nhan_vien:{"nhom":""}')
	la("máy chủ từ chối: báo đúng câu, không tải gì", k["xuat_loi"][:3], ["bao:Đang tạo tệp Excel...", cua + 'bao_cao:{"thang":"2026-12","diem":"","loc":"can"}',
		"bao:Màn này chỉ mở cho Kế toán và giám đốc."])
	la("máy chủ không trả tệp", k["xuat_rong"][2], "bao:Máy chủ chưa trả tệp Excel. Thử lại sau ít phút.")
	app = _doc("public", "js", "app_bep.js")
	la("app không còn màn và ô Phiếu hoa hồng của tôi", [x for x in ("scrHhToi", "HHTOI", "hoa-hong-cua-toi") if x in app], [])


@ca("v712 đổi tên ô Duyệt thành Cấp quản lý duyệt đơn: ô ngoài mục Nhân sự, tiêu đề màn, dòng trong Quyền nhân sự; mã quyền và khoá ô giữ nguyên; bốn ô cài đặt gom về một ô, các khoá cũ vẫn mở được")
def _doi_ten():
	la("dòng trong Quyền nhân sự (máy chủ là nguồn)", dict(cc.CHUC_NS)["duyet"], "Cấp quản lý duyệt đơn")
	la("mã quyền giữ nguyên", [k for k, _t in cc.CHUC_NS][:3], ["duyet", "xep_lich", "bang_cong"])
	tc = _doc("public", "js", "bep", "02-trang-chu.js")
	dung("ô ngoài mục Nhân sự", "'Cấp quản lý duyệt đơn'" in tc and "'NSDY'" in tc)
	dy = _doc("public", "js", "bep", "88-duyet-ns.js")
	la("ba chỗ dựng màn đều mang tên mới", (dy.count("frame('Cấp quản lý duyệt đơn'"), dy.count("frame('Duyệt'")), (3, 0))
	la("một ô Cài đặt nhân sự mở màn gom", tc.count("if (k === 'NSCD') return go(scrNsCdGom);"), 1)
	dung("khoá cũ vẫn mở được màn của nó", all(("k === '%s'" % x) in tc for x in ("NSCDC", "NSQ", "KPICD")))
	la("đường dẫn báo cáo", tc.count("'bao-cao-nhan-su': 'NSBAO'"), 1)

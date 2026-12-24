"""Ca kiểm v794: nhân sự phần 2 (anh Việt chốt 11/12/2026, "làm cả 2 chung 1 pr").

Khoá kỳ công tự động và tệp tính lương gửi Phòng Nhân sự (luong_ky.py); phiếu biến động nhân
sự báo nghỉ việc, đổi lương, chức vụ có duyệt (bien_dong_ns.py); phép đã dùng trên iPOS trừ vào
phép năm (yeu_cau_ns.phep_loai, chuyen_ho_so.nhap_phep); giám đốc gửi hồ sơ của mình là duyệt
luôn. Dữ liệu trong ca là dữ liệu giả cùng dạng. Hành vi màn ở hanh_vi/nhan_su_phan_2_794.js.
"""

import datetime
import json
import re
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import luong_ky as lk
from vagabond import bien_dong_ns as bd
from vagabond import yeu_cau_ns as yc
from vagabond import chuyen_ho_so as ch
from vagabond import cham_cong as cc
from vagabond import ho_so_nhan_su as hs_m

GOC = Path(__file__).resolve().parents[3]
D = datetime.date


# ------------------------------------------------------------- khoá kỳ, tệp tính lương

@ca("v794 tháng tự khoá: từ ngày khoá trở đi là tháng trước (máy dừng ngày 2 thì ngày 3 khoá bù); 0 là tắt; tháng 1 khoá tháng 12 năm trước")
def _thang_khoa():
	la("ngày 1 chưa tới", lk.thang_can_khoa(D(2027, 2, 1), 2), None)
	la("ngày 2", lk.thang_can_khoa(D(2027, 2, 2), 2), "2027-01")
	la("ngày 3 khoá bù", lk.thang_can_khoa(D(2027, 2, 3), 2), "2027-01")
	la("đầu năm", lk.thang_can_khoa(D(2027, 1, 2), 2), "2026-12")
	la("tắt", lk.thang_can_khoa(D(2027, 1, 20), 0), None)
	la("rỗng", lk.thang_can_khoa(D(2027, 1, 20), None), None)
	la("sau tháng 3 có 31 ngày", lk.thang_truoc(D(2027, 3, 31)), "2027-02")


@ca("v794 máy chỉ tự khoá kỳ chưa từng khoá; Kế toán mở lại để sửa (bản từ 1) thì máy không khoá chồng")
def _nen_khoa():
	la("chưa có dòng", lk.nen_tu_khoa(None), True)
	la("mở, bản 0", lk.nen_tu_khoa({"khoa": 0, "ban": 0}), True)
	la("đã khoá", lk.nen_tu_khoa({"khoa": 1, "ban": 1}), False)
	la("mở lại sau bản 1", lk.nen_tu_khoa({"khoa": 0, "ban": 1}), False)


@ca("v794 câu báo chưa khoá được: tên người còn dòng Cần sửa (gọn sau 8 người) và số yêu cầu chờ duyệt")
def _ly_do():
	la("không có gì", lk.ly_do_chua_khoa([], 0), [])
	r = lk.ly_do_chua_khoa(["Người %d" % i for i in range(10)], 3)
	dung("đếm 10 người", r[0].startswith("10 người còn dòng Cần sửa"))
	dung("gọn tên", "và 2 người khác" in r[0] and "Người 9" not in r[0])
	la("yêu cầu chờ", r[1], "3 yêu cầu nhân sự trong tháng còn chờ duyệt.")


@ca("v794 tệp tính lương ghi bản số; bản sau 1 là bản thay thế lần N, tên tệp và tiêu đề thư cũng ghi")
def _ban():
	la("bản 1", lk.ghi_chu_ban("2027-01", 1), "Bảng công tháng 01/2027. Đã khoá kỳ. Bản 1.")
	dung("bản 3", "Bản thay thế lần 2" in lk.ghi_chu_ban("2027-01", 3))
	la("tên tệp", (lk.ten_tep("2027-01", 1), lk.ten_tep("2027-01", 2)), ("du-lieu-tinh-luong-2027-01.xlsx", "du-lieu-tinh-luong-2027-01-ban-2.xlsx"))
	dung("tiêu đề thư bản thay thế", "(bản thay thế lần 1)" in lk.tieu_de_thu("2027-01", 2))
	dung("thân thư nói bản thay thế và link tải lại", any("bản thay thế lần 1" in d for d in lk.thu_than("2027-01", 2, 5, "https://x/bep"))
		and any("https://x/bep" in d for d in lk.thu_than("2027-01", 2, 5, "https://x/bep")))


@ca("v794 trang Nghỉ theo loại: cột mỗi loại nghỉ kèm có lương hay không, tổng; người không có công mà có nghỉ cũng có dòng")
def _trang_nghi():
	loai = [{"ma": "phep", "ten": "Nghỉ phép năm", "co_luong": 1}, {"ma": "kl", "ten": "Nghỉ không lương", "co_luong": 0}]
	nguoi = [{"nhan_vien": "E1", "ma": "NV1", "ho_ten": "Một", "bo_phan": "Bếp"}, {"nhan_vien": "E2", "ma": "NV2", "ho_ten": "Hai", "bo_phan": "Quầy"}]
	r = lk.trang_nghi(nguoi, {"E1": {"phep": 2, "kl": 1}}, loai)
	la("tiêu đề", r[0], ["Mã nhân viên", "Họ tên", "Bộ phận", "Nghỉ phép năm (có lương)", "Nghỉ không lương (không lương)", "Tổng ngày nghỉ"])
	la("dòng có nghỉ", r[1], ["NV1", "Một", "Bếp", 2.0, 1.0, 3.0])
	la("dòng không nghỉ", r[2], ["NV2", "Hai", "Quầy", 0.0, 0.0, 0.0])


@ca("v794 trang Biến động: xếp theo ngày, loại; tháng không có biến động ghi một dòng nói rõ")
def _trang_bd():
	r = lk.dong_bien_dong([{"loai": "Nghỉ việc", "ngay": "2027-01-20", "ho_ten": "B"}, {"loai": "Người mới", "ngay": "2027-01-05", "ho_ten": "A"}])
	la("thứ tự", [x[0] for x in r[1:]], ["Người mới", "Nghỉ việc"])
	la("rỗng", lk.dong_bien_dong([])[1][0], "Không có biến động trong tháng")
	la("số tiền, lương", (lk.so_tien(8000000), lk.chu_luong("Theo giờ", 30000), lk.chu_luong("Theo tháng", 9000000), lk.chu_luong("", None)),
		("8.000.000", "30.000 đ/giờ", "9.000.000 đ/tháng", ""))


@ca("v794 Codex loại 1, 4: khoá kỳ đọc dòng SAU khoá; khoá đã khoá không tăng bản, không xếp gửi; mở rồi khoá lại tăng bản và xếp đúng một lượt")
def _dat_khoa():
	ky = {"name": "KC-1", "khoa": 0, "ban": 0}
	ghi, xep, chot = [], [], []

	class Doc(dict):
		flags = NS()

		def update(self, gt):
			dict.update(self, gt)
			ghi.append(dict(gt))

		def save(self, ignore_permissions=False):
			ky.update({k: v for k, v in self.items() if k in ("khoa", "ban")})

	with patch.object(lk, "_ky_khoa_dong", lambda t: NS(**ky)), patch.object(lk.frappe, "get_doc", lambda *a: Doc(), create=True), \
			patch.object(lk, "chup", lambda t, b: chot.append((t, b))), patch.object(lk, "xep_gui", lambda t, b: xep.append((t, b))), patch.object(lk, "_bay_gio", lambda: "2027-02-02 07:10:00"):
		la("khoá lần đầu", lk.dat_khoa("2027-01", 1, "kt@x.vn"), {"khoa": 1, "ban": 1, "doi": 1})
		la("bấm lại khi đã khoá", lk.dat_khoa("2027-01", 1, "kt@x.vn"), {"khoa": 1, "ban": 1, "doi": 0})
		la("mở lại giữ số bản", lk.dat_khoa("2027-01", 0, "kt@x.vn"), {"khoa": 0, "ban": 1, "doi": 1})
		la("mở lần nữa không đổi", lk.dat_khoa("2027-01", 0, "kt@x.vn")["doi"], 0)
		la("khoá lại là bản 2", lk.dat_khoa("2027-01", 1, "kt@x.vn"), {"khoa": 1, "ban": 2, "doi": 1})
	la("xếp gửi đúng hai lượt", xep, [("2027-01", 1), ("2027-01", 2)])
	la("v944: mỗi bản khoá chụp số một lần", chot, [("2027-01", 1), ("2027-01", 2)])
	src = (GOC / "vagabond/luong_ky.py").read_text()
	dung("đọc dòng kỳ công bằng for update", "where thang=%%s for update" in src)
	dung("khoá tay đi qua đúng một đường", "luong_ky.dat_khoa(thang" in (GOC / "vagabond/cham_cong.py").read_text())


@ca("v794 lượt gửi: chỉ gửi khi còn Chờ gửi và kỳ còn khoá đúng bản; tháng trước mốc tự gửi, thiếu email thì không gửi, báo rõ")
def _gui_mot():
	ghi = []
	state = {"tt": lk.CHO_GUI, "ky": {"khoa": 1, "ban": 2}, "email": ["pns@x.vn"], "tu": "2027-01"}

	def sql(q, a=None, as_dict=False):
		return [NS(name="GL-1", thang="2027-01", ban=2, trang_thai=state["tt"], lan_thu=1)]

	cd_m = NS(_cd=lambda: {"gui_luong_tu": state["tu"]}, DT_KY="Vagabond Ky Cong")
	with patch.object(lk.frappe.db, "sql", sql, create=True), patch.object(lk, "_ky", lambda t: state["ky"]), patch.object(lk, "_cc", lambda: cd_m), \
			patch.object(lk, "_ghi", lambda t, gt: ghi.append(gt) or NS(name=t, lan_thu=1, trang_thai=gt.get("trang_thai"), da_bao="", thang="2027-01", ban=2, loi=gt.get("loi"))), \
			patch.object(lk, "_bao", lambda d: None), patch("vagabond.onboard._cai_dat", lambda: {"email_phong_nhan_su": state["email"]}), \
			patch.object(lk, "lam_tep", lambda t, b: (b"xlsx", 3)), patch.object(lk, "_gui_email", lambda *a: "EQ-1"), patch.object(lk, "cap_nhat", lambda t: "Đã gửi"):
		la("đủ điều kiện thì gửi", lk.gui_mot("GL-1"), "Đã gửi")
		la("ghi Đang gửi kèm mã băm và số người", (ghi[-1]["trang_thai"], ghi[-1]["so_nguoi"], len(ghi[-1]["ma_bam"])), (lk.DANG_GUI, 3, 64))
		state["ky"] = {"khoa": 1, "ban": 3}
		la("đã có bản mới hơn", lk.gui_mot("GL-1"), lk.KHONG_GUI)
		state["ky"] = {"khoa": 0, "ban": 2}
		la("kỳ đã mở lại", lk.gui_mot("GL-1"), lk.KHONG_GUI)
		state["ky"] = {"khoa": 1, "ban": 2}
		state["tu"] = "2027-02"
		la("trước mốc tự gửi", lk.gui_mot("GL-1"), lk.KHONG_GUI)
		dung("lý do nói mốc", "trước mốc tự gửi" in ghi[-1]["loi"])
		state["tu"] = "2027-01"
		state["email"] = []
		la("thiếu email", lk.gui_mot("GL-1"), lk.LOI)
		state["tt"] = lk.DA_GUI
		n = len(ghi)
		la("đã gửi thì thôi (bấm hai lần)", lk.gui_mot("GL-1"), None)
		la("không ghi thêm", len(ghi), n)


@ca("v794 thư nằm hàng đợi chưa phải đã gửi: chỉ Email Queue Sent là Đã gửi, Error là Lỗi")
def _cap_nhat():
	ghi = []
	q = {"status": "Not Sent"}

	def gv(dt, ten, f=None, as_dict=False):
		if dt == lk.DT:
			return NS(name="GL-1", trang_thai=lk.DANG_GUI, email_queue="EQ-1", da_bao="", lan_thu=1)
		return NS(status=q["status"], error="SMTP từ chối", modified="2027-02-02 07:12:00")

	with patch.object(lk.frappe.db, "get_value", gv, create=True), patch.object(lk, "_ghi", lambda t, gt: ghi.append(gt) or NS(trang_thai=gt["trang_thai"])), \
			patch.object(lk, "_bao", lambda d: None):
		la("còn hàng đợi", lk.cap_nhat("GL-1"), lk.DANG_GUI)
		la("không ghi gì", ghi, [])
		q["status"] = "Sent"
		la("đã gửi", lk.cap_nhat("GL-1"), lk.DA_GUI)
		q["status"] = "Error"
		la("lỗi", lk.cap_nhat("GL-1"), lk.LOI)
		dung("ghi lỗi máy gửi", "SMTP từ chối" in ghi[-1]["loi"])


@ca("v794 cài đặt: ngày tự khoá 0 tới 28 (0 là tắt, giữ 0 không thay mặc định), tháng tự gửi dạng yyyy-mm, mặc định ngày 2 và 2027-01")
def _cai_dat():
	cd = cc.lay_cai_dat({})
	la("mặc định", (cd["ngay_khoa_ky"], cd["gui_luong_tu"]), (2, "2027-01"))
	la("0 là tắt", cc.lay_cai_dat({"ngay_khoa_ky": 0})["ngay_khoa_ky"], 0)
	la("tháng sai giữ mặc định", cc.lay_cai_dat({"gui_luong_tu": "01/2027"})["gui_luong_tu"], "2027-01")
	loi, gt = cc.kiem_cai_dat({"ngay_khoa_ky": 29}, {})
	dung("quá 28", "ngay_khoa_ky" in loi)
	loi, gt = cc.kiem_cai_dat({"gui_luong_tu": "2027-13"}, {})
	dung("tháng 13", "2027-01" in loi)
	loi, gt = cc.kiem_cai_dat({"gui_luong_tu": "2027-03", "ngay_khoa_ky": 0}, {})
	la("lưu đúng", (loi, gt["gui_luong_tu"], gt["ngay_khoa_ky"]), ("", "2027-03", 0))


# ------------------------------------------------------------- phiếu biến động

CHON = {"chuc_vu": {"Nhân viên": "Nhân viên", "Quản lý điểm bán": "Quản lý điểm bán"}, "loai_nv": {"Toàn thời gian": 1, "Bán thời gian": 1},
	"bo_phan": {"Bếp - TV": "Bếp"}, "chi_nhanh": {"Điểm A": "Điểm A"}}
HN = D(2027, 1, 10)


@ca("v794 phiếu nghỉ việc: bắt ngày làm cuối, lý do; ngày báo không sau ngày làm cuối, không chưa tới; lùi quá 62 ngày thì chặn")
def _kiem_nghi():
	k = lambda **d: bd.kiem_phieu(bd.NGHI, d, {}, HN, CHON)
	dung("thiếu ngày", "ngày làm việc cuối" in k(ly_do="x")[0])
	dung("thiếu lý do", "lý do" in k(ngay_hieu_luc="2027-01-31")[0])
	la("đủ", k(ngay_hieu_luc="2027-01-31", ly_do="  Về quê  ", ngay_bao="2027-01-02"),
		("", {"ngay_hieu_luc": "2027-01-31", "ngay_bao": "2027-01-02", "ly_do": "Về quê", "moi": {}}))
	dung("báo sau ngày cuối", "trước hoặc bằng" in k(ngay_hieu_luc="2027-01-05", ly_do="x", ngay_bao="2027-01-06")[0])
	dung("báo chưa tới", "chưa tới" in k(ngay_hieu_luc="2027-02-28", ly_do="x", ngay_bao="2027-01-20")[0])
	dung("lùi quá xa", "lùi quá" in k(ngay_hieu_luc="2026-10-01", ly_do="x")[0])
	dung("loại lạ", "Chọn loại" in bd.kiem_phieu("Khác", {}, {}, HN, CHON)[0])


@ca("v794 phiếu thay đổi: chỉ giữ ô khác hiện tại; lương phải có cách tính; đổi cách tính phải ghi lại lương; mã danh mục phải có trong danh sách")
def _kiem_doi():
	cu = {"cach_luong": "Theo tháng", "luong": 8000000, "chuc_vu": "Nhân viên", "loai_nv": "Toàn thời gian", "bo_phan": "Bếp - TV"}
	k = lambda **d: bd.kiem_phieu(bd.DOI, dict(d, ngay_hieu_luc="2027-02-01"), cu, HN, CHON)
	la("lương có dấu chấm", k(luong="9.000.000")[1]["moi"], {"luong": 9000000})
	dung("không đổi gì", "Chưa có ô nào" in k(luong="8000000", chuc_vu="Nhân viên")[0])
	dung("chức vụ lạ", "không có trong danh sách" in k(chuc_vu="Tổng tư lệnh")[0])
	dung("bộ phận lạ", "không có trong danh sách" in k(bo_phan="Bếp")[0])
	dung("lương chữ", "số tiền" in k(luong="chín triệu")[0])
	dung("lương 0", "lớn hơn 0" in k(luong="0")[0])
	dung("đổi cách mà không ghi lương", "ghi lại số lương" in k(cach_luong="Theo giờ")[0])
	la("đổi cách kèm lương", k(cach_luong="Theo giờ", luong="30000")[1]["moi"], {"cach_luong": "Theo giờ", "luong": 30000})
	dung("người chưa có lương phải chọn cách", "cách tính" in bd.kiem_phieu(bd.DOI, {"ngay_hieu_luc": "2027-02-01", "luong": "5000000"}, {}, HN, CHON)[0])
	la("phụ cấp 0 là giá trị đã chọn (giữ, không thay mặc định)", bd.kiem_phieu(bd.DOI, {"ngay_hieu_luc": "2027-02-01", "phu_cap": "0"},
		{"phu_cap": 500000}, HN, CHON)[1]["moi"], {"phu_cap": 0})


@ca("v794 tới hạn áp: thay đổi từ ngày hiệu lực; nghỉ việc từ hôm sau ngày làm cuối (ngày cuối vẫn chấm công)")
def _den_han():
	la("thay đổi đúng ngày", bd.den_han(bd.DOI, "2027-01-10", HN), True)
	la("thay đổi chưa tới", bd.den_han(bd.DOI, "2027-01-11", HN), False)
	la("nghỉ việc ngày cuối", bd.den_han(bd.NGHI, "2027-01-10", HN), False)
	la("nghỉ việc hôm sau", bd.den_han(bd.NGHI, "2027-01-09", HN), True)
	la("báo trước", (bd.chu_bao_truoc(None)[1], bd.chu_bao_truoc(10)[1], bd.chu_bao_truoc(45)[1]), ("x", "y", "g"))


@ca("v794 Codex #744 loại 7: Phòng Nhân sự chỉ xem (công tắc tắt) không đề xuất, không huỷ phiếu; bật thì được; Kế toán, giám đốc luôn được; cả tao và xu_ly đều kiểm")
def _chi_xem():
	PNS = "VGB - Phòng Nhân sự"
	dung("PNS công tắc tắt chỉ xem", bd.chi_xem([PNS], False, False))
	dung("PNS công tắc bật ghi được", not bd.chi_xem([PNS], False, True))
	dung("PNS kiêm Kế toán ghi được", not bd.chi_xem([PNS, "Accounts Manager"], True, False))
	dung("quản lý bộ phận ghi được", not bd.chi_xem(["VGB - Quản lý cửa hàng"], False, False))
	src = (GOC / "vagabond/bien_dong_ns.py").read_text()
	for h in ("def tao(", "def xu_ly("):
		t = src[src.index(h):]
		t = t[:t.index("\ndef ", 1)]
		dung("%s kiểm quyền ghi ngay sau quyền xem" % h, t.index("_kiem_ghi(vai)") < t.index("_doc_khoa("))
	t = src[src.index("def xu_ly("):]
	t = t[:t.index("\ndef ", 1)]
	dung("Codex #744: duyệt không đụng lịch (chỉ lúc áp)", "_huy_ca_sau(" not in t)


@ca("v794 Codex loại 7: chỉ Kế toán, giám đốc duyệt, từ chối; người đề xuất huỷ khi Chờ duyệt; phiếu đã áp không huỷ")
def _xu_ly():
	la("kế toán duyệt", bd.kiem_xu_ly(bd.CHO, "duyet", True, False, False), ("", bd.DUYET))
	dung("quản lý không duyệt", bd.kiem_xu_ly(bd.CHO, "duyet", False, True, False)[0].startswith("Chỉ"))
	dung("duyệt hai lần", "không duyệt" in bd.kiem_xu_ly(bd.DUYET, "duyet", True, False, False)[0])
	la("người đề xuất huỷ", bd.kiem_xu_ly(bd.CHO, "huy", False, True, False), ("", bd.HUY))
	dung("người khác không huỷ", bd.kiem_xu_ly(bd.CHO, "huy", False, False, False)[0])
	la("kế toán huỷ phiếu đã duyệt chưa áp", bd.kiem_xu_ly(bd.DUYET, "huy", True, False, False), ("", bd.HUY))
	dung("đã áp không huỷ", bd.kiem_xu_ly(bd.AP, "huy", True, False, True)[0])
	dung("người đề xuất không huỷ phiếu đã duyệt", bd.kiem_xu_ly(bd.DUYET, "huy", False, True, False)[0])


@ca("v794 Codex loại 3: lương hiện tại một nguồn: phiếu đã áp mới nhất, rồi đánh giá thử việc, rồi onboard; ô trống lấy nguồn sau")
def _luong_tu():
	r = bd.luong_tu([("Phiếu", {"luong": 9000000, "cach_luong": "Theo tháng"}), ("Đánh giá", {"luong": 8000000, "ten_phu_cap": "Ăn trưa", "phu_cap": 500000}),
		("Onboard", {"luong": 7000000})])
	la("gộp", (r["luong"], r["ten_phu_cap"], r["phu_cap"], r["nguon"]), (9000000, "Ăn trưa", 500000, "Phiếu"))
	la("rỗng", bd.luong_tu([])["luong"], None)
	src = (GOC / "vagabond/bien_dong_ns.py").read_text()
	than = src[src.index("def nguon_luong"):]
	than = than[:than.index("\ndef ", 1)]
	dung("không chỗ nào khác tự đọc luong_chinh_thuc", src.count("luong_chinh_thuc") == than.count("luong_chinh_thuc") > 0)


@ca("v794 Codex #744: tệp tính lương ghi lương theo nguồn của từng sự kiện: vào làm theo onboard, chính thức theo đánh giá thử việc; phiếu tăng lương sau không đổi số sự kiện cũ")
def _luong_su_kien():
	ng = {"phieu": [("Phiếu BDNS-1", {"luong": 12000000, "cach_luong": "Theo tháng"})],
		"dg": [("Đánh giá thử việc", {"luong": 10000000, "cach_luong": "Theo tháng"})],
		"ob": [("Đề xuất onboard", {"luong": 8000000, "cach_luong": "Theo tháng", "ten_phu_cap": "Ăn trưa", "phu_cap": 300000})]}
	la("vào làm", bd.luong_su_kien(ng, "vao")["luong"], 8000000)
	la("chính thức", (bd.luong_su_kien(ng, "chinh_thuc")["luong"], bd.luong_su_kien(ng, "chinh_thuc")["phu_cap"]), (10000000, 300000))
	la("chưa có đánh giá thì chính thức theo onboard", bd.luong_su_kien(dict(ng, dg=[]), "chinh_thuc")["luong"], 8000000)
	src = (GOC / "vagabond/bien_dong_ns.py").read_text()
	than = src[src.index("def bien_dong_thang"):]
	dung("tệp tính lương không dùng lương hiện tại", "luong_hien_tai(" not in than and "luong_su_kien(" in than)


@ca("v794 Codex #744 vòng 2: đánh giá thử việc chỉ thành nguồn lương khi đã duyệt và đã tới ngày chính thức; lương đánh giá luôn là lương tháng, không theo cách tính giờ của onboard")
def _dg_nguon_luong():
	hn = "2027-03-10"
	nhap = {"name": "DG-2", "trang_thai": "Chờ duyệt", "ngay_chinh_thuc": "2027-03-01", "luong_chinh_thuc": 9000000}
	tra = {"name": "DG-3", "trang_thai": "Trả lại", "ngay_chinh_thuc": "2027-03-01", "luong_chinh_thuc": 9500000}
	tuong_lai = {"name": "DG-4", "trang_thai": "Đã duyệt", "ngay_chinh_thuc": "2027-04-01", "luong_chinh_thuc": 9900000}
	duyet = {"name": "DG-1", "trang_thai": "Hoàn tất", "ngay_chinh_thuc": "2027-03-01", "luong_chinh_thuc": 8500000}
	la("bỏ chờ duyệt, trả lại, ngày tương lai", (bd.chon_danh_gia([nhap, tra, tuong_lai, duyet], hn) or {}).get("name"), "DG-1")
	la("chỉ có bản chờ duyệt", bd.chon_danh_gia([nhap], hn), None)
	la("ngày trống coi như đã tới", bd.chon_danh_gia([dict(duyet, ngay_chinh_thuc=None)], hn)["name"], "DG-1")
	for tt in ("Đã duyệt", "Đã gửi Phòng Nhân sự", "Hoàn tất"):
		dung("tính " + tt, bd.chon_danh_gia([dict(duyet, trang_thai=tt)], hn) is not None)
	from vagabond import thu_viec as tv
	la("đúng bộ trạng thái đã duyệt của thu_viec", set(bd.DG_DA_DUYET), {tv.DA_DUYET, tv.DA_GUI, tv.HOAN_TAT})

	class Dd(dict):
		__getattr__ = dict.get
	goi = {}

	def get_all(dt, filters=None, **kw):
		if dt == tv.DT:
			goi["loc"] = filters
			return [Dd(x) for x in ([nhap, duyet] if filters.get("trang_thai") is None else [x for x in [nhap, duyet] if x["trang_thai"] in filters["trang_thai"][1]])]
		return []
	ob = Dd(cach_tinh_luong="Theo giờ", luong_gio=30000, luong_chinh_thuc=0, ten_phu_cap="", phu_cap=0)
	with patch.object(bd.frappe, "get_all", get_all), patch.object(bd.frappe.db, "get_value", lambda *a, **k: ob), \
			patch.object(bd.frappe.utils, "nowdate", lambda: hn, create=True):
		ng = bd.nguon_luong("HSNS-GIA-1", "OB-GIA-1")
	dung("lọc trạng thái ở câu hỏi", (goi.get("loc") or {}).get("trang_thai") == ["in", list(bd.DG_DA_DUYET)])
	la("đánh giá đã duyệt là lương tháng dù onboard theo giờ", (ng["dg"][0][1]["cach_luong"], ng["dg"][0][1]["luong"]), ("Theo tháng", 8500000))
	la("onboard vẫn theo giờ", (ng["ob"][0][1]["cach_luong"], ng["ob"][0][1]["luong"]), ("Theo giờ", 30000))
	la("chính thức lấy đánh giá", (bd.luong_su_kien(ng, "chinh_thuc")["cach_luong"], bd.luong_su_kien(ng, "chinh_thuc")["luong"]), ("Theo tháng", 8500000))


@ca("v794 dòng tệp tính lương của phiếu: nghỉ việc có ngày cuối, lý do, số ngày báo trước; đổi lương ghi lương cũ và mới")
def _dong_tep():
	n = bd.dong_cho_tep({"loai": bd.NGHI, "ho_ten": "A", "ten_bo_phan": "Bếp", "ngay_hieu_luc": "2027-01-31", "ngay_bao": "2027-01-01", "ly_do": "Đi học",
		"cu": {"luong": 8000000, "cach_luong": "Theo tháng"}, "moi": {}}, "NV9")
	la("nghỉ", (n["loai"], n["ma"], "Báo trước 30 ngày" in n["noi_dung"], n["luong_cu"]), ("Nghỉ việc", "NV9", True, "8.000.000 đ/tháng"))
	d = bd.dong_cho_tep({"loai": bd.DOI, "ho_ten": "A", "ngay_hieu_luc": "2027-02-01", "cu": {"luong": 8000000, "cach_luong": "Theo tháng"},
		"moi": {"luong": 9000000, "chuc_vu": "Quản lý điểm bán"}}, "NV9")
	la("đổi lương", (d["loai"], d["luong_cu"], d["luong_moi"]), ("Đổi lương", "8.000.000 đ/tháng", "9.000.000 đ/tháng"))
	dung("nội dung có cấp quản lý", "Cấp quản lý: trống thành Quản lý điểm bán" in d["noi_dung"])
	c = bd.dong_cho_tep({"loai": bd.DOI, "ho_ten": "A", "ngay_hieu_luc": "2027-02-01", "cu": {}, "moi": {"loai_nv": "Bán thời gian"}}, "NV9")
	la("chỉ đổi loại nhân viên", (c["loai"], c["luong_moi"]), ("Thay đổi", ""))


@ca("v794 nghỉ việc: tắt tài khoản app trừ tài khoản có vai quản trị hoặc giám đốc; huỷ ca chỉ ca sau ngày làm cuối chưa chấm")
def _ap_nghi():
	src = (GOC / "vagabond/bien_dong_ns.py").read_text()
	t = src[src.index("def _huy_ca_sau("):src.index("def ap(")]
	dung("chỉ ngày sau ngày cuối", '"ngay": [">", doc.ngay_hieu_luc]' in t)
	dung("bỏ qua ca đã chấm, đọc sau khoá", "for update" in t and "vao_luc or khoa[0].ra_luc" in t)
	dung("không tắt tài khoản giám đốc", "VAI_KHONG_TAT" in src and "Giám đốc" in src[src.index("VAI_KHONG_TAT ="):src.index("def _ap_nghi")])


# ------------------------------------------------------------- phép đã dùng trên iPOS

@ca("v794 phép iPOS cộng vào đã dùng của năm (không vào tháng); nửa ngày ghi dấu phẩy; ô hỏng là 0")
def _phep():
	ln = {"ngay_nam": 12, "toi_da_thang": 3}
	p = yc.con_phep(ln, 2, 1, 0, 3.5)
	la("còn năm, còn tháng", (p["con_nam"], p["con_thang"], p["ngoai"]), (6.5, 2, 3.5))
	la("không có iPOS giữ số nguyên", yc.con_phep(ln, 2, 1)["con_nam"], 10)
	dung("dòng phụ nói iPOS", "đã dùng 3,5 ngày trên iPOS" in yc.chu_phep(p))
	dung("cảnh báo nửa ngày", "còn 6,5 ngày" in yc.canh_bao_phep(p, 7))
	tho = json.dumps({"2027": {"phep": {"so": 4}}})
	la("đọc ô", (yc.doc_phep_ngoai(tho, "phep", 2027), yc.doc_phep_ngoai(tho, "phep", 2026), yc.doc_phep_ngoai("hỏng", "phep", 2027)), (4.0, 0.0, 0.0))
	src = (GOC / "vagabond/yeu_cau_ns.py").read_text()
	dung("phep_loai là nơi duy nhất cộng iPOS", len(re.findall(r"(?<![\w.])phep_ngoai\(", src)) == 2)


@ca("v794 bảng phép iPOS: đọc cột, số bội nửa ngày; Sẽ ghi khi khác số đang có; trùng email, không thấy, số sai báo rõ; ghi lại thay số cũ")
def _bang_phep():
	bg, loi = ch.doc_bang_phep([["Bảng phép"], ["Email", "Nhân viên", "Số ngày phép đã dùng"], ["A@x.vn", "Một", 2], ["b@x.vn", "Hai", "1,5"],
		["a@x.vn", "Một lặp", 1], ["z@x.vn", "Lạ", 1], ["c@x.vn", "Ba", 0.3], ["d@x.vn", "Bốn", 3]])
	la("không lỗi", loi, "")
	la("số", [ch.so_phep(x) for x in ("2", "1,5", 0.3, "", -1, "abc")], [2.0, 1.5, False, None, False, False])
	co = {"a@x.vn": {"ho_so": "HS-A", "ho_ten": "Một", "phep_ipos": ""}, "b@x.vn": {"ho_so": "HS-B", "ho_ten": "Hai", "phep_ipos": ""},
		"c@x.vn": {"ho_so": "HS-C", "ho_ten": "Ba", "phep_ipos": ""},
		"d@x.vn": {"ho_so": "HS-D", "ho_ten": "Bốn", "phep_ipos": json.dumps({"2027": {"phep": {"so": 3}}})}}
	kh = ch.ke_hoach_phep(bg, co, "phep", 2027)
	la("kết quả", [d["kq"] for d in kh["dong"]], ["se_ghi", "se_ghi", "loi", "khong_thay", "loi", "giu"])
	la("đếm", kh["dem"], {"se_ghi": 2, "loi": 2, "khong_thay": 1, "giu": 1})
	moi = json.loads(ch.ghi_phep(json.dumps({"2027": {"phep": {"so": 3}, "kl": {"so": 1}}}), "phep", 2027, 5, "kt@x.vn", "2027-01-05 09:00:00"))
	la("thay số cũ, giữ loại khác", (moi["2027"]["phep"]["so"], moi["2027"]["kl"]["so"]), (5, 1))
	dung("tệp lạ", "thiếu cột" in ch.doc_bang_phep([["Tên"], ["x"]])[1])


# ------------------------------------------------------------- hồ sơ giám đốc

@ca("v794 anh Việt 12/12: giám đốc gửi hồ sơ của chính mình là duyệt luôn; người khác (hay giám đốc gửi hồ sơ người khác) vẫn chờ duyệt")
def _tu_duyet():
	la("giám đốc chính chủ", hs_m.tu_duyet_chu({"Giám đốc"}, True), True)
	la("giám đốc không phải chủ", hs_m.tu_duyet_chu({"Giám đốc"}, False), False)
	la("nhân viên chính chủ", hs_m.tu_duyet_chu({"Sales User"}, True), False)
	src = (GOC / "vagabond/ho_so_nhan_su.py").read_text()
	g = src[src.index("def gui(ma=None"):src.index("def _chuyen(")]
	# v917: danh sách thiếu đi qua MỘT hàm _thieu_cua (con_thieu_du, cộng phần Công việc ở tiệm).
	dung("vẫn kiểm thiếu (kể cả lời đồng ý) trước khi duyệt", g.index("_thieu_cua(doc)") < g.index("tu_duyet_chu("))
	dung("tạo hồ sơ Nhân viên như nút Duyệt", "_tao_nhan_vien(doc)" in g)
	js = (GOC / "vagabond/public/js/bep/83-ho-so-nhan-su.js").read_text()
	dung("bỏ dòng tự nén ảnh ở màn Căn cước", "tự nén ảnh và tự đặt tên" not in js)


# ------------------------------------------------------------- nối dây

@ca("v794 nối dây: lịch chạy, tin Zalo trong danh mục và bản Cài đặt trùng chữ, đường app, việc cần làm, doctype khoá đường ghi")
def _noi():
	hk = (GOC / "vagabond/hooks.py").read_text()
	for f in ("vagabond.luong_ky.tu_khoa", "vagabond.luong_ky.kiem_dang_gui", "vagabond.bien_dong_ns.ap_den_han"):
		dung("lịch " + f, f in hk)
	kz = (GOC / "vagabond/kenh_zalo.py").read_text()
	js = (GOC / "vagabond/public/js/cai_dat_loi_chung.js").read_text()
	for m in ("ns_khoa_ky", "ns_gui_luong", "ns_bien_dong"):
		t = re.search(r'"%s": \("([^"]*)",\s*"([^"]*)",\s*"([^"]*)",' % m, kz)
		dung("tin " + m + " có trong danh mục", bool(t))
		dung("tin " + m, bool(t) and ("%s: ['%s', '%s', '%s']" % (m, t.group(1), t.group(2), t.group(3)) in js))
	da = (GOC / "vagabond/duong_app.py").read_text()
	dung("đường app", '("NSBD", "Biến động nhân sự", "bien-dong-nhan-su")' in da)
	dung("việc cần làm", "bien_dong_ns.viec(nguoi, vai)" in (GOC / "vagabond/yeu_cau_ns.py").read_text())
	for d, co in (("vagabond_gui_luong", "vgb_luong_ky"), ("vagabond_bien_dong_ns", "vgb_bien_dong")):
		dung("doctype %s chặn ghi ngoài app" % d, co in (GOC / ("vagabond/vagabond/doctype/%s/%s.py" % (d, d))).read_text())
	j = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_gui_luong/vagabond_gui_luong.json").read_text())
	dung("khoá lượt gửi duy nhất", [f for f in j["fields"] if f["fieldname"] == "khoa"][0].get("unique") == 1)


@ca("v794 màn Biến động nhân sự, thẻ Gửi Phòng Nhân sự, Phép đã dùng từ iPOS chạy thật trong DOM giả (hanh_vi/nhan_su_phan_2_794.js)")
def _hanh_vi():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/nhan_su_phan_2_794.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la("node xanh", (r.returncode, r.stderr[-600:]), (0, ""))
	dung("đủ ca", "ca dat" in r.stdout)

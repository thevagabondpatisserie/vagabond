# -*- coding: utf-8 -*-
"""v699 Onboard nhân viên mới (nhân sự đợt 1a, #632; tài liệu PR #628 mục 8).

Luồng anh Việt duyệt 28/11/2026: quản lý đề xuất (thấy và nhập được lương), Kế
toán hoặc giám đốc duyệt, duyệt xong mới gửi Phòng Nhân sự (email và Việc cần
làm), Phòng Nhân sự duyệt hoặc trả lại; chưa có tài khoản Phòng Nhân sự thì Kế
toán hoặc giám đốc ghi nhận thay.

Ca ở đây chạy phép THUẦN của vagabond/onboard.py (máy trạng thái và quyền, chuẩn
hoá phiếu, ngày hết thử việc, nội dung email, nhãn trên dòng ứng viên, cài đặt
0 khác để trống) và đối chiếu các bảng dùng chung giữa máy chủ và app. Hành vi
màn app nằm ở hanh_vi/onboard_app_699.js; chuỗi ghi thật trên ERPNext nằm ở
kiem_that/thu_onboard_699.py.
"""

import re
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import onboard as ob

GOC = Path(__file__).resolve().parents[3]
QL = {"VGB - Tuyển dụng"}
KT = {"Accounts Manager"}
GD = {"Giám đốc"}
PNS = {ob.VAI_PNS}

# Bảng ngày hết thử việc dùng chung với hanh_vi/onboard_app_699.js (cùng số).
BANG_HET = (
	("2026-12-01", 2, "2027-01-31"),
	("2026-12-31", 2, "2027-02-28"),
	("2026-12-30", 2, "2027-02-28"),
	("2026-12-28", 2, "2027-02-27"),
	("2027-11-30", 3, "2028-02-29"),
	("2026-01-31", 1, "2026-02-28"),
	("2026-03-15", 1, "2026-04-14"),
	("2026-10-01", 6, "2027-03-31"),
	("2026-12-01", 0, ""),
)


def _du(**k):
	d = {"ho_ten": "Phan Gia Huy", "sdt": "0900000318", "email": "giahuy@example.com", "bo_phan": "Giao hàng - VGB",
		"truong_bo_phan": "Người phụ trách Giao hàng", "ngay_bat_dau": "2026-12-01", "luong_chinh_thuc": 7000000,
		"ten_phu_cap": "Xe máy cá nhân", "phu_cap": 500000,
		# v728: nơi làm, hình thức, phân loại vào email (dữ liệu giả).
		"noi_lam": "Điểm bán Mẫu", "hinh_thuc": "Toàn thời gian", "phan_loai": "Chính thức",
		# v824: thời hạn hợp đồng bắt buộc khi đề xuất.
		"thoi_han_hd": "12 tháng",
		# v888: chức danh bắt buộc khi đề xuất; lương tháng thêm giờ chuẩn và ngày nghỉ.
		"chuc_danh": "Nhân viên giao hàng", "gio_chuan_tuan": 48, "ngay_nghi": "Nghỉ chủ nhật"}
	d.update(k)
	return d


@ca("v699 máy trạng thái onboard: đúng bước, đúng người; Phòng Nhân sự có tài khoản thì chỉ họ bấm, chưa có thì Kế toán, giám đốc ghi nhận thay")
def _may_trang_thai():
	kv = ob.kiem_viec
	la("quản lý đề xuất từ nháp", kv(ob.NHAP, "de_xuat", QL, True, False), ("", ob.CHO_DUYET))
	la("quản lý đề xuất lại sau khi bị trả", kv(ob.TRA_LAI, "de_xuat", QL, True, False)[1], ob.CHO_DUYET)
	la("đề xuất lại phiếu đã được Phòng Nhân sự duyệt về Chờ duyệt", kv(ob.PNS_DUYET, "de_xuat", QL, True, False)[1], ob.CHO_DUYET)
	dung("người không có quyền Tuyển dụng không lập phiếu", kv(ob.NHAP, "de_xuat", {"Stock User"}, False, False)[0])
	dung("đang chờ Phòng Nhân sự thì không sửa", kv(ob.DA_GUI, "luu", QL, True, False)[0])
	la("lưu nháp không đổi bước", kv(ob.CHO_DUYET, "luu", QL, True, False), ("", ob.CHO_DUYET))
	la("Kế toán duyệt", kv(ob.CHO_DUYET, "duyet", KT, False, False), ("", ob.DA_DUYET))
	la("giám đốc duyệt", kv(ob.CHO_DUYET, "duyet", GD, False, False)[1], ob.DA_DUYET)
	dung("quản lý tuyển dụng không tự duyệt", kv(ob.CHO_DUYET, "duyet", QL, True, False)[0])
	dung("Accounts User thường không duyệt lương", kv(ob.CHO_DUYET, "duyet", {"Accounts User"}, False, False)[0])
	dung("duyệt lần hai bị chặn (đã duyệt)", kv(ob.DA_DUYET, "duyet", KT, False, False)[0])
	dung("chưa duyệt thì không gửi", kv(ob.CHO_DUYET, "gui", KT, False, False)[0])
	la("duyệt rồi gửi", kv(ob.DA_DUYET, "gui", KT, False, False), ("", ob.DA_GUI))
	la("quản lý cũng gửi được phiếu đã duyệt", kv(ob.DA_DUYET, "gui", QL, True, False)[1], ob.DA_GUI)
	dung("gửi lần hai bị chặn", kv(ob.DA_GUI, "gui", KT, False, False)[0])
	la("chưa có tài khoản: Kế toán ghi nhận thay", kv(ob.DA_GUI, "pns_duyet", KT, False, False), ("", ob.PNS_DUYET))
	dung("chưa có tài khoản: quản lý không ghi nhận", kv(ob.DA_GUI, "pns_duyet", QL, True, False)[0])
	dung("có tài khoản: Kế toán không bấm thay", kv(ob.DA_GUI, "pns_duyet", KT, False, True)[0])
	la("có tài khoản: Phòng Nhân sự duyệt", kv(ob.DA_GUI, "pns_duyet", PNS, False, True), ("", ob.PNS_DUYET))
	la("Phòng Nhân sự trả lại về quản lý", kv(ob.DA_GUI, "pns_tra_lai", PNS, False, True), ("", ob.TRA_LAI))
	dung("Phòng Nhân sự không duyệt phiếu chưa gửi", kv(ob.DA_DUYET, "pns_duyet", PNS, False, True)[0])
	dung("Phòng Nhân sự không duyệt hộ đề xuất nội bộ", kv(ob.CHO_DUYET, "duyet", PNS, False, True)[0])
	dung("thao tác lạ bị chặn", kv(ob.NHAP, "xoa", GD, True, False)[0])
	# Bấm lần hai chỉ được coi là "đã xử lý" khi phiếu đã qua bước đó (bench v699 bắt:
	# trước đây Kế toán bấm thay lúc phiếu còn Đã gửi bị nuốt lỗi quyền thành "đã xử lý").
	dung("Phòng Nhân sự duyệt khi phiếu còn Đã gửi: chưa xử lý", not ob.da_xu_ly_truoc("pns_duyet", ob.DA_GUI))
	dung("duyệt khi phiếu đã gửi: đã xử lý", ob.da_xu_ly_truoc("duyet", ob.DA_GUI))
	dung("gửi khi phiếu còn Đã duyệt: chưa xử lý", not ob.da_xu_ly_truoc("gui", ob.DA_DUYET))
	dung("trả lại không bao giờ nuốt lỗi", not ob.da_xu_ly_truoc("tra_lai", ob.TRA_LAI))


@ca("v699 mọi cửa ghi phiếu onboard kiểm quyền xem trước khi trả màn (màn có lương)")
def _kiem_xem_truoc():
	import ast
	src = (GOC / "vagabond/onboard.py").read_text(encoding="utf-8")
	cay = ast.parse(src)
	ham = {n.name: n for n in cay.body if isinstance(n, ast.FunctionDef)}
	def goi_dau(ten):
		if ten == "cai_dat_xem":
			dung("cửa cấu hình dùng lõi đã kiểm vai", any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "_doc_cai_dat_xem" for n in ast.walk(ham[ten])))
			return goi_dau("_doc_cai_dat_xem")
		for n in ast.walk(ham[ten]):
			if isinstance(n, ast.Call) and getattr(n.func, "id", "") in ("_kiem_xem", "_chuyen", "_kiem_cai_dat"):
				return n.func.id
		return ""
	for ten in ("xem", "luu", "duyet", "tra_lai", "gui", "pns_duyet", "pns_tra_lai", "cai_dat_xem", "cai_dat_luu", "_chuyen"):
		dung("%s kiểm quyền" % ten, goi_dau(ten))
	dung("_chuyen kiểm quyền trước khi đọc phiếu", src.index("_kiem_xem()", src.index("def _chuyen")) < src.index("_doc_khoa(ma)", src.index("def _chuyen")))
	dung("luu kiểm quyền trước khi trả màn xung đột", src.index("_kiem_xem()", src.index("def luu")) < src.index("_xung_dot(doc, ban_luu)", src.index("def luu")))


@ca("v699 chuẩn hoá phiếu: đề xuất phải đủ mục (v824 thêm thời hạn hợp đồng); 0 tháng là không thử việc; ô trống lấy mặc định Cài đặt, không nuốt 0")
def _chuan_phieu():
	loi, gt = ob.chuan_phieu(_du(), {}, de_xuat=True)
	la("đủ thì không lỗi", loi, "")
	la("mặc định 85%", gt["ty_le_thu_viec"], 85.0)
	la("mặc định 2 tháng", gt["thang_thu_viec"], 2)
	la("hết thử việc tính sẵn", gt["het_thu_viec"], "2027-01-31")
	loi, gt = ob.chuan_phieu(_du(thang_thu_viec=0), {"thang_thu_viec": 3}, de_xuat=True)
	la("0 tháng giữ 0, không lấy 3 của Cài đặt", gt["thang_thu_viec"], 0)
	la("0 tháng không có ngày hết", gt["het_thu_viec"], None)
	loi, gt = ob.chuan_phieu(_du(), {"ty_le_thu_viec": 90.0, "thang_thu_viec": 1}, de_xuat=True)
	la("Cài đặt đã điền thì dùng", (gt["ty_le_thu_viec"], gt["thang_thu_viec"]), (90.0, 1))
	dung("thiếu lương thì không đề xuất", "Lương chính thức" in ob.chuan_phieu(_du(luong_chinh_thuc=None), {}, True)[0])
	dung("thiếu trưởng bộ phận", "Trưởng bộ phận" in ob.chuan_phieu(_du(truong_bo_phan=" "), {}, True)[0])
	# v917 (anh Việt 19/12/2026): email người mới không bắt buộc, mời bằng số điện thoại.
	la("thiếu email vẫn đề xuất được", ob.chuan_phieu(_du(email=""), {}, True)[0], "")
	dung("thiếu số điện thoại bị chặn", "Số điện thoại" in ob.chuan_phieu(_du(sdt=""), {}, True)[0])
	la("lưu nháp cho thiếu", ob.chuan_phieu(_du(luong_chinh_thuc=None, email=""), {}, False)[0], "")
	dung("email sai bị chặn", ob.chuan_phieu(_du(email="gia huy@"), {}, False)[0])
	dung("lương âm bị chặn", ob.chuan_phieu(_du(luong_chinh_thuc=-1), {}, False)[0])
	dung("thử việc 0% bị chặn", ob.chuan_phieu(_du(ty_le_thu_viec=0), {}, False)[0])
	dung("v824 thử việc 84% bị chặn (Điều 26 tối thiểu 85%)", ob.chuan_phieu(_du(ty_le_thu_viec=84), {}, False)[0])
	dung("thử việc quá 100% bị chặn", ob.chuan_phieu(_du(ty_le_thu_viec=101), {}, False)[0])
	dung("tháng lẻ bị chặn", ob.chuan_phieu(_du(thang_thu_viec=1.5), {}, False)[0])
	dung("có tiền phụ cấp mà thiếu tên", ob.chuan_phieu(_du(ten_phu_cap=""), {}, False)[0])
	dung("ngày sai bị chặn", ob.chuan_phieu(_du(ngay_bat_dau="31/12/2026"), {}, False)[0])


@ca("v699 ngày hết thử việc: cuối tháng, tháng 2 năm nhuận, qua năm, 0 tháng (cùng bảng với app)")
def _het():
	for bd, th, mong in BANG_HET:
		la("%s + %d tháng" % (bd, th), str(ob.het_thu_viec(bd, th) or ""), mong)


@ca("v699 đổi mục vào email: so theo giá trị, 7000000 và 7000000.0 là một; đổi lương mới tính là đổi")
def _doi():
	cu = _du(ty_le_thu_viec=85, thang_thu_viec=2)
	la("không đổi", ob.doi_khoa(cu, _du(luong_chinh_thuc=7000000.0, ty_le_thu_viec=85.0, thang_thu_viec="2")), [])
	la("đổi lương và ngày", ob.doi_khoa(cu, _du(luong_chinh_thuc=7500000, ngay_bat_dau="2026-12-02", ty_le_thu_viec=85, thang_thu_viec=2)),
		["ngay_bat_dau", "luong_chinh_thuc"])


@ca("v699 email onboard: đủ mục (v728 thêm nơi làm, hình thức, phân loại: 11 mục), tiền có dấu chấm, bản cập nhật ghi rõ mục đổi")
def _email():
	p = dict(_du(ten_bo_phan="Giao hàng", ty_le_thu_viec=85.0, thang_thu_viec=2), het_thu_viec="2027-01-31")
	td, than = ob.van_ban(p, {})
	la("tiêu đề mặc định", td, "Onboard nhân viên mới: Phan Gia Huy, bắt đầu 01/12/2026")
	dong = [d for d in than.split("\n") if re.match(r"^\d+\. ", d)]
	# v888 thêm mục 12 Thời giờ làm việc, 13 Bảo hiểm xã hội.
	la("đúng 13 mục, đúng thứ tự", [d.split(".")[0] for d in dong], [str(i) for i in range(1, 14)])
	dung("bộ phận hiện tên, không hiện mã", "Bộ phận: Giao hàng, chức danh: Nhân viên giao hàng, trưởng bộ phận" in than and "- VGB" not in than)
	dung("lương có dấu chấm và phụ cấp", "7.000.000 đ/tháng, phụ cấp xe máy cá nhân 500.000 đ/tháng" in than)
	dung("v824 thử việc một dòng: số tháng, ngày, 85%", "10. Thử việc: 2 tháng từ 01/12/2026 tới 31/01/2027, hưởng 85% lương chính thức" in than)
	dung("v824 hợp đồng sau thử việc", "11. Thời hạn hợp đồng: 12 tháng, hợp đồng lao động sau thử việc từ 01/02/2027 tới 31/01/2028" in than)
	td2, than2 = ob.van_ban(p, {}, doi=["luong_chinh_thuc"], lan=2)
	dung("bản cập nhật có dấu ở tiêu đề", td2.startswith("[Cập nhật lần 1] "))
	dung("bản cập nhật nói mục đổi", "Bản cập nhật: đổi lương chính thức." in than2)
	td3, _ = ob.van_ban(p, {"tieu_de_email": "Onboard {ho_ten} {sai_cho}"})
	la("mẫu tiêu đề sai chỗ trống thì dùng mẫu sẵn", td3, td)
	_, than4 = ob.van_ban(dict(p, thang_thu_viec=0), {})
	dung("0 tháng ghi không thử việc, 100%", "10. Thử việc: không thử việc, hưởng 100% lương chính thức từ ngày bắt đầu" in than4)
	dung("v824 0 tháng không còn chữ 85%", "85%" not in than4)
	html = ob.thu_html(td, than)
	dung("thư đi qua khuôn chung và đủ 11 nhãn", all(n in html for n in ("Họ và tên", "Số điện thoại", "Email", "Bộ phận",
		"Nơi làm", "Hình thức làm việc", "Phân loại nhân viên", "Ngày bắt đầu tính lương", "Lương chính thức", "Thử việc", "Thời hạn hợp đồng")))
	dung("thoát HTML trong ô người gõ", "&lt;b&gt;" in ob.thu_html(td, ob.van_ban(dict(p, ho_ten="<b>A</b>"), {})[1]))


@ca("v699 nhãn onboard trên dòng ứng viên: chỉ hiện từ bước đề nghị nhận việc; gửi hỏng là nhãn đỏ")
def _nhan():
	la("chưa tới bước", ob.nhan_ung_vien("Hẹn phỏng vấn", None), None)
	la("đề nghị mà chưa có phiếu", ob.nhan_ung_vien("Đề nghị nhận việc", None), ("Chưa đề xuất", "r"))
	la("đã nhận việc sau mốc mà chưa có phiếu", ob.nhan_ung_vien("Đã nhận việc", None, None, "2026-12-02 09:00:00"), ("Chưa đề xuất", "r"))
	la("đã nhận việc trước mốc (đã báo tay): không nhãn đỏ", ob.nhan_ung_vien("Đã nhận việc", None, None, "2026-11-20 09:00:00"), None)
	la("đã nhận việc không rõ lúc: coi là cũ", ob.nhan_ung_vien("Đã nhận việc", None), None)
	la("đề nghị nhận việc thì luôn nhắc dù cũ", ob.nhan_ung_vien("Đề nghị nhận việc", None, None, "2026-11-01 09:00:00"), ("Chưa đề xuất", "r"))
	la("chờ duyệt", ob.nhan_ung_vien("Đề nghị nhận việc", ob.CHO_DUYET), ("Chờ duyệt", "y"))
	la("đã gửi", ob.nhan_ung_vien("Đề nghị nhận việc", ob.DA_GUI, "da_gui"), ("Đã gửi onboard", "g"))
	la("gửi hỏng", ob.nhan_ung_vien("Đề nghị nhận việc", ob.DA_GUI, "loi"), ("Gửi chưa được", "r"))
	la("hàng đợi email", [ob.tinh_trang_email(x) for x in ("Sent", "Error", "Not Sent", "")], ["da_gui", "loi", "dang_gui", ""])
	for t in ob.TRANG_THAI:
		n = ob.nhan_ung_vien("Đã nhận việc", t)
		dung("nhãn %s ngắn, có màu" % t, n and len(n[0]) <= 18 and n[1] in "rybg")


@ca("v699 Cài đặt nhân sự: để trống là mặc định, 0 tháng là không thử việc, email sai bị chặn")
def _cai_dat():
	la("chưa điền gì thì dùng mặc định", {k: ob.lay_cai_dat({})[k] for k in ob.MAC_DINH}, ob.MAC_DINH)
	la("0 tháng không bị thay bằng 2", ob.lay_cai_dat({"thang_thu_viec": 0})["thang_thu_viec"], 0)
	la("tắt đồng gửi giữ 0", ob.lay_cai_dat({"dong_gui_ke_toan": 0})["dong_gui_ke_toan"], 0)
	loi, gt = ob.kiem_cai_dat({"email_phong_nhan_su": "Nhansu@Example.com, ke-toan@example.com\nnhansu@example.com",
		"thang_thu_viec": "0", "ty_le_thu_viec": None, "tieu_de_email": "  ", "dong_gui_ke_toan": 1})
	la("không lỗi", loi, "")
	la("email gom, bỏ trùng, chữ thường", gt["email_phong_nhan_su"], "nhansu@example.com\nke-toan@example.com")
	la("0 tháng lưu 0", gt["thang_thu_viec"], 0)
	la("tỷ lệ trống lưu None (dùng mặc định)", gt["ty_le_thu_viec"], None)
	la("tiêu đề trống lưu None (dùng mẫu sẵn)", gt["tieu_de_email"], None)
	dung("email sai bị chặn", ob.kiem_cai_dat({"email_phong_nhan_su": "nhansu@"})[0])
	# Bench v699 bắt: Frappe ghi sẵn 0 cho ô số của Single lúc migrate. 0 chỉ là lựa chọn
	# của người dùng khi ô có trong da_cai.
	tu_dien = ob.doc_cai_dat([("ty_le_thu_viec", "0"), ("thang_thu_viec", "0"), ("dong_gui_ke_toan", "0")])
	la("0 Frappe tự ghi coi là chưa điền", {k: ob.lay_cai_dat(tu_dien)[k] for k in ob.SO_CAI_DAT}, {"ty_le_thu_viec": 85.0, "thang_thu_viec": 2, "dong_gui_ke_toan": 1})
	nguoi = ob.doc_cai_dat([("thang_thu_viec", "0"), ("dong_gui_ke_toan", "0"), ("ty_le_thu_viec", "90"), ("da_cai", '["dong_gui_ke_toan", "thang_thu_viec", "ty_le_thu_viec"]')])
	la("0 người dùng lưu thì giữ 0", (nguoi["thang_thu_viec"], nguoi["dong_gui_ke_toan"], nguoi["ty_le_thu_viec"]), (0, 0, 90.0))
	la("da_cai hỏng thì coi như chưa cài", ob.doc_cai_dat([("thang_thu_viec", "0"), ("da_cai", "{")])["thang_thu_viec"], None)
	dung("7 tháng bị chặn", ob.kiem_cai_dat({"thang_thu_viec": 7})[0])
	dung("0% bị chặn", ob.kiem_cai_dat({"ty_le_thu_viec": 0})[0])


@ca("v699 xoá theo hạn lưu: phiếu onboard chưa được Phòng Nhân sự duyệt xoá hết thông tin cá nhân và lương")
def _an_danh():
	a = ob.an_danh()
	for k in ("ho_ten", "sdt", "email", "truong_bo_phan", "luong_chinh_thuc", "phu_cap", "ten_phu_cap", "noi_dung_gui", "ly_do_tra_lai"):
		dung("xoá %s" % k, k in a and not (a[k] and k != "ho_ten"))
	la("đánh dấu đã xoá", a["da_an_danh"], 1)
	src = (GOC / "vagabond/tuyen_dung.py").read_text(encoding="utf-8")
	i = src.index("def xoa_het_han")
	dung("nhịp xoá ứng viên gọi xoá phiếu onboard", "onboard.xoa_theo_ung_vien(r[\"name\"])" in src[i:i + 2500])


@ca("v699 quyền một nguồn: vai Phòng Nhân sự trùng bảng vai cửa hàng; vai Cài đặt nhân sự bên app trùng máy chủ; Việc cần làm có loại onboard")
def _quyen():
	from vagabond import vai_cua_hang as vch
	dung("vai Phòng Nhân sự được dựng", any(m["vai"] == ob.VAI_PNS for m in vch.BANG_VAI))
	js = (GOC / "vagabond/public/js/bep/82-onboard.js").read_text(encoding="utf-8")
	m = re.search(r"var OB_VAI_CAI_DAT = \[(.*?)\];", js, re.S)
	la("vai Cài đặt nhân sự app = máy chủ", sorted(re.findall(r"'([^']+)'", m.group(1))), sorted(ob.VAI_DUYET))
	dung("không ô xổ danh sách", "<select" not in js)
	dung("không ô gõ tay tài khoản Phòng Nhân sự", "nscd_tk" not in js and "data-nscdtk" in js)
	from vagabond import viec_can_lam as vcl
	dung("loại onboard có trong danh sách chip", any(x[0] == "onboard" for x in vcl.LOAI_PHIEU))
	dung("Kế toán thấy loại onboard", vcl.thay_duoc("onboard", {"Accounts Manager"}))
	dung("giám đốc (chế độ siết) thấy loại onboard", vcl.thay_duoc("onboard", {"Giám đốc"}))
	dung("Phòng Nhân sự thấy loại onboard", vcl.thay_duoc("onboard", {ob.VAI_PNS}))
	dung("kho không thấy loại onboard", not vcl.thay_duoc("onboard", {"Stock User"}))


@ca("v699 doctype phiếu onboard: mọi đường ghi ngoài app bị chặn; mỗi ứng viên một phiếu; bộ phận là mã danh mục")
def _doctype():
	import json
	d = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_onboard/vagabond_onboard.json").read_text(encoding="utf-8"))
	f = {x["fieldname"]: x for x in d["fields"]}
	dung("ứng viên duy nhất", f["ung_vien"].get("unique") == 1)
	la("bộ phận là Link Department", (f["bo_phan"]["fieldtype"], f["bo_phan"].get("options")), ("Link", "Department"))
	la("các bước trùng máy chủ", f["trang_thai"]["options"].split("\n"), list(ob.TRANG_THAI))
	dung("không vai nào ngoài System Manager ghi được trên Desk", all(not p.get("write") for p in d["permissions"] if p["role"] != "System Manager"))
	py = (GOC / "vagabond/vagabond/doctype/vagabond_onboard/vagabond_onboard.py").read_text(encoding="utf-8")
	dung("controller chặn ghi không qua app", "vgb_onboard" in py and "frappe.throw" in py)


@ca("v699 màn onboard trên app chạy thật trong DOM giả (hanh_vi/onboard_app_699.js)")
def _app():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/onboard_app_699.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	m = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", m and int(m.group(1)) >= 8)
	# Ca "ngày hết thử việc" bên node đọc chính BANG_HET của tệp này, nên app và máy
	# chủ phải ra cùng ngày trên cùng bảng.
	dung("node đã chạy đủ bảng ngày hết", ("bang ngay het %d dong" % len(BANG_HET)) in r.stdout)
	# v824: bảng ngày hợp đồng của thu_onboard_824 cũng chạy bên node.
	from vagabond.khung.kiem_thu.thu_onboard_824 import BANG_HD
	dung("node đã chạy đủ bảng ngày hợp đồng", ("bang ngay hop dong %d dong" % len(BANG_HD)) in r.stdout)
	# v888: bảng câu bảo hiểm xã hội của thu_onboard_888 cũng chạy bên node.
	from vagabond.khung.kiem_thu.thu_onboard_888 import BANG_BHXH
	dung("node đã chạy đủ bảng bảo hiểm xã hội", ("bang bhxh %d dong" % len(BANG_BHXH)) in r.stdout)


@ca("v787 kế hoạch #731 phần 5: giữ tài khoản Phòng Nhân sự, công tắc duyệt trên app mặc định tắt; một nguồn quyết người làm bước Phòng Nhân sự")
def _pns_thao_tac():
	tk = {"tai_khoan_phong_nhan_su": "pns@example.com"}
	la("chưa lưu công tắc: tắt, Kế toán làm", (ob.lay_cai_dat(tk)["pns_thao_tac"], ob.lay_cai_dat(tk)["pns_duyet"]), (0, False))
	la("tắt (0) đọc là tắt", ob.lay_cai_dat(dict(tk, pns_thao_tac="0"))["pns_duyet"], False)
	la("bật mà có tài khoản: Phòng Nhân sự làm", ob.lay_cai_dat(dict(tk, pns_thao_tac="1"))["pns_duyet"], True)
	la("bật mà chưa chọn tài khoản: Kế toán làm", ob.lay_cai_dat({"pns_thao_tac": "1"})["pns_duyet"], False)
	la("lưu từ màn: bật 1, tắt 0", [ob.kiem_cai_dat({"pns_thao_tac": v})[1].get("pns_thao_tac") for v in (1, 0, None, "1")], [1, 0, 0, 1])
	dung("màn không gửi công tắc thì không ghi đè", "pns_thao_tac" not in ob.kiem_cai_dat({"email_phong_nhan_su": "a@example.com"})[1])
	# Ba mô đun đọc cùng một hàm; không còn chỗ tự đọc ô tài khoản để quyết người duyệt.
	goc = Path(__file__).resolve().parents[2]
	for ten in ("onboard.py", "ho_so_nhan_su.py", "thu_viec.py"):
		nd = (goc / ten).read_text(encoding="utf-8")
		cho = [i + 1 for i, d in enumerate(nd.splitlines())
			if '["tai_khoan_phong_nhan_su"]' in d and "ra[" not in d and "tk = cd[" not in d]
		la("%s không tự đọc ô tài khoản" % ten, cho, [])
	for ten in ("ho_so_nhan_su.py", "thu_viec.py"):
		dung("%s gọi onboard.pns_lam_tren_app" % ten, "pns_lam_tren_app()" in (goc / ten).read_text(encoding="utf-8"))


@ca("v787 Codex #737: công tắc tắt thì vai Phòng Nhân sự chỉ xem ở mọi đường thao tác (mời, ghi nhận thử việc iPOS, duyệt yêu cầu, xếp lịch, sửa giờ)")
def _pns_chi_xem():
	import unittest.mock as um
	from vagabond import cham_cong as cc, ho_so_nhan_su as hs_m, moi_nhan_vien as mnv, thu_viec as tv
	P, KT = {ob.VAI_PNS}, {"Accounts Manager"}
	for bat in (False, True):
		with um.patch.object(ob, "pns_lam_tren_app", lambda: bat):
			la("bật=%s: thao tác của vai Phòng Nhân sự" % bat,
				[ob.pns_thao_tac_duoc(P), tv._pns_thao_tac(P), mnv._quyen(P)[0], cc.pns_chuc(P, "duyet"), cc.pns_chuc(P, "xep_lich"),
					ob.VAI_PNS in cc.vai_sua_cong(P), hs_m.thao_tac_duoc(P)], [bat] * 7)
			la("bật=%s: xem bảng công, xuất tệp vẫn được" % bat, [cc.pns_chuc(P, "bang_cong"), cc.pns_chuc(P, None)], [True, True])
			la("bật=%s: Kế toán, giám đốc thao tác hồ sơ" % bat, [hs_m.thao_tac_duoc(KT), hs_m.thao_tac_duoc({"Giám đốc"})], [True, True])
			la("bật=%s: Phòng Nhân sự vẫn xem hồ sơ" % bat, hs_m.xem_duoc(P, False), True)
			la("bật=%s: Kế toán không đổi" % bat, [ob.pns_thao_tac_duoc(KT), cc.pns_chuc(KT, "duyet"), cc.vai_sua_cong(KT)], [False, False, KT])
	with um.patch.object(ob, "pns_lam_tren_app", lambda: False):
		la("sửa giờ: bỏ đúng vai Phòng Nhân sự, giữ vai khác", sorted(cc.vai_sua_cong({ob.VAI_PNS, "Bếp trưởng"})), ["Bếp trưởng"])
	# Ca chốt: các đường thao tác không còn tự đọc vai Phòng Nhân sự trần.
	goc = Path(__file__).resolve().parents[2]
	for ten, mau in (("yeu_cau_ns.py", "cc.VAI_PNS in vai"), ("moi_nhan_vien.py", "or la_pns(vai)"), ("thu_viec.py", "(la_pns(vai) or la_nguoi_duyet(vai))"),
			("cham_cong.py", "la_ke_toan_gd(vai) or VAI_PNS in vai:\n\t\treturn True, set(), set()"),
			("chuyen_ho_so.py", "hs_m.xem_duoc(_vai(), False)"), ("ho_so_nhan_su.py", "if not (xem_duoc(_vai(), False) or _co_tuyen_dung())"),
			("thu_viec.py", '"chuyen_ho_so": 1 if xem_hs')):
		dung("%s không còn mẫu cũ" % ten, mau not in (goc / ten).read_text(encoding="utf-8"))

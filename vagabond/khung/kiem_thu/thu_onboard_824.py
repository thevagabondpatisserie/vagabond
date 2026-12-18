# -*- coding: utf-8 -*-
"""v824 phiếu onboard đủ ý cho Phòng Nhân sự (anh Việt 15/12/2026).

Phòng Nhân sự bên ngoài phải hỏi lại Kế toán hai chuyện: phiếu ghi "Lương thử việc 85%" cùng
"không thử việc", và "ký hợp đồng bao lâu". Từ v824:
- không thử việc thì lương 100%, email gộp một dòng Thử việc, không còn chữ 85%;
- phiếu bắt buộc Thời hạn hợp đồng khi đề xuất, email ghi ngày bắt đầu và ngày cuối hợp đồng;
- lương thử việc từ 85% (Bộ luật Lao động, Điều 26).

Ca ở đây chạy phép THUẦN của vagabond/onboard.py; màn app chạy thật trong DOM giả ở
hanh_vi/onboard_app_699.js (ca v824 đọc BANG_HD của tệp này để app và máy chủ ra cùng ngày).
"""

import json
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import onboard as ob
from vagabond import thu_viec as tv

GOC = Path(__file__).resolve().parents[3]

# (ngày bắt đầu tính lương, số tháng thử việc, thời hạn, ngày bắt đầu hợp đồng, ngày cuối hợp đồng)
BANG_HD = (
	("2026-12-16", 0, "12 tháng", "2026-12-16", "2027-12-15"),
	("2026-12-16", 0, "6 tháng", "2026-12-16", "2027-06-15"),
	("2026-12-01", 2, "12 tháng", "2027-02-01", "2028-01-31"),
	("2026-12-31", 2, "1 tháng", "2027-03-01", "2027-03-31"),
	("2027-01-31", 0, "1 tháng", "2027-01-31", "2027-02-28"),
	("2028-01-31", 0, "1 tháng", "2028-01-31", "2028-02-29"),
	("2026-11-30", 3, "36 tháng", "2027-03-01", "2030-02-28"),
	("2026-12-16", 0, "Không xác định thời hạn", "2026-12-16", ""),
	("2026-12-16", 2, "", "2027-02-16", ""),
)


def _du(**k):
	d = {"ho_ten": "Người Mới Giả", "sdt": "0900000824", "email": "nguoimoi@example.com", "bo_phan": "Bán hàng - VGB",
		"truong_bo_phan": "Người phụ trách Bán hàng", "ngay_bat_dau": "2026-12-16", "cach_tinh_luong": "Theo giờ",
		"luong_gio": 28000, "noi_lam": "Xưởng Mẫu", "hinh_thuc": "Thời vụ", "phan_loai": "Chính thức",
		"ty_le_thu_viec": 85, "thang_thu_viec": 0, "thoi_han_hd": "6 tháng",
		# v888: chức danh bắt buộc khi đề xuất.
		"chuc_danh": "Nhân viên bán hàng"}
	d.update(k)
	return d


@ca("v824 ngày hợp đồng: không thử việc tính từ ngày bắt đầu, có thử việc từ ngày sau khi hết thử việc; cuối tháng, năm nhuận, không xác định thời hạn")
def _bang():
	for bd, th, han, mong_bd, mong_het in BANG_HD:
		la("%s, %d tháng thử việc, %s: bắt đầu" % (bd, th, han), str(ob.bat_dau_hd(bd, th) or ""), mong_bd)
		la("%s, %d tháng thử việc, %s: ngày cuối" % (bd, th, han), str(ob.het_hd(bd, th, han) or ""), mong_het)
	la("số tháng", [ob.thang_hd(x) for x in ob.THOI_HAN_HD], [1, 3, 6, 12, 24, 36, None])
	la("chưa có ngày bắt đầu", (ob.bat_dau_hd(None, 2), ob.het_hd("", 0, "12 tháng")), (None, None))


@ca("v824 không thử việc là 100%: chuẩn hoá lưu 100 dù ô hay Cài đặt đang 85; có thử việc thì từ 85 tới 100")
def _ty_le():
	loi, gt = ob.chuan_phieu(_du(), {}, de_xuat=True)
	la("0 tháng: lưu 100", (loi, gt["ty_le_thu_viec"], gt["thang_thu_viec"]), ("", 100.0, 0))
	loi, gt = ob.chuan_phieu(_du(ty_le_thu_viec=None), {"ty_le_thu_viec": 90, "thang_thu_viec": 0}, de_xuat=True)
	la("0 tháng từ Cài đặt: vẫn 100", (loi, gt["ty_le_thu_viec"]), ("", 100.0))
	loi, gt = ob.chuan_phieu(_du(thang_thu_viec=2), {}, de_xuat=True)
	la("2 tháng giữ 85", (loi, gt["ty_le_thu_viec"]), ("", 85.0))
	la("2 tháng 84% bị chặn", ob.chuan_phieu(_du(thang_thu_viec=2, ty_le_thu_viec=84), {}, False)[0], ob.LOI_TY_LE)
	la("0 tháng ô 84 cũ không chặn (không thử việc thì không có lương thử việc)", ob.chuan_phieu(_du(ty_le_thu_viec=84), {}, False)[0], "")
	la("Cài đặt nhân sự 80% bị chặn", ob.kiem_cai_dat({"ty_le_thu_viec": 80})[0], ob.LOI_TY_LE)
	la("Cài đặt 85% được", ob.kiem_cai_dat({"ty_le_thu_viec": 85})[0], "")
	la("tỷ lệ có hiệu lực", [ob.ty_le_tv(0, 85), ob.ty_le_tv(None, 85), ob.ty_le_tv("2", 85), ob.ty_le_tv(1, "loi")], [100.0, 100.0, 85, "loi"])


@ca("v824 thời hạn hợp đồng: bắt buộc khi đề xuất, lưu nháp cho thiếu, chỉ nhận giá trị trong danh sách")
def _bat_buoc():
	la("đề xuất thiếu", ob.chuan_phieu(_du(thoi_han_hd=""), {}, de_xuat=True)[0], "Còn thiếu: Thời hạn hợp đồng.")
	la("lưu nháp cho thiếu", ob.chuan_phieu(_du(thoi_han_hd=None), {}, de_xuat=False), ("", ob.chuan_phieu(_du(thoi_han_hd=""), {}, False)[1]))
	dung("chữ lạ bị chặn", ob.chuan_phieu(_du(thoi_han_hd="60 tháng"), {}, False)[0].startswith("Thời hạn hợp đồng chọn"))
	la("vào nhóm ô khoá (đổi phải duyệt lại)", ("thoi_han_hd" in ob.O_KHOA, ob.TEN_O["thoi_han_hd"]), (True, "Thời hạn hợp đồng"))
	la("đổi thời hạn tính là đổi", ob.doi_khoa(_du(), _du(thoi_han_hd="12 tháng")), ["thoi_han_hd"])


@ca("v824 phiếu cũ: 0 tháng mà còn ghi 85% không tính là đổi khi mở lại hay lưu; email ghi 100%, không còn chữ 85%")
def _phieu_cu():
	cu = _du(ty_le_thu_viec=85.0, thoi_han_hd="")
	moi = ob.chuan_phieu(cu, {}, de_xuat=False)[1]
	la("lưu lại phiếu cũ không đổi gì", ob.doi_khoa(cu, moi), [])
	la("2 tháng đổi tỷ lệ vẫn là đổi", ob.doi_khoa(_du(thang_thu_viec=2), _du(thang_thu_viec=2, ty_le_thu_viec=90)), ["ty_le_thu_viec"])
	_, than = ob.van_ban(cu, {})
	dung("email không còn 85%", "85%" not in than)
	dung("dòng thử việc 100% lương giờ", "10. Thử việc: không thử việc, hưởng 100% lương giờ từ ngày bắt đầu" in than)
	# v888: mục 11 nay là Bảo hiểm xã hội khi phiếu chưa chọn thời hạn.
	dung("phiếu cũ chưa chọn thời hạn thì không có dòng thời hạn", "Thời hạn hợp đồng" not in than)


@ca("v824 email đủ hai câu Phòng Nhân sự từng hỏi: thử việc một dòng kèm tiền một giờ, thời hạn hợp đồng có ngày")
def _email():
	p = ob.chuan_phieu(_du(), {}, de_xuat=True)[1]
	p["ten_bo_phan"] = "Bán hàng"
	_, than = ob.van_ban(p, {})
	dung("không thử việc", "10. Thử việc: không thử việc, hưởng 100% lương giờ từ ngày bắt đầu" in than)
	dung("thời hạn 6 tháng có ngày", "11. Thời hạn hợp đồng: 6 tháng, hợp đồng lao động từ 16/12/2026 tới 15/06/2027" in than)
	p2 = ob.chuan_phieu(_du(thang_thu_viec=2, thoi_han_hd="Không xác định thời hạn"), {}, de_xuat=True)[1]
	_, than2 = ob.van_ban(p2, {})
	dung("có thử việc: số tháng, ngày, tỷ lệ và tiền một giờ",
		"10. Thử việc: 2 tháng từ 16/12/2026 tới 15/02/2027, hưởng 85% lương giờ (23.800 đ/giờ)" in than2)
	dung("không xác định thời hạn, sau thử việc", "11. Thời hạn hợp đồng: Không xác định thời hạn, hợp đồng lao động sau thử việc từ 16/02/2027" in than2)
	p3 = ob.chuan_phieu(_du(cach_tinh_luong="Theo tháng", luong_chinh_thuc=8000000, thang_thu_viec=1, gio_chuan_tuan=48, ngay_nghi="Nghỉ chủ nhật"), {}, de_xuat=True)[1]
	dung("theo tháng ghi lương chính thức, không ghi tiền giờ", "hưởng 85% lương chính thức\n" in ob.van_ban(p3, {})[1] + "\n")
	html = ob.thu_html(*ob.van_ban(p, {}))
	dung("thư HTML có hai nhãn mới", "Thử việc" in html and "Thời hạn hợp đồng" in html)


@ca("v824 doctype có ô Thời hạn hợp đồng cùng danh sách máy chủ; màn nhận danh sách chip; phiếu đánh giá thử việc mở với thời hạn đã ghi")
def _cau_truc():
	dt = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_onboard/vagabond_onboard.json").read_text(encoding="utf-8"))
	o = {f["fieldname"]: f for f in dt["fields"]}
	la("ô Select đúng danh sách", (o["thoi_han_hd"]["fieldtype"], o["thoi_han_hd"]["options"].split("\n")[1:]), ("Select", list(ob.THOI_HAN_HD)))
	dung("field_order có ô", "thoi_han_hd" in dt["field_order"])
	dung("đẩy mốc modified", dt["modified"] >= "2026-12-15")
	la("đánh giá thử việc: 12 tháng giữ", tv.thoi_han_tu_onboard("12 tháng"), "12 tháng")
	la("đánh giá thử việc: không xác định giữ", tv.thoi_han_tu_onboard(ob.KHONG_XD), ob.KHONG_XD)
	la("đánh giá thử việc: 6 tháng, rỗng về Theo Phòng Nhân sự", [tv.thoi_han_tu_onboard("6 tháng"), tv.thoi_han_tu_onboard(None)],
		[tv.THOI_HAN_HD[0], tv.THOI_HAN_HD[0]])

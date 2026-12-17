# -*- coding: utf-8 -*-
"""v888 (#793 mục Onboard) bốn câu Phòng Nhân sự từng hỏi lại, anh Việt chốt 17/12/2026.

1. Chức danh là ô gõ, bắt buộc khi đề xuất, vào email cùng dòng Bộ phận.
2. Giờ chuẩn theo bộ phận, có bộ phận không nghỉ thứ 7: phiếu ghi giờ một tuần (tối đa 48,
   Bộ luật Lao động Điều 105) và ngày nghỉ; phiếu mới điền sẵn theo phiếu gần nhất cùng bộ phận.
   Lương tháng bắt buộc hai ô này khi đề xuất; lương giờ thì không.
3. Ký hợp đồng lao động thì đóng bảo hiểm xã hội từ tháng đầu của hợp đồng.
4. Thực tập sinh ký thoả thuận thực tập, không đóng bảo hiểm xã hội.

Ca ở đây chạy phép THUẦN của vagabond/onboard.py; màn app chạy thật trong DOM giả ở
hanh_vi/onboard_app_699.js (ca v888 đọc BANG_BHXH của tệp này để app và máy chủ ra cùng tháng).
"""

import json
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import onboard as ob

GOC = Path(__file__).resolve().parents[3]

# (ngày bắt đầu tính lương, số tháng thử việc, phân loại, câu bảo hiểm xã hội trên màn app)
BANG_BHXH = (
	("2026-12-16", 0, "Chính thức", "Đóng từ tháng 12/2026, tháng đầu của hợp đồng lao động"),
	("2026-12-01", 2, "Chính thức", "Đóng từ tháng 02/2027, tháng đầu của hợp đồng lao động"),
	("2026-11-30", 1, "Chính thức", "Đóng từ tháng 12/2026, tháng đầu của hợp đồng lao động"),
	("2026-12-31", 2, "Chính thức", "Đóng từ tháng 03/2027, tháng đầu của hợp đồng lao động"),
	("2026-12-16", 2, "Thực tập", "Không đóng, thực tập sinh ký thoả thuận thực tập"),
	("", 0, "Chính thức", ""),
)


def _du(**k):
	d = {"ho_ten": "Người Mới Giả", "sdt": "0900000888", "email": "nguoimoi@example.com", "bo_phan": "Văn phòng - VGB",
		"chuc_danh": "Nhân viên kế toán", "truong_bo_phan": "Người phụ trách Văn phòng", "ngay_bat_dau": "2026-12-16",
		"cach_tinh_luong": "Theo tháng", "luong_chinh_thuc": 9000000, "noi_lam": "Xưởng Mẫu", "hinh_thuc": "Toàn thời gian",
		"phan_loai": "Chính thức", "ty_le_thu_viec": 85, "thang_thu_viec": 0, "thoi_han_hd": "12 tháng",
		"gio_chuan_tuan": 44, "ngay_nghi": "Nghỉ thứ 7 và CN"}
	d.update(k)
	return d


@ca("v888 chức danh: ô gõ bắt buộc khi đề xuất, lưu nháp cho thiếu, cắt 140 ký tự, vào nhóm ô khoá")
def _chuc_danh():
	la("đề xuất thiếu", ob.chuan_phieu(_du(chuc_danh=" "), {}, de_xuat=True)[0], "Còn thiếu: Chức danh.")
	la("lưu nháp cho thiếu", ob.chuan_phieu(_du(chuc_danh=None), {}, de_xuat=False)[0], "")
	la("cắt khoảng trắng và 140 ký tự", (ob.chuan_phieu(_du(chuc_danh="  Baker  "), {})[1]["chuc_danh"],
		len(ob.chuan_phieu(_du(chuc_danh="x" * 300), {})[1]["chuc_danh"])), ("Baker", 140))
	la("ô khoá", [k in ob.O_KHOA for k in ("chuc_danh", "gio_chuan_tuan", "ngay_nghi")], [True] * 3)
	la("đổi chức danh tính là đổi", ob.doi_khoa(_du(), _du(chuc_danh="Baker")), ["chuc_danh"])


@ca("v888 giờ chuẩn và ngày nghỉ: 1 tới 48 giờ, ngày nghỉ trong danh sách; lương tháng bắt buộc, lương giờ không; 44 và 44.0 là một")
def _gio():
	la("44 giờ, nghỉ thứ 7 và CN", ob.chuan_phieu(_du(), {}, de_xuat=True)[1]["gio_chuan_tuan"], 44.0)
	for v in (-1, 49, 48.5, "abc"):
		dung("giờ %r bị chặn" % (v,), ob.chuan_phieu(_du(gio_chuan_tuan=v), {}, False)[0].startswith("Giờ chuẩn một tuần là số giờ"))
	la("48 được", ob.chuan_phieu(_du(gio_chuan_tuan="48"), {}, True)[0], "")
	dung("ngày nghỉ lạ bị chặn", ob.chuan_phieu(_du(ngay_nghi="Nghỉ thứ 2"), {}, False)[0].startswith("Ngày nghỉ trong tuần chọn"))
	la("lương tháng thiếu cả hai", ob.chuan_phieu(_du(gio_chuan_tuan=None, ngay_nghi=""), {}, True)[0],
		"Còn thiếu: Giờ chuẩn một tuần, Ngày nghỉ trong tuần.")
	la("lương giờ không bắt buộc", ob.chuan_phieu(_du(cach_tinh_luong="Theo giờ", luong_gio=30000, gio_chuan_tuan=None, ngay_nghi=""), {}, True)[0], "")
	# Codex #852 vòng 2: ERPNext lưu ô Float trống thành 0; mở lại phiếu gửi 0 lên thì là "chưa điền",
	# không phải giờ sai (sổ mẫu lỗi loại 10).
	la("lương giờ, giờ 0 sau khi lưu: không chặn, lưu trống", (lambda r: (r[0], r[1].get("gio_chuan_tuan")))(
		ob.chuan_phieu(_du(cach_tinh_luong="Theo giờ", luong_gio=30000, gio_chuan_tuan=0, ngay_nghi=""), {}, True)), ("", None))
	la("lương tháng, giờ 0: báo thiếu, không báo sai", ob.chuan_phieu(_du(gio_chuan_tuan=0.0), {}, True)[0], "Còn thiếu: Giờ chuẩn một tuần.")
	la("0 và trống không tính là đổi", ob.doi_khoa(_du(gio_chuan_tuan=0), _du(gio_chuan_tuan=None)), [])
	la("44 và 44.0 không tính là đổi", ob.doi_khoa(_du(gio_chuan_tuan=44), _du(gio_chuan_tuan=44.0)), [])
	la("câu giờ làm", [ob.dong_gio_lam(_du()), ob.dong_gio_lam(_du(gio_chuan_tuan=48, ngay_nghi="Nghỉ chủ nhật")),
		ob.dong_gio_lam(_du(gio_chuan_tuan=40.5, ngay_nghi="Nghỉ xoay ca")), ob.dong_gio_lam(_du(gio_chuan_tuan=None, ngay_nghi=""))],
		["44 giờ một tuần, nghỉ thứ 7 và chủ nhật", "48 giờ một tuần, nghỉ chủ nhật", "40,5 giờ một tuần, nghỉ một ngày theo ca xoay", ""])


@ca("v888 giờ chuẩn theo bộ phận: lấy phiếu gần nhất có đủ giờ và ngày nghỉ của từng bộ phận, bỏ dòng thiếu hay lạ")
def _theo_bo_phan():
	rows = [
		{"bo_phan": "Bếp - VGB", "gio_chuan_tuan": 0, "ngay_nghi": "Nghỉ chủ nhật"},
		{"bo_phan": "Bếp - VGB", "gio_chuan_tuan": 48, "ngay_nghi": "Nghỉ xoay ca"},
		{"bo_phan": "Bếp - VGB", "gio_chuan_tuan": 40, "ngay_nghi": "Nghỉ chủ nhật"},
		{"bo_phan": "Văn phòng - VGB", "gio_chuan_tuan": 44, "ngay_nghi": "Nghỉ thứ 2"},
		{"bo_phan": "Văn phòng - VGB", "gio_chuan_tuan": 40, "ngay_nghi": "Nghỉ thứ 7 và CN"},
		{"bo_phan": "", "gio_chuan_tuan": 40, "ngay_nghi": "Nghỉ chủ nhật"},
	]
	la("mỗi bộ phận lấy dòng mới nhất hợp lệ", ob.lich_theo_bo_phan(rows), {
		"Bếp - VGB": {"gio_chuan_tuan": 48.0, "ngay_nghi": "Nghỉ xoay ca"},
		"Văn phòng - VGB": {"gio_chuan_tuan": 40.0, "ngay_nghi": "Nghỉ thứ 7 và CN"}})
	la("không có phiếu", ob.lich_theo_bo_phan(None), {})
	# Codex #852: chỉ phiếu đã qua người duyệt làm mẫu (nháp, chờ duyệt, trả lại thì không).
	la("trạng thái làm mẫu", set(ob.TT_LAM_MAU_LICH), {ob.DA_DUYET, ob.DA_GUI, ob.PNS_DUYET})


@ca("v888 bảo hiểm xã hội và thoả thuận thực tập: đóng từ tháng đầu hợp đồng lao động (sau thử việc), thực tập không đóng")
def _bhxh():
	la("không thử việc", ob.dong_bhxh(_du()), "đóng từ tháng 12/2026, tháng đầu của hợp đồng lao động")
	la("thử việc 2 tháng từ 01/12", ob.dong_bhxh(_du(ngay_bat_dau="2026-12-01", thang_thu_viec=2)), "đóng từ tháng 02/2027, tháng đầu của hợp đồng lao động")
	la("thực tập", ob.dong_bhxh(_du(phan_loai="Thực tập")), "không đóng, thực tập sinh ký thoả thuận thực tập")
	la("phiếu cũ ghi Thực tập ở ô hình thức", ob.dong_bhxh(_du(phan_loai="", hinh_thuc="Thực tập")), "không đóng, thực tập sinh ký thoả thuận thực tập")
	la("chưa có ngày", ob.dong_bhxh(_du(ngay_bat_dau=None)), "")
	la("giấy ký", [ob.giay_ky(_du()), ob.giay_ky(_du(phan_loai="Thực tập"))], ["hợp đồng lao động", "thoả thuận thực tập"])
	la("câu thời hạn thực tập", ob.dong_hd(_du(phan_loai="Thực tập", thoi_han_hd="3 tháng")), "3 tháng, thoả thuận thực tập từ 16/12/2026 tới 15/03/2027")
	# Bảng chung với app: câu trên màn viết hoa chữ đầu, máy chủ viết thường trong email.
	for bd, th, pl, mong in BANG_BHXH:
		la("bảng %s %d %s" % (bd, th, pl), ob.dong_bhxh(_du(ngay_bat_dau=bd or None, thang_thu_viec=th, phan_loai=pl)), mong[:1].lower() + mong[1:])


@ca("v888 email: chức danh cùng dòng Bộ phận, giờ làm và bảo hiểm xã hội đánh số nối tiếp; thực tập ghi Thời hạn thực tập; phiếu cũ giữ 11 mục")
def _email():
	p = ob.chuan_phieu(_du(), {}, de_xuat=True)[1]
	p["ten_bo_phan"] = "Văn phòng"
	_, than = ob.van_ban(p, {})
	dung("dòng 4 có chức danh", "4. Bộ phận: Văn phòng, chức danh: Nhân viên kế toán, trưởng bộ phận: Người phụ trách Văn phòng" in than)
	dung("11 thời hạn hợp đồng", "11. Thời hạn hợp đồng: 12 tháng, hợp đồng lao động từ 16/12/2026 tới 15/12/2027" in than)
	dung("12 giờ làm", "12. Thời giờ làm việc: 44 giờ một tuần, nghỉ thứ 7 và chủ nhật" in than)
	dung("13 BHXH", "13. Bảo hiểm xã hội: đóng từ tháng 12/2026, tháng đầu của hợp đồng lao động" in than)
	tt = ob.chuan_phieu(_du(phan_loai="Thực tập", thoi_han_hd="3 tháng"), {}, de_xuat=True)[1]
	_, than2 = ob.van_ban(tt, {})
	dung("thực tập: thời hạn thực tập", "11. Thời hạn thực tập: 3 tháng, thoả thuận thực tập từ 16/12/2026" in than2)
	dung("thực tập: không đóng BHXH", "13. Bảo hiểm xã hội: không đóng, thực tập sinh ký thoả thuận thực tập" in than2)
	# Phiếu tạo trước v888 (sổ mẫu lỗi loại 5): không có ba ô mới thì email như cũ, dòng 4 không đổi.
	cu = {k: v for k, v in _du(thoi_han_hd="").items() if k not in ("chuc_danh", "gio_chuan_tuan", "ngay_nghi")}
	_, than3 = ob.van_ban(cu, {})
	dung("phiếu cũ: dòng 4 như cũ", "4. Bộ phận: Văn phòng - VGB, trưởng bộ phận: Người phụ trách Văn phòng" in than3)
	dung("phiếu cũ chưa chọn thời hạn: BHXH là mục 11, không có giờ làm",
		"11. Bảo hiểm xã hội: đóng từ tháng 12/2026" in than3 and "Thời giờ làm việc" not in than3)
	html = ob.thu_html(*ob.van_ban(p, {}))
	dung("thư HTML có hai nhãn mới", "Thời giờ làm việc" in html and "Bảo hiểm xã hội" in html)
	la("phiếu cũ mở lại không tính là đổi", ob.doi_khoa(cu, ob.chuan_phieu(cu, {}, de_xuat=False)[1]), [])


@ca("v888 doctype có ba ô mới chỉ đọc trên Desk, danh sách ngày nghỉ khớp máy chủ, đẩy mốc modified")
def _cau_truc():
	dt = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_onboard/vagabond_onboard.json").read_text(encoding="utf-8"))
	o = {f["fieldname"]: f for f in dt["fields"]}
	la("kiểu ô", [o[k]["fieldtype"] for k in ("chuc_danh", "gio_chuan_tuan", "ngay_nghi")], ["Data", "Float", "Select"])
	la("danh sách ngày nghỉ", o["ngay_nghi"]["options"].split("\n")[1:], list(ob.NGAY_NGHI))
	la("chỉ đọc trên Desk (ghi qua app)", [o[k].get("read_only") for k in ("chuc_danh", "gio_chuan_tuan", "ngay_nghi")], [1, 1, 1])
	dung("field_order có ô", all(k in dt["field_order"] for k in ("chuc_danh", "gio_chuan_tuan", "ngay_nghi")))
	dung("đẩy mốc modified", dt["modified"] >= "2026-12-17")
	dung("chip ngày nghỉ tối đa 16 ký tự", all(len(x) <= 16 for x in ob.NGAY_NGHI))

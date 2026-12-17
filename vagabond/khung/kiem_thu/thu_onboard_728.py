# -*- coding: utf-8 -*-
"""v728 phiếu onboard: cách tính lương (theo tháng, theo giờ kèm lương giờ), hình thức
làm việc, phân loại nhân viên (chính thức, thực tập), nơi làm. Anh Việt chọn 07/12/2026.

Ca ở đây chạy phép THUẦN của vagabond/onboard.py. Màn app chạy thật trong DOM giả ở
hanh_vi/onboard_app_699.js (các ca v728); đường ghi thật ở kiem_that/thu_onboard_699.py.
"""

import ast
import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import onboard as ob

GOC = Path(__file__).resolve().parents[3]


def _du(**k):
	d = {"ho_ten": "Phan Gia Huy", "sdt": "0900000318", "email": "giahuy@example.com", "bo_phan": "Giao hàng - VGB",
		"truong_bo_phan": "Người phụ trách Giao hàng", "ngay_bat_dau": "2026-12-01", "luong_chinh_thuc": 7000000,
		"ten_phu_cap": "", "phu_cap": None, "noi_lam": "Điểm bán Mẫu", "hinh_thuc": "Bán thời gian", "phan_loai": "Chính thức",
		"thoi_han_hd": "12 tháng",
		# v888: chức danh bắt buộc khi đề xuất; lương tháng thêm giờ chuẩn và ngày nghỉ.
		"chuc_danh": "Nhân viên giao hàng", "gio_chuan_tuan": 48, "ngay_nghi": "Nghỉ chủ nhật"}
	d.update(k)
	return d


@ca("v728 cách tính lương: thiếu ô (phiếu cũ, bản app cũ) hay giá trị lạ là Theo tháng; Theo giờ bắt buộc lương giờ, bỏ trống lương tháng; Theo tháng bỏ lương giờ")
def _cach_tinh():
	for v, mong in ((None, "Theo tháng"), ("", "Theo tháng"), ("Theo tháng", "Theo tháng"), ("Theo giờ", "Theo giờ"), ("theo giờ", "Theo tháng")):
		la("cach_tinh(%r)" % v, ob.cach_tinh(v), mong)
	loi, gt = ob.chuan_phieu(_du(), {}, de_xuat=True)
	la("phiếu không gửi cách tính: đủ, theo tháng", (loi, gt["cach_tinh_luong"], gt["luong_gio"]), ("", "Theo tháng", None))
	loi, gt = ob.chuan_phieu(_du(cach_tinh_luong="Theo giờ", luong_gio=30000), {}, de_xuat=True)
	la("theo giờ: đủ, lương tháng bỏ trống", (loi, gt["luong_gio"], gt["luong_chinh_thuc"]), ("", 30000.0, None))
	loi, _ = ob.chuan_phieu(_du(cach_tinh_luong="Theo giờ", luong_gio=None), {}, de_xuat=True)
	la("theo giờ thiếu lương giờ", loi, "Còn thiếu: Lương giờ.")
	loi, _ = ob.chuan_phieu(_du(cach_tinh_luong="Theo giờ", luong_gio=None), {}, de_xuat=False)
	la("lưu nháp theo giờ cho thiếu", loi, "")
	loi, gt = ob.chuan_phieu(_du(luong_gio=30000), {}, de_xuat=True)
	la("theo tháng bỏ lương giờ gửi kèm", (loi, gt["luong_gio"], gt["luong_chinh_thuc"]), ("", None, 7000000.0))
	dung("cách tính lạ bị chặn", ob.chuan_phieu(_du(cach_tinh_luong="Theo ngày"), {}, False)[0])
	dung("lương giờ âm bị chặn", ob.chuan_phieu(_du(cach_tinh_luong="Theo giờ", luong_gio=-1), {}, False)[0])
	dung("lương giờ quá trần bị chặn", ob.chuan_phieu(_du(cach_tinh_luong="Theo giờ", luong_gio=ob.TOI_DA_LUONG_GIO + 1), {}, False)[0])
	loi, gt = ob.chuan_phieu(_du(cach_tinh_luong="Theo giờ", luong_gio=0), {}, de_xuat=False)
	la("lương giờ 0 giữ 0 khi lưu nháp (không nuốt thành trống)", (loi, gt["luong_gio"]), ("", 0.0))


@ca("v728 hình thức, phân loại, nơi làm: chỉ nhận giá trị trong danh sách; Thực tập ở ô hình thức cũ thành phân loại; đề xuất phải đủ ba mục")
def _ba_muc():
	dung("hình thức lạ bị chặn", ob.chuan_phieu(_du(hinh_thuc="Cộng tác"), {}, False)[0])
	dung("phân loại lạ bị chặn", ob.chuan_phieu(_du(phan_loai="Học việc"), {}, False)[0])
	loi, gt = ob.chuan_phieu(_du(hinh_thuc="Thực tập", phan_loai=""), {}, False)
	la("Thực tập ở ô hình thức: phân loại Thực tập, hình thức trống", (loi, gt["hinh_thuc"], gt["phan_loai"]), ("", "", "Thực tập"))
	loi, gt = ob.chuan_phieu(_du(hinh_thuc="Thực tập", phan_loai="Chính thức"), {}, False)
	la("đã chọn phân loại thì giữ phân loại đã chọn", gt["phan_loai"], "Chính thức")
	la("vị trí tuyển cũ Thực tập", ob.nang_phan_loai({"hinh_thuc": "Thực tập"}), {"hinh_thuc": "", "phan_loai": "Thực tập"})
	la("vị trí tuyển Toàn thời gian giữ nguyên", ob.nang_phan_loai({"hinh_thuc": "Toàn thời gian"}), {"hinh_thuc": "Toàn thời gian", "phan_loai": ""})
	loi, _ = ob.chuan_phieu(_du(noi_lam="", hinh_thuc="", phan_loai=""), {}, de_xuat=True)
	la("đề xuất thiếu cả ba", loi, "Còn thiếu: Nơi làm, Hình thức làm việc, Phân loại nhân viên.")
	la("lưu nháp cho thiếu", ob.chuan_phieu(_du(noi_lam="", hinh_thuc="", phan_loai=""), {}, False)[0], "")
	la("danh sách chip hình thức không còn Thực tập", ob.HINH_THUC_LAM, ("Toàn thời gian", "Bán thời gian", "Thời vụ"))
	la("chip nơi làm: thêm nơi đang ghi nếu ngoài danh sách, không lặp", ob.ds_noi_lam(["Điểm A", " Xưởng ", ""], "Điểm B"), ["Điểm A", "Xưởng", "Điểm B"])
	la("chip nơi làm: nơi đang ghi có sẵn thì không thêm", ob.ds_noi_lam(["Điểm A"], "Điểm A"), ["Điểm A"])


@ca("v728 đổi mục vào email: phiếu cũ (không có cách tính lương, Thực tập ở ô hình thức) mở lại không tính là đổi; đổi lương giờ, phân loại, nơi làm là đổi")
def _doi():
	cu = _du(ty_le_thu_viec=85, thang_thu_viec=2, phan_loai=None)
	cu.pop("phan_loai")
	moi = dict(_du(ty_le_thu_viec=85, thang_thu_viec=2, cach_tinh_luong="Theo tháng"))
	moi["phan_loai"] = ""
	la("thiếu cách tính lương bằng Theo tháng", ob.doi_khoa(cu, moi), [])
	cu2 = _du(hinh_thuc="Thực tập", phan_loai="")
	la("Thực tập cũ bằng phân loại mới", ob.doi_khoa(cu2, _du(hinh_thuc="", phan_loai="Thực tập")), [])
	gio = _du(cach_tinh_luong="Theo giờ", luong_gio=30000, luong_chinh_thuc=None)
	la("đổi lương giờ", ob.doi_khoa(gio, dict(gio, luong_gio=32000)), ["luong_gio"])
	la("đổi cách tính", ob.doi_khoa(_du(), gio), ["cach_tinh_luong", "luong_chinh_thuc", "luong_gio"])
	la("đổi nơi làm và phân loại", ob.doi_khoa(_du(), _du(noi_lam="Xưởng", phan_loai="Thực tập")), ["noi_lam", "phan_loai"])
	for k in ("noi_lam", "hinh_thuc", "phan_loai", "cach_tinh_luong", "luong_gio"):
		dung("%s vào email và có tên" % k, k in ob.O_KHOA and k in ob.TEN_O)


@ca("v728 email onboard: 11 mục, mục 5 tới 7 là nơi làm, hình thức, phân loại; theo giờ ghi đ/giờ; phiếu cũ thiếu ô vẫn ra đủ mục theo tháng")
def _email():
	p = dict(_du(ten_bo_phan="Giao hàng", ty_le_thu_viec=85.0, thang_thu_viec=2), het_thu_viec="2027-01-31")
	_, than = ob.van_ban(p, {})
	dung("5. nơi làm", "5. Nơi làm: Điểm bán Mẫu" in than)
	dung("6. hình thức", "6. Hình thức làm việc: Bán thời gian" in than)
	dung("7. phân loại", "7. Phân loại nhân viên: Chính thức" in than)
	dung("9. lương tháng", "9. Lương chính thức: 7.000.000 đ/tháng" in than)
	_, than2 = ob.van_ban(dict(p, cach_tinh_luong="Theo giờ", luong_gio=30000, luong_chinh_thuc=None), {})
	dung("9. lương giờ", "9. Lương chính thức: 30.000 đ/giờ, tính theo giờ công" in than2)
	dung("theo giờ không ghi đ/tháng ở dòng lương", "/tháng" not in [d for d in than2.split("\n") if d.startswith("9.")][0])
	cu = {k: v for k, v in p.items() if k not in ("noi_lam", "hinh_thuc", "phan_loai", "cach_tinh_luong", "luong_gio",
		"chuc_danh", "gio_chuan_tuan", "ngay_nghi")}
	# v824: phiếu cũ chưa có thời hạn hợp đồng thì email không có mục 11, mười mục còn lại giữ nguyên.
	cu.pop("thoi_han_hd", None)
	_, than3 = ob.van_ban(dict(cu, hinh_thuc="Thực tập"), {})
	so = [d.split(".")[0] for d in than3.split("\n") if re.match(r"^\d+\. ", d)]
	# v888: mục 11 là Bảo hiểm xã hội (Thực tập không đóng); phiếu cũ không có giờ chuẩn nên không có mục giờ làm.
	la("phiếu cũ đủ 10 mục cũ, thêm mục 11 bảo hiểm xã hội", so, [str(i) for i in range(1, 12)])
	dung("phiếu cũ Thực tập ghi ở phân loại", "7. Phân loại nhân viên: Thực tập" in than3 and "6. Hình thức làm việc: \n" in than3 + "\n")
	dung("phiếu cũ tính theo tháng", "7.000.000 đ/tháng" in than3)
	html = ob.thu_html("T", than2)
	dung("thư HTML có ba nhãn mới", all(n in html for n in ("Nơi làm", "Hình thức làm việc", "Phân loại nhân viên")))


@ca("v728 cửa lưu kiểm nơi làm trong danh sách trước khi ghi; màn nhận danh sách chip từ máy chủ; doctype có ô mới")
def _cua():
	src = (GOC / "vagabond/onboard.py").read_text(encoding="utf-8")
	cay = ast.parse(src)
	ham = {n.name: ast.get_source_segment(src, n) for n in cay.body if isinstance(n, ast.FunctionDef)}
	luu = ham["luu"]
	dung("luu gọi _kiem_noi_lam sau chuan_phieu, trước khi ghi", luu.index("chuan_phieu(") < luu.index("_kiem_noi_lam(") < luu.index("doc.update(gt)"))
	dung("_cho_man trả lua_chon", "\"lua_chon\"" in ham["_cho_man"])
	dung("nơi làm dùng chung nguồn với Vị trí tuyển", "tuyen_dung import _noi_lam_mau" in ham["_noi_lam_mau"])
	import json
	dt = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_onboard/vagabond_onboard.json").read_text(encoding="utf-8"))
	o = {f["fieldname"]: f for f in dt["fields"]}
	la("ô cách tính lương", o["cach_tinh_luong"]["options"].split("\n")[1:], list(ob.CACH_TINH_LUONG))
	la("ô phân loại", o["phan_loai"]["options"].split("\n")[1:], list(ob.PHAN_LOAI))
	la("ô lương giờ", o["luong_gio"]["fieldtype"], "Currency")
	dung("field_order có ô mới", all(k in dt["field_order"] for k in ("cach_tinh_luong", "phan_loai", "luong_gio")))
	dung("đẩy mốc modified", dt["modified"] >= "2026-12-07")

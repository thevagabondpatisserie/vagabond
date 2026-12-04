"""v714: bấm việc Hồ sơ thanh toán mở đúng màn với mã mới dùng chung dãy (04/12/2026).

Từ 01/12/2026 hồ sơ thanh toán và phiếu chi cùng dãy mã APP-yymmdd-nnnnnn (v680, ma_chung_tu).
Màn Việc cần làm còn đoán "có gạch, không có chấm là phiếu chi" nên mở hồ sơ APP-261203-000062
bằng màn phiếu chi; máy chủ báo không tìm thấy và màn đứng ở đồng hồ cát. Sửa: máy chủ gửi rõ
ô phieu_chi cho cả hai loại dòng; app tin ô đó, mã mới không đoán; màn phiếu chi không tìm thấy
phiếu thì mở màn hồ sơ, lỗi khác thì nói bằng chữ. Dữ liệu trong ca là giả.
"""

import json
import os
import subprocess
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _node():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "mo_ho_so_714.js")], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	return json.loads(r.stdout.decode("utf-8"))


@ca("v714 app nhận dạng phiếu chi hay hồ sơ (node chạy hàm thật): tin ô máy chủ gửi, kể cả mã mới APP-yymmdd-nnnnnn; thiếu ô thì chỉ nhận mã cũ, mã mới coi là hồ sơ")
def _nhan_dang():
	k = _node()["nhan"]
	la("mã mới, máy chủ nói hồ sơ", k["moi_co_o_0"], "ho_so")
	la("mã mới, máy chủ nói phiếu chi", k["moi_co_o_1"], "phieu_chi")
	la("ô dạng chuỗi", k["moi_co_o_chuoi"], "phieu_chi")
	la("mã mới thiếu ô: hồ sơ (dòng phiếu chi luôn có ô)", k["moi_thieu_o"], "ho_so")
	la("mã cũ phiếu chi APP-26-08-534", k["cu_phieu_chi_thieu_o"], "phieu_chi")
	la("mã cũ hồ sơ APP.26.08.027", k["cu_ho_so_thieu_o"], "ho_so")
	la("dòng rỗng", k["rong"], "ho_so")


@ca("v714 màn phiếu chi (node chạy hàm thật): không tìm thấy phiếu thì mở màn hồ sơ cùng mã; lỗi khác (quyền, mạng) thì hiện chữ, không đứng ở đồng hồ cát; phiếu thật thì không lùi")
def _man_phieu_chi():
	k = _node()
	la("nhận ra lỗi không tìm thấy, không nhầm lỗi quyền hay mạng", k["khong"], [True, True, False, False])
	la("không có phiếu chi mang mã này: mở màn hồ sơ", k["mo_ho_so_khi_khong_co_phieu"][-1], "hoso:APP-261203-000062")
	la("lỗi quyền: màn hiện chữ lỗi", k["loi_khac_hien_chu"][-1], "frame:APP-261203-000070:loi")
	dung("lỗi quyền: không mở màn hồ sơ", not any(x.startswith("hoso:") for x in k["loi_khac_hien_chu"]))
	dung("phiếu có thật: không lùi sang hồ sơ", not any(x.startswith("hoso:") for x in k["phieu_that_khong_lui"]))
	la("phiếu có thật: màn vẽ xong, không còn đồng hồ cát", k["phieu_that_khong_lui"][-1], "frame:APP-261203-000070:khac")


@ca("v714 máy chủ (hàm thật _viec_ho_so_tt, bản giả frappe.get_all): mỗi dòng hồ sơ mang phieu_chi 0, kể cả mã mới; dòng trả trước vẫn mang phieu_chi 1")
def _may_chu():
	import frappe
	from vagabond import viec_can_lam as v
	ho_so = [{"name": "APP-261203-000062", "trang_thai": "Cho giam doc", "ten_ncc": "Nhà cung cấp mẫu", "ten_nguoi_ung": "",
		"tong_tien": 1200000, "con_lai": 1200000, "han_tra_som_nhat": None},
		{"name": "APP.26.11.125", "trang_thai": "Cho ke toan", "ten_ncc": "", "ten_nguoi_ung": "Người ứng mẫu",
		"tong_tien": 50000, "con_lai": None, "han_tra_som_nhat": None}]
	with patch.object(frappe, "get_all", lambda *a, **k: [frappe._dict(x) for x in ho_so], create=True), \
			patch.object(v, "_viec_tra_truoc", lambda vai: [{"phieu_chi": 1, "loai": "ho_so_tt", "ma": "APP-261203-000070"}]):
		ra = v._viec_ho_so_tt({"AP Giám đốc"})
	la("hai hồ sơ, mỗi dòng phieu_chi 0", [(x["ma"], x["phieu_chi"], x["loai"]) for x in ra if x["ma"] != "APP-261203-000070"],
		[("APP-261203-000062", 0, "ho_so_tt"), ("APP.26.11.125", 0, "ho_so_tt")])
	la("dòng trả trước vẫn là phiếu chi", [x["phieu_chi"] for x in ra if x["ma"] == "APP-261203-000070"], [1])

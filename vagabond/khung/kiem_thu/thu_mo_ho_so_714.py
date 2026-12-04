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


def _man(k, ten):
	x = k[ten]
	la("%s: không nổ" % ten, (x.get("loi"), x["no"], x["no_nen"]), (None, [], []))
	return x


@ca("v714 Codex #650: nạp nguyên app, mở màn Việc cần làm, bấm dòng: hồ sơ mã mới (có ô hoặc thiếu ô) mở màn Hồ sơ và gọi đúng hàm hồ sơ; phiếu trả trước mã mới và phiếu chi mã cũ mở màn phiếu chi; hồ sơ mã cũ vẫn đúng; không màn nào đứng ở đồng hồ cát")
def _bam_dong():
	k = _node()
	for ten, man, goi in (
			("ho_so_moi", "Hồ sơ APP-261203-000062", ["vagabond.ho_so_tt.chi_tiet:APP-261203-000062"]),
			("ho_so_moi_thieu_o", "Hồ sơ APP-261203-000062", ["vagabond.ho_so_tt.chi_tiet:APP-261203-000062"]),
			("phieu_chi_moi", "APP-261203-000070", ["frappe.client.get:APP-261203-000070"]),
			("phieu_chi_cu", "APP-26-08-534", ["frappe.client.get:APP-26-08-534"]),
			("ho_so_cu", "Hồ sơ APP.26.11.125", ["vagabond.ho_so_tt.chi_tiet:APP.26.11.125"])):
		x = _man(k, ten)
		la("%s: màn và hàm máy chủ" % ten, (x["man"], x["goi"]), (man, goi))
		la("%s: không đứng ở đồng hồ cát, không báo lỗi" % ten, (x["cho"], x["loi_man"]), (False, False))


@ca("v714 màn phiếu chi tự lùi: dòng nói là phiếu chi mà không có phiếu chi mang mã đó thì mở màn hồ sơ cùng mã; lỗi máy chủ khác thì hiện chữ lỗi, không lùi, không đứng ở đồng hồ cát")
def _tu_lui():
	k = _node()
	x = _man(k, "o_sai")
	la("thử phiếu chi rồi mở hồ sơ", (x["man"], x["goi"]), ("Hồ sơ APP-261203-000062",
		["frappe.client.get:APP-261203-000062", "vagabond.ho_so_tt.chi_tiet:APP-261203-000062"]))
	la("màn hồ sơ vẽ xong", (x["cho"], x["loi_man"]), (False, False))
	x = _man(k, "loi_khac")
	la("lỗi máy chủ: ở màn phiếu chi, hiện chữ lỗi", (x["man"], x["cho"], x["loi_man"]), ("APP-261203-000070", False, True))
	dung("lỗi máy chủ: không mở màn hồ sơ", not any("ho_so_tt" in g for g in x["goi"]))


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

# -*- coding: utf-8 -*-
"""v1389 Đề xuất tháng trên thẻ Gợi ý của màn Quảng cáo Meta.

Anh Việt chọn 02/01/2027. Ca chốt: trạng thái của việc trong tháng không hết hạn
sau 7 ngày như gợi ý máy; sửa lý do không làm mất trạng thái; người lưu sau không
đè bản người khác vừa sửa; thiếu quyền thì không ghi gì. Dữ liệu là dữ liệu giả.
"""

import json
import os
import subprocess
import unittest.mock as um
from types import SimpleNamespace

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import quang_cao_meta_gio as X  # noqa: E402

T = "2027-01"


class _Loi(Exception):
	pass


def _throw(m, *a, **k):
	raise _Loi(m)


@ca("v1389 Đề xuất tháng: đọc từng dòng Việc | Lý do, bỏ dòng trống, giữ dấu | trong lý do; chặn thiếu việc, trùng việc, quá dài, quá 20 việc")
def _doc():
	ds, loi = X.doc_viec_thang(T, "  Giảm  mẫu A | Giá cao | xem lại\n\n Tăng mẫu B \r\n")
	la("không lỗi", loi, "")
	la("việc, lý do", [(v["tieu_de"], v["ly_do"]) for v in ds], [("Giảm mẫu A", "Giá cao | xem lại"), ("Tăng mẫu B", "")])
	la("rỗng", X.doc_viec_thang(T, None), ([], ""))
	for nhan, chu, can in (("thiếu việc", "| chỉ có lý do", "trước dấu |"), ("trùng", "Giảm A | 1\ngiảm  a | 2", "hai lần"),
			("việc dài", "a" * 141, "140"), ("lý do dài", "A | " + "b" * 501, "500"),
			("quá 20", "\n".join("Việc %d" % i for i in range(21)), "tối đa 20")):
		ds, loi = X.doc_viec_thang(T, chu)
		dung(nhan, ds == [] and can in loi)
	la("đúng mức tối đa", (len(X.doc_viec_thang(T, "\n".join("Việc %d" % i for i in range(20)))[0]), X.doc_viec_thang(T, "a" * 140)[1]), (20, ""))


@ca("v1389 Đề xuất tháng: mã việc giữ nguyên khi sửa lý do, đổi khi đổi tên việc hay khác tháng; tháng sai dạng bị loại; lùi tới tháng qua năm đúng")
def _ma():
	a = X.doc_viec_thang(T, "Giảm A | cũ")[0][0]["ma"]
	la("sửa lý do", X.doc_viec_thang(T, "Việc khác\ngiảm a | mới")[0][1]["ma"], a)
	dung("đổi tên việc", X.ma_viec_thang(T, "Giảm B") != a)
	dung("khác tháng", X.ma_viec_thang("2027-02", "Giảm A") != a)
	dung("vừa ô nhật ký", len(a) <= 140)
	la("tháng", [X.chuan_thang(s) for s in ("2027-01", "2027-13", "2027-1", "", None, "2027-01' or 1")], ["2027-01", "", "", "", "", ""])
	la("lệch tháng", [X.thang_lech(T, i) for i in (-1, 0, 1)] + [X.thang_lech("2026-12", 1)], ["2026-12", "2027-01", "2027-02", "2027-01"])


@ca("v1389 Đề xuất tháng: trạng thái việc của tháng đọc không giới hạn ngày và lấy lần bấm mới nhất; gợi ý máy vẫn 7 ngày")
def _trang_thai():
	loc = []

	def get_all(dt, filters=None, **k):
		loc.append(filters)
		return [SimpleNamespace(ma_goi_y="m", loai=x, ket_qua="Đã ghi", luc="2027-01-0%d 09:00:00" % n, nguoi="a") for x, n in (("Bỏ qua", 2), ("Đã chỉnh", 1))]
	with um.patch.object(X.frappe, "get_all", get_all), um.patch.object(X, "now_datetime", lambda: "N"), \
			um.patch.object(X, "add_to_date", lambda d, **k: k):
		la("mới nhất", X._trang_thai_goi_y(["m"], so_ngay=None)["m"]["loai"], "Bỏ qua")
		X._trang_thai_goi_y(["m"])
	la("việc của tháng không lọc ngày", "luc" in loc[0], False)
	la("gợi ý máy lọc 7 ngày", loc[1]["luc"], [">=", {"days": -7}])


def _luu(roles=("Marketing",), noi_dung="Giảm A | lý do\n", luc_db=None, luc_cu="", khoa=1, thang=T):
	vet, doc = [], um.MagicMock()
	doc.save = lambda **k: vet.append("save")
	doc.update = lambda d: vet.append(("gia", d["noi_dung"]))

	def sql(q, *a, **k):
		vet.append(q.split("(")[0].replace("select ", ""))
		return [[khoa]]
	with um.patch.object(X.frappe, "get_roles", lambda *a: list(roles)), um.patch.object(X.frappe, "throw", _throw), \
			um.patch.object(X.frappe, "PermissionError", _Loi, create=True), um.patch.object(X.frappe.db, "sql", sql), \
			um.patch.object(X.frappe.db, "get_value", lambda *a, **k: luc_db), um.patch.object(X.frappe.db, "commit", lambda: vet.append("commit")), \
			um.patch.object(X.frappe, "get_doc", lambda *a: doc), um.patch.object(X, "_tra_thang", lambda t: {"thang": t}):
		try:
			return X.luu_de_xuat_thang(thang, noi_dung, luc_cu), vet
		except _Loi as e:
			return str(e), vet


@ca("v1389 Đề xuất tháng lưu: ghi chắc trước khi nhả khoá; thiếu quyền, tháng sai, chữ sai, đang có người lưu, bản đã bị sửa thì không ghi")
def _ghi():
	ra, vet = _luu()
	la("lưu được", ra, {"thang": T})
	la("thứ tự", vet, ["get_lock", ("gia", "Giảm A | lý do"), "save", "commit", "release_lock"])
	la("sửa đúng bản đang thấy", _luu(luc_db="L1", luc_cu="L1")[0], {"thang": T})
	for nhan, k, chu in (("thiếu quyền", dict(roles=("Sales User", "Accounts User")), "chưa có quyền"), ("tháng sai", dict(thang="2027-13"), "Tháng không"),
			("chữ sai", dict(noi_dung="| a"), "trước dấu |"), ("đang có người lưu", dict(khoa=0), "Đang có người"),
			("người khác vừa sửa", dict(luc_db="L2", luc_cu="L1"), "vừa sửa"), ("người khác vừa tạo", dict(luc_db="L2", luc_cu=""), "vừa sửa")):
		ra, vet = _luu(**k)
		dung(nhan + ": báo đúng", isinstance(ra, str) and chu in ra)
		dung(nhan + ": không ghi", "save" not in vet and "commit" not in vet)
	dung("bị chặn vẫn nhả khoá", _luu(luc_db="L2")[1][-1] == "release_lock")


def _node(ten):
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", ten)
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	if r.returncode:
		raise AssertionError(r.stderr[-800:])
	return json.loads(r.stdout)


@ca("v1389 Đề xuất tháng màn (nạp hàm thật): nút theo quyền, chữ đang gõ không mất, lưu lỗi giữ ô nhập, xoá hết phải hỏi lại, đổi tháng nhanh không lẫn")
def _man():
	ra = _node("de_xuat_thang_qc_1389.js")
	s = ra["sua_duoc"]
	dung("tiến độ", "Đã xử lý 1/2 việc" in s)
	la("một việc chưa bấm có đủ hai nút", (s.count(">Đã chỉnh</button>"), s.count(">Bỏ qua</button>")), (1, 1))
	dung("việc đã bấm đổi lại được", ">Đổi thành Bỏ qua</button>" in s)
	dung("chữ nhập không thành mã trang", "<b>mẫu" not in s and "&lt;b>mẫu" in s)
	dung("có nút sửa", "Sửa danh sách việc" in s)
	dung("chỉ xem: không nút ghi", 'data-qcgdx="dd"' not in ra["chi_xem"] and 'data-qcgdx="sua"' not in ra["chi_xem"] and "Giá cao" in ra["chi_xem"])
	dung("rỗng nói ai nhập", "chưa có đề xuất" in ra["rong"] and "Marketing" in ra["rong"])
	dung("lỗi có Thử lại", "Mất mạng" in ra["loi"] and 'data-qcgdx="lai"' in ra["loi"])
	la("Đã chỉnh", ra["danh_dau"][0], ["danh_dau", {"ma_goi_y": "thang:a", "loai": "Đã chỉnh", "tieu_de": "Giảm <b>mẫu</b>"}])
	la("chỉ đọc lại khối, không đọc Meta", [g[0] for g in ra["danh_dau"]], ["danh_dau", "de_xuat_thang"])
	dung("ô nhập có chữ cũ", "Tăng mẫu</textarea>" in ra["o_sua"])
	dung("quay lại thẻ: còn chữ đang gõ, không tải đè", ra["quay_lai"]["goi"] == [] and "Việc mới | Vì sao" in ra["quay_lai"]["html"])
	la("Huỷ khi đang gõ dở: hỏi, không đồng ý thì ở lại", (len(ra["huy_khong"]["hoi"]), ra["huy_khong"]["sua"]), (1, 1))
	la("lưu lỗi giữ chữ", (ra["luu_loi"]["sua"], ra["luu_loi"]["chu"], ra["luu_loi"]["bao"]), (1, "Việc mới | Vì sao", "Có người vừa sửa"))
	la("gửi kèm bản đang thấy", ra["luu_loi"]["goi"][0][1]["luc_cu"], "L1")
	dung("xoá hết: hỏi, không đồng ý thì không gửi", "2 việc" in ra["xoa_het"]["hoi"][0] and ra["xoa_het"]["goi"] == [])
	dung("lưu xong đóng ô nhập", ra["luu_xong"]["sua"] == 0 and "textarea" not in ra["luu_xong"]["html"])
	la("trả lời muộn của tháng cũ bị bỏ", ra["doi_thang"], "2027-02")


@ca("v1389 Đề xuất tháng (Codex #1479): đang gõ mà phản hồi Đã chỉnh, lượt tải lại cả màn hay lỗi mạng về muộn thì vẫn đúng ô đó, gõ tiếp vẫn được ghi")
def _dang_go():
	ra = _node("de_xuat_thang_go_1389.js")
	con = [True, "Đang go nữa", "Đang go nữa"]
	la("việc trong tháng", ra["viecThang"], con)
	dung("gợi ý máy: khung chờ không đè ô", ra["khungCho"])
	la("gợi ý máy: vẽ lại cả màn", ra["caMan"], con)
	la("gợi ý máy: tải lại lỗi chỉ báo", ra["loi"], con + ["Mất mạng"])

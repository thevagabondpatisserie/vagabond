# -*- coding: utf-8 -*-
"""v807 (#766): tin tuần và báo cáo BC18 "Dữ liệu hao hụt" chỉ nói điều dữ liệu chứng minh.

Dữ liệu giả cùng dạng (mã MON-x, hoá đơn HD-x). Không gán cứng tên hay mã món thật: phân
loại chỉ đọc cấu hình trên dòng (is_stock_item, Product Bundle, update_stock của hoá đơn).
Ca node hanh_vi/bc18_ky_807.js chạy màn thật: mở đúng kỳ, F5, chuyển màn, không TỔNG giả.
"""
import base64
import io
import re
import subprocess
import sys
import unittest.mock as um
from datetime import date
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
if not hasattr(sys.modules["frappe"].utils, "get_url"):
	sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import tin_hao_hut as th  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
TU, DEN = date(2026, 12, 7), date(2026, 12, 13)


def _dong(ma, sl, hd, ton=1, bo=0, tru=0, ten=None, bep="", dvt="Cái"):
	return {"ma": ma, "ten": ten or ("Món giả " + ma), "sl": sl, "hd": hd, "ton": ton, "bo": bo, "tru": tru, "bep": bep, "dvt": dvt}


def _ban():
	"""Bán giữ tồn, không tồn có công thức, bộ đã trừ, bộ trên hoá đơn không trừ, dòng cũ thiếu cờ."""
	return [
		_dong("MON-1", 4, "HD-1", ton=1, bep="Baker"),
		_dong("MON-1", 2, "HD-2", ton=1, bep="Baker"),
		_dong("MON-2", 3, "HD-3", ton=1, bep="Pastry"),
		# Không tồn, không bộ: hai ly trên HD-10, một ly trên HD-11; món B cùng HD-10.
		_dong("NUOC-A", 2, "HD-10", ton=0, tru=1),
		_dong("NUOC-A", 1, "HD-11", ton=0, tru=0),
		_dong("NUOC-B", 1, "HD-10", ton=0, tru=1),
		# Món đang có bộ sản phẩm, hoá đơn có cờ trừ kho: cấu hình HIỆN TẠI không chứng minh dòng đã trừ.
		_dong("BO-1", 5, "HD-20", ton=0, bo=1, tru=1),
		# Bộ trên hoá đơn KHÔNG trừ kho: chưa xác minh.
		_dong("BO-2", 2, "HD-21", ton=0, bo=1, tru=0),
		# Dòng cũ không có cờ ton: coi như giữ tồn (giữ hành vi trước v807).
		{"ma": "MON-3", "ten": "Món giả MON-3", "sl": 1, "bep": ""},
		# Món giữ tồn đơn vị gram: không được gọi là cái.
		_dong("MON-4", 200, "HD-4", ton=1, dvt="Gram"),
	]


def _du_lieu(**k):
	d = {"ban": _ban(), "da_lam": {"MON-2"}, "phieu": [], "kho_bep": [], "lan_cuoi": {}, "bins": [], "btp": [],
		"so_ct": 10, "co_hh": 0, "nhap_khac": {}, "luc_doc": "2026-12-14 08:00:05", "tu": str(TU), "den": str(DEN)}
	d.update(k)
	return d


@ca("v807 phân loại dòng bán: mọi dòng không giữ tồn là chưa xác minh, kể cả đang có bộ và hoá đơn có cờ trừ kho")
def _loai():
	la("giữ tồn", th.loai_dong_ban({"ton": 1}), th.GIU_TON)
	la("dòng cũ thiếu cờ", th.loai_dong_ban({}), th.GIU_TON)
	la("không tồn không bộ", th.loai_dong_ban({"ton": 0, "tru": 1}), th.CHUA_XAC_MINH)
	# Codex 7687204929: bộ đọc theo cấu hình hiện tại, cờ trừ kho là của cả hoá đơn.
	for ten, x in (("bộ hiện tại + hoá đơn trừ kho", {"ton": 0, "bo": 1, "tru": 1}),
			("bộ trên hoá đơn không trừ", {"ton": 0, "bo": 1, "tru": 0}),
			("bộ thêm sau ngày bán / đã tắt (bo=0)", {"ton": 0, "bo": 0, "tru": 1}),
			("thiếu dữ liệu cờ", {"ton": 0})):
		la(ten, th.loai_dong_ban(x), th.CHUA_XAC_MINH)
	dung("không còn nhóm 'bộ đã trừ'", not hasattr(th, "BO_DA_TRU"))
	nguon = Path(th.__file__).read_text(encoding="utf-8")
	dung("không gán cứng mã đồ uống trong mã nguồn", not re.search(r"NUCC\d|Cacao|NVLT\d|BTPN\d", nguon))


@ca("v807 món không tồn có công thức KHÔNG bị báo thiếu lệnh sản xuất, mà vào nhóm chưa xác minh tiêu hao")
def _khong_ton():
	r = th.mon_ban_chua_lenh(_ban(), {"MON-2"})
	la("chỉ món giữ tồn thiếu lệnh", sorted(t for t, *_ in r["ds"]), ["Món giả MON-1", "Món giả MON-3", "Món giả MON-4"])
	la("tổng theo đơn vị kho, không cộng gram với cái", r["tong_theo_dvt"], {"cái": 9.0, "chưa rõ đơn vị": 1.0, "gram": 200.0})
	la("MON-4 ghi gram", [v for v in r["ds"] if v[0] == "Món giả MON-4"][0], ("Món giả MON-4", 200.0, "gram"))
	x = th.ban_chua_xac_minh(_ban())
	la("món chưa xác minh (kể cả bộ)", sorted(t for t, *_ in x["ds"]), ["Món giả BO-1", "Món giả BO-2", "Món giả NUOC-A", "Món giả NUOC-B"])
	# NUOC-A 3 ly trên 2 hoá đơn, NUOC-B 1 ly trên HD-10 (đã đếm), BO-1 5 trên HD-20, BO-2 2 trên HD-21.
	la("số và hoá đơn đếm riêng, không đếm trùng hoá đơn", (x["theo_dvt"], x["hd"]), ({"cái": 11.0}, 4))
	a = [v for v in x["ds"] if v[0] == "Món giả NUOC-A"][0]
	la("NUOC-A: cùng mã nhiều dòng, 3 cái, 2 hoá đơn, không bộ", a[1:], (3.0, 2, 0, "cái"))
	dung("bộ có cờ để ghi kèm", [v for v in x["ds"] if v[0] == "Món giả BO-1"][0][3] == 1)
	dong = th.dong_bao_cao(_du_lieu(), DEN)
	b1 = [d for d in dong if d["chi_tiet"] == "Món giả BO-1"][0]
	dung("ghi chú nói cấu hình hiện tại, không khẳng định đã trừ", "cấu hình hiện tại" in b1["ghi_chu"] and "chưa chứng minh" in b1["ghi_chu"])
	n = [d for d in dong if d["chi_tiet"] == "Món giả NUOC-A"][0]
	dung("không khẳng định không có chứng từ", "không có chứng từ" not in n["ghi_chu"] and "chưa đối chiếu" in n["ghi_chu"])
	la("đơn vị dòng BC18 lấy từ dữ liệu", [d["dv"] for d in dong if d["chi_tiet"] == "Món giả MON-4"], ["gram"])


@ca("v807 nguồn nhập khác chỉ ghi kèm, món vẫn ở danh sách (không tự coi là đã giải quyết vì còn tồn)")
def _nhap_khac():
	nk = th.nguon_nhap_khac([{"ma": "MON-1", "loai": "Stock Entry", "muc_dich": "Material Transfer"},
		{"ma": "MON-1", "loai": "Purchase Receipt"}, {"ma": "MON-9", "loai": "Stock Entry", "muc_dich": "Manufacture"}])
	la("nguồn", nk, {"MON-1": ["mua", "điều chuyển"]})
	r = th.mon_ban_chua_lenh(_ban(), {"MON-2"}, nk)
	dung("MON-1 vẫn trong danh sách", any(t == "Món giả MON-1" for t, *_ in r["ds"]))
	la("đếm món có nhập khác", r["co_nhap_khac"], 1)
	dong = th.dong_bao_cao(_du_lieu(nhap_khac=nk), DEN)
	m1 = [x for x in dong if x["chi_tiet"] == "Món giả MON-1"][0]
	dung("BC18 ghi kèm nguồn", "mua, điều chuyển" in m1["ghi_chu"])


def _phieu(n, dvt, kho="Baker - TV"):
	return [{"kho": kho, "lam": 10, "thuc_te": 10, "ke_hoach": 10, "dvt": dvt} for _ in range(n)]


@ca("v807 số cân: chỉ dấu hiệu, tách đơn vị cân đong với đơn vị đếm, không kết luận không cân")
def _can():
	la("đơn vị", [th.nhom_dvt(x) for x in ("Gram", "ml", "Cái", "", None)], ["can_dong", "can_dong", "dem", "khong_ro", "khong_ro"])
	dung("mẻ đơn vị đếm không thành dấu hiệu", th.lenh_khong_can(_phieu(6, "Cái")) is None)
	dung("mẻ thiếu đơn vị không gọi là cân đong", th.lenh_khong_can(_phieu(6, "")) is None)
	dr = th.dong_bao_cao(_du_lieu(phieu=_phieu(6, "")), DEN)
	la("BC18 ghi chưa rõ đơn vị", [x["muc"] for x in dr if x["dv"] == "mẻ"], [th.MUC_KHONG_RO])
	k = th.lenh_khong_can(_phieu(6, "Gram"))
	la("mẻ cân đong", (k["bang"], k["tong"]), (6, 6))
	dong = th.dong_bao_cao(_du_lieu(phieu=_phieu(6, "Gram") + _phieu(3, "Cái")), DEN)
	la("BC18 tách hai dòng", sorted(x["muc"] for x in dong if x["dv"] == "mẻ"), sorted([th.MUC_CAN, th.MUC_DEM]))
	tin = th.soan(TU, DEN, None, k, [], [], [], 0, 0)
	dung("tin nói dấu hiệu", "Dấu hiệu cần kiểm số cân" in tin)
	for chu in (tin, th.soan_bep("Baker", TU, DEN, None, k, [])):
		dung("không còn chữ kết luận 'không cân'", "lệnh không cân" not in chu.lower() and "không cân" not in chu.lower())


@ca("v807 0% hao hụt: chỉ nói số công thức ghi > 0, không gọi là chưa khai")
def _khong_phan_tram():
	tin = th.soan(TU, DEN, None, None, [], [], ["BTP Giả A"], 10, 0)
	dung("câu > 0", "0/10 công thức ghi % hao hụt lớn hơn 0" in tin)
	dung("không 'chưa khai'", "chưa khai" not in tin)
	dong = th.dong_bao_cao(_du_lieu(), DEN)
	c = [x for x in dong if x["dv"] == "công thức"][0]
	dung("ghi chú nói rõ giới hạn dữ liệu", "không phân biệt" in c["ghi_chu"])


@ca("v807 hết cảnh báo không phải đủ dữ liệu; tin ghi giờ đọc; link mở đúng kỳ")
def _het_canh_bao():
	link = "https://vagabond.test" + th.duong_bc18(TU, DEN)
	tin = th.soan(TU, DEN, None, None, [], [], [], 0, 0, link=link, luc_doc="2026-12-14 08:00:05")
	dung("câu chốt", th.CHU_DONG_VIEC in tin)
	dung("không nói đủ", "đủ để tính" not in tin and "đủ dữ liệu tính" not in tin.replace(th.CHU_DONG_VIEC, ""))
	dung("giờ đọc", "Đọc lúc 08:00 14/12" in tin)
	dung("link có kỳ", tin.rstrip().endswith("/du-lieu-hao-hut?tu=2026-12-07&den=2026-12-13"))
	la("đường từ datetime", th.duong_bc18("2026-12-07 00:00:00", "2026-12-13"), "/du-lieu-hao-hut?tu=2026-12-07&den=2026-12-13")


@ca("v807 tin bếp không có món không tồn và không có số tiền; dòng có người xử lý")
def _bep():
	d = _du_lieu(bins=[{"ma": "NL-1", "ten": "NL giả", "dvt": "Gram", "kho": "Baker - TV", "gia": 1},
		{"ma": "NL-1", "ten": "NL giả", "dvt": "Gram", "kho": "Pastry - TV", "gia": 9}])
	tb = th.theo_bep(d, DEN)
	ban = tb["Baker"][0]
	la("bếp Baker chỉ món giữ tồn", [t for t, *_ in ban["ds"]], ["Món giả MON-1"])
	chu = th.soan_bep("Baker", TU, DEN, *tb["Baker"])
	dung("không đồ uống", "NUOC" not in chu and "BO-2" not in chu)
	dung("không tiền", not re.search(r"\d[\d.,]*\s*(đ\b|vnđ|vnd)", chu.lower()) and "giá vốn" not in chu.lower())
	tin = th.soan(TU, DEN, th.mon_ban_chua_lenh(d["ban"], d["da_lam"]), None, [], th.gia_lech_kho(d["bins"]), [], 0, 0,
		chua_xm=th.ban_chua_xac_minh(d["ban"]))
	dung("mỗi dòng có người xử lý", all(x.startswith("- [") for x in tin.split("\n") if x.startswith("- ")))
	dung("dòng chưa xác minh nêu số theo đơn vị và hoá đơn", "11 cái trên 4 hoá đơn" in tin)
	dung("bánh gram không bị gọi cái", "Món giả MON-4 200 gram" in tin)


class _Db:
	"""Bản giả frappe.db ghi lại câu SQL để kiểm cột đọc và điều kiện."""
	def __init__(self):
		self.sql_da = []

	def sql(self, q, v=None, as_dict=False):
		self.sql_da.append((q, v))
		if "`tabSales Invoice Item`" in q:
			return [dict(x) for x in _ban()]
		if "`tabStock Ledger Entry`" in q:
			return [{"ma": "MON-1", "loai": "Purchase Receipt", "muc_dich": None}]
		if "count(*), sum(" in q:
			return [(10, 0)]
		return []

	def sql_list(self, q, v=None):
		self.sql_da.append((q, v))
		return ["MON-2"] if "Manufacture" in q else []

	def table_exists(self, t):
		return False


@ca("v807 đọc dữ liệu: dòng bán có cờ tồn/bộ/trừ/hoá đơn, mẻ có đơn vị, nguồn nhập chỉ đọc cho món giữ tồn thiếu lệnh")
def _doc():
	import frappe
	db = _Db()
	with um.patch.object(frappe, "db", db, create=True), um.patch.object(frappe, "get_all", lambda *a, **k: [], create=True), \
			um.patch("frappe.utils.add_days", lambda d, n: d, create=True), \
			um.patch("vagabond.kho_san_xuat._bep_cua_mon", lambda m: "", create=True):
		d = th._doc_du_lieu(TU, DEN)
	q_ban = [q for q, v in db.sql_da if "`tabSales Invoice Item`" in q][0]
	for cot in ("si.name hd", "si.update_stock tru", "i.is_stock_item ton", " bo"):
		dung("cột bán " + cot.strip(), cot in q_ban)
	dung("ngày ghi sổ", "si.posting_date between" in q_ban)
	q_phieu = [q for q, v in db.sql_da if "fg_completed_qty" in q][0]
	dung("mẻ có đơn vị", "stock_uom dvt" in q_phieu)
	q_nk = [(q, v) for q, v in db.sql_da if "`tabStock Ledger Entry`" in q]
	dung("dòng bán có đơn vị kho", "sii.stock_uom dvt" in q_ban)
	la("nguồn nhập chỉ cho món giữ tồn thiếu lệnh", sorted(q_nk[0][1]["ma"]), ["MON-1", "MON-3", "MON-4"])
	la("kết quả nguồn", d["nhap_khac"], {"MON-1": ["mua"]})
	la("kỳ trả về", (d["tu"], d["den"]), (str(TU), str(DEN)))


@ca("v807 Zalo, web, Excel cùng kỳ; Excel nhãn phạm vi riêng BC18; BC17 giữ nhãn cũ; không dòng TỔNG giả")
def _excel():
	from vagabond import bao_cao as bc

	b = bc.THEO_MA["BC18"]
	# Codex 7687204929: mô tả thật trên danh sách báo cáo và đầu màn (không dùng fixture).
	dung("mô tả BC18 không kết luận 'không cân': " + b["mo"], "không cân" not in b["mo"].lower())
	dung("BC18 có chữ phạm vi ngày ghi sổ", "ngày ghi sổ" in b.get("pham_vi", "") and "ngày lập" not in b.get("pham_vi", ""))
	dung("BC17 không có chữ riêng", not bc.THEO_MA["BC17"].get("pham_vi"))
	d = _du_lieu()
	with um.patch.object(th, "_doc_du_lieu", lambda tu, den: d):
		kq18 = th.bao_cao(TU, DEN, bc._cot)
	dung("cột Số không cộng", [c for c in kq18["cot"] if c["k"] == "so"][0].get("kc") == 1)
	bat = {}

	def _xlsx(bang, ten):
		bat["bang"] = bang
		return io.BytesIO(b"x")

	def _gia_chay(ma, **k):
		if ma == "BC18":
			return {"ma": "BC18", "ten": "Dữ liệu hao hụt", "nhan_ky": "07/12 - 13/12/2026", "khong_loc": 1,
				"pham_vi": b["pham_vi"], "ghi_chu": kq18["ghi_chu"], "cot": kq18["cot"], "dong": kq18["dong"],
				"cong": {}, "tu": k.get("tu"), "den": k.get("den"), "ss": None, "phu": None}
		return {"ma": "BC17", "ten": "x", "nhan_ky": "y", "khong_loc": 1, "pham_vi": "", "ghi_chu": "", "cot": [],
			"dong": [], "cong": {}, "tu": k.get("tu"), "den": k.get("den"), "ss": None, "phu": None}

	import types
	xu = types.ModuleType("frappe.utils.xlsxutils")
	xu.make_xlsx = _xlsx
	with um.patch.object(bc, "_kiem_quyen", lambda: None), um.patch.object(bc, "chay", _gia_chay), \
			um.patch.dict(sys.modules, {"frappe.utils.xlsxutils": xu}):
		f = bc.xuat_excel("BC18", ky="tuy_chon", tu=str(TU), den=str(DEN))
		bang18 = bat["bang"]
		bc.xuat_excel("BC17", ky="tuy_chon", tu=str(TU), den=str(DEN))
		bang17 = bat["bang"]
	dung("Excel BC18 nhãn ngày ghi sổ", bang18[2] == [b["pham_vi"]])
	dung("Excel BC18 có ghi chú giờ đọc", bang18[3][0].startswith("Đọc lúc 08:00 14/12"))
	dung("không dòng TỔNG", not any(r and r[0] == "TỔNG" for r in bang18))
	la("tên tệp đúng kỳ", f["ten_file"], "BC18-2026-12-07-2026-12-13.xlsx")
	dung("BC17 giữ nhãn ngày lập", bang17[2] == ["Đếm theo ngày lập hoá đơn, chỉ đơn đã ghi sổ"])
	dung("b64", bool(base64.b64decode(f["b64"])))


@ca("v807 rỗng và lỗi: không dữ liệu thì không gửi tin bếp, tin kế toán vẫn ghi giới hạn")
def _rong():
	d = _du_lieu(ban=[], da_lam=set(), so_ct=0)
	la("không dòng BC18", th.dong_bao_cao(d, DEN), [])
	la("bếp không việc", th.soan_bep("Baker", TU, DEN, *th.theo_bep(d, DEN)["Baker"]), "")
	tin = th.soan(TU, DEN, th.mon_ban_chua_lenh([], set()), None, [], [], [], 0, 0, chua_xm=th.ban_chua_xac_minh([]))
	dung("vẫn có câu chốt", th.CHU_DONG_VIEC in tin)


@ca("v807 màn BC18 chạy thật: mở đúng kỳ, F5, chuyển màn (hanh_vi/bc18_ky_807.js)")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/bc18_ky_807.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 6)


@ca("v807 BC18 kiểm tích hợp router (go, back, vgbApDiaChi thật; cắt hàm nguồn, không phải cả app): link cũ đổi chip, đổi Tuỳ chọn, rời màn, lùi (hanh_vi/bc18_dieu_huong_807.js)")
def _dieu_huong():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/bc18_dieu_huong_807.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 22)


@ca("v807 BC18 trình duyệt thật nạp NGUYÊN app_bep.js (cong_cu/ui_b/kiem_bc18_807.cjs): link cũ, chip, Tuỳ chọn, F5, khách đăng nhập rồi về đúng link")
def _trinh_duyet():
	"""Codex 4908466301: bằng chứng cả app. Máy có Playwright (máy làm việc) thì chạy đủ, đòi
	>= 20 ca đạt; CI không có Playwright (mã 2) thì chỉ kiểm cú pháp, như do_dieu_huong.cjs."""
	import os
	tep = str(GOC / "cong_cu" / "ui_b" / "kiem_bc18_807.cjs")
	r = subprocess.run(["node", "--check", tep], capture_output=True, text=True, timeout=60)
	la("node --check kiem_bc18_807.cjs", (r.returncode, r.stderr), (0, ""))
	mt = dict(os.environ)
	if os.path.isdir("/opt/node22/lib/node_modules"):
		mt["NODE_PATH"] = "/opt/node22/lib/node_modules" + (os.pathsep + mt["NODE_PATH"] if mt.get("NODE_PATH") else "")
	r = subprocess.run(["node", tep], cwd=GOC, env=mt, capture_output=True, text=True, timeout=300)
	if r.returncode == 2 and "Thiếu Playwright" in r.stdout:
		return
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca trình duyệt", so and int(so.group(1)) >= 20)

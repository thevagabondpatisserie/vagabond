"""Ca kiểm v830 (#760 M06b): phương án quảng cáo GrabFood dạng nháp và cổng chặn tạo.

Anh Việt giao 15/12/2026: tự lập nháp, kiểm quyền API chính thức để tự tạo, theo dõi
và dừng quảng cáo; chỉ code, mô phỏng; ngân sách thật 0 đ, không chạy quảng cáo.
Số trong ca là số nghiệm thu ghi ở #760 (gói tín dụng, ngân sách, hoà vốn), dữ liệu
món và mã cửa hàng là dữ liệu giả.
"""

import datetime
import json
import re
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
from vagabond import grab_qc_thuan as T  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
D = datetime.date

# Số nghiệm thu #760 (truyền vào làm tham số, mô đun không viết cứng).
GOI_TIN_DUNG = 293488
HET_HAN = D(2027, 1, 14)
NS_NGAY = 70000
NGUONG_KIEM = 180000
NGUONG_SO_DU = 280000
LAI_DON = 45000


def _mon(item, sl=56, dtr=60000, gv=20000, kho=1, ton=40, ten=None):
	return {"item": item, "ten": ten or item, "so_luong": sl, "so_ngay_ban": 28,
		"doanh_thu_rong": None if dtr is None else sl * dtr, "gia_von": None if gv is None else sl * gv,
		"co_hang_kho": kho, "ton_kho": ton}


def _pa(**k):
	return T.phuong_an([_mon("CRO-01", ten="Croissant bơ The Vagabond")], "2027-01-05", 3, NS_NGAY, LAI_DON,
		tai_tro_ngay=k.get("tai_tro_ngay", NS_NGAY))


def _tk(**k):
	tk = {"api_chinh_thuc": True, "so_du": GOI_TIN_DUNG, "chien_dich_chung": False, "tin_dung_het_han": HET_HAN,
		"phi_ngoai_goi": 0}
	tk.update(k)
	return tk


def _cs(**k):
	cs = {"tran_that": 0, "nguong_kiem": NGUONG_KIEM, "nguong_so_du": NGUONG_SO_DU, "cho_tu_chay": False}
	cs.update(k)
	return cs


def _co(ly, chu):
	return any(chu in x for x in ly)


@ca("v830 nghiệm thu #760: 70.000 đ x 3 ngày = 210.000 đ, lãi 45.000 đ mỗi đơn, tài trợ toàn bộ: hoà vốn 5 đơn")
def _nghiem_thu_so():
	pa = _pa()
	la("từ ngày", pa["tu_ngay"], "2027-01-05")
	la("đến ngày cố định", pa["den_ngay"], "2027-01-07")
	la("tổng ngân sách", pa["tong_ngan_sach"], 210000)
	la("tài trợ toàn bộ", (pa["tai_tro"], pa["tiem_chiu"]), (210000, 0))
	la("hoà vốn", pa["hoa_von_don"], 5)
	kb = {k["tang_don"]: k for k in pa["kich_ban"]}
	la("+4 đơn: tài trợ +180.000, tự trả -30.000", (kb[4]["lai_tai_tro"], kb[4]["lai_tu_tra"]), (180000, -30000))
	la("+6 đơn: tài trợ +270.000, tự trả +60.000", (kb[6]["lai_tai_tro"], kb[6]["lai_tu_tra"]), (270000, 60000))
	la("đối chứng cùng thứ trước", pa["doi_chung"]["truoc"], ["2026-12-29", "2026-12-30", "2026-12-31"])
	la("đối chứng cùng thứ sau (12-14/01)", pa["doi_chung"]["sau"], ["2027-01-12", "2027-01-13", "2027-01-14"])
	# 34 đơn so với nền 30: +4 đơn, như mô tả #760.
	la("34 so với 30", 34 - 30, 4)


@ca("v830 tài trợ chưa biết: lãi khi tài trợ để trống, không coi như tự trả hay 0")
def _tai_tro_chua_biet():
	pa = _pa(tai_tro_ngay=None)
	la("tài trợ chưa biết", (pa["tai_tro"], pa["tiem_chiu"]), (None, None))
	la("lãi khi tài trợ trống", [k["lai_tai_tro"] for k in pa["kich_ban"]], [None, None, None])
	la("lãi tự trả vẫn tính", [k["lai_tu_tra"] for k in pa["kich_ban"]], [-30000, 15000, 60000])
	pa2 = T.phuong_an([], "2027-01-05", 3, NS_NGAY, None)
	la("chưa có lãi mỗi đơn: không hoà vốn, không kịch bản", (pa2["hoa_von_don"], pa2["kich_ban"]), (None, []))


@ca("v830 cổng chặn tạo: trần thật 0 đ, vượt ngưỡng kiểm 180.000, chưa có chính sách tự chạy")
def _cong_nghiem_thu():
	ly = T.cong_tao(_pa(), _tk(), _cs())
	dung("trần 0 đ chặn", _co(ly, "Trần chi thật đang là 0 đ"))
	dung("210.000 vượt ngưỡng kiểm 180.000", _co(ly, "vượt ngưỡng kiểm 180.000"))
	dung("tự chạy chưa có chính sách", _co(ly, "Tự chạy chưa có chính sách"))
	dung("số dư 293.488 đủ ngưỡng 280.000: không chặn số dư", not _co(ly, "Số dư"))
	dung("tín dụng hạn 14/01 sau 07/01: không chặn", not _co(ly, "Gói tín dụng"))
	ok = T.cong_tao(_pa(), _tk(), _cs(tran_that=300000, kiem_da_duyet=True, cho_tu_chay=True))
	la("đủ mọi điều kiện thì rỗng", ok, [])


@ca("v830 cổng chặn: số dư chưa biết, dưới ngưỡng, chiến dịch dùng chung, tín dụng hết hạn, phí ngoài gói chưa biết, không API")
def _cong_tung_ly_do():
	cs = _cs(tran_that=300000, kiem_da_duyet=True, cho_tu_chay=True)
	ca_ds = [
		("số dư chưa biết", _tk(so_du=None), cs, "Chưa biết số dư"),
		("số dư dưới ngưỡng", _tk(so_du=250000), cs, "thấp hơn ngưỡng 280.000"),
		("ngưỡng số dư chưa đặt", _tk(), dict(cs, nguong_so_du=None), "Chưa có ngưỡng số dư"),
		("chiến dịch dùng chung", _tk(chien_dich_chung=True), cs, "chiến dịch dùng chung"),
		("chưa rõ chiến dịch dùng chung", _tk(chien_dich_chung=None), cs, "Chưa rõ còn chiến dịch"),
		("tín dụng hết hạn trước ngày kết thúc", _tk(tin_dung_het_han=D(2027, 1, 6)), cs, "Gói tín dụng hết hạn 06/01/2027"),
		("hạn tín dụng chưa biết", _tk(tin_dung_het_han=None), cs, "Chưa biết hạn gói"),
		("phí ngoài gói chưa biết", _tk(phi_ngoai_goi=None), cs, "phí ngoài gói"),
		("không có API chính thức", _tk(api_chinh_thuc=False), cs, "chưa có API quảng cáo chính thức"),
		("dừng khẩn", _tk(), dict(cs, dung_khan=True), "dừng khẩn"),
		("ngưỡng kiểm chưa đặt", _tk(), dict(cs, nguong_kiem=None), "Chưa có ngưỡng kiểm"),
		("vượt trần thật", _tk(), dict(cs, tran_that=200000), "vượt trần chi thật 200.000"),
	]
	for ten, tk, c, chu in ca_ds:
		ly = T.cong_tao(_pa(), tk, c)
		dung(ten, _co(ly, chu) and len(ly) == 1)


@ca("v830 ngưỡng là tham số: đổi ngưỡng số dư lên 300.000 thì 293.488 bị chặn; mô đun không viết cứng số nghiệm thu")
def _khong_viet_cung():
	cs = _cs(tran_that=300000, kiem_da_duyet=True, cho_tu_chay=True, nguong_so_du=300000)
	dung("ngưỡng mới chặn", _co(T.cong_tao(_pa(), _tk(), cs), "thấp hơn ngưỡng 300.000"))
	for tep in ("grab_qc_thuan.py", "grab_qc.py"):
		ma = (GOC / "vagabond" / tep).read_text(encoding="utf-8")
		for so in ("293488", "293.488", "280000", "280.000", "180000", "180.000", "70000", "45000", "210000"):
			dung("%s không viết cứng %s" % (tep, so), so not in ma)


@ca("v830 không gia hạn, không tăng ngân sách đợt đang chạy; đợt sau khi đợt trước đã xong thì không chặn")
def _gia_han():
	cs = _cs(tran_that=300000, kiem_da_duyet=True, cho_tu_chay=True)
	truoc = {"tu_ngay": "2027-01-05", "den_ngay": "2027-01-07", "ngan_sach_ngay": NS_NGAY}
	gh = T.phuong_an([], "2027-01-06", 3, NS_NGAY, LAI_DON)
	dung("gia hạn bị chặn", _co(T.cong_tao(gh, _tk(), cs, truoc), "gia hạn"))
	tang = T.phuong_an([], "2027-01-05", 3, NS_NGAY + 10000, LAI_DON)
	dung("tăng ngân sách bị chặn", _co(T.cong_tao(tang, _tk(), cs, truoc), "tăng ngân sách"))
	sau = T.phuong_an([], "2027-01-12", 3, NS_NGAY, LAI_DON)
	la("đợt mới sau khi đợt trước hết", T.cong_tao(sau, _tk(), cs, truoc), [])
	cs2 = dict(cs)
	pa = _pa()
	pa["den_ngay"] = ""
	dung("thiếu ngày kết thúc", _co(T.cong_tao(pa, _tk(), cs2), "Thiếu ngày kết thúc"))


@ca("v830 chọn món: có lãi, đủ giá vốn, đủ tồn; lỗ, thiếu giá vốn, thiếu tồn, chưa đọc tồn đều loại kèm lý do; tối đa 5 món")
def _chon_mon():
	ds = [_mon("LAI"), _mon("LO", dtr=20000, gv=25000), _mon("THIEU_GV", gv=None), _mon("THIEU_TON", ton=3),
		_mon("TON_CHUA_DOC", ton=None), _mon("LAM_THEO_DON", kho=0, ton=None), _mon("CHUA_BAN", sl=0)]
	chon, loai = T.chon_mon(ds, 3)
	la("món chọn", sorted(r["item"] for r in chon), ["LAI", "LAM_THEO_DON"])
	ly = {r["item"]: r["ly_do"] for r in loai}
	dung("lỗ", "không có lãi" in ly["LO"])
	dung("thiếu giá vốn", "Chưa đủ giá vốn" in ly["THIEU_GV"])
	dung("thiếu tồn: tồn 3 cần 6", "Tồn 3 phần, cần khoảng 6 phần" in ly["THIEU_TON"])
	dung("chưa đọc tồn", "Chưa đọc được tồn" in ly["TON_CHUA_DOC"])
	dung("chưa bán", "Chưa bán qua GrabFood" in ly["CHUA_BAN"])
	la("lãi mỗi phần", [r["lai_moi_phan"] for r in chon if r["item"] == "LAI"], [40000])
	nhieu = [_mon("M%d" % i, dtr=30000 + i * 1000) for i in range(8)]
	chon, loai = T.chon_mon(nhieu, 3)
	la("tối đa 5 món, lãi tổng cao nhất trước", [r["item"] for r in chon], ["M7", "M6", "M5", "M4", "M3"])
	la("3 món ngoài nhóm có lý do", sorted(r["item"] for r in loai if "Ngoài 5 món" in r["ly_do"]), ["M0", "M1", "M2"])


@ca("v830 từ khoá không chứa tên tiệm")
def _tu_khoa():
	kw = T.tu_khoa([{"ten": "Croissant bơ The Vagabond"}, {"ten": "Vagabond Pâtisserie cookie"}])
	dung("có croissant", "croissant" in kw and "bánh sừng bò" in kw)
	dung("không tên tiệm", not [x for x in kw if "vagabond" in x or "patisserie" in T.khong_dau(x)])
	dung("tối đa 10", len(kw) <= T.TOI_DA_TU_KHOA)


class _Cong(object):
	"""Cổng nối giả cho mô phỏng: ghi số lần gọi, có thể mất phản hồi."""

	def __init__(self, mat_tao=False, mat_dung=False, co_tren_grab=None, trang_thai="Đã dừng"):
		self.goi = []
		self.mat_tao, self.mat_dung, self.co, self.tt = mat_tao, mat_dung, co_tren_grab, trang_thai

	def tao(self, khoa, pa):
		self.goi.append("tao")
		if self.mat_tao:
			raise T.LoiMatPhanHoi("Hết giờ chờ trả lời.")
		return "QC-1"

	def tim(self, khoa):
		self.goi.append("tim")
		return self.co

	def dung(self, ma):
		self.goi.append("dung")
		if self.mat_dung:
			raise T.LoiMatPhanHoi("Hết giờ chờ trả lời.")

	def trang_thai(self, ma):
		self.goi.append("trang_thai")
		return self.tt


@ca("v830 gửi tạo: bị chặn thì không gọi; tạo rồi bấm lại không tạo lần hai; hai lượt cùng lúc chỉ một lượt gửi")
def _gui_tao():
	nk, c = [], _Cong()
	la("bị chặn", T.gui_tao("K1", {}, c, nk, ["Trần chi thật đang là 0 đ."])["ket_qua"], "Bị chặn")
	la("không gọi cổng", c.goi, [])
	la("tạo được", T.gui_tao("K1", {}, c, nk, [])["ket_qua"], "Thành công")
	r = T.gui_tao("K1", {}, c, nk, [])
	la("bấm lại: dùng kết quả cũ", (r["ket_qua"], r.get("lap_lai"), r.get("ma")), ("Thành công", True, "QC-1"))
	la("chỉ tạo một lần", c.goi.count("tao"), 1)
	# Lượt thứ hai thấy lượt đầu đang gửi (cùng nhật ký dưới khoá) thì không gửi.
	nk2, c2 = [{"khoa": "K2", "viec": "tao", "ket_qua": "Đang gửi"}], _Cong()
	la("lượt thứ hai", T.gui_tao("K2", {}, c2, nk2, [])["ket_qua"], "Đang có lượt khác")
	la("lượt thứ hai không gọi", c2.goi, [])


@ca("v830 mất phản hồi khi tạo: lượt sau tìm theo khoá, thấy thì nhận, không thấy thì chờ người kiểm, không tạo lại")
def _mat_phan_hoi_tao():
	nk, c = [], _Cong(mat_tao=True)
	la("mất phản hồi", T.gui_tao("K3", {}, c, nk, [])["ket_qua"], "Không rõ")
	c.mat_tao, c.co = False, "QC-9"
	r = T.gui_tao("K3", {}, c, nk, [])
	la("tìm thấy trên Grab", (r["ket_qua"], r["ma"], r.get("tim_lai")), ("Thành công", "QC-9", True))
	la("chỉ một lần tạo", c.goi.count("tao"), 1)
	nk, c = [], _Cong(mat_tao=True)
	T.gui_tao("K4", {}, c, nk, [])
	c.mat_tao = False
	la("không thấy: chờ người kiểm", T.gui_tao("K4", {}, c, nk, [])["ket_qua"], "Chờ người kiểm")
	la("vẫn chờ người kiểm ở lượt sau", T.gui_tao("K4", {}, c, nk, [])["ket_qua"], "Chờ người kiểm")
	la("không tạo lại lần nào", c.goi.count("tao"), 1)


@ca("v830 dừng: mất phản hồi vẫn đọc lại trạng thái; chưa dừng thật thì không ghi Đã dừng")
def _gui_dung():
	nk, c = [], _Cong(mat_dung=True)
	r = T.gui_dung("K1", "QC-1", c, nk)
	la("mất phản hồi, đọc lại thấy đã dừng", r["ket_qua"], "Đã dừng")
	la("có đọc lại", c.goi, ["dung", "trang_thai"])
	c = _Cong(trang_thai="Đang chạy")
	r = T.gui_dung("K1", "QC-1", c, nk)
	la("đọc lại còn chạy", r["ket_qua"], "Chưa xác nhận dừng")
	la("nhật ký đủ hai lượt", [x["ket_qua"] for x in nk], ["Đã dừng", "Chưa xác nhận dừng"])


@ca("v830 cổng nối hiện tại KhongCoApi: mọi lệnh tạo, dừng đều không tới Grab")
def _khong_api():
	nk, c = [], T.KhongCoApi()
	r = T.gui_tao("K1", {}, c, nk, [])
	la("tạo lỗi", r["ket_qua"], "Lỗi")
	dung("lý do không có API", T.KHONG_API in r["ly_do"])
	la("dừng lỗi", T.gui_dung("K1", "QC-1", c, nk)["ket_qua"], "Lỗi")
	dung("cổng nối báo không có API", c.co_api is False)


@ca("v830 lập nháp: sai số ngày, ngân sách 0, ngày bắt đầu hôm nay đều bị chặn trước khi đọc số")
def _lap_nhap_cua():
	from unittest import mock
	from vagabond import grab_qc as G
	bay = datetime.datetime(2027, 1, 4, 10, 0)
	with mock.patch.object(G, "_bay_gio", lambda: bay), mock.patch.object(G, "_mon", side_effect=AssertionError("không được đọc")):
		for ten, tham, chu in [
			("không chọn cửa hàng", ("", "2027-01-05", 3, NS_NGAY), "Chọn cửa hàng"),
			("4 ngày", ("MC", "2027-01-05", 4, NS_NGAY), "3, 5 hoặc 7"),
			("ngân sách 0", ("MC", "2027-01-05", 3, 0), "lớn hơn 0"),
			("ngân sách trống", ("MC", "2027-01-05", 3, ""), "lớn hơn 0"),
			("bắt đầu hôm nay", ("MC", "2027-01-04", 3, NS_NGAY), "sau hôm nay"),
			("ngày sai", ("MC", "05/01/2027", 3, NS_NGAY), "sau hôm nay"),
		]:
			try:
				G._lap_nhap(*tham)
				dung(ten, False)
			except frappe.ValidationError as e:
				dung(ten, chu in str(e))
	la("trần thật của đợt này", G.TRAN_THAT, 0)
	la("trạng thái tài khoản: không có API, mọi mục chưa biết", G.trang_thai_tai_khoan(),
		{"api_chinh_thuc": False, "so_du": None, "chien_dich_chung": None, "tin_dung_het_han": None, "phi_ngoai_goi": None})


@ca("v830 an toàn: không lịch chạy, không gọi mạng, không gửi tin, không ghi sổ; doctype khớp cột và quyền")
def _an_toan():
	for tep in ("grab_qc.py", "grab_qc_thuan.py"):
		ma = (GOC / "vagabond" / tep).read_text(encoding="utf-8").split('"""', 2)[-1]
		for cam in ("requests", "urllib", "http", "sendmail", "gui_tin", "enqueue", "submit", "Journal Entry",
				"Payment Entry", "telegram", "zalo"):
			dung("%s không có %s" % (tep, cam), not re.search(r"\b" + re.escape(cam) + r"\b", ma))
	hooks = (GOC / "vagabond" / "hooks.py").read_text(encoding="utf-8")
	dung("không có lịch tự chạy phương án", "grab_qc" not in hooks)
	dt = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_grab_qc_nhap/vagabond_grab_qc_nhap.json").read_text(encoding="utf-8"))
	o = {f["fieldname"]: f for f in dt["fields"]}
	g = (GOC / "vagabond" / "grab_qc.py").read_text(encoding="utf-8")
	cot = re.search(r'frappe\.db\.get_value\(DT, ten, \[(.*?)\]', g, re.S).group(1)
	la("cột đọc có trên doctype", [c for c in re.findall(r'"(\w+)"', cot) if c not in o and c != "name"], [])
	la("khoá duy nhất", o["khoa"].get("unique"), 1)
	vai = sorted(p["role"] for p in dt["permissions"] if p.get("read"))
	dung("Sales không đọc", "Sales User" not in vai)
	dung("không ai sửa, tạo trên Desk", not [p for p in dt["permissions"] if p.get("write") or p.get("create") or p.get("delete")])


def _du_cot(r):
	"""Dòng đối soát thật luôn có cửa hàng, giảm giá (GL.COT_DONG); v958 lọc và cộng theo các cột đó."""
	return type(r)({"merchant": "MC", "giam_gia": 0, "tien_hang": 0, **r})


@ca("v830 Codex #794: bộ món lấy tồn từ thành phần; thành phần hết thì không đề xuất")
def _bo_mon():
	la("đủ hai thành phần", T.ton_bo_mon([("A", 2, 1), ("B", 1, 1)], {"A": 9, "B": 3}), 3)
	la("thành phần hết", T.ton_bo_mon([("A", 2, 1), ("B", 1, 1)], {"A": 9, "B": 0}), 0)
	la("thành phần không theo tồn không giới hạn", T.ton_bo_mon([("A", 2, 1), ("HOP", 1, 0)], {"A": 4}), 2)
	la("chưa đọc tồn thành phần", T.ton_bo_mon([("A", 2, 1)], {}), None)
	la("không thành phần nào theo tồn", T.ton_bo_mon([("HOP", 1, 0)], {}), None)
	from unittest import mock
	from vagabond import grab_qc as G
	from vagabond import grab_lai as GL
	dong = [frappe._dict(loai="ban", sales_invoice="SI-1", trang_thai_khop="Đã nối", thuc_nhan=200000, ngay="2027-01-02")]
	hd = {"SI-1": {"docstatus": 1, "update_stock": 1, "co_hang_kho": 1, "qua_phieu_giao": 0, "vgb_chua_tru_kho": 0,
		"vgb_tru_bu": "", "gv_hoa_don": 60000, "gv_tru_bu": 0, "gv_tra_hang": 0, "thue": 0}}

	def sql(q, *a, **k):
		if "Sales Invoice Item" in q:
			return [("SI-1", "SII-1", "BO-1", "Bộ hai croissant", 1, 200000, "KHO-1", 0, "")]
		if "Stock Ledger Entry" in q:
			return []
		if "Product Bundle" in q:
			return [("BO-1", "CRO", 2, 1), ("HOP", "HOP", 1, 0)]
		raise AssertionError(q)
	ton = {"CRO": 1}
	with mock.patch.object(GL, "_nguon", lambda tu, den, gh, *mau: {"N1": {"merchant": "MC", "ok": True}}), \
			mock.patch.object(GL, "_dong", lambda n: [_du_cot(r) for r in dong]), mock.patch.object(GL, "_hoa_don", lambda ds: hd), \
			mock.patch.object(frappe.db, "sql", sql, create=True), \
			mock.patch.object(frappe.db, "get_value", lambda dt, f, c: ton.get(f["item_code"]), create=True):
		m = G._mon("MC", D(2026, 12, 6), D(2027, 1, 2))
	la("bộ món theo tồn, tồn 1 croissant làm được 0 bộ", [(x["item"], x["co_hang_kho"], x["ton_kho"]) for x in m], [("BO-1", 1, 0)])
	chon, loai = T.chon_mon(m, 3)
	la("không đề xuất bộ khi thành phần hết", ([r["item"] for r in chon], [r["item"] for r in loai]), ([], ["BO-1"]))


@ca("v830 Codex #794: ngưỡng chưa đặt, lãi chưa tính giữ Chưa biết qua lưu và đọc (cột số của Frappe lưu None thành 0)")
def _chua_biet_qua_luu():
	from unittest import mock
	from vagabond import grab_qc as G
	pa = T.phuong_an([], "2027-01-05", 3, 70000, None)
	pa["chinh_sach"] = {"tran_that": 0, "nguong_kiem": None, "nguong_so_du": None}
	cot = frappe._dict(name="GQC-1", nguong_kiem=0, nguong_so_du=0, tran_that=0, lai_moi_don=0, hoa_von_don=0,
		noi_dung=json.dumps(pa), chan="", tu_ngay="2027-01-05", den_ngay="2027-01-07", tao_luc="")
	with mock.patch.object(frappe.db, "get_value", lambda *a, **k: frappe._dict(cot), create=True):
		r = G._mot("GQC-1")
	la("đọc lại vẫn chưa biết", (r["nguong_kiem"], r["nguong_so_du"], r["lai_moi_don"], r["hoa_von_don"], r["tran_that"]),
		(None, None, None, None, 0))


@ca("v830 phần Phương án quảng cáo theo luật 17: lời không có API dưới nút, danh sách dài thu gọn (node hanh_vi/grab_qc_ly_do_830.js)")
def _ly_do_gon():
	import subprocess
	js = GOC / "vagabond/khung/kiem_thu/hanh_vi/grab_qc_ly_do_830.js"
	r = subprocess.run(["node", str(js)], capture_output=True, text=True, timeout=120)
	dung("node chạy được: " + (r.stdout[-1500:] + r.stderr[-800:]), r.returncode == 0)
	dung("đủ 4 ca", "4 dat, 0 hong" in r.stdout)


@ca("v830 Codex #794: đơn gộp nối chung một hoá đơn cộng đủ thực nhận; số lượng theo đơn vị kho để so với tồn")
def _don_gop_don_vi():
	from unittest import mock
	from vagabond import grab_qc as G
	from vagabond import grab_lai as GL
	dong = [frappe._dict(loai="ban", sales_invoice="SI-1", trang_thai_khop="Đã nối", thuc_nhan=60000, ngay="2027-01-02"),
		frappe._dict(loai="ban", sales_invoice="SI-1", trang_thai_khop="Đã nối", thuc_nhan=40000, ngay="2027-01-02")]
	hd = {"SI-1": {"docstatus": 1, "update_stock": 1, "co_hang_kho": 1, "qua_phieu_giao": 0, "vgb_chua_tru_kho": 0,
		"vgb_tru_bu": "", "gv_hoa_don": 30000, "gv_tru_bu": 0, "gv_tra_hang": 0, "thue": 8000}}

	def sql(q, *a, **k):
		if "Sales Invoice Item" in q:
			# Một hộp bán ra = 6 chiếc theo đơn vị kho: cơ sở dữ liệu thật trả stock_qty 6, qty 1.
			return [("SI-1", "SII-1", "HOP6", "Hộp 6 chiếc", 6 if "stock_qty" in q else 1, 100000, "KHO-1", 1, "")]
		if "Stock Ledger Entry" in q:
			return [("SII-1", 30000)]
		if "Product Bundle" in q:
			return []
		raise AssertionError(q)
	with mock.patch.object(GL, "_nguon", lambda tu, den, gh, *mau: {"N1": {"merchant": "MC", "ok": True}}), \
			mock.patch.object(GL, "_dong", lambda n: [_du_cot(r) for r in dong]), mock.patch.object(GL, "_hoa_don", lambda ds: hd), \
			mock.patch.object(frappe.db, "sql", sql, create=True), \
			mock.patch.object(frappe.db, "get_value", lambda dt, f, c: 10, create=True):
		m = G._mon("MC", D(2026, 12, 6), D(2027, 1, 2))
	la("doanh thu ròng = 60.000 + 40.000 - thuế 8.000", m[0]["doanh_thu_rong"], 92000.0)
	la("số lượng theo đơn vị kho", m[0]["so_luong"], 6.0)
	r = dict(m[0], so_ngay_ban=1)
	chon, loai = T.chon_mon([r], 3)
	la("cần 18 chiếc cho 3 ngày, tồn 10: không đủ tồn", ([x["item"] for x in chon], [x["item"] for x in loai]), ([], ["HOP6"]))


@ca("v830 Codex #794: lượt bị chặn chen giữa không làm quên lần đã tạo hay lần mất phản hồi")
def _chan_chen_giua():
	nk, c = [], _Cong()
	la("tạo được", T.gui_tao("K5", {}, c, nk, [])["ket_qua"], "Thành công")
	la("lượt sau bị chặn", T.gui_tao("K5", {}, c, nk, ["Số dư dưới ngưỡng."])["ket_qua"], "Bị chặn")
	r = T.gui_tao("K5", {}, c, nk, [])
	la("hết chặn: dùng kết quả đã tạo", (r["ket_qua"], r.get("lap_lai"), r.get("ma")), ("Thành công", True, "QC-1"))
	la("chỉ tạo một lần", c.goi.count("tao"), 1)
	nk, c = [], _Cong(mat_tao=True)
	T.gui_tao("K6", {}, c, nk, [])
	T.gui_tao("K6", {}, c, nk, ["Số dư dưới ngưỡng."])
	c.mat_tao, c.co = False, "QC-7"
	r = T.gui_tao("K6", {}, c, nk, [])
	la("mất phản hồi, bị chặn, hết chặn: tìm theo khoá", (r["ket_qua"], r.get("ma"), r.get("tim_lai")), ("Thành công", "QC-7", True))
	la("không tạo lại", c.goi.count("tao"), 1)

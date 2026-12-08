"""v745 Quản lý đơn hàng đặt trước (Sổ đơn của điểm bán), anh Việt 08/12/2026.

Ca kiểm tầng khung:
  - phép thuần (so_don_thuan): suy điểm bán từ tên, ghi chú đơn chat, địa chỉ;
    trạng thái chung; gộp Van Don vào đơn chat, web; khoảng ngày; số cần chuẩn bị;
  - đường chạm hệ trên bảng giả: một đơn chat cho 20 ngày tới hiện đúng điểm,
    đơn web tự lấy và giao, Van Don cùng đơn không đếm hai lần, đơn Pancake tay
    đọc điểm từ ghi chú, đơn ngoài khoảng không lọt, nguồn thiếu quyền bị bỏ
    mà màn vẫn chạy, người không có vai bị chặn;
  - kéo đơn xa: khúc 7 ngày phủ kín ngày kia tới 30 ngày tới, xoay vòng, và
    van_don._dong_bo_pancake_ruot hỏi Pancake đúng cả khúc.

Dữ liệu giả cùng dạng (tên, số điện thoại bịa), không đụng site.
"""

import datetime as dt
import json
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

frappe = gia_lap()

from vagabond import so_don_thuan as t  # noqa: E402

HOM_NAY = "2026-12-08"
DIEM = [
	{"ma": "SALES", "ten": "Sales Online", "ten_ngan": "Sales Online", "ngan": "307/1", "nhan": "Pickup tại 307/1",
		"dia_chi": "307/1 Nguyễn Văn Trỗi, Phường 1, Quận Tân Bình"},
	{"ma": "TCV", "ten": "The Vagabond District 1", "ten_ngan": "District 1", "ngan": "9TCV", "nhan": "Pickup tại 9TCV",
		"dia_chi": "9 Trần Cao Vân, Quận 1"},
	{"ma": "NVHTN", "ten": "NVHTN", "ten_ngan": "NVHTN", "ngan": "NVHTN", "nhan": "Pickup tại NVHTN", "dia_chi": "12 Đường Giả, Quận 3"},
]


def _ngay(a, n):
	return str(dt.date.fromisoformat(str(a)[:10]) + dt.timedelta(days=n))


# ================================================================ phép thuần

@ca("v745 điểm theo tên: khớp trọn tên, mã, nhãn pickup, bỏ dấu; 'District 1' không khớp 'District 10'")
def _diem_ten():
	la("tên ngắn", t.diem_theo_ten("district 1", DIEM), "TCV")
	la("nhãn pickup", t.diem_theo_ten("Pickup tại 9TCV", DIEM), "TCV")
	la("mã", t.diem_theo_ten("nvhtn", DIEM), "NVHTN")
	la("có dấu", t.diem_theo_ten("The Vagabond District 1", DIEM), "TCV")
	la("không khớp một phần", t.diem_theo_ten("District 10", DIEM), "")
	la("rỗng", t.diem_theo_ten("", DIEM), "")


@ca("v745 điểm theo ghi chú: đọc đúng dòng do thẻ Tạo đơn của Chat tư vấn khách viết (ghi_chu_don thật), giao lẫn nhận tại quầy")
def _diem_ghi_chu():
	from vagabond import hop_thu_thuan as ht

	g = ht.ghi_chu_don({"tai_quay": 0, "thanh_toan": "chuyen_khoan"}, "DHT-1", "Sales A", "Facebook", "Pickup tại 9TCV")
	la("cửa hàng làm và giao", t.diem_theo_ghi_chu(g, DIEM), "TCV")
	g = ht.ghi_chu_don({"tai_quay": 1}, "DHT-2", "", "", "Pickup tại 307/1")
	la("nhận tại quầy", t.diem_theo_ghi_chu(g, DIEM), "SALES")
	la("ghi chú thường không đoán", t.diem_theo_ghi_chu("Khách dặn giao sớm, gần District 1", DIEM), "")


@ca("v745 điểm theo địa chỉ: đơn web tự lấy mang địa chỉ cửa hàng; trùng hai điểm hoặc địa chỉ khách thì không đoán")
def _diem_dia_chi():
	la("trùng số nhà, tên đường", t.diem_theo_dia_chi("9 Tran Cao Van, Phường Tân Định, TP HCM", DIEM), "TCV")
	la("địa chỉ khách", t.diem_theo_dia_chi("15 Lê Lợi, Quận 1", DIEM), "")
	hai = DIEM + [{"ma": "X", "dia_chi": "9 Trần Cao Vân, Quận 3"}]
	la("trùng hai điểm", t.diem_theo_dia_chi("9 Trần Cao Vân", hai), "")


@ca("v745 trạng thái chung: Van Don, đơn chat (chuyển khoản chưa trả là chờ thanh toán), đơn web (cash là đơn cũ trả khi nhận)")
def _trang_thai():
	la("vd chờ", t.tt_van_don("Chờ khách lấy"), "cho_giao")
	la("vd lỗi", t.tt_van_don("Không giao được"), "can_xu")
	la("vd huỷ", t.tt_van_don("Huỷ"), "da_huy")
	la("chat ck chưa trả", t.tt_chat("Đã lên đơn", "chuyen_khoan", False), "cho_tt")
	la("chat ck đã trả", t.tt_chat("Đã lên đơn", "chuyen_khoan", True), "cho_giao")
	la("chat tiền mặt", t.tt_chat("Đã lên đơn", "tien_mat", False), "cho_giao")
	la("chat đang gửi", t.tt_chat("Đang gửi", "tien_mat", False), "cho_tt")
	la("chat đã giao theo vd", t.tt_chat("Đã lên đơn", "chuyen_khoan", False, "Đã giao"), "da_giao")
	la("web bank chưa thu", t.tt_web("Da nhan", "", "bank"), "cho_tt")
	la("web bank đã thu", t.tt_web("Da nhan", "Da thu", "bank"), "cho_giao")
	la("web cash", t.tt_web("Da nhan", "", "cash"), "cho_giao")
	la("web huỷ", t.tt_web("Da huy", "Da thu", "bank", "Chờ giao"), "da_huy")


@ca("v745 gộp Van Don: đơn chat có Van Don cùng mã Pancake chỉ còn một dòng, lấy trạng thái giao; Van Don lạ thành dòng Pancake")
def _gop():
	r = t.dong("chat", "91001", "2026-12-28", "Khách A", [{"ma": "M1", "ten": "Bánh A", "sl": 1}], diem="TCV", pancake_id="P1")
	r.update({"_d_tt": "Đã lên đơn", "_pt": "chuyen_khoan"})
	vd1 = {"name": "VD-1", "pancake_id": "P1", "trang_thai": "Chờ giao", "tien_thu_ho": 0,
		"dong": t.dong("pancake", "91001", "2026-12-28", "Khách A", [], diem="SALES", pancake_id="P1")}
	vd2 = {"name": "VD-2", "pancake_id": "P2", "trang_thai": "Chờ giao", "tien_thu_ho": 300000,
		"dong": t.dong("pancake", "91002", "2026-12-28", "Khách B", [], pancake_id="P2")}
	ra = t.gop_van_don([r], [vd1, vd2])
	la("hai dòng, không trùng", [x["nguon"] for x in ra], ["chat", "pancake"])
	la("điểm giữ của đơn chat", ra[0]["diem"], "TCV")
	la("tiền thu hộ 0 là đã trả", ra[0]["tt"], "cho_giao")
	dung("không còn khoá phụ", not any(k.startswith("_") for k in ra[0]))
	r2 = dict(r)
	ra = t.gop_van_don([r2], [dict(vd1, tien_thu_ho=500000)])
	la("còn thu hộ là chưa trả", ra[0]["tt"], "cho_tt")
	ra = t.gop_van_don([dict(r)], [])
	la("chưa có Van Don, chuyển khoản là chờ thanh toán", ra[0]["tt"], "cho_tt")


@ca("v745 khoảng ngày: mặc định 7 ngày qua tới 60 ngày tới, đảo khi ngược, cắt khi quá 92 ngày, chuỗi lạ về mặc định; qua năm, 28/02, nửa đêm")
def _khoang():
	la("mặc định", t.chuan_khoang(None, None, HOM_NAY, _ngay), ("2026-12-01", "2027-02-06"))
	la("đảo", t.chuan_khoang("2026-12-20", "2026-12-10", HOM_NAY, _ngay), ("2026-12-10", "2026-12-20"))
	la("cắt", t.chuan_khoang("2026-12-01", "2027-12-01", HOM_NAY, _ngay), ("2026-12-01", "2027-03-03"))
	la("chuỗi lạ", t.chuan_khoang("hôm qua", "x' or 1=1", HOM_NAY, _ngay), ("2026-12-01", "2027-02-06"))
	# Mốc ngày (loại 6): qua năm, 28/02, nửa đêm.
	la("cắt qua 28/02", t.chuan_khoang("2027-01-01", "2027-12-31", HOM_NAY, _ngay), ("2027-01-01", "2027-04-03"))
	la("28/02 tới 01/03", t.chuan_khoang("2027-02-28", "2027-03-01", HOM_NAY, _ngay), ("2027-02-28", "2027-03-01"))
	la("23:59 ngày 31/12 trong ngày 31/12", t.trong_khoang("2026-12-31 23:59:59", "2026-12-31", "2026-12-31"), True)
	la("00:00 ngày 01/01 không lọt vào năm cũ", t.trong_khoang("2027-01-01 00:00:00", "2026-12-01", "2026-12-31"), False)
	la("khoảng qua năm", t.trong_khoang("2027-01-01", "2026-12-31", "2027-01-02"), True)


@ca("v745 số cần chuẩn bị: cộng theo món qua mọi đơn, bỏ đơn huỷ, nhiều trước")
def _tong_mon():
	rows = [{"tt": "cho_giao", "mon": [{"ma": "A", "ten": "Bánh A", "sl": 2}, {"ma": "B", "ten": "Bánh B", "sl": 1}]},
		{"tt": "da_huy", "mon": [{"ma": "B", "ten": "Bánh B", "sl": 9}]},
		{"tt": "cho_tt", "mon": [{"ma": "B", "ten": "Bánh B", "sl": 3}]}]
	la("tổng", [(m["ma"], m["sl"]) for m in t.tong_mon(rows)], [("B", 4), ("A", 2)])


# ================================================================ chạm hệ

def _khop(r, loc):
	for k, v in (loc or {}).items():
		gt = r.get(k)
		if isinstance(v, list):
			op, x = v[0], v[1]
			if op == "between":
				if gt is None or not (str(x[0]) <= str(gt) <= str(x[1])):
					return False
			elif op == "in":
				if gt not in x:
					return False
			elif op == "!=":
				if gt == x:
					return False
			elif op == ">=":
				if gt is None or str(gt) < str(x):
					return False
			else:
				raise AssertionError("phép lọc lạ %s" % op)
		elif gt != v:
			return False
	return True


TEP_DT = {"Van Don": "van_don", "Van Don Mon": "van_don_mon", "Vagabond Don Hop Thu": "vagabond_don_hop_thu",
	"Vagabond Don Web": "vagabond_don_web"}
CHUAN = {"name", "creation", "modified", "parent", "idx", "docstatus"}


def _cot_that(dtp):
	"""Cột có thật của doctype theo JSON trong repo (sổ mẫu lỗi loại 10: cột đọc
	phải có thật). Cột vgb_ của Don Web là Custom Field khai trong mã."""
	import os

	ten = TEP_DT.get(dtp)
	if not ten:
		return None
	goc = os.path.join(os.path.dirname(__file__), "..", "..", "vagabond", "doctype", ten, ten + ".json")
	return {f["fieldname"] for f in json.load(open(goc))["fields"]} | CHUAN


class Bang:
	"""get_all giả như Frappe: lọc theo filters, trả ĐÚNG các cột xin (cột không
	có giá trị là None), và từ chối cột không có trên doctype."""

	def __init__(self, bang):
		self.bang = bang
		self.hoi = []

	def get_all(self, dtp, filters=None, fields=None, **k):
		self.hoi.append(dtp)
		cot = _cot_that(dtp)
		for f in list(fields or []) + list((filters or {}).keys()):
			if cot is not None and f not in cot and not f.startswith("vgb_"):
				raise AssertionError("%s không có cột %s" % (dtp, f))
		return [Doi({f: r.get(f) for f in (fields or r.keys())}) for r in self.bang.get(dtp, []) if _khop(r, filters)]


def _bang():
	d20, d5 = _ngay(HOM_NAY, 20), _ngay(HOM_NAY, 5)
	return {
		"Vagabond Don Hop Thu": [
			{"name": "DHT-1", "trang_thai": "Đã lên đơn", "tong": 780000, "ma_don": "91001", "don_pancake": "P1",
				"hoi_thoai": "HT-1", "modified": HOM_NAY + " 09:00:00", "du_lieu": json.dumps({"ngay": d20, "khung_gio": "13h - 15h",
				"cua_hang": "TCV", "tai_quay": 0, "ten": "Khách Chat", "sdt": "0900000001", "dia_chi": "1 Đường Giả",
				"thanh_toan": "chuyen_khoan", "mon": [{"ma": "M1", "ten": "Bánh A", "sl": 2}]})},
			{"name": "DHT-2", "trang_thai": "Đã lên đơn", "tong": 1, "ma_don": "91003", "don_pancake": "P3",
				"hoi_thoai": "HT-2", "modified": HOM_NAY + " 09:00:00", "du_lieu": json.dumps({"ngay": _ngay(HOM_NAY, 70),
				"cua_hang": "TCV", "ten": "Khách Xa", "mon": []})},
			{"name": "DHT-3", "trang_thai": "Nháp", "modified": HOM_NAY + " 09:00:00", "du_lieu": json.dumps({"ngay": d5})},
		],
		"Vagabond Don Web": [
			{"name": "DW-1", "trang_thai": "Da nhan", "ho_ten": "Khách Web Lấy", "dien_thoai": "0900000002",
				"ngay_nhan": d5 + " 10:00:00", "tu_lay": 1, "thanh_toan": "bank", "tien_banh": 500000, "vgb_kenh": None,
				"vgb_tt_trang_thai": "Da thu", "pancake_id": "P5", "pancake_display_id": "91005",
				"snapshot": json.dumps({"diem_lay_ten": "District 1", "dia_chi": "9 Trần Cao Vân, Quận 1",
					"mon": [{"ma": "M2", "ten": "Bánh B", "sl": 1}]})},
			{"name": "DW-2", "trang_thai": "Da nhan", "ho_ten": "Khách Web Giao", "dien_thoai": "0900000003",
				"ngay_nhan": d5 + " 15:00:00", "tu_lay": 0, "thanh_toan": "bank", "tien_banh": 600000, "vgb_kenh": "",
				"vgb_tt_trang_thai": "", "pancake_id": "P6", "pancake_display_id": "91006",
				"snapshot": json.dumps({"dia_chi": "5 Đường Giả", "mon": [{"ma": "M2", "ten": "Bánh B", "sl": 2}]})},
			{"name": "DW-3", "vgb_kenh": "WEBORDER", "creation": HOM_NAY + " 08:30:00", "ho_ten": "Khách Quầy", "dien_thoai": "",
				"tu_lay": 1, "tien_banh": 90000, "vgb_tt_quay": "Chờ quầy xác nhận", "vgb_diem": "TCV",
				"ngay_nhan": HOM_NAY + " 08:30:00", "snapshot": json.dumps({"weborder": {"dong": [{"ma": "M3", "ten": "Cà phê", "sl": 1}]}})},
		],
		"Van Don": [
			{"name": "VD-1", "ma_don": "91001", "khach": "Khách Chat", "ngay_giao": d20, "trang_thai": "Chờ giao",
				"kenh": "Shipper nội bộ", "pancake_id": "P1", "tien_thu_ho": 0, "la_dieu_chuyen": 0, "ghi_chu": ""},
			{"name": "VD-9", "ma_don": "91009", "khach": "Khách Pancake", "ngay_giao": d20, "trang_thai": "Chờ giao",
				"kenh": "Shipper nội bộ", "pancake_id": "P9", "tien_thu_ho": 100000, "la_dieu_chuyen": 0,
				"ghi_chu": "Mã nháp chat tư vấn: X\nCửa hàng làm và giao: Pickup tại NVHTN"},
			{"name": "VD-DC", "ma_don": "DC-1", "ngay_giao": d20, "trang_thai": "Chờ giao", "la_dieu_chuyen": 1},
		],
		"Van Don Mon": [{"parent": "VD-9", "ma_hang": "M1", "ten": "Bánh A", "so_luong": 3}],
		"Item": [{"name": "M1", "image": "/files/a.jpg"}],
	}


LOI = []


def _throw(msg, exc=None, **k):
	"""Như Frappe thật: có lớp lỗi thì ném đúng lớp đó."""
	raise (exc or frappe.ValidationError)(msg)


PE = type("PermissionError", (Exception,), {})


def _vao(bang, vai=("Sales User",), mac_dinh="", tkr=None, si=None):
	import vagabond as goi
	from vagabond import so_don

	b = Bang(bang)
	tkr_mod = types.SimpleNamespace(ds_don=tkr or (lambda: {"rows": []}), QUYEN_TKR=("Sales User",))
	si_mod = types.SimpleNamespace(ds_don=si or (lambda: {"rows": []}), QUYEN_XEM_SI=("Sales User",))
	db = types.ModuleType("vagabond.diem_ban")
	db.ds = lambda chi_bat=False: [dict(d, bat=1) for d in DIEM]
	db.diem_cua_nguoi = lambda ds, u: ["TCV"]
	va = [
		um.patch.object(frappe, "get_all", b.get_all, create=True),
		um.patch.object(frappe, "get_roles", lambda *a, **k: list(vai), create=True),
		um.patch.object(frappe, "PermissionError", PE, create=True),
		um.patch.object(frappe, "throw", _throw, create=True),
		um.patch.object(frappe, "log_error", lambda *a, **k: LOI.append(a), create=True),
		um.patch.object(so_don, "nowdate", lambda: HOM_NAY),
		um.patch.object(so_don, "add_days", lambda d, n: _ngay(d, n)),
		um.patch.object(so_don, "_ds_diem", lambda: [dict(d) for d in DIEM]),
		um.patch.object(so_don, "diem_giao_web", lambda: mac_dinh),
		um.patch.dict("sys.modules", {"vagabond.thiet_ke_rieng": tkr_mod, "vagabond.banh_si": si_mod, "vagabond.diem_ban": db}),
		# "from vagabond import X" đọc thuộc tính của gói trước sys.modules: ca khác đã nạp mô đun
		# thật thì phải thay cả thuộc tính, không thì chạy cả bộ ra kết quả khác chạy riêng.
		um.patch.object(goi, "thiet_ke_rieng", tkr_mod, create=True),
		um.patch.object(goi, "banh_si", si_mod, create=True),
		um.patch.object(goi, "diem_ban", db, create=True),
	]
	return so_don, b, va, PE


def _chay(bang, **k):
	so_don, b, va, PE = _vao(bang, **k)
	for v in va:
		v.start()
	try:
		return so_don.danh_sach(), b
	finally:
		for v in reversed(va):
			v.stop()


def _chay_khoang(bang, tu, den, **k):
	so_don, b, va, PE = _vao(bang, **k)
	for v in va:
		v.start()
	try:
		return so_don.danh_sach(tu=tu, den=den)
	finally:
		for v in reversed(va):
			v.stop()


@ca("v745 danh sách: đơn chat 20 ngày tới hiện đúng điểm District 1 và gộp với Van Don cùng đơn thành MỘT dòng")
def _ds_chat():
	kq, _ = _chay(_bang())
	chat = [r for r in kq["rows"] if r["ma"] == "91001"]
	la("một dòng cho đơn 91001", len(chat), 1)
	la("nguồn chat", chat[0]["nguon"], "chat")
	la("điểm", chat[0]["diem"], "TCV")
	la("ngày", chat[0]["ngay"], _ngay(HOM_NAY, 20))
	la("đã trả (thu hộ 0) nên chờ giao", chat[0]["tt"], "cho_giao")
	la("mở hội thoại", (chat[0]["man"], chat[0]["mo"]), ("HTK", "HT-1"))


@ca("v745 danh sách: đơn web tự lấy theo điểm khách chọn; web giao theo Cài đặt; chưa cài thì Chưa rõ điểm")
def _ds_web():
	kq, _ = _chay(_bang())
	theo = {r["ma"]: r for r in kq["rows"]}
	la("tự lấy", theo["91005"]["diem"], "TCV")
	la("web giao chưa cài", theo["91006"]["diem"], "")
	la("web giao chưa thu tiền", theo["91006"]["tt"], "cho_tt")
	kq, _ = _chay(_bang(), mac_dinh="SALES")
	la("web giao có cài", {r["ma"]: r for r in kq["rows"]}["91006"]["diem"], "SALES")
	kq, _ = _chay(_bang(), mac_dinh="LA")
	la("cài mã lạ thì không gán", {r["ma"]: r for r in kq["rows"]}["91006"]["diem"], "")


@ca("v745 danh sách: đơn Pancake tay đọc điểm từ ghi chú; điều chuyển kho, bản nháp chat, đơn ngoài khoảng không lọt; ảnh món có")
def _ds_khac():
	kq, b = _chay(_bang())
	theo = {r["ma"]: r for r in kq["rows"]}
	la("pancake tay", (theo["91009"]["nguon"], theo["91009"]["diem"]), ("pancake", "NVHTN"))
	la("ảnh món", theo["91009"]["anh"], "/files/a.jpg")
	dung("không có điều chuyển", "DC-1" not in theo)
	dung("không có nháp", "DHT-3" not in theo)
	dung("đơn 70 ngày ngoài khoảng mặc định", "91003" not in theo)
	la("web tại quầy theo điểm", (theo["DW-3"]["nguon"], theo["DW-3"]["diem"], theo["DW-3"]["tt"]), ("quay", "TCV", "can_xu"))
	la("đếm đủ dòng", len(kq["rows"]), 5)
	kq = _chay_khoang(_bang(), _ngay(HOM_NAY, 70), _ngay(HOM_NAY, 70))
	la("chọn đúng ngày xa thì có", [r["ma"] for r in kq["rows"]], ["91003"])


@ca("v745 danh sách: nguồn thiếu quyền hay lỗi bị bỏ và báo, màn vẫn chạy; thiết kế riêng, sỉ ra đúng dòng")
def _ds_nguon():
	_so_don, _b, _va, PE = _vao(_bang())

	def tkr():
		raise PE("x")

	si = lambda: {"rows": [{"ma": "SI-1", "name": "SO-1", "ngay": _ngay(HOM_NAY, 3), "khach": "Quán Giả", "trang_thai": "cho_giao",
		"nhan": "Chờ giao", "dong": [{"ma": "M1", "ten": "Bánh A", "sl": 10}]},
		{"ma": "SI-2", "name": "SO-2", "ngay": _ngay(HOM_NAY, 90), "trang_thai": "cho_giao", "dong": []}]}
	kq, _ = _chay(_bang(), tkr=tkr, si=si)
	la("báo nguồn bị bỏ", kq["an"], [{"nguon": "dat_truoc", "ly_do": "thiếu quyền"}])
	si_ds = [r for r in kq["rows"] if r["nguon"] == "si"]
	la("sỉ trong khoảng", [r["ma"] for r in si_ds], ["SI-1"])
	la("sỉ chưa gắn điểm", si_ds[0]["diem"], "")


@ca("v745 quyền: tài khoản không có vai Sales, cửa hàng, kế toán, giám đốc bị chặn; đổi Cài đặt chỉ quản lý")
def _quyen():
	so_don, b, va, PE = _vao(_bang(), vai=("Shipper",))
	for v in va:
		v.start()
	try:
		nem("bị chặn", lambda: so_don.danh_sach(), PE)
		la("chưa đọc bảng nào", b.hoi, [])
		nem("không đổi được cài đặt", lambda: so_don.luu_diem_giao_web("TCV"), PE)
	finally:
		for v in reversed(va):
			v.stop()


# ================================================================ kéo đơn xa

@ca("v745 kéo đơn xa: các khúc 7 ngày phủ kín từ ngày kia tới 30 ngày tới, không chồng, không hở; xoay vòng đủ mọi khúc")
def _khuc():
	from vagabond import so_don

	with um.patch.object(so_don, "add_days", lambda d, n: _ngay(d, n)):
		k = so_don.khuc_xa(HOM_NAY)
	la("đầu", k[0][0], _ngay(HOM_NAY, 2))
	la("cuối", k[-1][1], _ngay(HOM_NAY, 30))
	for a, b in zip(k, k[1:]):
		la("liền khúc %s" % a[1], _ngay(a[1], 1), b[0])
	for i in range(len(k)):
		la("xoay %d đủ khúc" % i, sorted(so_don.xoay(k, i)), sorted(k))
	la("xoay bắt đầu đúng khúc", so_don.xoay(k, 1)[0], k[1])


@ca("v745 kéo đơn xa: mỗi khúc gọi _dong_bo_pancake với đúng ngày cuối; khoá bận thì dừng lượt; lỗi một khúc không chặn khúc sau")
def _dong_bo_xa():
	from vagabond import so_don, van_don

	goi = []

	def gia(tu, den=None):
		goi.append((tu, den))
		if len(goi) == 2:
			raise ValueError("Pancake chưa trả")
		return {}

	vi = [um.patch.object(so_don, "add_days", lambda d, n: _ngay(d, n)), um.patch.object(so_don, "nowdate", lambda: HOM_NAY),
		um.patch.object(van_don, "_dong_bo_pancake", gia)]
	for v in vi:
		v.start()
	try:
		with um.patch.object(frappe.utils, "now_datetime", lambda: dt.datetime(2026, 12, 8, 0, 18)):
			so_don.dong_bo_xa()
		la("đủ khúc dù một khúc lỗi", goi, so_don.khuc_xa(HOM_NAY))
		goi.clear()
		LockTimeoutError = type("LockTimeoutError", (Exception,), {})

		def ban(tu, den=None):
			goi.append(tu)
			raise LockTimeoutError("bận")

		with um.patch.object(van_don, "_dong_bo_pancake", ban), \
				um.patch.object(frappe.utils, "now_datetime", lambda: dt.datetime(2026, 12, 8, 0, 18)):
			so_don.dong_bo_xa()
		la("khoá bận dừng ngay", len(goi), 1)
	finally:
		for v in reversed(vi):
			v.stop()


@ca("v745 van_don: _dong_bo_pancake_ruot có den thì hỏi Pancake từ nửa đêm ngày đầu tới hết ngày cuối; không den giữ một ngày")
def _ruot_khuc():
	from vagabond import van_don

	hoi = []

	def keo(c, k, loai, dau, cuoi):
		hoi.append((loai, dau, cuoi))
		return []

	vi = [um.patch.object(van_don, "cfg", lambda: Doi(pancake_shop_id="1")), um.patch.object(van_don, "key", lambda c, f: "k"),
		um.patch.object(van_don, "_keo_don", keo), um.patch.object(van_don, "_bo_sung_don_da_co", lambda ds, *a, **k: ds)]
	for v in vi:
		v.start()
	try:
		van_don._dong_bo_pancake_ruot("2026-12-10", "2026-12-16")
		van_don._dong_bo_pancake_ruot("2026-12-10")
	finally:
		for v in reversed(vi):
			v.stop()
	dau, _ = van_don._khoang_unix("2026-12-10")
	_, cuoi = van_don._khoang_unix("2026-12-16")
	la("khúc", hoi[0], ("estimate_delivery_date", dau, cuoi))
	la("một ngày", hoi[1], ("estimate_delivery_date",) + van_don._khoang_unix("2026-12-10"))

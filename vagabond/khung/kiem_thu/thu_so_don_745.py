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
	la("vận đơn chưa có món thì giữ món của đơn gốc", [m["ma"] for m in t.gop_van_don([dict(r)], [vd1])[0]["mon"]], ["M1"])


@ca("v1160 khách đổi bánh sau khi đặt: đơn web, đơn chat trên màn Đơn hàng hiện món của vận đơn, không hiện món lúc khách gửi")
def _doi_banh():
	for nguon in ("web", "chat"):
		goc = t.dong(nguon, "91003", "2026-12-28", "Khách C", [{"ma": "M1", "ten": "Bánh cũ", "sl": 1}, {"ma": "PK", "ten": "Dĩa", "sl": 3}], pancake_id="P3")
		moi = [{"ma": "M2", "ten": "Bánh mới", "sl": 2}, {"ma": "PK", "ten": "Dĩa", "sl": 3}, {"ma": "HOP", "ten": "Hộp", "sl": 1}]
		vd = {"name": "VD-3", "pancake_id": "P3", "trang_thai": "Chờ giao", "tien_thu_ho": 0,
			"dong": t.dong("pancake", "91003", "2026-12-28", "Khách C", moi, pancake_id="P3")}
		ra = t.gop_van_don([goc], [vd])
		la("%s: đủ món mới, bỏ món cũ" % nguon, [(m["ma"], m["ten"], m["sl"]) for m in ra[0]["mon"]], [("M2", "Bánh mới", 2), ("PK", "Dĩa", 3), ("HOP", "Hộp", 1)])
		la("%s: dòng gốc giữ nguyên" % nguon, goc["mon"][0]["ma"], "M1")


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
# loai_van_don: ô tự thêm trên site, mã dò cột trước khi đọc (v1102).
CHUAN = {"name", "creation", "modified", "parent", "idx", "docstatus", "loai_van_don"}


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
			{"name": "VD-NB", "ma_don": "PDC-GIA-1", "khach": "Kho Mẫu", "ngay_giao": d20, "trang_thai": "Chờ giao", "la_dieu_chuyen": 0, "loai_van_don": "Nội bộ"},
		],
		"Van Don Mon": [{"parent": "VD-9", "ma_hang": "M1", "ten": "Bánh A", "so_luong": 3}],
		"Item": [{"name": "M1", "image": "/files/a.jpg"}],
	}


LOI = []


def _throw(msg, exc=None, **k):
	"""Như Frappe thật: có lớp lỗi thì ném đúng lớp đó."""
	raise (exc or frappe.ValidationError)(msg)


PE = type("PermissionError", (Exception,), {})


def _vao(bang, vai=("Sales User",), mac_dinh="", tkr=None, si=None, cht=None):
	import vagabond as goi
	from vagabond import so_don

	b = Bang(bang)
	tkr_mod = types.SimpleNamespace(_kiem_quyen=lambda: None, _doc_ds_don=tkr or (lambda: {"rows": []}), QUYEN_TKR=("Sales User",))
	si_mod = types.SimpleNamespace(_doc_ds_don=si or (lambda: {"rows": []}), _kiem_quyen_xem=lambda: None, QUYEN_XEM_SI=("Sales User",))
	db = types.ModuleType("vagabond.diem_ban")
	db.ds = lambda chi_bat=False: [dict(d, bat=1) for d in DIEM]
	db.diem_cua_nguoi = lambda ds, u: ["TCV"]
	va = [
		um.patch.object(frappe, "get_all", b.get_all, create=True),
		um.patch.object(frappe.db, "has_column", lambda dt, cot: (dt, cot) == ("Van Don", "loai_van_don"), create=True),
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
	if cht is not None:
		va += [um.patch.dict("sys.modules", {"vagabond.don_chat_erp": cht}), um.patch.object(goi, "don_chat_erp", cht, create=True)]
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


@ca("v745 danh sách: đơn Pancake tay đọc điểm từ ghi chú; bản nháp chat, đơn ngoài khoảng không lọt; ảnh món có")
def _ds_khac():
	kq, b = _chay(_bang())
	theo = {r["ma"]: r for r in kq["rows"]}
	la("pancake tay", (theo["91009"]["nguon"], theo["91009"]["diem"]), ("pancake", "NVHTN"))
	la("ảnh món", theo["91009"]["anh"], "/files/a.jpg")
	la("v1102 vận đơn kho cũ, cả tờ lập tay và tờ tự sinh, không hiện ở màn của Sales", [r["ma"] for r in kq["rows"] if (r.get("vd") or "") in ("VD-DC", "VD-NB")], [])
	la("v1084 ảnh từng món, đơn Pancake tay", [m["anh"] for m in theo["91009"]["mon"]], ["/files/a.jpg"])
	la("v1084 ảnh từng món, đơn chat", [m["anh"] for m in theo["91001"]["mon"]], ["/files/a.jpg"])
	la("v1084 món chưa có ảnh thì ô rỗng", [m["anh"] for m in theo["91005"]["mon"]], [""])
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


@ca("v745 điểm đơn web giao: ô chưa từng lưu là District 1 (anh chốt 08/12); chọn Chưa chọn lưu dấu riêng và đọc ra rỗng; mã khác giữ nguyên")
def _diem_giao_web_mac_dinh():
	from vagabond import so_don

	la("thuần: trống là mặc định", t.chot_diem_giao_web("", "TCV", "-"), "TCV")
	la("thuần: None là mặc định", t.chot_diem_giao_web(None, "TCV", "-"), "TCV")
	la("thuần: dấu chưa chọn là rỗng", t.chot_diem_giao_web("-", "TCV", "-"), "")
	la("thuần: mã khác giữ", t.chot_diem_giao_web(" nvhtn ", "TCV", "-"), "NVHTN")
	la("mặc định là TCV", so_don.DIEM_GIAO_WEB_MAC_DINH, "TCV")
	luu = {}
	so_don_, b, va, PE = _vao(_bang(), vai=("Giám đốc",))
	# Bỏ bản giả diem_giao_web của _vao: ca này đọc thật qua cfg_o.
	va = [v for v in va if getattr(v, "attribute", "") != "diem_giao_web"]
	va += [um.patch.object(frappe.db, "set_single_value", lambda dtp, o, v: luu.__setitem__(o, v), create=True),
		um.patch.object(frappe.db, "commit", lambda: None, create=True),
		um.patch.object(frappe.db, "get_single_value", lambda dtp, o: luu.get(o), create=True)]
	for v in va:
		v.start()
	try:
		la("chưa lưu: District 1", so_don.diem_giao_web(), "TCV")
		so_don.luu_diem_giao_web("")
		la("lưu Chưa chọn thì ô mang dấu riêng", luu.get(so_don.O_DIEM_GIAO_WEB), "-")
		la("đọc lại Chưa chọn", so_don.diem_giao_web(), "")
		so_don.luu_diem_giao_web("nvhtn")
		la("đọc lại NVHTN", so_don.diem_giao_web(), "NVHTN")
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


@ca("v745 van_don: khúc nhiều ngày thì hàng đối chiếu đọc lại theo ID mọi vận đơn trong CẢ khúc, khoá con trỏ riêng của khúc; một ngày giữ như cũ")
def _doi_chieu_ca_khuc():
	from vagabond import van_don

	hoi, hang = [], []

	def get_all(dtp, filters=None, **k):
		hoi.append(filters.get("ngay_giao"))
		return []

	def doc(ids, khoa, *a):
		hang.append(khoa)
		return {"da_thu": 0}

	vi = [um.patch.object(frappe, "get_all", get_all, create=True), um.patch.object(van_don, "_doc_hang_doi", doc),
		um.patch.object(van_don, "nowdate", lambda: "2026-12-08")]
	for v in vi:
		v.start()
	try:
		c = Doi(pancake_shop_id="1")
		van_don._bo_sung_don_da_co([], "2026-12-10", c, "k", [], None, den="2026-12-16")
		van_don._bo_sung_don_da_co([], "2026-12-10", c, "k", [])
		van_don._bo_sung_don_da_co([], "2026-12-10", c, "k", [], None, den="2026-12-10")
	finally:
		for v in reversed(vi):
			v.stop()
	la("khúc đọc cả bảy ngày", hoi[0], ["between", ["2026-12-10", "2026-12-16"]])
	la("một ngày", hoi[1], "2026-12-10")
	la("den bằng ngày đầu là một ngày", hoi[2], "2026-12-10")
	dung("khoá con trỏ của khúc khác khoá của ngày", hang[0] != hang[2] and hang[0].endswith("2026-12-10..2026-12-16"))
	la("ruột truyền den xuống hàng đối chiếu", _den_tu_ruot(van_don), "2026-12-16")


def _den_tu_ruot(van_don):
	nhan = []
	vi = [um.patch.object(van_don, "cfg", lambda: Doi(pancake_shop_id="1")), um.patch.object(van_don, "key", lambda c, f: "k"),
		um.patch.object(van_don, "_keo_don", lambda *a: []),
		um.patch.object(van_don, "_bo_sung_don_da_co", lambda ds, *a, **k: nhan.append(k.get("den")) or ds)]
	for v in vi:
		v.start()
	try:
		van_don._dong_bo_pancake_ruot("2026-12-10", "2026-12-16")
	finally:
		for v in reversed(vi):
			v.stop()
	return nhan[0]


def _bang_doi_lich():
	"""Đơn web nhận ngày +5 mà Sales dời trên Pancake sang +8; đơn chat ngày +30
	dời về +6. Van Don mang ngày mới (như _theo_ngay_giao), đơn gốc giữ ngày cũ."""
	b = _bang()
	d5, d8, d30, d6 = _ngay(HOM_NAY, 5), _ngay(HOM_NAY, 8), _ngay(HOM_NAY, 30), _ngay(HOM_NAY, 6)
	b["Vagabond Don Web"].append({"name": "DW-7", "trang_thai": "Da nhan", "ho_ten": "Khách Dời", "ngay_nhan": d5 + " 10:00:00",
		"tu_lay": 1, "thanh_toan": "bank", "vgb_kenh": None, "vgb_tt_trang_thai": "Da thu", "pancake_id": "P7",
		"pancake_display_id": "91007", "snapshot": json.dumps({"diem_lay_ten": "District 1", "mon": []})})
	b["Vagabond Don Hop Thu"].append({"name": "DHT-8", "trang_thai": "Đã lên đơn", "ma_don": "91008", "don_pancake": "P8",
		"hoi_thoai": "HT-8", "modified": _ngay(HOM_NAY, -200) + " 09:00:00",
		"du_lieu": json.dumps({"ngay": d30, "cua_hang": "TCV", "ten": "Khách Chat Dời", "mon": []})})
	b["Van Don"] += [
		{"name": "VD-7", "ma_don": "91007", "ngay_giao": d8, "tag_gio": "15h - 17h", "trang_thai": "Chờ khách lấy",
			"kenh": "Khách tự lấy", "pancake_id": "P7", "tien_thu_ho": 0, "la_dieu_chuyen": 0, "ghi_chu": ""},
		{"name": "VD-8", "ma_don": "91008", "ngay_giao": d6, "trang_thai": "Chờ giao", "kenh": "Shipper nội bộ",
			"pancake_id": "P8", "tien_thu_ho": 0, "la_dieu_chuyen": 0, "ghi_chu": ""}]
	return b


@ca("v745 dời lịch trên Pancake: đơn web, chat nằm theo ngày Van Don hiện hành, MỘT dòng, giữ nguồn gốc, dù xem khoảng nào")
def _doi_lich():
	d5, d8, d30, d6 = _ngay(HOM_NAY, 5), _ngay(HOM_NAY, 8), _ngay(HOM_NAY, 30), _ngay(HOM_NAY, 6)

	def xem(tu=None, den=None):
		kq = _chay_khoang(_bang_doi_lich(), tu, den)
		return [(r["ma"], r["nguon"], r["ngay"]) for r in kq["rows"] if r["ma"] in ("91007", "91008")]

	la("mặc định: theo ngày mới, nguồn gốc", sorted(xem()), [("91007", "web", d8), ("91008", "chat", d6)])
	la("ngày gốc của đơn web không còn đơn", xem(d5, d5), [])
	la("ngày mới của đơn web: dòng web, không thành Pancake", xem(d8, d8), [("91007", "web", d8)])
	la("ngày gốc của đơn chat không còn đơn", xem(d30, d30), [])
	la("ngày mới của đơn chat: dòng chat", xem(d6, d6), [("91008", "chat", d6)])
	kq = _chay_khoang(_bang_doi_lich(), d8, d8)
	la("giờ theo Van Don", [r["gio"] for r in kq["rows"] if r["ma"] == "91007"], ["15h - 17h"])
	la("thuần: trùng khoá chỉ giữ một", len(t.chot_ngay([{"khoa": "web:1", "ngay": d5}] * 2, {}, d5, d5)), 1)


# ================================================================ bốn mục học từ Pancake (anh chọn 08/12)

def _bang_pancake():
	"""Đơn chat trả tiền mặt (thu đủ khi giao, có lời chúc, Sales), đơn web trả
	tiền mặt chưa thu, đơn web đã thu thẻ, Van Don thu hộ, đơn trễ chưa giao."""
	b = _bang()
	d3, hq = _ngay(HOM_NAY, 3), _ngay(HOM_NAY, -2)
	b["Vagabond Don Hop Thu"] += [
		{"name": "DHT-TM", "trang_thai": "Đã lên đơn", "tong": 450000, "ma_don": "92001", "don_pancake": "",
			"hoi_thoai": "HT-TM", "modified": HOM_NAY + " 09:00:00", "du_lieu": json.dumps({"ngay": d3, "cua_hang": "TCV",
			"ten": "Khách Tiền Mặt", "thanh_toan": "tien_mat", "loi_chuc": "Mừng sinh nhật Bé Na", "sales": "sales.thu@vagabond.thu",
			"mon": []})},
		{"name": "DHT-TRE", "trang_thai": "Đã lên đơn", "tong": 300000, "ma_don": "92002", "don_pancake": "",
			"hoi_thoai": "HT-TRE", "modified": HOM_NAY + " 09:00:00", "du_lieu": json.dumps({"ngay": hq, "cua_hang": "TCV",
			"ten": "Khách Trễ", "thanh_toan": "tien_mat", "mon": []})},
	]
	b["Vagabond Don Hop Thu"].append({"name": "DHT-CK", "trang_thai": "Đã lên đơn", "tong": 700000, "ma_don": "92005",
		"don_pancake": "", "hoi_thoai": "HT-CK", "modified": HOM_NAY + " 09:00:00", "du_lieu": json.dumps({"ngay": d3,
		"cua_hang": "TCV", "ten": "Khách Chuyển Khoản", "thanh_toan": "chuyen_khoan", "mon": []})})
	b["Vagabond Don Web"] += [
		{"name": "DW-TM", "trang_thai": "Da nhan", "ho_ten": "Web Tiền Mặt", "ngay_nhan": d3 + " 10:00:00", "tu_lay": 1,
			"thanh_toan": "cash", "tien_banh": 260000, "vgb_kenh": None, "vgb_tt_trang_thai": "", "pancake_id": "",
			"pancake_display_id": "92003", "snapshot": json.dumps({"ghi_chu_in": "Happy Birthday", "mon": []})},
		{"name": "DW-THE", "trang_thai": "Da nhan", "ho_ten": "Web Thẻ", "ngay_nhan": d3 + " 11:00:00", "tu_lay": 1,
			"thanh_toan": "card", "tien_banh": 900000, "vgb_kenh": None, "vgb_tt_trang_thai": "Da thu", "pancake_id": "",
			"pancake_display_id": "92004", "snapshot": json.dumps({"mon": []})},
	]
	b["Van Don"][1]["ghi_chu_in"] = "Chúc mừng khai trương"
	b["User"] = [{"name": "sales.thu@vagabond.thu", "full_name": "Sales Ca Sáng"}]
	return b


@ca("v745 tiền cần thu khi giao: tiền mặt thu đủ; đã trả online không thu; Van Don thu hộ là nguồn hiện hành; đơn đã giao, huỷ về 0; sỉ không theo dõi")
def _tien_can_thu():
	kq, _ = _chay(_bang_pancake())
	theo = {r["ma"]: r for r in kq["rows"]}
	la("chat tiền mặt", theo["92001"]["thu"], 450000)
	la("web tiền mặt chưa thu", theo["92003"]["thu"], 260000)
	la("web đã thu thẻ", theo["92004"]["thu"], 0)
	la("Pancake tay: thu hộ Van Don", theo["91009"]["thu"], 100000)
	la("chat chuyển khoản gộp Van Don thu hộ 0", theo["91001"]["thu"], 0)
	la("chat chuyển khoản chưa có Van Don: không thu khi giao", theo["92005"]["thu"], 0)
	# Chat tiền mặt 780.000 nhưng Van Don thu hộ còn 500.000 (khách cọc trước): Van Don thắng.
	bg = _bang_pancake()
	p1 = json.loads(bg["Vagabond Don Hop Thu"][0]["du_lieu"])
	p1["thanh_toan"] = "tien_mat"
	bg["Vagabond Don Hop Thu"][0]["du_lieu"] = json.dumps(p1)
	bg["Van Don"][0]["tien_thu_ho"] = 500000
	kq2, _ = _chay(bg)
	la("gộp Van Don: thu theo thu hộ", {r["ma"]: r for r in kq2["rows"]}["91001"]["thu"], 500000)
	la("thuần: đã giao về 0", t.chot_thu({"thu": 500000, "tt": "da_giao"})["thu"], 0)
	la("thuần: huỷ về 0", t.chot_thu({"thu": 500000, "tt": "da_huy"})["thu"], 0)
	la("thuần: âm về 0", t.chot_thu({"thu": -5, "tt": "cho_giao"})["thu"], 0)
	la("thuần: không theo dõi giữ None", t.chot_thu({"thu": None, "tt": "cho_giao"})["thu"], None)
	la("thuần: chữ lạ về 0", t.chot_thu({"thu": "x", "tt": "cho_giao"})["thu"], 0)


@ca("v745 lời chúc và Sales phụ trách: lời chúc từ thẻ Tạo đơn, ô ghi chú in của web, Van Don; Sales hiện họ tên, không hiện email")
def _loi_chuc_sales():
	kq, _ = _chay(_bang_pancake())
	theo = {r["ma"]: r for r in kq["rows"]}
	la("chat", (theo["92001"]["loi_chuc"], theo["92001"]["sales"]), ("Mừng sinh nhật Bé Na", "Sales Ca Sáng"))
	la("web", theo["92003"]["loi_chuc"], "Happy Birthday")
	la("Pancake tay", theo["91009"]["loi_chuc"], "Chúc mừng khai trương")
	dung("không lộ email", all("@" not in (r.get("sales") or "") for r in kq["rows"]))


@ca("v745 trễ giao: đã qua ngày nhận mà chưa giao xong mới là trễ; đã giao, huỷ, hôm nay không trễ")
def _tre_giao():
	kq, _ = _chay(_bang_pancake())
	theo = {r["ma"]: r for r in kq["rows"]}
	la("đơn hôm qua chưa giao", theo["92002"]["tre"], 1)
	la("đơn tương lai", theo["92001"]["tre"], 0)
	la("cũ hai ngày, đơn tương lai: không báo quên giao", (theo["92002"].get("quen"), theo["92001"].get("quen")), (None, None))
	bang = _bang_pancake()
	for d in bang["Vagabond Don Hop Thu"]:
		if d["name"] == "DHT-TRE":
			d["du_lieu"] = json.dumps(dict(json.loads(d["du_lieu"]), ngay=_ngay(HOM_NAY, -1)))
	la("đơn hôm qua chưa ai nhận: máy chủ gắn cờ quên giao", {r["ma"]: r.get("quen") for r in _chay(bang)[0]["rows"] if r.get("quen")}, {"92002": "hom_qua"})
	hq = _ngay(HOM_NAY, -1)
	la("thuần", [t.tre_giao({"ngay": hq, "tt": x}, HOM_NAY) for x in ("cho_tt", "cho_giao", "can_xu", "da_giao", "da_huy")],
		[True, True, True, False, False])
	la("thuần: hôm nay không trễ", t.tre_giao({"ngay": HOM_NAY, "tt": "cho_giao"}, HOM_NAY), False)


def _ham_js(src, ten):
	"""Cắt nguyên văn một hàm JS (đếm ngoặc) để chạy trong node."""
	i = src.index("function %s(" % ten)
	j = src.index("{", i)
	sau = 0
	for k in range(j, len(src)):
		sau += {"{": 1, "}": -1}.get(src[k], 0)
		if sau == 0:
			return src[i:k + 1]
	raise AssertionError("không cắt được %s" % ten)


@ca("v745 màn: chip Đơn cũ chưa xong lọc đúng cờ của máy chủ, đếm khớp danh sách; tổng cần thu chỉ cộng số dương (chạy thật mã của màn trong node)")
def _js_tre_thu():
	import os
	import subprocess

	goc = os.path.join(os.path.dirname(__file__), "..", "..", "public", "js", "bep")
	src = open(os.path.join(goc, "63-don-dat-truoc.js"), encoding="utf-8").read()
	nen_ds = open(os.path.join(goc, "15-khuon-danh-sach.js"), encoding="utf-8").read()
	ma = "\n".join([_ham_js(nen_ds, "dsTrongKhoangToi")] + [_ham_js(src, x) for x in ("sddKhoangNgay", "sddTrongNgay", "sddDemNgay", "sddTongThu")])
	ma += """
var HN = '2026-12-08';
var rows = [
  { ngay: '2026-12-06', tt: 'cho_giao', tre: 1, thu: 300000 },
  { ngay: '2026-12-06', tt: 'da_giao', tre: 0, thu: 0 },
  { ngay: '2026-12-08', tt: 'cho_giao', tre: 0, thu: 450000 },
  { ngay: '2026-12-09', tt: 'cho_tt', tre: 0, thu: null },
  { ngay: '2026-12-20', tt: 'cho_giao', tre: 0, thu: -1 }
];
rows[2].quen = 'gio';
var loc = rows.filter(function (r) { return sddTrongNgay(r, 'tre_giao', HN); });
process.stdout.write(JSON.stringify({ tre: loc.length, dem: sddDemNgay(rows, HN), thu: sddTongThu(rows),
  homNay: rows.filter(function (r) { return sddTrongNgay(r, 'hom_nay', HN); }).length,
  chip: sddKhoangNgay().map(function (x) { return x.k; }) }));
"""
	r = subprocess.run(["node", "-e", ma], capture_output=True, text=True, timeout=60)
	la("node chạy", r.returncode, 0)
	kq = json.loads(r.stdout)
	la("lọc Đơn cũ chưa xong", kq["tre"], 1)
	la("đếm chip khớp lọc", (kq["dem"]["tre_giao"], kq["dem"]["quen"], kq["dem"]["hom_nay"], kq["dem"]["ngay_mai"], kq["dem"]["tat_ca"]), (1, 1, 1, 1, 3))
	la("tổng cần thu", kq["thu"], 750000)
	la("chip ngày: có thể quên giao, đơn cũ chưa xong", kq["chip"], ["hom_nay", "ngay_mai", "7_ngay", "quen", "tre_giao"])


@ca("v746 đổi giờ, địa chỉ, lời chúc trên Pancake trong CÙNG ngày: dòng chat theo Van Don (Codex #682 vòng 2); ngày, giờ chốt độc lập")
def _doi_gio_cung_ngay():
	b = _bang()
	b["Van Don"][0].update({"tag_gio": "17h - 19h", "dia_chi": "9 Đường Mới", "ghi_chu_in": "Lời chúc mới"})
	kq, _ = _chay(b)
	r = {x["ma"]: x for x in kq["rows"]}["91001"]
	la("giờ, địa chỉ, lời chúc theo Van Don", (r["gio"], r["dia_chi"], r["loi_chuc"]), ("17h - 19h", "9 Đường Mới", "Lời chúc mới"))
	la("ngày giữ", r["ngay"], _ngay(HOM_NAY, 20))
	# Van Don trống giờ, lời chúc: giữ giá trị của đơn gốc, không xoá.
	b2 = _bang()
	p1 = json.loads(b2["Vagabond Don Hop Thu"][0]["du_lieu"])
	p1["loi_chuc"] = "Chúc gốc"
	b2["Vagabond Don Hop Thu"][0]["du_lieu"] = json.dumps(p1)
	kq2, _ = _chay(b2)
	r2 = {x["ma"]: x for x in kq2["rows"]}["91001"]
	la("Van Don trống thì giữ của đơn", (r2["gio"], r2["loi_chuc"], r2["dia_chi"]), ("13h - 15h", "Chúc gốc", "1 Đường Giả"))
	d = _ngay(HOM_NAY, 3)
	la("thuần: cùng ngày khác giờ vẫn chốt giờ",
		[x["gio"] for x in t.chot_ngay([{"khoa": "web:1", "ngay": d, "gio": "10:00", "pancake_id": "P"}], {"P": (d, "15:00")}, d, d)],
		["15:00"])
	la("thuần: Van Don không có giờ thì giữ giờ đơn",
		[x["gio"] for x in t.chot_ngay([{"khoa": "web:1", "ngay": d, "gio": "10:00", "pancake_id": "P"}], {"P": (d, "")}, d, d)],
		["10:00"])


def _cht_gia(tien, hoi):
	"""don_chat_erp giả: hằng số lấy từ mô đun thật, tom_tat trả theo bảng của ca."""
	from vagabond import don_chat_erp as that

	def tom_tat(so, khoa=False):
		hoi.append(so)
		return tien.get(so)
	return types.SimpleNamespace(SO=that.SO, PT_TM=that.PT_TM, PT_CK=that.PT_CK, tom_tat=tom_tat)


def _bang_cht():
	from vagabond import don_chat_erp as that

	d5 = _ngay(HOM_NAY, 5)
	bg = _bang()

	def dht(i, pt, so, ngay=d5):
		return {"name": "DHT-E%d" % i, "trang_thai": "Đã lên đơn", "tong": 1, "ma_don": "CHT-0000%d" % i, "don_pancake": "",
			"phieu_dat": so, "hoi_thoai": "HT-E%d" % i, "modified": HOM_NAY + " 09:00:00",
			"du_lieu": json.dumps({"ngay": ngay, "khung_gio": "9h - 11h", "cua_hang": "TCV", "tai_quay": 1, "ten": "Khách ERP %d" % i,
				"thanh_toan": pt, "mon": [{"ma": "M1", "ten": "Bánh A", "sl": 1}]})}
	bg["Vagabond Don Hop Thu"] += [dht(1, "tien_mat", "SO-1"), dht(2, "chuyen_khoan", "SO-2"), dht(3, "chuyen_khoan", "SO-3"),
		dht(4, "tien_mat", "SO-4"), dht(5, "tien_mat", "SO-5"), dht(6, "tien_mat", "SO-6"), dht(7, "tien_mat", "SO-7", _ngay(HOM_NAY, -1))]
	bg["Sales Order"] = [{"name": "SO-%d" % i, "per_billed": 100 if i == 5 else 0, "status": "To Deliver and Bill"} for i in range(1, 8)]
	tm, ck = that.PT_TM, that.PT_CK
	tien = {
		"SO-1": {"tong": 400000, "con_lai": 300000, "cach": tm, "huy": 0},
		"SO-2": {"tong": 500000, "con_lai": 500000, "cach": ck, "huy": 0},
		"SO-3": {"tong": 350000, "con_lai": 0, "cach": ck, "huy": 0},
		"SO-4": {"tong": 200000, "con_lai": 200000, "cach": tm, "huy": 1},
		"SO-5": {"tong": 250000, "con_lai": 250000, "cach": tm, "huy": 0},
		"SO-7": {"tong": 300000, "con_lai": 300000, "cach": tm, "huy": 0},
	}
	return bg, tien


@ca("v748 đơn chat lên thẳng ERP (mã CHT, không có Van Don): tiền, đã trả, huỷ, đã giao, cần thu đọc theo phiếu đặt (don_chat_erp.tom_tat)")
def _don_chat_erp():
	bg, tien = _bang_cht()
	hoi = []
	kq, _ = _chay(bg, cht=_cht_gia(tien, hoi))
	theo = {r["ma"]: r for r in kq["rows"]}
	la("tiền mặt đã cọc: thu phần còn lại", (theo["CHT-00001"]["tt"], theo["CHT-00001"]["thu"], theo["CHT-00001"]["tien"]),
		("cho_giao", 300000, 400000))
	la("chuyển khoản chưa trả: chờ thanh toán, không thu khi giao", (theo["CHT-00002"]["tt"], theo["CHT-00002"]["thu"]), ("cho_tt", 0))
	la("chuyển khoản đã trả đủ: chờ giao", (theo["CHT-00003"]["tt"], theo["CHT-00003"]["thu"]), ("cho_giao", 0))
	la("phiếu đặt huỷ", (theo["CHT-00004"]["tt"], theo["CHT-00004"]["thu"]), ("da_huy", 0))
	la("phiếu đặt đã ra hoá đơn: đã giao", (theo["CHT-00005"]["tt"], theo["CHT-00005"]["thu"]), ("da_giao", 0))
	la("không đọc được phiếu: giữ cách cũ (tiền mặt thu tổng của bản nháp)", (theo["CHT-00006"]["tt"], theo["CHT-00006"]["thu"]),
		("cho_giao", 1))
	la("qua ngày nhận chưa giao: trễ", theo["CHT-00007"]["tre"], 1)
	la("đã giao không trễ", theo["CHT-00005"]["tre"], 0)
	la("mỗi phiếu đọc một lần, chỉ phiếu của đơn chat", sorted(hoi), ["SO-%d" % i for i in range(1, 8)])
	la("không thành dòng Pancake trùng", len([r for r in kq["rows"] if str(r["ma"]).startswith("CHT-")]), 7)
	la("điểm, giờ từ bản nháp", (theo["CHT-00001"]["diem"], theo["CHT-00001"]["gio"]), ("TCV", "9h - 11h"))
	# Đơn chat Pancake cũ (không có phiếu đặt) giữ đường Van Don, không gọi tom_tat.
	la("đơn Pancake cũ giữ nguyên", theo["91001"]["nguon"], "chat")
	# Tổng cần thu của ngày chỉ cộng đơn còn thu: 300.000 (SO-1) + 1 (SO-6, bản nháp).
	la("tổng cần thu ngày", sum(r["thu"] or 0 for r in kq["rows"] if r["ngay"] == _ngay(HOM_NAY, 5) and str(r["ma"]).startswith("CHT-")),
		300001)
	la("thuần: None giữ dòng", t.ap_phieu_dat({"thu": 9}, None, False, True), {"thu": 9})

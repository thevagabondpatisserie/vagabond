# -*- coding: utf-8 -*-
"""v877: bán món không theo dõi tồn có công thức thì trừ thẳng nguyên liệu.

Khải báo 16/12/2026: món nước District 1 (mã NU...) đã có công thức nhưng tắt
theo dõi tồn, bấm Bill bán ERP không trừ nguyên liệu. Anh Việt chốt: D1 pha
nước thì trừ thẳng, không lệnh sản xuất; bán thành phẩm pha tại D1 bung công
thức. Mã và số dưới đây là dữ liệu giả cùng dạng.

Sổ kho, sổ cái thật nằm ở bench: vagabond/khung/kiem_that/thu_tru_nvl_cong_thuc_877.py.
"""
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import tru_kho_bu as tb
from vagabond import tru_nvl_cong_thuc as ct
from vagabond.khung.kiem_thu.nen import ca, dung, la

KHO = "Kho D1 - TV"
KHAC = "Kho Q3 - TV"

TON = {"NVL-CACAO", "NVL-SUA", "NVL-KEM", "NVL-DUONG", "BTP-LAB"}
BOM = {
	# Ly cacao kem: một ly, nước lọc không theo dõi tồn, foam pha tại quầy.
	"NU-CACAO-KEM": {"sl": 1, "kho": KHO, "tp": [("NVL-CACAO", 10), ("NUOC", 30), ("NVL-SUA", 50), ("BTP-FOAM", 60)]},
	# Foam pha tại D1, không theo dõi tồn: mẻ ra 420 g.
	"BTP-FOAM": {"sl": 420, "kho": KHO, "tp": [("NVL-KEM", 210), ("NVL-DUONG", 42)]},
	# Trà sữa dùng bán thành phẩm nhận từ Lab (theo dõi tồn): trừ bán thành phẩm.
	"NU-TRA": {"sl": 1, "kho": KHO, "tp": [("BTP-LAB", 150), ("NVL-SUA", 10)]},
	# Bánh không theo dõi tồn, công thức không ghi kho nguồn: không bung.
	"BANH-KHO": {"sl": 1, "kho": "", "tp": [("NVL-KEM", 20)]},
	# Món pha ở điểm khác.
	"NU-Q3": {"sl": 1, "kho": KHAC, "tp": [("NVL-SUA", 100)]},
	# Công thức vòng: A chứa B, B chứa A.
	"VONG-A": {"sl": 1, "kho": KHO, "tp": [("VONG-B", 1), ("NVL-SUA", 1)]},
	"VONG-B": {"sl": 1, "kho": KHO, "tp": [("VONG-A", 1), ("NVL-DUONG", 1)]},
}


def _bung(dong, kho=KHO):
	return ct.bung_cong_thuc(dong, kho, lambda m: m in TON, BOM.get)


@ca("v877 bung công thức: ly cacao kem trừ cacao, sữa và nguyên liệu foam theo tỉ lệ mẻ; nước lọc bỏ qua")
def _cacao():
	ra = _bung([("NU-CACAO-KEM", 2)])
	la("đúng từng nguyên liệu", ra, {("NVL-CACAO", KHO): 20.0, ("NVL-SUA", KHO): 100.0,
		("NVL-KEM", KHO): 60.0, ("NVL-DUONG", KHO): 12.0})
	dung("không trừ bán thành phẩm foam (đã bung)", ("BTP-FOAM", KHO) not in ra)
	dung("không trừ nước lọc", ("NUOC", KHO) not in ra)


TON_975 = TON | {"BTP-BINH", "BTP-SAUCE", "BTP-RA0"}
BOM_975 = dict(BOM, **{
	# Bình cà phê phin pha tại D1, CÓ theo dõi tồn (từng có phiếu kho): mẻ 250 ra từ 50 hạt + 200 nước.
	"BTP-BINH": {"sl": 250, "kho": KHO, "tp": [("NVL-DUONG", 50), ("NUOC", 200)]},
	# Sốt Lab có công thức nhưng kho nguồn là kho Lab: trừ tồn sốt.
	"BTP-SAUCE": {"sl": 500, "kho": "Kho Lab - TV", "tp": [("NVL-KEM", 500)]},
	# Bán thành phẩm quầy có công thức số ra 0: không bung được thì trừ nguyên mã.
	"BTP-RA0": {"sl": 0, "kho": KHO, "tp": [("NVL-KEM", 1)]},
	"NU-PHIN": {"sl": 1, "kho": KHO, "tp": [("BTP-BINH", 90), ("BTP-SAUCE", 30), ("BTP-RA0", 5), ("NVL-SUA", 40)]},
})


def _bung_975(dong, kho=KHO, sau=ct.SAU_TOI_DA):
	return ct.bung_cong_thuc(dong, kho, lambda m: m in TON_975, BOM_975.get, sau)


@ca("v975 bán thành phẩm pha tại quầy có theo dõi tồn (bình phin) bung ra nguyên liệu; sốt Lab và mã số ra 0 trừ tồn")
def _btp_quay_975():
	ra = _bung_975([("NU-PHIN", 2)])
	la("đúng từng mã", ra, {("NVL-DUONG", KHO): 36.0, ("BTP-SAUCE", KHO): 60.0,
		("BTP-RA0", KHO): 10.0, ("NVL-SUA", KHO): 80.0})
	dung("không trừ tồn bình phin", ("BTP-BINH", KHO) not in ra)
	dung("không trừ nước lọc trong bình", ("NUOC", KHO) not in ra)
	la("bán ở điểm khác: bình phin không phải pha tại quầy đó, món gốc cũng không bung",
		_bung_975([("NU-PHIN", 1)], KHAC), {})
	la("bán thẳng bình phin (mã theo dõi tồn) không bung ở đây, đi luồng trừ kho cũ",
		_bung_975([("BTP-BINH", 3)]), {})
	la("chạm trần tầng: trừ nguyên mã bình, không mất số",
		_bung_975([("NU-PHIN", 1)], sau=1)[("BTP-BINH", KHO)], 90.0)


# v976: dòng "Thay Sữa Yến Mạch" đổi sữa tươi sang sữa yến mạch cho đúng số ly.
TON_976 = TON | {"NVL-YM"}
BOM_976 = dict(BOM, **{
	"NU-LATTE": {"sl": 1, "kho": KHO, "tp": [("NVL-DUONG", 5), ("NVL-SUA", 100)]},
	# Ly có foam: sữa tươi nằm cả ở ly (40) lẫn trong foam bung ra (60 * 100 / 300 = 20).
	"NU-FOAM": {"sl": 1, "kho": KHO, "tp": [("NVL-SUA", 40), ("BTP-FOAM2", 60)]},
	"NU-DEN": {"sl": 1, "kho": KHO, "tp": [("NVL-DUONG", 5), ("NUOC", 100)]},
	"BTP-FOAM2": {"sl": 300, "kho": KHO, "tp": [("NVL-SUA", 100), ("NVL-KEM", 200)]},
})
DOI_976 = {"DOI-YM": ("NVL-SUA", "NVL-YM")}


def _bill_976(dong, kho=KHO):
	return ct.bung_ca_bill(dong, kho, lambda m: m in TON_976, BOM_976.get, DOI_976)


@ca("v976 dòng Thay Sữa Yến Mạch: ly đứng trước gần nhất đổi sữa tươi sang yến mạch đúng số ly, ly khác giữ sữa tươi")
def _doi_sua_976():
	la("không dòng đổi: như cũ", _bill_976([("NU-LATTE", 2)]),
		{("NVL-DUONG", KHO): 10.0, ("NVL-SUA", KHO): 200.0})
	la("hai ly latte, đổi một ly", _bill_976([("NU-LATTE", 2), ("DOI-YM", 1)]),
		{("NVL-DUONG", KHO): 10.0, ("NVL-SUA", KHO): 100.0, ("NVL-YM", KHO): 100.0})
	la("đổi cả hai ly", _bill_976([("NU-LATTE", 2), ("DOI-YM", 2)]),
		{("NVL-DUONG", KHO): 10.0, ("NVL-YM", KHO): 200.0})
	la("đổi gắn ly đứng trước gần nhất, ly đầu giữ sữa tươi",
		_bill_976([("NU-LATTE", 1), ("NU-FOAM", 1), ("DOI-YM", 1)]),
		{("NVL-DUONG", KHO): 5.0, ("NVL-SUA", KHO): 100.0, ("NVL-YM", KHO): 60.0, ("NVL-KEM", KHO): 40.0})
	la("thu ngân bấm đổi trước ly: gán ly đứng sau", _bill_976([("DOI-YM", 1), ("NU-LATTE", 1)]),
		{("NVL-DUONG", KHO): 5.0, ("NVL-YM", KHO): 100.0})
	la("đổi nhiều hơn số ly của dòng trước: tràn sang ly kế tiếp",
		_bill_976([("NU-LATTE", 1), ("NU-FOAM", 1), ("DOI-YM", 2)]),
		{("NVL-DUONG", KHO): 5.0, ("NVL-YM", KHO): 160.0, ("NVL-KEM", KHO): 40.0})
	la("dòng đổi nằm giữa hai ly: gán ly đứng trước, không gán ly đứng sau",
		_bill_976([("NU-LATTE", 1), ("DOI-YM", 1), ("NU-FOAM", 1)]),
		{("NVL-DUONG", KHO): 5.0, ("NVL-YM", KHO): 100.0, ("NVL-SUA", KHO): 60.0, ("NVL-KEM", KHO): 40.0})
	la("hai dòng đổi riêng cho một dòng 2 ly: đổi đủ cả hai ly",
		_bill_976([("NU-LATTE", 2), ("DOI-YM", 1), ("DOI-YM", 1)]),
		{("NVL-DUONG", KHO): 10.0, ("NVL-YM", KHO): 200.0})
	la("một ly chỉ đổi một lần", _bill_976([("NU-LATTE", 1), ("DOI-YM", 1), ("DOI-YM", 1)]),
		{("NVL-DUONG", KHO): 5.0, ("NVL-YM", KHO): 100.0})
	la("bill không có ly sữa tươi: bỏ qua dòng đổi", _bill_976([("NU-DEN", 1), ("DOI-YM", 1)]),
		{("NVL-DUONG", KHO): 5.0})
	la("bán ở điểm khác: không bung, không đổi", _bill_976([("NU-LATTE", 1), ("DOI-YM", 1)], KHAC), {})
	dung("bảng đổi mặc định: Thay Sữa Yến Mạch đổi sữa tươi Meiji sang Oatside",
		ct.DOI_SUA.get("NUTP00006") == ("NVLT00012", "NVLT00017"))


@ca("v976 số cần trừ của hoá đơn (ghi sổ, Trừ bù, Excel) đi qua bảng đổi sữa theo đúng thứ tự dòng")
def _doi_sua_mot_nguon_976():
	items = [{"item_code": "NU-TRA", "stock_qty": 1}, {"item_code": "DOI-YM", "stock_qty": 1}]
	vua = _vua("2026-12-17") + [patch.object(ct, "DOI_SUA", {"DOI-YM": ("NVL-SUA", "NVL-YM")})]
	ra = _chay(vua, lambda: tb.can_tu_dong(items, [], KHO, "2026-12-17"))
	la("sữa của ly trà sữa chuyển sang yến mạch", ra, {("BTP-LAB", KHO): 150.0, ("NVL-YM", KHO): 10.0})


# v993: ô Không triển khai trên dòng công thức món của điểm bán, máy tự đặt.
BOM_993 = {
	"BTP-QUAY": {"ten": "BOM-BTP-QUAY-001", "sl": 400, "kho": KHO, "phantom": 1, "tp": []},
	"BTP-BINH": {"ten": "BOM-BTP-BINH-001", "sl": 250, "kho": KHO, "phantom": 0, "tp": []},
	"BTP-LAB": {"ten": "BOM-BTP-LAB-001", "sl": 620, "kho": "Kho Lab - TV", "phantom": 0, "tp": []},
	"BTP-RA0": {"ten": "BOM-BTP-RA0-001", "sl": 0, "kho": KHO, "phantom": 0, "tp": []},
}


@ca("v993 ô Không triển khai: BTP pha tại quầy phân rã, BTP Lab chuyển sang tích, nguyên liệu để yên; cùng luật với máy trừ kho")
def _co_dong_993():
	co = lambda m, kho=KHO: ct.co_dong_diem_ban(kho, BOM_993.get(m))
	la("BTP pha tại quầy, công thức phantom", co("BTP-QUAY"),
		{"do_not_explode": 0, "bom_no": "BOM-BTP-QUAY-001", "is_phantom_item": 1})
	la("BTP pha tại quầy có theo dõi tồn (bình phin): vẫn phân rã", co("BTP-BINH"),
		{"do_not_explode": 0, "bom_no": "BOM-BTP-BINH-001", "is_phantom_item": 0})
	la("BTP Lab chuyển sang: Không triển khai", co("BTP-LAB"),
		{"do_not_explode": 1, "bom_no": "", "is_phantom_item": 0})
	la("công thức số ra 0: không coi là pha tại quầy", co("BTP-RA0"),
		{"do_not_explode": 1, "bom_no": "", "is_phantom_item": 0})
	la("bình phin dùng ở điểm khác: không pha tại đó", co("BTP-BINH", KHAC),
		{"do_not_explode": 1, "bom_no": "", "is_phantom_item": 0})
	la("nguyên liệu (không công thức): để yên", co("NVL-SUA"), {})
	dong = [
		{"item_code": "BTP-LAB", "do_not_explode": 0, "bom_no": "BOM-BTP-LAB-001", "is_phantom_item": 0},
		{"item_code": "BTP-QUAY", "do_not_explode": 0, "bom_no": "BOM-BTP-QUAY-001", "is_phantom_item": 1},
		{"item_code": "NVL-SUA", "do_not_explode": 0, "bom_no": None, "is_phantom_item": 0},
		{"item_code": "BTP-BINH", "do_not_explode": 1, "bom_no": "", "is_phantom_item": 0},
	]
	la("chỉ sửa dòng lệch luật", ct.dong_can_doi(KHO, dong, BOM_993.get),
		[(0, {"do_not_explode": 1, "bom_no": ""}), (3, {"do_not_explode": 0, "bom_no": "BOM-BTP-BINH-001"})])
	# Cùng một nguồn với máy trừ kho: BTP nào phân rã ở ô cờ thì cũng bung lúc bán.
	for m in BOM_993:
		dung("%s: ô cờ và máy trừ kho cùng luật" % m,
			(co(m).get("do_not_explode") == 0) == ct.pha_tai(KHO, BOM_993[m]))


@ca("v993 lưu công thức món của điểm bán: hook BOM before_validate đặt cờ từng dòng; công thức bếp không phải điểm bán để yên")
def _hook_co_dong_993():
	import vagabond.hooks as hk
	dung("hook đăng ký ở BOM before_validate",
		"vagabond.tru_nvl_cong_thuc.dat_co_dong" in hk.doc_events["BOM"]["before_validate"])

	class Dong(dict):
		__getattr__ = dict.get

		def set(self, k, v):
			self[k] = v

		def as_dict(self):
			return dict(self)

	def doc(kho):
		return Item(default_source_warehouse=kho, docstatus=0, items=[
			Dong(item_code="BTP-LAB", do_not_explode=0, bom_no="BOM-BTP-LAB-001", is_phantom_item=0),
			Dong(item_code="BTP-BINH", do_not_explode=1, bom_no="", is_phantom_item=0)])
	with patch.object(ct, "kho_diem", lambda: {KHO}), patch.object(ct, "bom_cua", BOM_993.get), \
			patch.object(ct.frappe, "local", NS(), create=True):
		d = doc(KHO)
		ct.dat_co_dong(d)
		la("dòng Lab tích Không triển khai, bỏ công thức con", (d["items"][0]["do_not_explode"], d["items"][0]["bom_no"]), (1, ""))
		la("dòng bình phin phân rã, trỏ công thức con", (d["items"][1]["do_not_explode"], d["items"][1]["bom_no"]),
			(0, "BOM-BTP-BINH-001"))
		d = doc("Pastry - TV")
		ct.dat_co_dong(d)
		la("công thức bếp (kho không phải điểm bán): để yên", d["items"][0]["do_not_explode"], 0)


@ca("v993 bản vá (Codex #973): công thức cha của công thức vừa sửa cũng dựng lại, con trước cha sau, vòng lặp không treo")
def _thu_tu_cha_993():
	cap = [("LY", "BINH"), ("BINH", "SOT"), ("SET", "LY"), ("BANH", "KEM")]
	tt = ct.thu_tu_dung_lai_cha(["BINH"], cap)
	la("đủ công thức cha, không kéo công thức lạ", sorted(tt), ["BINH", "LY", "SET"])
	dung("con trước cha sau", tt.index("BINH") < tt.index("LY") < tt.index("SET"))
	tt = ct.thu_tu_dung_lai_cha(["SET", "BINH"], cap)
	dung("sửa cả cha lẫn con: con vẫn trước", tt.index("BINH") < tt.index("LY") < tt.index("SET"))
	la("vòng lặp: mỗi công thức một lần", sorted(ct.thu_tu_dung_lai_cha(["A"], [("A", "B"), ("B", "A")])), ["A", "B"])
	la("không sửa gì: không dựng gì", ct.thu_tu_dung_lai_cha([], cap), [])


@ca("v993 bản vá đặt lại cờ công thức đã duyệt: có trong patches.txt sau dòng v993, gọi đúng hàm sửa")
def _ban_va_993():
	import os
	from vagabond.patches import v993_co_dong_diem_ban as bv
	goc = os.path.dirname(os.path.dirname(os.path.abspath(ct.__file__)))
	dong = [x.strip() for x in open(os.path.join(goc, "vagabond", "patches.txt"), encoding="utf-8")]
	dung("có dòng bản vá", "vagabond.patches.v993_co_dong_diem_ban" in dong)
	goi = []
	with patch.object(ct, "sua_cong_thuc_da_duyet", lambda ten_ds=None: goi.append(ten_ds) or {}):
		bv.execute()
	la("execute gọi hàm sửa cho mọi công thức", goi, [None])


@ca("v877 bán thành phẩm nhận từ Lab (theo dõi tồn) thì trừ bán thành phẩm, không bung tiếp")
def _btp_lab():
	la("trà sữa", _bung([("NU-TRA", 3)]), {("BTP-LAB", KHO): 450.0, ("NVL-SUA", KHO): 30.0})


@ca("v877 chỉ bung khi kho nguồn của công thức là kho điểm bán; món theo dõi tồn và món không công thức không bung")
def _pham_vi():
	la("bánh không ghi kho nguồn", _bung([("BANH-KHO", 5)]), {})
	la("món của điểm khác bán ở D1", _bung([("NU-Q3", 1)]), {})
	la("món của điểm khác bán đúng điểm đó", _bung([("NU-Q3", 1)], KHAC), {("NVL-SUA", KHAC): 100.0})
	la("món theo dõi tồn bán thẳng không bung", _bung([("NVL-SUA", 4)]), {})
	la("món không công thức", _bung([("LA", 1)]), {})
	la("không có kho điểm bán", _bung([("NU-TRA", 1)], ""), {})
	la("số lượng 0 hay âm (dòng trả) không trừ", _bung([("NU-TRA", 0), ("NU-TRA", -1)]), {})


@ca("v877 hai ly cùng món trên một tờ cộng dồn; công thức vòng không lặp mãi")
def _cong_don():
	la("cộng hai dòng", _bung([("NU-TRA", 1), ("NU-TRA", 2)]), {("BTP-LAB", KHO): 450.0, ("NVL-SUA", KHO): 30.0})
	ra = _bung([("VONG-A", 1)])
	la("vòng: mỗi tầng trừ một lần rồi dừng", ra, {("NVL-SUA", KHO): 1.0, ("NVL-DUONG", KHO): 1.0})


@ca("v877 số ra của công thức bằng 0 thì không chia, không trừ")
def _so_ra_0():
	la("không chia 0", ct.bung_cong_thuc([("X", 1)], KHO, lambda m: m in TON,
		{"X": {"sl": 0, "kho": KHO, "tp": [("NVL-SUA", 1)]}}.get), {})


# ----------------------------------- một nguồn: can_tu_dong gọi bung công thức

class Item(dict):
	__getattr__ = dict.get


def _vua(ngay_bat):
	f = tb.frappe
	return [
		patch.object(f, "get_cached_value", lambda dt, ma, o: (ma in TON) if o == "is_stock_item" else None, create=True),
		patch.object(f, "_dict", Item, create=True),
		patch.object(ct, "bom_cua", BOM.get),
		patch("vagabond.hach_toan_kho._moc", lambda o: ngay_bat if o == "vgb_tru_nvl_ct_tu" else None),
	]


def _chay(vua, ham):
	for v in vua:
		v.start()
	try:
		return ham()
	finally:
		for v in reversed(vua):
			v.stop()


@ca("v877 số cần trừ của hoá đơn (nút Trừ bù, màn Hoá đơn chưa trừ kho, Excel) gồm nguyên liệu theo công thức từ ngày bật")
def _mot_nguon():
	items = [{"item_code": "NU-TRA", "stock_qty": 2}, {"item_code": "NVL-SUA", "stock_qty": 5}]
	ra = _chay(_vua("2026-12-17"), lambda: tb.can_tu_dong(items, [], KHO, "2026-12-17"))
	la("món bán thẳng cộng với nguyên liệu công thức", ra, {("NVL-SUA", KHO): 25.0, ("BTP-LAB", KHO): 300.0})
	ra = _chay(_vua("2026-12-17"), lambda: tb.can_tu_dong(items, [], KHO, "2026-12-16"))
	la("hoá đơn trước ngày bật: không trừ công thức", ra, {("NVL-SUA", KHO): 5.0})
	ra = _chay(_vua(None), lambda: tb.can_tu_dong(items, [], KHO, "2026-12-17"))
	la("ngày bật trống là tắt", ra, {("NVL-SUA", KHO): 5.0})
	si = Item(items=items, packed_items=[], posting_date="2026-12-17")
	ra = _chay(_vua("2026-12-17"), lambda: tb.can_cua(si, KHO))
	la("can_cua truyền ngày hoá đơn", ra, {("NVL-SUA", KHO): 25.0, ("BTP-LAB", KHO): 300.0})


# ----------------------------------- hook ghi sổ hoá đơn

class Doc(Item):
	def set(self, k, v):
		self[k] = v


def _hook(doc, can_ct, bat=True):
	goi, ghi = [], []
	f = tb.frappe
	db = NS(get_value=lambda dt, ten, o: doc.get(o))
	with patch.object(f, "db", db), \
			patch.object(f, "log_error", lambda *a, **k: goi.append(("loi", a)), create=True), \
			patch.object(f, "get_traceback", lambda: "tb", create=True), \
			patch.object(tb, "_kho_diem_ban", lambda d: KHO), \
			patch.object(ct, "can_cong_thuc", lambda items, kho, ngay: dict(can_ct)), \
			patch.object(ct, "ap_dung", lambda ngay: bat), \
			patch.object(tb, "_ghi_hd", lambda si, gt: (ghi.append(dict(gt)), si.update(gt))), \
			patch.object(tb, "tru_bu", lambda ten, nguon="": goi.append(("tru_bu", ten, nguon)) or {"ok": 1}):
		tb.khi_ghi_so_hd(doc)
	return goi, ghi


@ca("v877 ghi sổ hoá đơn có món bung công thức: đánh dấu chờ trừ rồi trừ ngay bằng phiếu xuất dùng")
def _hook_ghi_so():
	doc = Doc(name="HDB-GIA-1", vgb_tru_kho_ban=1, vgb_chua_tru_kho=0, items=[], posting_date="2026-12-17")
	goi, ghi = _hook(doc, {("NVL-SUA", KHO): 10.0})
	la("đánh dấu chờ trừ", [g.get("vgb_chua_tru_kho") for g in ghi], [1])
	la("gọi trừ bù một lần", [g[0] for g in goi], ["tru_bu"])
	doc = Doc(name="HDB-GIA-2", vgb_tru_kho_ban=1, vgb_chua_tru_kho=0, items=[], posting_date="2026-12-17")
	goi, ghi = _hook(doc, {})
	la("tờ không có công thức: chốt rỗng, không đánh dấu, không trừ bù", (goi, [sorted(g) for g in ghi]), ([], [["vgb_nvl_ct"]]))
	la("chốt rỗng là danh sách rỗng", ct.doc_luu(ghi[0]["vgb_nvl_ct"]), {})
	doc = Doc(name="HDB-GIA-2B", vgb_tru_kho_ban=1, vgb_chua_tru_kho=0, items=[], posting_date="2026-12-10")
	goi, ghi = _hook(doc, {("NVL-SUA", KHO): 10.0}, bat=False)
	la("hoá đơn trước ngày bật: không chốt, không trừ", (goi, ghi), ([], []))
	doc = Doc(name="HDB-GIA-3", vgb_tru_kho_ban=0, vgb_chua_tru_kho=0, items=[], posting_date="2026-12-17")
	goi, ghi = _hook(doc, {("NVL-SUA", KHO): 10.0})
	la("hoá đơn không qua luồng bán trừ kho (trả hàng, hàng tặng, trước ngày): bỏ qua", (goi, ghi), ([], []))
	doc = Doc(name="HDB-GIA-4", vgb_tru_kho_ban=1, vgb_chua_tru_kho=1, items=[], posting_date="2026-12-17")
	goi, ghi = _hook(doc, {})
	la("tờ thiếu hàng sẵn: trừ bù như cũ", [g[0] for g in goi], ["tru_bu"])
	la("không ghi đè lý do thiếu hàng, chỉ chốt rỗng", [sorted(g) for g in ghi], [["vgb_nvl_ct"]])
	la("chốt rỗng", ct.doc_luu(ghi[0]["vgb_nvl_ct"]), {})


@ca("v877 Cài đặt có ô Trừ nguyên liệu theo công thức từ ngày, đặt ngay sau ô Sản xuất qua 621/154")
def _o_cai_dat():
	from vagabond import hach_toan_kho as hk
	o = [d for d in hk.TRUONG_MOI["Vagabond Settings"] if d["fieldname"] == hk.O_CT_TU]
	la("có một ô", len(o), 1)
	la("kiểu ngày", o[0]["fieldtype"], "Date")
	la("đặt sau ô sản xuất", o[0]["insert_after"], hk.O_SX_TU)
	dung("mô tả nói rõ để trống là tắt", "Để trống là tắt" in o[0]["description"])


@ca("v877 Codex #833: số nguyên liệu chốt lúc ghi sổ; đổi công thức trong lúc chờ hàng về thì trừ bù vẫn theo số đã chốt")
def _chot_luu():
	chot = ct.dong_luu({("NVL-SUA", KHO): 25.0, ("BTP-LAB", KHO): 300.0})
	la("vòng đi vòng về", ct.doc_luu(chot), {("NVL-SUA", KHO): 25.0, ("BTP-LAB", KHO): 300.0})
	la("chưa chốt", ct.doc_luu(None), None)
	la("chuỗi rỗng", ct.doc_luu(""), None)
	la("chuỗi hỏng không ném", ct.doc_luu("{khong phai json"), None)
	la("chốt rỗng là không có nguyên liệu, khác chưa chốt", ct.doc_luu("[]"), {})
	items = [{"item_code": "NU-TRA", "stock_qty": 2}]
	# Công thức đã đổi (NU-TRA nay cần 999 sữa) nhưng hoá đơn đã chốt số cũ.
	moi = dict(BOM, **{"NU-TRA": {"sl": 1, "kho": KHO, "tp": [("NVL-SUA", 999)]}})
	vua = [v for v in _vua("2026-12-17") if getattr(v, "attribute", "") != "bom_cua"]
	vua.append(patch.object(ct, "bom_cua", moi.get))
	ra = _chay(vua, lambda: tb.can_tu_dong(items, [], KHO, "2026-12-17", chot))
	la("dùng số đã chốt, không đọc công thức mới", ra, {("NVL-SUA", KHO): 25.0, ("BTP-LAB", KHO): 300.0})
	ra = _chay(vua, lambda: tb.can_tu_dong(items, [], KHO, "2026-12-17", None))
	la("chưa chốt thì tính theo công thức hiện tại", ra, {("NVL-SUA", KHO): 1998.0})
	si = Item(items=items, packed_items=[], posting_date="2026-12-17", vgb_nvl_ct=chot)
	ra = _chay(vua, lambda: tb.can_cua(si, KHO))
	la("can_cua (nút Trừ bù) đọc ô đã chốt", ra, {("NVL-SUA", KHO): 25.0, ("BTP-LAB", KHO): 300.0})
	dung("danh sách màn hình đọc cột đã chốt", "vgb_nvl_ct" in tb._O_DS)


@ca("v877 ghi sổ lần đầu chốt nguyên liệu vào hoá đơn; hoá đơn đã chốt thì không tính lại")
def _hook_chot():
	doc = Doc(name="HDB-GIA-5", vgb_tru_kho_ban=1, vgb_chua_tru_kho=0, items=[], posting_date="2026-12-17")
	goi, ghi = _hook(doc, {("NVL-SUA", KHO): 10.0})
	la("chốt cùng lúc đánh dấu chờ trừ", [sorted(g) for g in ghi],
		[["vgb_chua_tru_kho", "vgb_ly_do_chua_tru_kho", "vgb_nvl_ct"]])
	la("số chốt đúng", ct.doc_luu(ghi[0]["vgb_nvl_ct"]), {("NVL-SUA", KHO): 10.0})
	doc = Doc(name="HDB-GIA-6", vgb_tru_kho_ban=1, vgb_chua_tru_kho=1, items=[], posting_date="2026-12-17")
	goi, ghi = _hook(doc, {("NVL-SUA", KHO): 10.0})
	la("tờ đã thiếu hàng sẵn: chỉ thêm số chốt, giữ lý do thiếu hàng", [sorted(g) for g in ghi], [["vgb_nvl_ct"]])
	doc = Doc(name="HDB-GIA-7", vgb_tru_kho_ban=1, vgb_chua_tru_kho=1, items=[], posting_date="2026-12-17",
		vgb_nvl_ct=ct.dong_luu({("NVL-SUA", KHO): 3.0}))
	goi, ghi = _hook(doc, {("NVL-SUA", KHO): 99.0})
	la("đã chốt rồi thì không chốt lại", ghi, [])


@ca("v877 ô vgb_nvl_ct có trong bộ ô mới của hoá đơn, ẩn và chỉ đọc")
def _o_chot():
	from vagabond import hach_toan_kho as hk
	o = [d for d in hk.TRUONG_MOI["Sales Invoice"] if d["fieldname"] == "vgb_nvl_ct"]
	la("có một ô", len(o), 1)
	la("ẩn, chỉ đọc, không chép sang bản sao", (o[0]["hidden"], o[0]["read_only"], o[0]["no_copy"]), (1, 1, 1))


@ca("v975 sau migrate ẩn ô Kho đích mặc định trên form công thức: hook after_migrate đăng ký trong hooks.py gọi tới đúng một lệnh ẩn")
def _an_kho_dich_975():
	import importlib
	import sys
	import types
	from vagabond import hooks
	ten_hook = [h for h in hooks.after_migrate if h.endswith(".an_kho_dich")]
	la("đúng một hook ẩn ô", ten_hook, ["vagabond.tru_nvl_cong_thuc.an_kho_dich"])
	mod, ham = ten_hook[0].rsplit(".", 1)
	goi = []
	gia = types.ModuleType("frappe.custom.doctype.property_setter.property_setter")
	gia.make_property_setter = lambda *a, **k: goi.append(a)
	ten = "frappe.custom.doctype.property_setter.property_setter"
	with patch.dict(sys.modules, {ten: gia}):
		getattr(importlib.import_module(mod), ham)()
	la("hook chạy thật tạo một lệnh ẩn đúng ô, chỉ ẩn", goi, [("BOM", "default_target_warehouse", "hidden", 1, "Check")])

"""Ca kiểm v834 (#760 M06c): màn Lãi và quảng cáo Food App gom GrabFood và ShopeeFood.

Anh Việt duyệt 16/12/2026: ShopeeFood đã có báo cáo qua thư đối soát mỗi ngày (một tệp
cho mọi cửa hàng, không có phí quảng cáo); cùng một màn với GrabFood, chip chọn sàn.
Dữ liệu trong ca là dữ liệu giả cùng dạng (mã cửa hàng, mã đơn, hoá đơn đều bịa).
"""

import datetime
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
from vagabond import grab_lai as G  # noqa: E402
from vagabond import grab_lai_thuan as T  # noqa: E402

SP1, SP2 = "90000001", "90000002"
GR = "5-GIAMAU0000TCV"
N1 = datetime.date(2027, 1, 5)
N2 = datetime.date(2027, 1, 6)


def _don(nguon, mc, ma, si, tn, ngay=N1):
	return {"nguon": nguon, "merchant": mc, "diem_ban": "", "ngay": ngay.isoformat(), "gio": "12:00:00", "loai": "ban",
		"ma_don": ma, "mo_ta": "ShopeeFood", "tien_hang": tn + 20000, "giam_gia": 5000, "phi": 25000, "dieu_chinh": 0,
		"thue": 0, "thuc_nhan": tn, "trang_thai_khop": "Đã nối", "sales_invoice": si}


def _hd(gv, thue=0):
	return {"docstatus": 1, "update_stock": 1, "co_hang_kho": 1, "qua_phieu_giao": 0, "vgb_chua_tru_kho": 0,
		"vgb_tru_bu": "", "gv_hoa_don": gv, "gv_tru_bu": 0, "gv_tra_hang": 0, "thue": thue}


def _nguon_sp():
	return {"S1": {"kenh": G.KENH_SHOPEE, "merchant": "", "ngay": N1.isoformat(), "ok": True, "ly_do": ""},
		"S2": {"kenh": G.KENH_SHOPEE, "merchant": "", "ngay": N2.isoformat(), "ok": True, "ly_do": ""},
		"G1": {"kenh": G.KENH_GRAB, "merchant": GR, "ngay": N1.isoformat(), "ok": True, "ly_do": ""}}


@ca("v834 báo cáo ShopeeFood chung: mỗi cửa hàng đã bán trong cửa sổ đều có báo cáo, kể cả ngày 0 đơn")
def _chia_nguon():
	ng = _nguon_sp()
	dong = [_don("S1", SP1, "SPF-1", "SI-1", 100000), _don("S1", SP2, "SPF-2", "SI-2", 80000)]
	T.chia_nguon_chung(ng, dong)
	la("nguồn chung gắn hai cửa hàng", (ng["S1"]["ds_merchant"], ng["S2"]["ds_merchant"]), ([SP1, SP2], [SP1, SP2]))
	dung("nguồn Grab giữ mã riêng", "ds_merchant" not in ng["G1"])
	so = T.tinh_ngay(dong, {"SI-1": _hd(40000, 8000), "SI-2": _hd(30000)}, ng, ())
	theo = {(x["merchant"], x["ngay"]): x for x in so}
	a, b = theo[(SP1, N1)], theo[(SP1, N2)]
	la("ngày có đơn", (a["trang_thai"], a["so_don"], a["thuc_nhan_don"], a["lai_truoc_qc"]), (T.TT_DU, 1, 100000, 52000))
	la("ngày 0 đơn vẫn có báo cáo (không phải Thiếu)", (b["trang_thai"], b["so_don"]), (T.TT_DU, 0))
	la("Grab không bị nguồn Shopee lẫn", theo[(GR, N1)]["so_don"], 0)
	la("kênh của từng cửa hàng", T.kenh_cua_hang(ng, dong), {GR: G.KENH_GRAB, SP1: G.KENH_SHOPEE, SP2: G.KENH_SHOPEE})


@ca("v834 sàn chưa có dòng nào trong cửa sổ: báo cáo chung không sinh cửa hàng rỗng")
def _nguon_chung_rong():
	ng = _nguon_sp()
	T.chia_nguon_chung(ng, [])
	la("không gắn cửa hàng nào", ng["S1"]["ds_merchant"], [])
	so = T.tinh_ngay([], {}, ng, ())
	la("không có dòng số mang mã rỗng", [x["merchant"] for x in so if not x["merchant"]], [])


@ca("v834 lượt tính ghi kênh ShopeeFood cho cửa hàng Shopee, GrabFood cho cửa hàng Grab")
def _quet_kenh():
	ng = _nguon_sp()
	dong = [frappe._dict(_don("S1", SP1, "SPF-1", "SI-1", 100000))]
	ghi = []
	with um.patch.object(G, "_bay_gio", lambda: datetime.datetime(2027, 1, 7, 10, 0)), \
			um.patch.object(G, "_nguon", lambda tu, den, gh, mau=None: {k: dict(v) for k, v in ng.items()}), \
			um.patch.object(G, "_dong", lambda n: dong), um.patch.object(G, "_hoa_don", lambda ds: {"SI-1": _hd(40000)}), \
			um.patch.object(G, "_ngay_le", lambda: set()), um.patch.object(G, "_da_luu", lambda tu, den, gh: []), \
			um.patch.object(G, "_ghi", lambda x, luc: ghi.append(dict(x)) or "moi"):
		G._quet(None)
	la("kênh theo cửa hàng", sorted({(x["merchant"], x["kenh"]) for x in ghi}), [(GR, G.KENH_GRAB), (SP1, G.KENH_SHOPEE)])


@ca("v834 nguồn ShopeeFood cuối của cửa hàng bị từ chối: ngày dựng lại thành Thiếu báo cáo giữ sàn đã lưu (Codex #801)")
def _mat_nguon_giu_san():
	ng = {"S2": {"kenh": G.KENH_SHOPEE, "merchant": "", "ngay": N2.isoformat(), "ok": True, "ly_do": ""}}
	ghi = []
	luu = [(SP2, N1, T.TT_DU, G.KENH_SHOPEE), (GR, N1, T.TT_DU, G.KENH_GRAB)]
	with um.patch.object(G, "_bay_gio", lambda: datetime.datetime(2027, 1, 7, 10, 0)), \
			um.patch.object(G, "_nguon", lambda tu, den, gh, mau=None: {k: dict(v) for k, v in ng.items()}), \
			um.patch.object(G, "_dong", lambda n: []), um.patch.object(G, "_hoa_don", lambda ds: {}), \
			um.patch.object(G, "_ngay_le", lambda: set()), um.patch.object(G, "_da_luu", lambda tu, den, gh: list(luu)), \
			um.patch.object(G, "_ghi", lambda x, luc: ghi.append(dict(x)) or "doi"):
		G._quet(None)
	theo = {(x["merchant"], x["ngay"]): x for x in ghi}
	la("ngày Shopee mất căn cứ vẫn là ShopeeFood", (theo[(SP2, N1)]["kenh"], theo[(SP2, N1)]["trang_thai"]), (G.KENH_SHOPEE, T.TT_THIEU))
	la("ngày Grab mất căn cứ vẫn là GrabFood", theo[(GR, N1)]["kenh"], G.KENH_GRAB)
	la("sàn đọc từ ngày đã lưu", T.kenh_da_luu(luu + [("X", N1, T.TT_DU)]), {SP2: G.KENH_SHOPEE, GR: G.KENH_GRAB})


@ca("v834 màn: chọn ShopeeFood chỉ thấy cửa hàng Shopee, không đánh giá quảng cáo dù có số quảng cáo")
def _lai_kenh():
	nay = datetime.datetime(2027, 1, 20, 9, 0)
	theo = {}
	for i in range(30):
		x = nay.date() - datetime.timedelta(days=i)
		theo[x] = {"ngay": x, "kenh": G.KENH_SHOPEE, "trang_thai": T.TT_DU, "so_don": 5, "thuc_nhan_don": 100, "gia_von": 40,
			"lai_truoc_qc": 60, "qc_cp": 100 if i < 3 else 0}
	ds = [(G.KENH_GRAB, GR), (G.KENH_SHOPEE, SP1), (G.KENH_SHOPEE, SP2)]
	with um.patch.object(G, "_bay_gio", lambda: nay), um.patch.object(G, "_ngay_le", lambda: set()), \
			um.patch.object(G, "_cua_hang", lambda chi=None: ds), \
			um.patch.object(G, "_theo_ngay", lambda mc, tu, den, chi: {a: dict(b) for a, b in theo.items() if tu <= a <= den}):
		kq = G._lai_grab("", 7, kenh=G.KENH_SHOPEE)
		la("cửa hàng của sàn", [c["ma"] for c in kq["cua_hang"]], [SP1, SP2])
		la("chọn cửa hàng đầu", kq["merchant"], SP1)
		la("không đánh giá quảng cáo", (kq["co_qc"], kq["danh_gia"], kq["dot"]), (False, None, []))
		la("đếm cửa hàng theo sàn", kq["kenh_ds"], [{"ma": G.KENH_GRAB, "so": 1}, {"ma": G.KENH_SHOPEE, "so": 2}])
		kq = G._lai_grab(SP2, 7)
		la("mở thẳng cửa hàng Shopee thì tự chọn sàn", (kq["kenh"], kq["merchant"]), (G.KENH_SHOPEE, SP2))
		kq = G._lai_grab(SP2, 7, kenh=G.KENH_GRAB)
		la("đổi sang Grab: cửa hàng của sàn cũ không lọt", (kq["kenh"], kq["merchant"], kq["co_qc"]), (G.KENH_GRAB, GR, True))


@ca("v834 tên cửa hàng theo sàn: mã ShopeeFood tra bảng ShopeeFood, mã lạ hiện bốn số cuối")
def _ten():
	from vagabond.doi_soat_mau import SHOPEE_DIEM
	ma = next(k for k, v in SHOPEE_DIEM.items() if v == "TCV")
	la("Shopee Trần Cao Vân", G.ten_cua_hang(ma, G.KENH_SHOPEE), "Trần Cao Vân")
	la("mã lạ", G.ten_cua_hang("99991234", G.KENH_SHOPEE), "Cửa hàng 1234")


@ca("v834 doctype: có cột Sàn, mặc định GrabFood cho số cũ")
def _doctype():
	import json
	from pathlib import Path
	goc = Path(__file__).resolve().parents[3]
	dt = json.loads((goc / "vagabond/vagabond/doctype/vagabond_grab_lai_ngay/vagabond_grab_lai_ngay.json").read_text(encoding="utf-8"))
	o = {f["fieldname"]: f for f in dt["fields"]}
	la("cột Sàn", (o["kenh"]["fieldtype"], o["kenh"]["options"].split("\n"), o["kenh"]["default"]),
		("Select", list(G.KENH_DS), G.KENH_GRAB))
	dung("kenh trong field_order", "kenh" in dt["field_order"])
	dung("cột màn có trên doctype", all(c in o or c == "name" for c in G.COT_MAN))


@ca("v834 phương án quảng cáo chỉ cho cửa hàng GrabFood")
def _qc_chi_grab():
	from vagabond import grab_qc as Q
	with um.patch.object(G, "kenh_cua", lambda mc: G.KENH_SHOPEE):
		try:
			Q._lap_nhap(SP1, "2027-01-10", 3, 50000)
			dung("phải chặn", False)
		except frappe.ValidationError as e:
			dung("lời chặn nói rõ: " + str(e), "ShopeeFood" in str(e))

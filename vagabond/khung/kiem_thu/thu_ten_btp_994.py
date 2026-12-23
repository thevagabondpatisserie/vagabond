"""Ca kiểm v994: thống nhất tên, bếp, kho mặc định của mã bán thành phẩm (anh Việt 23/12/2026).

Phép thuần chuan_ten, loi_ten, kho_mac_dinh; hook khi_luu_mon trên bản Item giả; bảng đổi tên
anh duyệt (v994_ten_btp.json) đạt khuôn; nguồn sức khoẻ "Tồn bánh tươi để lâu". Dữ liệu trong
ca là dữ liệu giả, trừ phép đọc bảng đổi tên của chính bản vá.
"""

import json
from datetime import datetime
from pathlib import Path

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la, nem

frappe = gia_lap()
from vagabond import ten_btp as B  # noqa: E402
from vagabond import suc_khoe_thuan as T  # noqa: E402
from vagabond import suc_khoe as S  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
BANG = GOC / "vagabond" / "patches" / "v994_ten_btp.json"


@ca("#994 chuan_ten dọn mã, ngày, chữ bếp, chữ BTP đầu tên, chính tả; giữ tên đã đúng")
def _chuan_ten():
	la("bỏ mã và chữ BTP", B.chuan_ten("BTPB00999 BTP Choux Craquelin, vỏ su"), "Choux Craquelin, vỏ su")
	la("bỏ ngày và BAKER", B.chuan_ten("Sourdough 231226 BAKER, bột chua"), "Sourdough, bột chua")
	la("sửa chính tả", B.chuan_ten("Pitaschio Creamux, kem hạt dẻ cười"), "Pistachio Cremeux, kem hạt dẻ cười")
	la("dọn cách quanh phẩy, ngoặc", B.chuan_ten("Ganache  ,ganache sô cô la ( 70% )"), "Ganache, ganache sô cô la (70%)")
	la("mã CAP giữ khuôn", B.chuan_ten("btp cấp 2 bánh Roman size 14cm"), "BTP CAP2 Roman Size 14")
	la("tên đúng giữ nguyên", B.chuan_ten("Vanilla Chantilly, kem tươi vani"), "Vanilla Chantilly, kem tươi vani")
	la("chạy hai lần như một", B.chuan_ten(B.chuan_ten("NBTP Foccacia 101226 NEW")), "Focaccia")


@ca("#994 loi_ten chặn tên còn mã hàng và tên nhiều hơn một dấu phẩy ngoài ngoặc")
def _loi_ten():
	la("đúng khuôn", B.loi_ten("Mango Compote, mứt xoài (Cát Chu)"), [])
	la("phẩy trong ngoặc không tính", B.loi_ten("Sablé, đế bánh (bơ, đường)"), [])
	la("hai phẩy", len(B.loi_ten("Sablé, đế bánh, bơ")), 1)
	la("còn mã", len(B.loi_ten("Sablé NVLT00041, đế bánh")), 1)
	la("rỗng", len(B.loi_ten("")), 1)
	la("mã CAP không xét phẩy", B.loi_ten("BTP CAP2 Roman Size 14"), [])


@ca("#994 kho_mac_dinh theo bếp: Pastry, Baker ra kho Nguyên liệu bếp, Lab ra Kho Lab, chưa biết bếp ra None")
def _kho():
	la("pastry", B.kho_mac_dinh("Bếp Pastry"), "Pastry - Nguyên liệu - TV")
	la("baker", B.kho_mac_dinh("Bếp Baker"), "Baker - Nguyên liệu - TV")
	la("lab", B.kho_mac_dinh("Bếp Lab"), B.KHO_LAB)
	la("trống", B.kho_mac_dinh(""), None)
	dung("không bao giờ ra Kho tổng 307", B.KHO_GOC not in {B.kho_mac_dinh(b) for b in ("Bếp Pastry", "Bếp Baker", "Bếp Lab")})


@ca("#994 bảng anh duyệt: 376 mã BTP, mọi tên mới đạt khuôn và ổn định qua chuan_ten, kho không phải 307, bếp đúng lựa chọn")
def _bang():
	d = json.loads(BANG.read_text(encoding="utf-8"))
	la("số mã", len(d), 376)
	dung("toàn mã BTP", all(B.la_ma_btp(m) for m in d))
	hong = [(m, v["ten"], B.loi_ten(v["ten"])) for m, v in d.items() if B.loi_ten(v["ten"])]
	la("tên đạt khuôn", hong[:3], [])
	lech = [(m, v["ten"], B.chuan_ten(v["ten"])) for m, v in d.items() if B.chuan_ten(v["ten"]) != v["ten"]]
	la("hook không đổi lại tên đã duyệt", lech[:3], [])
	la("kho mới không phải 307", [m for m, v in d.items() if v.get("kho") == B.KHO_GOC], [])
	la("đổi kho có kho cũ để so", [m for m, v in d.items() if v.get("kho") and not v.get("kho_cu")], [])
	# Anh Việt 23/12/2026: gộp Monsoon về BTPB00286-89 (giữ), NBTP00070-73 do thread gộp mã tắt sau.
	la("không tắt 4 mã Monsoon BTPB", [m for m in ("BTPB00286", "BTPB00287", "BTPB00288", "BTPB00289") if d[m].get("tat")], [])
	la("bếp đúng lựa chọn ô Select", sorted({v["bep"] for v in d.values() if v.get("bep")} - {"Bếp Pastry", "Bếp Baker", "Bếp Lab"}), [])


class _Dong(Doi):
	pass


class _Mon(Doi):
	def __init__(self, moi=False, doi_ten=False, **k):
		super().__init__(**k)
		self._moi, self._doi = moi, doi_ten

	def is_new(self):
		return self._moi

	def has_value_changed(self, f):
		return self._doi and f == "item_name"

	def append(self, f, v):
		self.setdefault(f, []).append(_Dong(v))


def _voi_kho(ham):
	cu = frappe.db.exists, frappe.db.get_value
	frappe.db.exists = lambda dt, ten=None, *a, **k: dt == "Warehouse"
	frappe.db.get_value = lambda dt, ten=None, f=None, *a, **k: "Cty Giả" if dt == "Warehouse" else None
	try:
		return ham()
	finally:
		frappe.db.exists, frappe.db.get_value = cu


@ca("#994 hook lưu mã BTP: tạo mới tự dọn tên, sai khuôn thì chặn; mã cũ lưu việc khác không bị chặn; kho 307 hay trống về kho bếp")
def _hook():
	m = _Mon(moi=True, item_code="BTPB09999", item_name="BTP Sablé 231226 PASTRY, đế bánh",
		custom_bep_phu_trach="Bếp Pastry", item_defaults=[_Dong(company="Cty Giả", default_warehouse=B.KHO_GOC)])
	_voi_kho(lambda: B.khi_luu_mon(m))
	la("tên dọn", m.item_name, "Sablé, đế bánh")
	la("kho 307 về kho bếp", m.item_defaults[0].default_warehouse, "Pastry - Nguyên liệu - TV")
	sai = _Mon(moi=True, item_code="BTPB09998", item_name="Sablé, đế, bánh", item_defaults=[])
	nem("tên hai phẩy bị chặn", lambda: _voi_kho(lambda: B.khi_luu_mon(sai)), frappe.ValidationError)
	cu = _Mon(item_code="BTPB09997", item_name="Sablé, đế, bánh", custom_bep_phu_trach="Bếp Baker", item_defaults=[])
	_voi_kho(lambda: B.khi_luu_mon(cu))
	la("mã cũ không đổi tên vẫn lưu được", cu.item_name, "Sablé, đế, bánh")
	la("chưa có dòng kho thì thêm dòng", [(d.company, d.default_warehouse) for d in cu.item_defaults], [("Cty Giả", "Baker - Nguyên liệu - TV")])
	rieng = _Mon(item_code="BTPB09996", item_name="Sablé, đế bánh", custom_bep_phu_trach="Bếp Baker",
		item_defaults=[_Dong(company="Cty Giả", default_warehouse="Kho Riêng - TV")])
	_voi_kho(lambda: B.khi_luu_mon(rieng))
	la("kho người dùng đã chọn khác 307 thì giữ", rieng.item_defaults[0].default_warehouse, "Kho Riêng - TV")
	nvl = _Mon(moi=True, item_code="NVLT09999", item_name="Bơ, lạt, Pháp", item_defaults=[])
	B.khi_luu_mon(nvl)
	la("mã không phải BTP không đụng", nvl.item_name, "Bơ, lạt, Pháp")


@ca("#994 hook đăng ký trên validate Item, không trên \"*\"")
def _dang_ky():
	from vagabond import hooks
	la("trong Item validate", "vagabond.ten_btp.khi_luu_mon" in hooks.doc_events["Item"]["validate"], True)
	dung("không ở *", "vagabond.ten_btp.khi_luu_mon" not in str(hooks.doc_events.get("*", "")))


LUC = datetime(2099, 3, 20, 10, 0, 0)


@ca("#994 sức khoẻ: bánh tươi tồn quá 7 ngày không nhập xuất là lỗi; trong 7 ngày, tồn 0, không đọc được thì khác")
def _ton_banh():
	cu = {"ma": "BAKE09999", "kho": "Pastry - Thành phẩm - TV", "sl": 3, "gt": 150000, "cuoi": "2099-03-01"}
	moi = {"ma": "BAKE09998", "kho": "Kho D1 - TV", "sl": 2, "gt": 80000, "cuoi": "2099-03-18"}
	q = T.danh_gia_ton_banh_cu([cu, moi], LUC)
	la("lỗi, 1 dòng", (q["tt"], q["so"]), (T.LOI, 1))
	dung("nói giá trị và kho", "150.000" in q["anh_huong"] and "Pastry - Thành phẩm" in q["anh_huong"])
	la("mới nhập trong 7 ngày là bình thường", T.danh_gia_ton_banh_cu([moi], LUC)["tt"], T.ON)
	la("đúng 7 ngày chưa tính", T.danh_gia_ton_banh_cu([dict(cu, cuoi="2099-03-13")], LUC)["tt"], T.ON)
	la("8 ngày là lỗi", T.danh_gia_ton_banh_cu([dict(cu, cuoi="2099-03-12")], LUC)["tt"], T.LOI)
	la("tồn 0 không tính", T.danh_gia_ton_banh_cu([dict(cu, sl=0)], LUC)["tt"], T.ON)
	la("không đọc được là thiếu nguồn", T.danh_gia_ton_banh_cu(None, LUC)["tt"], T.THIEU_NGUON)
	dung("thiếu nguồn không mở sự cố", not T.la_su_co(T.danh_gia_ton_banh_cu(None, LUC)))
	dung("có trong danh mục nguồn", "ton_banh_cu" in [n[0] for n in T.NGUON])
	la("bản giả truyền dòng vào doc_nguon", [x["tt"] for x in S._nguon_ton_banh_cu(LUC, [cu])], [T.LOI])

"""v1287: đơn sỉ, mỗi món trừ đúng kho của nó; hoá đơn đứng tên công ty khai riêng, tên quán giữ nguyên.

Phần ghi sổ thật (131, 511, 3331, 632, kho) ở kiem_that/thu_si_kho_tung_mon_1287.py. Dữ liệu giả.
"""

import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond.khung.kiem_thu.thu_banh_si_630 import _fr  # noqa: E402
from vagabond.khung.kiem_thu.thu_si_xuat_thieu_1255 import KHO, _chay  # noqa: E402
from vagabond import banh_si as bs  # noqa: E402
from vagabond import cong_ty_khach as ct  # noqa: E402
from vagabond import hach_toan_kho as hk  # noqa: E402
from vagabond import hop_thu_khach  # noqa: E402
from vagabond import may_ghi_sx as M  # noqa: E402
from vagabond import tru_kho_bu as tb  # noqa: E402
from vagabond import tru_nvl_cong_thuc as nvl  # noqa: E402

A, B = "Kho Bếp A - VGB", "Kho Bếp B - VGB"


@ca("v1287 xếp kho: mỗi món kho của nó, món chưa khai theo kho nhiều món nhất; chọn một kho thì mọi món ở đó; chưa món nào khai thì rỗng")
def _xep():
	la("mỗi món một kho", bs.xep_kho([("M1", B), ("M2", A), ("M3", A)]), (A, {"M1": B, "M2": A, "M3": A}))
	la("bằng nhau thì kho của món đầu", bs.xep_kho([("M1", B), ("M2", A)])[0], B)
	la("món chưa khai", bs.xep_kho([("M1", ""), ("M2", A)]), (A, {"M1": A, "M2": A}))
	la("một món hai dòng, dòng đầu chưa khai", bs.xep_kho([("M1", ""), ("M1", B)]), (B, {"M1": B}))
	la("chọn một kho thắng", bs.xep_kho([("M1", B), ("M2", A)], KHO), (KHO, {"M1": KHO, "M2": KHO}))
	la("chưa món nào khai", bs.xep_kho([("M1", ""), ("M2", None)]), ("", {"M1": "", "M2": ""}))


@ca("v1287 giao không chọn kho: đủ hàng thì phiếu giao từng dòng đúng kho; đếm tồn đúng kho của món, không dồn vào một kho")
def _du():
	kq, vet, si, _s = _chay(kho="", kho_mon={"BANU00001": A, "BANU00002": B})
	la("có phiếu giao", (kq["phieu_giao"], [d.warehouse for d in vet["dong_dn"].items]), ("DN-1", [A, B]))
	la("không ép một kho ở đầu phiếu", vet["dong_dn"].set_warehouse, None)
	la("đếm tồn từng kho", vet["ton"], [(A, ["BANU00001"]), (B, ["BANU00002"])])
	_kq, vet, _a, _b = _chay(kho="", kho_mon={"BANU00001": A, "BANU00002": A})
	la("một kho thì vẫn ghi ở đầu phiếu", vet["dong_dn"].set_warehouse, A)
	_kq, vet, _a, _b = _chay(kho=KHO, kho_mon={"BANU00001": A, "BANU00002": B})
	la("người bán chọn hẳn một kho", [d.warehouse for d in vet["dong_dn"].items], [KHO, KHO])


@ca("v1287 giao không chọn kho, chỉ kho thứ hai thiếu: ra hoá đơn từ phiếu đặt, dòng nào kho nấy; phí giao đi theo kho chính")
def _thieu():
	kq, vet, _dn, si = _chay(kho="", kho_mon={"BANU00001": A, "BANU00002": B, "DVBH00001": ""},
		thieu=lambda k, ds: ["thiếu"] if k == B else [])
	la("không phiếu giao", (kq["phieu_giao"], si.docstatus, si.vgb_kho_xuat), ("", 1, A))
	la("kho từng dòng", [d.warehouse for d in si.items], [A, B, A])
	dung("ghi chú nêu đủ kho", A in si.remarks and B in si.remarks)


@ca("v1287 kho ghi trên phiếu đặt không còn dùng mà món chưa khai kho khác: hỏi kho, không ghi bừa; chưa bật trừ kho thì vẫn đếm từng kho")
def _hoi_kho():
	for mon in ({"BANU00001": "Kho đã đóng"}, {"DVBH00001": ""}):
		try:
			_chay(kho="", kho_mon=mon)
		except _fr.ValidationError as e:
			dung("nói việc cần làm", "Chọn kho xuất hàng" in str(e))
		else:
			dung("phải hỏi kho", False)
	nem("kho lạ", lambda: _chay(kho="Kho Lạ - VGB"))
	_kq, vet, _a, _b = _chay(kho="", kho_mon={"BANU00001": A, "BANU00002": B}, bat=False)
	la("chặn quá tồn hỏi cả hai kho", vet["chan"], 2)


def _can(si, items, packed=(), luu=None):
	with mock.patch.object(tb, "_la_hang_ton", lambda ma: not ma.startswith("BO")), \
			mock.patch.object(nvl, "doc_luu", lambda x: luu), \
			mock.patch.object(nvl, "can_cong_thuc", lambda i, k, n, m=None: {}):
		return tb.can_tu_dong(items, list(packed), si.get("vgb_kho_xuat") or KHO, "2026-11-05", si=si)


@ca("v1287 số phải trừ của đơn sỉ theo kho từng dòng, thành phần bộ theo kho dòng bộ; hoá đơn quầy và hoá đơn sỉ cũ một kho y như trước")
def _so_can():
	dong = [_fr._dict(name="r1", item_code="M1", stock_qty=3, warehouse=A), _fr._dict(name="r2", item_code="M2", stock_qty=5, warehouse=B),
		_fr._dict(name="r3", item_code="BO1", stock_qty=1, warehouse=B), _fr._dict(name="r4", item_code="M3", stock_qty=1, warehouse="")]
	bo = [_fr._dict(item_code="M1", qty=2, parent_detail_docname="r3")]
	la("đơn sỉ", _can({"vgb_kho_xuat": A}, dong, bo), {("M1", A): 3.0, ("M1", B): 2.0, ("M2", B): 5.0, ("M3", A): 1.0})
	la("quầy: luôn kho điểm bán dù dòng còn ghi kho khác", _can({}, dong, bo), {("M1", KHO): 5.0, ("M2", KHO): 5.0, ("M3", KHO): 1.0})
	cu = [_fr._dict(d, warehouse=A) for d in dong]
	la("hoá đơn sỉ cũ", _can({"vgb_kho_xuat": A}, cu, bo), {("M1", A): 5.0, ("M2", A): 5.0, ("M3", A): 1.0})
	la("một nguồn", (hk.kho_cua_dong({"vgb_kho_xuat": A}, {"warehouse": B}, A), hk.kho_cua_dong({}, {"warehouse": B}, KHO)), (B, KHO))


@ca("v1287 hàng về kho nào gọi đúng đơn sỉ có món ở kho đó; hoá đơn quầy có dòng ghi kho khác thì không bị gọi nhầm")
def _hang_ve():
	hd = [_fr._dict(name="S1", vgb_quay="", vgb_kho_xuat=A, vgb_tru_bu=""), _fr._dict(name="S2", vgb_quay="", vgb_kho_xuat=A, vgb_tru_bu=""),
		_fr._dict(name="Q1", vgb_quay="", vgb_kho_xuat="", vgb_tru_bu="")]
	tren = {"S1": {A, B}, "S2": {A}, "Q1": {B}}
	hoi = []

	def kho_tren_dong(ds):
		hoi.append(sorted(ds))
		return {t: tren[t] for t in ds}

	def get_all(dt, filters=None, fields=None, pluck=None, **k):
		if pluck:
			loc = filters["vgb_kho_xuat"]
			return [r[pluck] for r in hd if r.vgb_kho_xuat and (loc[0] == "is" or r.vgb_kho_xuat in loc[1])]
		return [_fr._dict({f: r.get(f) for f in fields}) for r in hd]
	with mock.patch.object(_fr, "get_all", get_all, create=True), mock.patch.object(tb, "_kho_tren_dong", kho_tren_dong), \
			mock.patch.object(tb, "_kho_diem_ban", lambda r: r.get("vgb_kho_xuat") or KHO):
		la("về kho B", tb._hd_cho(B), ["S1"])
		la("chỉ soi đơn sỉ", hoi, [["S1", "S2"]])
		la("về kho A", sorted(tb._hd_cho(A)), ["S1", "S2"])
		la("về kho điểm bán", tb._hd_cho(KHO), ["Q1"])
		la("kho đang có đơn sỉ chờ", (tb.kho_cho_rieng([B, KHO]), tb.kho_cho_rieng([A]), tb.kho_cho_rieng([])), ({B}, {A}, set()))


@ca("v1287 máy tự ghi sản xuất: bánh thiếu ở kho của món thì ghi làm về đúng kho đó, không về kho đầu hoá đơn")
def _san_xuat():
	hd = [{"name": "S1", "kho": A, "posting_date": "2026-11-05", "posting_time": "10:00:00",
		"dong": [{"ma": "M1", "kho": A, "can": 3, "da_tru": 3}, {"ma": "M2", "kho": B, "can": 5, "da_tru": 1}]}]
	with mock.patch.object(M, "_hoa_don", lambda tu, chi: hd), mock.patch.object(M, "_la_banh", lambda ds: set(ds)), \
			mock.patch.object(M, "_ton_moi_kho", lambda ds: {("M2", B): 1.0}), mock.patch.object(M, "_kho_kiem_banh", lambda: KHO), \
			mock.patch.object(tb, "tat_ca_kho_diem", lambda: {KHO}), mock.patch.object(M, "_da_vao", lambda *a: {}), \
			mock.patch.object(M, "nowdate", lambda: "2026-11-05"):
		kh = M.ke_hoach("2026-11-05", chi_hd=["S1"], dem={})
	la("làm 3 về kho B", (kh["lam"], kh["cho"], kh["hd"]), ({("M2", B): 3.0}, {}, {("M2", B): ["S1"]}))


@ca("v1287 hoá đơn đứng tên ai: dòng Mặc định trong sổ thắng hồ sơ; hồ sơ không có mã số thuế mà sổ có đúng một dòng thì dùng dòng đó; bỏ rồi thì thôi")
def _dung_ten():
	x, y = {"ten_cty": "HỘ KINH DOANH GIẢ", "mst": "079000000000", "dia_chi": "Số 1", "email": "a@example.invalid", "mac_dinh": 0, "an": 0}, \
		{"ten_cty": "CÔNG TY GIẢ", "mst": "0100000000", "dia_chi": "", "email": "", "mac_dinh": 0, "an": 0}
	la("mặc định", ct.xuat_cho([y, dict(x, mac_dinh=1)], True)["ten_cty"], x["ten_cty"])
	la("mặc định đã bỏ", ct.xuat_cho([dict(x, mac_dinh=1, an=1)], False), None)
	la("một dòng, hồ sơ chưa có mã", ct.xuat_cho([x, dict(y, an=1)], False), x)
	la("một dòng, hồ sơ có mã: theo hồ sơ", ct.xuat_cho([x], True), None)
	la("hai dòng chưa chọn: không đoán", ct.xuat_cho([x, y], False), None)
	kh = _fr._dict(customer_name="Quán Giả", tax_id="", customer_primary_address=None, customer_primary_contact=None)
	# ban_hang nạp requests ở đầu tệp mà CI không có: chỉ cần hằng tên mặc định.
	bh = types.ModuleType("vagabond.ban_hang")
	bh.XHD_MAC_DINH = "Bán cho người tiêu dùng"
	with mock.patch.dict(sys.modules, {"vagabond.ban_hang": bh}), \
			mock.patch.object(_fr.db, "get_value", lambda dt, n, f=None, **k: kh if dt == "Customer" else None):
		with mock.patch.object(ct, "cua_so", lambda k: [dict(x, mac_dinh=1)]):
			la("bốn ô người mua", bs._nguoi_mua("SI1"), {"vgb_xhd_ten": x["ten_cty"], "vgb_xhd_mst": "079000000000",
				"vgb_xhd_dia_chi": "Số 1", "vgb_xhd_email": "a@example.invalid"})
			la("màn thấy trước", (bs._dung_ten("SI1")["ten_cty"], bs._dung_ten("SI1")["le"]), (x["ten_cty"], 0))
		with mock.patch.object(ct, "cua_so", lambda k: []):
			la("chưa khai gì", (bs._dung_ten("SI1")["le"], bs._nguoi_mua("SI1")["vgb_xhd_mst"]), (1, ""))
			kh["tax_id"] = "0100000000"
			la("có mã trên hồ sơ như cũ", (bs._nguoi_mua("SI1")["vgb_xhd_ten"], bs._dung_ten("SI1")["le"]), ("Quán Giả", 0))


@ca("v1287 ai sửa sổ công ty: người quản khách sỉ chỉ sửa được khách sỉ; khách khác vẫn hỏi quyền Madeleine")
def _quyen():
	def hoi():
		raise _fr.PermissionError("Madeleine")
	vai = sorted(bs.QUYEN_SALES_SI)[0]
	kho = types.SimpleNamespace(si=1, vai=[vai])
	with mock.patch.object(hop_thu_khach, "_kiem", hoi), mock.patch.object(_fr, "get_roles", lambda *a: kho.vai, create=True), \
			mock.patch.object(_fr.db, "get_value", lambda dt, n, f=None, **k: kho.si if f == "vgb_si_web" else None):
		ct._kiem_sua("SI1")
		kho.si = 0
		nem("khách lẻ", lambda: ct._kiem_sua("KH1"))
		kho.si, kho.vai = 1, ["Vai Khác"]
		nem("không có vai", lambda: ct._kiem_sua("SI1"))
		kho.vai = [vai]
		nem("không có mã khách", lambda: ct._kiem_sua(""))

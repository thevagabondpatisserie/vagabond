"""Ca kiểm v1373: phiếu giám đốc đã duyệt thì rời Việc cần làm của giám đốc, dù giám đốc cũng mang vai kế toán.

Anh Việt 01/01/2027: "Mấy phiếu này là anh đã duyệt hết rồi mà sao nó vẫn nằm ở trong cái màn việc cần làm của anh nhỉ?".
Dữ liệu trong ca là dữ liệu giả.
"""

import sys
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
import vagabond  # noqa: E402
from vagabond import giao_viec as gv  # noqa: E402
from vagabond import ho_so_tt as hs  # noqa: E402
from vagabond import hom_nay_gd as G  # noqa: E402
from vagabond import nhac_duyet_ns as nd  # noqa: E402
from vagabond import tra_truoc as tt  # noqa: E402
from vagabond import viec_can_lam as vcl  # noqa: E402

GD = {"AP Giám đốc", "AP Kiểm soát (FIN)", "Accounts Manager", "System Manager", "Sales User"}
KT = {"AP Kiểm soát (FIN)", "Accounts Manager", "Sales User"}
NGUOI = "xem@example.test"


def _don(loai, ma, ben=None, **k):
	return dict({"loai": loai, "ma": ma, "tt": "cho_duyet", "nhom": "x", "ngay": "2026-12-20"}, **dict(k, **({} if ben is None else {"ben_cho": ben})))


def _xem(vai, dem=None, loai="", ho=None, tra=None, khac=()):
	"""Chạy danh_sach THẬT với hàm hồ sơ thanh toán, trả trước, nộp quỹ thật trên bảng giả."""
	rows = {"Vagabond Ho So TT": ho if ho is not None else [frappe._dict(name="HS-" + t, trang_thai=t, ten_ncc="NCC giả", tong_tien=1, con_lai=1, han_tra_som_nhat="2026-12-20", nguoi_tao="tm@example.test")
		for t in (hs.TT_NHAP, hs.TT_CHO_FIN, hs.TT_CHO_GD, hs.TT_DA_DUYET)],
		"Vagabond Nop Quy": [frappe._dict(name="NQ-" + str(n), ngay="2026-12-20", nguoi_nhan_du_kien=n, tong_thuc_nhan=1) for n in (NGUOI, "khac@example.test", None)]}

	def doc(dt, filters=None, **k):
		buoc = (filters or {}).get("trang_thai")
		return [r for r in rows.get(dt, []) if not isinstance(buoc, list) or r.trang_thai in buoc[1]]
	bh = types.SimpleNamespace(QUYEN_BAN_HANG={"Sales User"}, _kiem_quyen=lambda: None)
	tra = tra if tra is not None else [{"name": "TT-" + b, "buoc_phieu_chi": b} for b in (tt.TT_CHO_FIN, tt.TT_CHO_GD, tt.TT_DA_DUYET_CHI)]
	khac = {"du_chi": [_don("du_chi", "DC-TM", "Thu mua"), _don("du_chi", "DC-GD", "")], "yeu_cau_ns": [_don("yeu_cau_ns", "nghi", mo="duyet", phu="3 đơn")]}
	nguon = {n: (lambda *a, r=khac.get(n[len("_viec_"):], []): [dict(x) for x in r]) for n in dir(vcl)
		if n.startswith("_viec_") and n not in ("_viec_ho_so_tt", "_viec_tra_truoc", "_viec_nop_quy")}
	with um.patch.dict(sys.modules, {"vagabond.ban_hang": bh}), um.patch.object(vagabond, "ban_hang", bh, create=True), um.patch.multiple(vcl, **nguon), \
			um.patch.object(vcl, "vai_cua", lambda n=None: set(vai)), um.patch.object(vcl, "_giao_dich_danh", lambda n: {"TT-" + tt.TT_DA_DUYET_CHI}), \
			um.patch.object(vcl, "_kho_cua", lambda n=None: []), um.patch.object(vcl, "_bo_phan", lambda n=None: ""), \
			um.patch.object(tt, "gom_phieu", lambda so_ngay=0: tra), um.patch.object(frappe, "get_all", doc, create=True), \
			um.patch.object(nd, "dem_cua_toi", dem or (lambda: {})), um.patch.object(frappe.session, "user", NGUOI):
		return vcl.danh_sach(loai)


@ca("v1373 Việc cần làm của giám đốc mang cả vai kế toán: chỉ còn bước chờ giám đốc; đã duyệt chờ chi, chờ kế toán kiểm, nháp của thu mua đều rời màn, số đếm và chip khớp")
def _gd():
	kq = _xem(GD)
	la("chỉ việc tới lượt", sorted(x["ma"] for x in kq["ds"]), sorted(["HS-" + hs.TT_CHO_GD, "TT-" + tt.TT_CHO_GD, "NQ-" + NGUOI, "DC-GD"]))
	la("số đếm, chip, giao đích danh", (kq["tong"], kq["dem_loai"], kq["so_dich_danh"]), (4, {"ho_so_tt": 2, "nop_quy": 1, "du_chi": 1}, 0))
	la("không chip chờ chi", "cho_chi" in kq["dem_trang_thai"], False)
	la("lọc Hồ sơ thanh toán", len(_xem(GD, loai="ho_so_tt")["ds"]), 2)


@ca("v1373 không mất việc: bước chuyển tiền và bước kiểm vẫn nằm đủ ở Việc cần làm của kế toán")
def _ke_toan():
	ma = [x["ma"] for x in _xem(KT)["ds"]]
	la("kế toán thấy", [m in ma for m in ("HS-" + hs.TT_DA_DUYET, "HS-" + hs.TT_CHO_FIN, "TT-" + tt.TT_DA_DUYET_CHI, "TT-" + tt.TT_CHO_FIN)], [True] * 4)
	la("không bước của giám đốc", [m for m in ma if m in ("HS-" + hs.TT_CHO_GD, "TT-" + tt.TT_CHO_GD)], [])
	la("người không phải giám đốc không có phần bên khác", _xem(KT)["cho_ben_khac"], [])


@ca("v1373 đơn nhân sự: chỉ hiện đơn chính giám đốc phải duyệt; đếm hỏng thì vẫn hiện, không giấu")
def _don_ns():
	def hong():
		raise RuntimeError("x")
	phu = lambda dem: [x["phu"] for x in _xem(GD, dem)["ds"] if x["loai"] == "yeu_cau_ns"]  # noqa: E731
	frappe.PermissionError = getattr(frappe, "PermissionError", None) or type("PermissionError", (Exception,), {})
	frappe.local.message_log = []
	la("không đơn nào, một đơn, đếm hỏng", [phu(lambda: {}), phu(lambda: {"nghi": 1}), phu(hong)], [[], ["1 đơn"], ["3 đơn"]])


@ca("v1373 Hôm nay của giám đốc vẫn đếm đủ việc đang chờ bên khác, không đổi so với trước")
def _hom_nay():
	kq = _xem(GD)
	with um.patch.object(vcl, "danh_sach", lambda: kq), um.patch.object(G, "_ra_ho_so", lambda ds: None), um.patch.object(nd, "dem_cua_toi", lambda: {}):
		c = G._cho_anh()
	la("việc của anh, việc bên khác", (c["tong"], c["khac"], sorted(c["khac_ai"])), (4, 9, ["Kế toán", "Người nhận tiền", "Quản lý bộ phận", "Thu mua"]))


@ca("v1373 giao đích danh: việc của kế toán không giao cho giám đốc dù cùng vai; chỉ có giám đốc giữ vai thì vẫn giao, phiếu không mất người nhận")
def _giao():
	with um.patch.object(gv, "_nguoi_theo_vai", lambda vai: ["gd@example.test"]):
		la("bỏ giám đốc", gv.bo_giam_doc(["gd@example.test", "kt@example.test"]), ["kt@example.test"])
		la("chỉ có giám đốc", gv.bo_giam_doc(["gd@example.test"]), ["gd@example.test"])
		la("rỗng", gv.bo_giam_doc([]), [])


@ca("v1373 phiếu trả trước và đề nghị chi chờ kế toán: người nhận việc không có giám đốc; đề nghị chi chờ giám đốc thì giao đúng giám đốc")
def _giao_that():
	from vagabond import de_nghi_chi as dn
	nhan = []
	theo = lambda vai: ["gd@example.test"] if set(vai) <= {"AP Giám đốc", "Giám đốc", "System Manager"} else ["gd@example.test", "kt@example.test"]  # noqa: E731
	zalo = types.SimpleNamespace(bao_hoac_ghi_loi=lambda *a, **k: None)
	with um.patch.object(gv, "_nguoi_theo_vai", theo), um.patch.object(gv, "giao", lambda dt, ma, nguoi, *a, **k: nhan.append((ma, list(nguoi)))), \
			um.patch.dict(sys.modules, {"vagabond.kenh_zalo": zalo}), um.patch.object(vagabond, "kenh_zalo", zalo, create=True), \
			um.patch.object(frappe.utils, "get_url", lambda p="": p, create=True), um.patch.object(dn, "_bao_zalo", lambda *a, **k: None):
		tt._bao_ke_toan("TT-1", frappe._dict(name="PO-1", supplier="NCC giả"), 1000)
		for b in (dn.TT_CHO_KE_TOAN, dn.TT_CHO_GIAM_DOC):
			dn._bao_buoc_ke_tiep(frappe._dict(name=b, trang_thai=b, tong_tien=1000))
	la("người nhận", nhan, [("TT-1", ["kt@example.test"]), (dn.TT_CHO_KE_TOAN, ["kt@example.test"]), (dn.TT_CHO_GIAM_DOC, ["gd@example.test"])])


@ca("v1373 loại việc giám đốc thấy: nguồn nào có bước chờ bên khác đều ghi ben_cho")
def _ghi_ben():
	import inspect
	from vagabond import du_chi, ho_so_nhan_su, onboard, tai_san_ban_giao, thu_viec
	thieu = [m.__name__ for m in (du_chi, onboard, thu_viec, ho_so_nhan_su, tai_san_ban_giao) if "ben_cho" not in inspect.getsource(m.viec)]
	la("thiếu", thieu, [])
	dung("lô thiếu UNC là của kế toán", '"ben_cho": KE_TOAN' in inspect.getsource(vcl._viec_lo_thieu_unc))

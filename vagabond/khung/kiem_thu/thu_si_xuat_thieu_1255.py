"""v1255: đơn sỉ xuất hoá đơn cả khi kho thiếu tồn, đi đường trừ kho và trừ bù của bán lẻ.

Phần ghi sổ thật (131, 511, 3331, 632, kho) ở kiem_that/thu_si_xuat_thieu_1255.py. Dữ liệu giả.
"""

import contextlib
import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond.khung.kiem_thu.thu_banh_si_630 import _Doc, _fr  # noqa: E402
from vagabond import banh_si as bs  # noqa: E402
from vagabond import hach_toan_kho as hk  # noqa: E402
from vagabond import may_ghi_sx as M  # noqa: E402
from vagabond import thu_tien, xuat_kho  # noqa: E402
from vagabond import tru_kho_bu as tb  # noqa: E402
from vagabond import ung_truoc_don as utd  # noqa: E402

KHO = "Kho Sỉ - VGB"


class PermissionError_(_fr.ValidationError):
	pass


PermissionError_.__name__ = "PermissionError"


def _chay(thieu=(), bat=True, loi_dn=None, tra_truoc=False, cho=("Bánh A 2 cái",), kho=KHO, kho_mon=None):
	"""giao_hang thật trên Frappe giả. thieu: câu thiếu tồn; bat: bán trừ kho đã bật; loi_dn: lỗi lúc ghi phiếu giao.
	kho_mon (v1287): {mã: kho} khai trên phiếu đặt, để món ở nhiều kho; thieu nhận cả hàm (kho, dòng)."""
	mon = kho_mon or {"BANU00001": "Kho cũ"}
	vet = {"ton": [], "dn": 0, "chan": 0, "lui": 0, "cap": None, "skip": []}
	t = {"name": "SO-1", "ma": "BSI26110001", "trang_thai": "cho_giao", "nhan": "", "khach": "Quán Thử", "con_lai": 0.0,
		"tra_truoc": 1 if tra_truoc else 0, "phieu": [{"name": "PE-1", "docstatus": 1}] if tra_truoc else [], "ghi_chu": "",
		"dong": [{"ma": ma, "sl": 30} for ma in mon], "hoa_don": ""}
	def hang(k=None):
		return [_fr._dict(item_code=ma, warehouse=k or "Kho cũ") for ma in mon]
	dn, si_dn, si_so = _Doc(doctype="Delivery Note", items=hang()), _Doc(doctype="Sales Invoice", items=hang(KHO)), \
		_Doc(doctype="Sales Invoice", items=hang())
	vet["dong_dn"] = dn
	goc_submit = dn.submit

	def ghi_dn(*a, **k):
		vet["dn"] += 1
		if loi_dn:
			raise loi_dn
		return goc_submit()
	dn.submit = ghi_dn
	so_m, dn_m = types.ModuleType("so"), types.ModuleType("dn")
	so_m.make_delivery_note = lambda n: dn
	so_m.make_sales_invoice = lambda n, **k: si_so
	dn_m.make_sales_invoice = lambda n: si_dn
	ten_so, ten_dn = "erpnext.selling.doctype.sales_order", "erpnext.stock.doctype.delivery_note"
	mods = {x: types.ModuleType(x) for x in ("erpnext", "erpnext.selling", "erpnext.selling.doctype", ten_so, "erpnext.stock",
		"erpnext.stock.doctype", ten_dn)}
	mods.update({ten_so + ".sales_order": so_m, ten_dn + ".delivery_note": dn_m})

	def chan(kho, ds):
		vet["chan"] += 1
		if thieu:
			raise _fr.ValidationError("Số lượng xuất vượt quá tồn kho")

	def thieu_ton(k, ds):
		vet["ton"].append((k, [d["ma"] for d in ds]))
		return thieu(k, ds) if callable(thieu) else list(thieu)

	def cap(s, ds):
		vet["cap"] = list(ds)
	ps = [mock.patch.dict(sys.modules, mods), mock.patch.object(bs, "tom_tat", lambda n, khoa=False: dict(t)),
		mock.patch.object(bs, "_khoa_don", lambda n: None), mock.patch.object(bs, "_phieu_giao_cua", lambda n, khoa=False: ()),
		mock.patch.object(bs, "_cong_ty", lambda: "Vagabond"), mock.patch.object(bs, "_hom_nay", lambda: "2026-11-05"),
		mock.patch.object(bs, "_quay", lambda: "SALES"), mock.patch.object(bs, "_kiem_quyen_giao", lambda: None),
		mock.patch.object(bs, "_nguoi_mua", lambda k: {}), mock.patch.object(bs, "_con_cho_hang", lambda n: list(cho)),
		mock.patch.object(hk, "ban_tru_kho_dang_bat", lambda c, n: bat),
		mock.patch.object(xuat_kho, "_kho_that", lambda c: [_fr._dict(name=k) for k in [KHO] + sorted(set((kho_mon or {}).values()) - {KHO, "Kho đã đóng"})]),
		mock.patch.object(_fr, "get_all", lambda dt, **k: [_fr._dict(item_code=ma, warehouse=w) for ma, w in mon.items()], create=True),
		mock.patch.object(_fr, "get_cached_value", lambda dt, n, f=None: 0 if n.startswith("DV") else 1, create=True),
		mock.patch.object(bs, "_kho_mac_dinh", lambda ma, c: ""),
		mock.patch.object(xuat_kho, "_chan_qua_ton", chan), mock.patch.object(xuat_kho, "thieu_ton", thieu_ton),
		mock.patch.object(thu_tien, "nang_quyen_lap_phieu", lambda: contextlib.nullcontext("x")),
		mock.patch.object(thu_tien, "_giu_chu", lambda d, g: None), mock.patch.object(utd, "cap_ung_truoc", cap),
		mock.patch.object(_fr, "get_doc", lambda dt, n=None: _fr._dict(name="SO-1", customer="SI1")),
		mock.patch.object(_fr.db, "get_value", lambda dt, n, f=None, **k: (0 if n.startswith("DV") else 1) if f == "is_stock_item" else None),
		mock.patch.object(_fr.db, "set_value", lambda *a, **k: vet["skip"].append(a), create=True),
		mock.patch.object(_fr.db, "rollback", lambda **k: vet.__setitem__("lui", vet["lui"] + 1), create=True),
		mock.patch.object(_fr, "clear_last_message", lambda: None, create=True),
		mock.patch.object(_fr, "generate_hash", lambda length=8: "a" * length, create=True)]
	for p in ps:
		p.start()
	try:
		return bs.giao_hang("SO-1", kho), vet, si_dn, si_so
	finally:
		for p in reversed(ps):
			p.stop()


@ca("v1255 kho thiếu bánh: ra hoá đơn ngay từ phiếu đặt, ghi đúng kho người bán chọn, không lập phiếu giao, báo món còn chờ")
def _thieu():
	kq, vet, si_dn, si = _chay(thieu=["BANU00001 (tồn 10, xuất 30)"])
	la("không phiếu giao, có hoá đơn", (kq["phieu_giao"], vet["dn"], si.docstatus, si_dn.get("docstatus") or 0), ("", 0, 1, 0))
	la("kho xuất trên hoá đơn và từng dòng", (si.vgb_kho_xuat, [d.warehouse for d in si.items]), (KHO, [KHO]))
	la("công nợ hạn 15 ngày, không tự cấn", (si.vgb_pt_thanh_toan, str(si.due_date), si.allocate_advances_automatically), ("Công nợ", "2026-11-20", 0))
	la("mã đơn giữ như cũ", (si.custom_pancake_id, si.vgb_quay), ("BSI-BSI26110001", ""))
	from vagabond import hddt_cho_xuat as hx
	hd = {"custom_nguon": si.custom_nguon, "vgb_quay": si.vgb_quay}
	la("vào đúng lượt xuất hoá đơn điện tử 23:00 và phép đếm tờ sót", (hx.nguon_con_thieu([hd], ["Pancake"], ["@", "D1"]),
		hx.thuoc_diem_dang_xuat(hd, ["Pancake", "Khách sỉ"], ["@", "D1"])), (["Khách sỉ"], True))
	la("tắt xuất ở Sales Online thì tờ này cũng tắt", hx.thuoc_diem_dang_xuat(hd, ["Pancake", "Khách sỉ"], ["D1"]), False)
	la("phiếu đặt không chờ phiếu giao nữa", vet["skip"], [("Sales Order", "SO-1", "skip_delivery_note", 1)])
	dung("người bấm biết món nào chờ", "Bánh A 2 cái" in kq["nhac"] and "tự trừ" in kq["nhac"])


@ca("v1255 kho đủ: đường cũ y nguyên, phiếu giao rồi hoá đơn, không ghi kho riêng (không trừ hai lần)")
def _du():
	kq, vet, si, si_so = _chay()
	la("có phiếu giao", (kq["phieu_giao"], vet["dn"], si.docstatus, si_so.get("docstatus") or 0), ("DN-1", 1, 1, 0))
	la("không kho riêng, không nhắc", (si.get("vgb_kho_xuat"), kq["nhac"], vet["skip"]), (None, "", []))


@ca("v1255 đếm tồn thấy đủ mà ghi phiếu giao lỗi lô: lùi rồi ra hoá đơn; lỗi quyền, khoá thì không lách; trả trước vẫn cấn đúng phiếu")
def _loi_lo():
	kq, vet, _d, si = _chay(loi_dn=_fr.ValidationError("Lô không đủ"), tra_truoc=True)
	la("lùi phiếu giao một lần rồi ra hoá đơn", (vet["dn"], vet["lui"], kq["phieu_giao"], si.docstatus, si.vgb_kho_xuat), (1, 1, "", 1, KHO))
	la("cấn đúng phiếu thu của đơn", (si.vgb_pt_thanh_toan, vet["cap"]), ("Trả trước", ["PE-1"]))
	nem("lỗi quyền vẫn chặn", lambda: _chay(loi_dn=PermissionError_("không có quyền")))
	nem("chưa bật trừ kho: lỗi lô vẫn chặn", lambda: _chay(bat=False, loi_dn=_fr.ValidationError("Lô không đủ")))


@ca("v1255 chưa bật bán trừ kho: thiếu tồn vẫn chặn như cũ, không ra hoá đơn mất giá vốn")
def _chua_bat():
	nem("chặn", lambda: _chay(thieu=["x"], bat=False))
	with mock.patch.object(hk, "_ghi_so_lien_tuc", lambda c: True):
		for moc, mong in ((None, False), ("2026-11-06", False), ("2026-11-05", True)):
			with mock.patch.object(hk, "_moc", lambda o, moc=moc: moc):
				la("ngày bật %s" % moc, hk.ban_tru_kho_dang_bat("V", "2026-11-05"), mong)
	with mock.patch.object(hk, "_ghi_so_lien_tuc", lambda c: False), mock.patch.object(hk, "_moc", lambda o: "2026-11-05"):
		la("không ghi sổ kho liên tục", hk.ban_tru_kho_dang_bat("V", "2026-11-05"), False)


@ca("v1255 một nguồn trả lời hoá đơn trừ kho nào: kho riêng thắng kho điểm bán; trừ bù theo kho và theo điểm đều gồm đơn sỉ")
def _mot_kho():
	from vagabond import diem_ban
	hd = [_fr._dict(name="A", vgb_quay="", vgb_kho_xuat=KHO, vgb_tru_bu=""), _fr._dict(name="B", vgb_quay="", vgb_kho_xuat="", vgb_tru_bu=None),
		_fr._dict(name="C", vgb_quay="D1", vgb_kho_xuat=None, vgb_tru_bu="")]
	hoi = []

	def get_all(dt, filters=None, fields=None, **k):
		hoi.append(fields)
		return [_fr._dict({f: r.get(f) for f in fields}) for r in hd]
	with mock.patch.object(diem_ban, "ma_theo_quay", lambda q: "D1" if q == "D1" else "SALES"), \
			mock.patch.object(diem_ban, "theo_ma", lambda m: {"kho_tang": "Kho " + m}), \
			mock.patch.object(hk, "_moc", lambda o: None), mock.patch.object(M, "moc_hieu_luc", lambda: None), \
			mock.patch.object(_fr, "get_all", get_all, create=True), \
			mock.patch.object(tb, "_kho_tren_dong", lambda ds: {t: {KHO} for t in ds}):
		la("kho của từng tờ", [hk._kho_diem_ban(r) for r in hd], [KHO, "Kho SALES", "Kho D1"])
		la("hàng về kho sỉ", tb._hd_cho(KHO), ["A"])
		la("hàng về kho điểm", tb._hd_cho("Kho SALES"), ["B"])
		la("nút trừ bù cả điểm Sales", tb._hd_cho("Kho SALES", tu_dong=False, diem="SALES"), ["A", "B"])
		la("nút trừ bù D1 không vơ đơn sỉ", tb._hd_cho("Kho D1", tu_dong=False, diem="D1"), ["C"])
	dung("danh sách màn đọc cả kho riêng", "vgb_kho_xuat" in tb._O_DS)


@ca("v1255 máy ghi sản xuất đêm: bánh ở kho sỉ mà đơn sỉ đang cần thì không hẹn chuyển cho điểm bán; kho sỉ thiếu thì làm vào đúng kho đó")
def _may():
	lam, cho = M.tinh_can_lam({("B1", "KSI"): 4, ("B1", "KD1"): 3}, {("B1", "KSI"): 5}, {"KD1"})
	la("chỉ còn 1 để chuyển, làm thêm 2", (lam, cho), ({("B1", "KD1"): 2}, {("B1", "KD1"): 1}))
	lam, cho = M.tinh_can_lam({("B1", "KSI"): 4}, {("B1", "KSI"): 1}, {"KD1"})
	la("kho sỉ thiếu 3", (lam, cho), ({("B1", "KSI"): 3}, {}))
	lam, cho = M.tinh_can_lam({("B1", "KD1"): 3}, {("B1", "KBEP"): 5}, {"KD1"})
	la("không có đơn sỉ: như cũ", (lam, cho), ({}, {("B1", "KD1"): 3}))

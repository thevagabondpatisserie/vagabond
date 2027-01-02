# -*- coding: utf-8 -*-
"""Bench v1423: Xuất huỷ bán thành phẩm không tồn, giấy báo huỷ từ nhóm Zalo, chi phí huỷ. Chạy THẬT trên ERPNext.

Hỏi điều bản giả không trả lời được: công thức nhiều tầng tách ra đúng gram không, sổ kho và sổ cái (Nợ 6328, Có kho) có bằng nhau không,
phần kho đã kiểm kê có bị trừ lần nữa không, hai lần ghi một giấy có ra hai phiếu không, huỷ phiếu thì giấy mở lại không.
Kho, mã, công thức, ảnh đều do ca tạo; máy đọc ảnh là giả; ca chỉ đọc giấy và phiếu của chính nó."""

import contextlib
import io
import json
from datetime import timedelta
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, now_datetime, nowdate

from vagabond import giay_huy as G, giay_huy_thuan as T, huy_btp as H, kho_san_xuat, tai_chinh, xuat_kho
from vagabond.de_xuat_cong_thuc import NHOM_BTP, NHOM_NL_CONG_THUC
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gia_von_kiem_ke_547 import _phieu_kk
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, chu_thu, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_giay_bep_so_banh_1249 import _la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _gl, _so, _tk
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _kho, _luu, _nhap, _ton

LY = T.TAP_CHAT


def _nhom(ten):
	if not frappe.db.exists("Item Group", ten):
		_luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": ten, "is_group": 0,
			"parent_item_group": frappe.db.get_value("Item Group", {"is_group": 1}, "name")}))
	return ten


def _mon(dau, nhom):
	return _luu(frappe.get_doc({"doctype": "Item", "item_code": dau + chu_thu().upper(), "item_name": "Món %s" % chu_thu(), "item_group": _nhom(nhom),
		"stock_uom": "Gram", "is_stock_item": 1, "is_purchase_item": 1, "include_item_in_manufacturing": 1})).name


def _bom(ct, mon, dong):
	b = _luu(frappe.get_doc({"doctype": "BOM", "item": mon, "company": ct, "quantity": 100, "is_active": 1, "is_default": 1,
		"rm_cost_as_per": "Valuation Rate", "items": dong}))
	b.submit()


def _kho_moi(ct, ten):
	"""Kho mới trong cùng một ca: ERPNext nhớ bảng kho và tài khoản cho cả lượt chạy, phải bỏ bảng cũ."""
	k = _kho(ct, ten)
	frappe.flags.pop("warehouse_account_map", None)
	return k


class _Canh:
	"""Cốt: 100 g gồm 60 g bột, 40 g kem. Kem giữ tồn riêng (không bung): 100 g gồm 50 g sữa, 50 g bơ. Mọi nguyên liệu giá 5.000 một gram giả."""

	def __init__(self, bot=10000, sua=10000, bo=10000):
		frappe.db.set_single_value("Stock Settings", "allow_negative_stock", 0)
		frappe.clear_document_cache("Stock Settings")
		self.ct = cong_ty()
		self.kho = _kho_moi(self.ct, "HUY")
		self.tk = _tk(self.ct, "6328", "Hao hụt hàng tồn kho", "Expense")
		self.bot, self.sua, self.bo = (_mon("KT1411-", NHOM_NL_CONG_THUC[0]) for _ in range(3))
		self.kem, self.cot = _mon("BTPK", NHOM_BTP[0]), _mon("BTPC", NHOM_BTP[0])
		_bom(self.ct, self.kem, [{"item_code": self.sua, "qty": 50}, {"item_code": self.bo, "qty": 50}])
		_bom(self.ct, self.cot, [{"item_code": self.bot, "qty": 60}, {"item_code": self.kem, "qty": 40, "do_not_explode": 1}])
		for m, sl in ((self.bot, bot), (self.sua, sua), (self.bo, bo)):
			if sl:
				_nhap(self.ct, m, self.kho, sl)
		self.tra, self.giay, self.phieu = {}, [], []

	def ton(self):
		return tuple(_ton(m, self.kho) for m in (self.bot, self.sua, self.bo, self.kem, self.cot))

	def huy(self, sl, ma=None, **k):
		r = xuat_kho.luu_xuat_huy(kho=self.kho, ly_do=LY, dong=json.dumps([{"ma": ma or self.cot, "sl": sl}]), anh=k.pop("anh", "/files/gia.jpg"), **k)
		for dt, n in (("Stock Entry", r.get("name")), (G.DT, r.get("ghi_nhan"))):
			if n:
				self.phieu.append(n)
			if n and (dt, n) not in _DA_TAO:
				_DA_TAO.append((dt, n))
		return r

	def dem(self):
		"""Số phiếu kho, dòng sổ kho, bút toán thuộc kho của ca, không đếm chứng từ khác trên site."""
		so = frappe.get_all("Stock Ledger Entry", filters={"warehouse": self.kho}, pluck="voucher_no", limit_page_length=0)
		return (frappe.db.count("Stock Entry", {"from_warehouse": self.kho}), len(so), frappe.db.count("GL Entry", {"voucher_no": ["in", so + self.phieu + [""]]}))

	def gui(self, *to):
		"""Bếp chụp giấy gửi nhóm Pastry, máy đọc ra các tờ này."""
		from PIL import Image

		b = io.BytesIO()
		Image.effect_noise((200, 150), 40).convert("RGB").save(b, "JPEG")
		self.tra = {"to": [dict({"anh": [1], "bep": "Pastry"}, **t) for t in to]}
		lo = G.nhan_anh([(b.getvalue(), "image/jpeg", "giay:" + frappe.generate_hash(length=16))], now_datetime(), "Bếp Pastry giả")
		_DA_TAO.append((G.DT, lo))
		them, moi = [], G._moi
		with patch.object(G, "_moi", lambda **k: them.append(moi(**k)) or them[-1]):
			G.doc_cho([lo])
		ds = [lo] + them
		self.giay += ds
		for x in ds[1:]:
			_DA_TAO.append((G.DT, x))
		for f in frappe.get_all("File", filters={"attached_to_doctype": G.DT, "attached_to_name": ["in", ds]}, pluck="name"):
			_DA_TAO.append(("File", f))
		return ds


@contextlib.contextmanager
def _canh(**k):
	o, doc_that = _Canh(**k), H.chua_tru
	# huy_btp.tinh tự đọc các lần huỷ trước trong kỳ, không nhận danh sách: trong ca chỉ được thấy phiếu, giấy ca đã ghi (#592).
	rieng = lambda tu, den, phieu=None: doc_that(tu, den, list(o.phieu) if phieu is None else phieu)
	# Ô Bếp phụ trách trên món chỉ có trên site: coi như món chưa khai bếp.
	with patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), patch.object(kho_san_xuat, "_bep_cua_mon", lambda ma: None), \
			patch.object(xuat_kho, "_duoc_xuat", lambda: True), patch.object(G, "_goi_ai", lambda anh: o.tra), patch.object(G, "_het_luot", lambda: False), \
			patch.object(H, "chua_tru", rieng), \
			patch.object(G, "kho_cua", lambda ma, bep: o.kho if bep else ""):
		yield o


def _dong(p):
	return sorted((d.item_code, d.s_warehouse, flt(d.qty), d.vgb_btp_goc or "", flt(d.vgb_btp_sl)) for d in frappe.get_doc("Stock Entry", p).items)


@ca("v1423 thật: huỷ 1.000 g bán thành phẩm không có tồn: trừ đúng nguyên liệu hai tầng, Nợ 6328 / Có kho bằng giá trị xuất, tháng cộng về đúng bán thành phẩm")
def _tron():
	with _canh() as o:
		la("món không tồn có trong danh sách của Xuất huỷ, không có ở màn khác",
			[any(x["ma"] == o.cot for x in xuat_kho.tim_hang(o.kho, o.cot, btp=b)) for b in (1, 0)], [True, False])
		xem = xuat_kho.xem_xuat_huy(o.kho, json.dumps([{"ma": o.cot, "sl": 1000}]))
		la("xem trước: tách một món ra ba nguyên liệu, chưa trừ", ([(x["ma"], x["so_nl"]) for x in xem["tach"]], xem["chua"], xem["lan_dem"], o.ton()[:3]), ([(o.cot, 3)], [], [], (10000.0,) * 3))
		p = o.huy(1000)["name"]
		se = frappe.get_doc("Stock Entry", p)
		la("phiếu", (se.docstatus, se.purpose, se.vgb_ly_do_huy, se.vgb_huy_chua_tru or ""), (1, "Material Issue", LY, ""))
		la("dòng", _dong(p), sorted([(o.bot, o.kho, 600.0, o.cot, 1000.0), (o.sua, o.kho, 200.0, o.cot, 1000.0), (o.bo, o.kho, 200.0, o.cot, 1000.0)]))
		la("tồn", o.ton(), (9400.0, 9800.0, 9800.0, 0.0, 0.0))
		tien = round(-sum(x.stock_value_difference for x in frappe.get_all("Stock Ledger Entry", filters={"voucher_no": p, "is_cancelled": 0}, fields=["stock_value_difference"])), 2)
		la("giá trị xuất: 1.000 g giá 5.000", tien, 5000000.0)
		gl = _gl("Stock Entry", p)
		la("Nợ 6328 đúng giá trị xuất", _so(gl, se.items[0].expense_account), tien)
		dung("tài khoản 6328", str(frappe.db.get_value("Account", se.items[0].expense_account, "account_number")).startswith("6328"))
		la("Có tài khoản kho đúng giá trị xuất", _so(gl, frappe.db.get_value("Warehouse", o.kho, "account")), -tien)
		b = H.bang_huy(tai_chinh.dong_huy(nowdate(), nowdate(), [p]), H.chua_tru(nowdate(), nowdate(), [p]), tai_chinh.ten_bep)
		la("chi phí huỷ cộng về bán thành phẩm", (b["tong"], [(x["ma"], x["sl"], x["tien"]) for x in b["theo_mon"]], [x["ten"] for x in b["theo_ly_do"]]), (tien, [(o.cot, 1000.0, tien)], [LY]))
		ct = xuat_kho.chi_tiet(p)
		la("mở lại phiếu thấy món gốc", {d.get("goc") for d in ct["dong"]}, {o.cot})


@ca("v1423 thật: còn tồn bán thành phẩm thì trừ tồn trước, chỉ phần thiếu mới tách; bán thành phẩm con còn tồn cũng trừ trước")
def _con_ton():
	with _canh() as o:
		_nhap(o.ct, o.cot, o.kho, 300)
		_nhap(o.ct, o.kem, o.kho, 100)
		p = o.huy(800)["name"]
		la("300 g từ tồn, 500 g tách: 300 bột, 100 kem có sẵn, 50 sữa, 50 bơ", _dong(p), sorted([(o.cot, o.kho, 300.0, "", 0.0), (o.bot, o.kho, 300.0, o.cot, 500.0),
			(o.kem, o.kho, 100.0, o.cot, 500.0), (o.sua, o.kho, 50.0, o.cot, 500.0), (o.bo, o.kho, 50.0, o.cot, 500.0)]))
		la("số huỷ của món trong tháng vẫn là 800", [(x["ma"], x["sl"]) for x in H.theo_mon(tai_chinh.dong_huy(nowdate(), nowdate(), [p]))], [(o.cot, 800.0)])


@ca("v1423 thật: nguyên liệu đã kiểm kê sau lúc làm mẻ thì không trừ lần nữa; làm sau lần đếm thì trừ; chưa chọn thì không ghi gì")
def _kiem_ke():
	with _canh() as o:
		luc = now_datetime()
		_phieu_kk(o.ct, o.kho, [{"item_code": o.bot, "qty": 9000, "valuation_rate": 5000}], ngay=luc.date(), gio=str(luc.time()))
		xem = xuat_kho.xem_xuat_huy(o.kho, json.dumps([{"ma": o.cot, "sl": 1000}]))
		la("máy hỏi, hai lựa chọn", len(xem["lan_dem"]), 2)
		truoc = o.ton()
		dung("chưa chọn thì dừng", "trước hay sau lần đếm" in str(_la("Administrator", lambda: o.huy(1000))))
		la("không đổi tồn", o.ton(), truoc)
		sau, trc = (x["luc"] for x in xem["lan_dem"])
		p = o.huy(1000, luc_lam=trc)["name"]
		la("làm trước lần đếm: bột giữ nguyên", (o.ton()[:3], [d[0] for d in _dong(p)]), ((9000.0, 9800.0, 9800.0), sorted([o.sua, o.bo])))
		ch = H.chua_tru(nowdate(), nowdate(), [p])
		la("bột ghi lại kèm tiền tạm tính", [(x["ma"], x["sl"], x["ly_do"], x["tien"]) for x in ch], [(o.bot, 600.0, H.DEM, 3000000.0)])
		o.huy(1000, luc_lam=sau)
		la("làm sau lần đếm: trừ đủ", o.ton()[:3], (8400.0, 9600.0, 9600.0))


@ca("v1423 thật: kem đã có trong sổ rồi đếm thiếu thì sữa, bơ của nó không trừ lần nữa; đếm khớp sổ thì vẫn tách; kho khác đã đếm không ảnh hưởng kho đang huỷ")
def _kiem_ke_trung_gian():
	for hut in (True, False):
		with _canh() as o:
			if hut:
				_nhap(o.ct, o.kem, o.kho, 400)
			luc = now_datetime()
			_phieu_kk(o.ct, o.kho, [{"item_code": o.kem, "qty": 0 if hut else 50, "valuation_rate": 5000}], ngay=luc.date(), gio=str(luc.time()))
			xem = xuat_kho.xem_xuat_huy(o.kho, json.dumps([{"ma": o.cot, "sl": 1000}]))
			la("máy hỏi", len(xem["lan_dem"]), 2)
			p = o.huy(1000, luc_lam=xem["lan_dem"][1]["luc"])["name"]
			la("đếm thiếu 400: chỉ trừ bột" if hut else "đếm dư: tách đủ, không lấy 50 g đếm được", o.ton()[:4], (9400.0, 10000.0, 10000.0, 0.0) if hut else (9400.0, 9800.0, 9800.0, 50.0))
			la("ghi lại phần đã đếm", [(x["ma"], x["sl"], x["ly_do"]) for x in H.chua_tru(nowdate(), nowdate(), [p])], [(o.kem, 400.0, H.DEM)] if hut else [])
	with _canh() as o:
		kho2 = _kho_moi(o.ct, "HUY2")
		_nhap(o.ct, o.bot, kho2, 1000)
		luc = now_datetime()
		_phieu_kk(o.ct, kho2, [{"item_code": o.bot, "qty": 900, "valuation_rate": 5000}], ngay=luc.date(), gio=str(luc.time()))
		with patch.object(H, "_cac_kho", lambda m, kho, ct: [kho, kho2]):
			o.huy(1000, luc_lam=str(now_datetime() - timedelta(minutes=5)))
		la("trừ đủ bột ở kho đang huỷ, kho kia giữ nguyên", (o.ton()[:3], _ton(o.bot, kho2)), ((9400.0, 9800.0, 9800.0), 900.0))


@ca("v1423 thật: sổ 1.500, bỏ 500, kiểm kê còn 1.000 rồi mới báo huỷ 500: không trừ lần nữa, không phiếu, không bút toán; bỏ sau lần đếm thì trừ 500; một số thiếu chỉ dùng một lần")
def _kiem_ke_con_ton():
	for loai in ("cot", "bot"):
		with _canh(bot=0) as o:
			ma = getattr(o, loai)
			_nhap(o.ct, ma, o.kho, 1500)
			luc = now_datetime()
			_phieu_kk(o.ct, o.kho, [{"item_code": ma, "qty": 1000, "valuation_rate": 5000}], ngay=luc.date(), gio=str(luc.time()))
			la("kiểm kê đã về 1.000", _ton(ma, o.kho), 1000.0)
			xem = xuat_kho.xem_xuat_huy(o.kho, json.dumps([{"ma": ma, "sl": 500}]))
			la("xem: hỏi hàng bỏ lúc nào, hai lựa chọn", (xem["bo"], len(xem["lan_dem"])), (1, 2))
			sau, trc = (x["luc"] for x in xem["lan_dem"])
			ngoai = G.ghi_khong_tru(None, o.kho, LY, [{"ma": ma, "kho": o.kho, "sl": 500, "luc": trc, "ly_do": H.DEM, "tien": 1}])
			_DA_TAO.append((G.DT, ngoai))
			la("chứng từ huỷ ngoài ca không lọt vào phép tính của ca", len(xuat_kho.xem_xuat_huy(o.kho, json.dumps([{"ma": ma, "sl": 500}]))["lan_dem"]), 2)
			xt = xuat_kho.xem_xuat_huy(o.kho, json.dumps([{"ma": ma, "sl": 500}]), trc)
			la("xem, bỏ trước: không dòng nào trừ", (xt["so_dong"], [(x["ma"], x["sl"], x["ly_do"]) for x in xt["chua"]]), (0, [(ma, 500.0, H.DEM)]))
			n = o.dem()
			dung("chưa chọn thì dừng", "trước hay sau lần đếm" in str(_la("Administrator", lambda: o.huy(500, ma=ma))))
			r = o.huy(500, ma=ma, luc_lam=trc, ghi_chu="mẻ sáng")
			la("ảnh chứng minh và ghi chú vẫn giữ", frappe.db.get_value(G.DT, r["ghi_nhan"], ["anh_chung_minh", "ghi_chu"]), ("/files/gia.jpg", "mẻ sáng"))
			la("bỏ trước: giữ 1.000, không phiếu, không sổ kho, không bút toán", (r["name"], _ton(ma, o.kho), o.dem()), ("", 1000.0, n))
			la("tiền tạm tính vẫn ghi", [(x["ma"], x["sl"], x["tien"]) for x in H.chua_tru(nowdate(), nowdate(), [r["ghi_nhan"]])], [(ma, 500.0, 2500000.0)])
			xem = xuat_kho.xem_xuat_huy(o.kho, json.dumps([{"ma": ma, "sl": 500}]))
			la("số thiếu đã dùng hết: lần huỷ sau không hỏi, trừ thật", (xem["lan_dem"], xem["so_dong"]), ([], 1))
			p = o.huy(500, ma=ma)["name"]
			la("lần sau trừ 500", (_dong(p), _ton(ma, o.kho)), ([(ma, o.kho, 500.0, "", 0.0)], 500.0))
		with _canh(bot=0) as o:
			ma = getattr(o, loai)
			_nhap(o.ct, ma, o.kho, 1500)
			luc = now_datetime()
			_phieu_kk(o.ct, o.kho, [{"item_code": ma, "qty": 1000, "valuation_rate": 5000}], ngay=luc.date(), gio=str(luc.time()))
			sau = xuat_kho.xem_xuat_huy(o.kho, json.dumps([{"ma": ma, "sl": 500}]))["lan_dem"][0]["luc"]
			p = o.huy(500, ma=ma, luc_lam=sau)["name"]
			se = frappe.get_doc("Stock Entry", p)
			la("bỏ sau: trừ 500, Nợ 6328 2.500.000", (_ton(ma, o.kho), _so(_gl("Stock Entry", p), se.items[0].expense_account)), (500.0, 2500000.0))


@ca("v1423 thật: bấm lại cùng lần gửi sau khi kho đã nhập thêm thì nhận đúng mẻ đã ghi nhận, không lập phiếu kho")
def _gui_lai():
	with _canh(bot=0, sua=0, bo=0) as o:
		ma = "ca1411" + frappe.generate_hash(length=20)
		mot = o.huy(1000, ma_gui=ma)
		_nhap(o.ct, o.bot, o.kho, 5000)
		n = o.dem()[0]
		hai = o.huy(1000, ma_gui=ma)
		la("cùng bản ghi, không phiếu mới, không đổi tồn", (hai["ghi_nhan"], hai["name"], o.dem()[0] - n, o.ton()[0]), (mot["ghi_nhan"], "", 0, 5000.0))
		dung("đổi số thì báo", "Lần bấm trước" in str(_la("Administrator", lambda: o.huy(900, ma_gui=ma))))
		la("gửi mới thì trừ bình thường", bool(o.huy(1000, ma_gui=ma + "b")["name"]), True)


@ca("v1423 thật: kho thiếu nguyên liệu thì trừ phần có, không âm, phần thiếu ghi lại; không còn gì để trừ thì chỉ ghi nhận, không phiếu kho, vẫn vào tổng kết tháng")
def _thieu():
	with _canh(bot=100, sua=0) as o:
		p = o.huy(1000)["name"]
		la("trừ phần có", o.ton()[:3], (0.0, 0.0, 9800.0))
		la("phần thiếu", sorted((x["ma"], x["sl"], x["ly_do"]) for x in H.chua_tru(nowdate(), nowdate(), [p])), sorted([(o.bot, 500.0, H.THIEU), (o.sua, 200.0, H.THIEU)]))
	with _canh(bot=0, sua=0, bo=0) as o:
		n = o.dem()[0]
		r = o.huy(1000)
		la("không lập phiếu kho, có ghi nhận", (r["name"], bool(r["ghi_nhan"]), o.dem()[0] - n), ("", True, 0))
		la("vào tổng kết tháng", sorted(x["ma"] for x in H.chua_tru(nowdate(), nowdate(), [r["ghi_nhan"]])), sorted([o.bot, o.sua, o.bo]))
		dung("nguyên liệu lẻ vượt tồn vẫn bị chặn như cũ", "vượt quá tồn kho" in str(_la("Administrator", lambda: o.huy(5, ma=o.bot))))


@ca("v1423 thật: giấy Zalo ra phiếu soạn sẵn, người bấm mới trừ kho; ghi lần hai bị chặn; huỷ phiếu thì giấy mở lại; ảnh giấy theo sang phiếu")
def _giay():
	with _canh() as o:
		ten = frappe.db.get_value("Item", o.cot, "item_name")
		to = {"ngay": "", "dong": [{"ten": ten, "so": "1.000", "dvt": "g", "ly_do": "dính mạt sắt máy trộn", "chac": True}, {"ten": "zzqx vvkw", "so": "5", "dvt": "g", "ly_do": "dính mạt sắt", "chac": True}]}
		ds = o.gui(to)
		g = ds[0]
		la("một giấy chờ ghi, chưa trừ kho", (len(ds), frappe.db.get_value(G.DT, g, "trang_thai"), o.ton()[:3]), (1, T.CHO_GHI, (10000.0,) * 3))
		m = G.mo(g)
		la("soạn sẵn", (m["kho"], m["ly_do"], [(d["ma"], d["sl"], bool(d["nhac"])) for d in m["dong"]]), (o.kho, LY, [(o.cot, 1000.0, False), ("", None, True)]))
		dung("có ở danh sách và Việc cần làm", g in [x["ten"] for x in G._cho(o.giay)["ds"]] and g in [x["ma"] for x in G.viec(o.giay)])
		p = o.huy(1000, giay=g, anh="")["name"]
		la("đã ghi, trừ một lần", (frappe.db.get_value(G.DT, g, ["trang_thai", "phieu"]), o.ton()[0]), ((T.DA_GHI, p), 9400.0))
		f = frappe.get_all("File", filters={"attached_to_doctype": "Stock Entry", "attached_to_name": p}, fields=["name", "file_url", "is_private"])
		_DA_TAO.extend(("File", x.name) for x in f)
		la("ảnh giấy thành ảnh chứng minh, riêng tư", ([x.file_url for x in f], [x.is_private for x in f]), ([frappe.db.get_value("Stock Entry", p, "vgb_anh_xuat")], [1]))
		dung("người thứ hai ghi cùng giấy bị chặn", "đã có người ghi" in str(_la("Administrator", lambda: o.huy(1000, giay=g, anh=""))))
		la("không trừ lần hai", o.ton()[0], 9400.0)
		lap = o.gui(to)[0]
		la("chụp lại tờ đã ghi thì nhắc trùng", [x["lap"] for x in G._cho(o.giay)["ds"] if x["ten"] == lap], [1])
		G.bo(lap, "gửi trùng")
		dung("giấy đã bỏ không ghi được", "đã bỏ" in str(_la("Administrator", lambda: o.huy(1000, giay=lap, anh=""))))
		frappe.get_doc("Stock Entry", p).cancel()
		la("huỷ phiếu: tồn về, giấy mở lại, nêu phiếu cũ", (o.ton()[0], [x["phieu_cu"] for x in G._cho(o.giay)["ds"] if x["ten"] == g]), (10000.0, [p]))
		hai = o.gui(dict(to, dong=[to["dong"][0], dict(to["dong"][0], ly_do="hết hạn")]))
		la("hai lý do thành hai giấy, mỗi giấy có ảnh riêng", sorted((frappe.db.get_value(G.DT, x, "ly_do"), len(G._json(frappe.db.get_value(G.DT, x, "anh")))) for x in hai), sorted([(LY, 1), (T.HET_HAN, 1)]))


@ca("v1423 thật: giấy chỉ ghi nhận tiền, không trừ kho, mà bếp chụp lại thì vẫn nhắc có thể gửi trùng")
def _giay_ghi_nhan_trung():
	with _canh(bot=0, sua=0, bo=0) as o:
		to = {"ngay": "", "dong": [{"ten": frappe.db.get_value("Item", o.cot, "item_name"), "so": "1.000", "dvt": "g", "ly_do": "dính mạt sắt", "chac": True}]}
		g = o.gui(to)[0]
		r = o.huy(1000, giay=g, anh="")
		la("giấy thành ghi nhận", (r["ghi_nhan"], frappe.db.get_value(G.DT, g, "trang_thai")), (g, T.KHONG_TRU))
		lap = o.gui(to)[0]
		la("chụp lại thì nhắc", [x["lap"] for x in G._cho(o.giay)["ds"] if x["ten"] == lap], [1])


@ca("v1423 thật: máy đọc hỏng ba lần thì hiện giấy chưa đọc được; dọn giấy cũ không đụng giấy còn chờ và mẻ chỉ ghi nhận; người không có quyền kho bị chặn")
def _hong_don():
	with _canh() as o:
		with patch.object(G, "_goi_ai", side_effect=RuntimeError("Máy chưa đọc được giấy này.")):
			lo = o.gui({})[0]
			G.doc_cho([lo]), G.doc_cho([lo])
		la("dừng ở ba lần, hiện ở màn", (frappe.db.get_value(G.DT, lo, "trang_thai"), lo in [x["ten"] for x in G._cho(o.giay)["hong"]]), (T.HONG, True))
		cho = o.gui({"dong": [{"ten": "abc", "so": "1"}]})[0]
		gn = G.ghi_khong_tru(None, o.kho, LY, [{"ma": o.bot, "tien": 1}])
		_DA_TAO.append((G.DT, gn))
		for x in (lo, cho, gn):
			frappe.db.sql("update `tab%s` set modified=%%s where name=%%s" % G.DT, (add_days(now_datetime(), -20), x))
		G.don_cu([lo, cho, gn])
		la("chỉ giấy hỏng cũ bị dọn", [bool(frappe.db.exists(G.DT, x)) for x in (lo, cho, gn)], [False, True, True])
	khach = _nguoi("sales1411", ["Sales User"])
	for nhan, ham in (("danh sách", G.cho), ("mở giấy", lambda: G.mo(cho)), ("ảnh", lambda: G.anh(cho, 1)), ("bỏ", lambda: G.bo(cho, "x")), ("xem trước", lambda: xuat_kho.xem_xuat_huy("K", "[]"))):
		dung("Sales không mở được " + nhan, str(_la(khach, ham)).startswith("CHẶN"))


# Cài đặt kho là bản riêng của ca: bản thật không bị đọc hay ghi.
nen.cai_dat_rieng_cho_tep(__name__, "Stock Settings", "Vagabond Settings")

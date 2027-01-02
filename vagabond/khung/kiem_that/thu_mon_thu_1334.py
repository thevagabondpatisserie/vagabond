# -*- coding: utf-8 -*-
"""Bench v1343: giấy thử món của R&D thành lần thử và phiếu xuất kho NHÁP, chạy THẬT trên Frappe và MariaDB.

Hỏi điều bản giả không trả lời được: bảng mới lưu được không, ERPNext có nhận phiếu xuất máy soạn không, quản lý kho ghi sổ thì sổ kho và
sổ cái có đúng số trên giấy không, bếp chụp lại tờ cũ thì có ra phiếu thứ hai không, kho đã sửa số thì máy có ghi đè không, ai bị chặn.
Kho, nguyên liệu, món, người, ảnh đều do ca tạo; máy đọc ảnh là giả; ca chỉ đọc lô ảnh của chính nó."""

import contextlib
import io
from unittest.mock import patch

import frappe
from frappe.utils import flt, now_datetime

from vagabond import chung_tu, de_xuat_cong_thuc as dx, thu_mon as M, thu_mon_thuan as T, xuat_kho, xuat_noi_bo
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, chu_thu, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_giay_bep_so_banh_1249 import _la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _gl, _so, _tk, _tt_bep
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _kho, _luu, _nhap, _ton

LAN, ANH = M.DT, M.DT_ANH


class _Canh:
	def __init__(self):
		frappe.db.set_single_value("Stock Settings", "allow_negative_stock", 0)
		frappe.clear_document_cache("Stock Settings")
		self.ct = cong_ty()
		self.kho = _kho(self.ct, "LAB")
		_tk(self.ct, "6278", "Chi phí khác bằng tiền", "Expense")
		_tt_bep(self.ct, "Sonneto Lab")
		if not frappe.db.exists("Item Group", dx.NHOM_NL_CONG_THUC[0]):
			_luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": dx.NHOM_NL_CONG_THUC[0], "is_group": 0,
				"parent_item_group": frappe.db.get_value("Item Group", {"is_group": 1}, "name")}))
		self.a, self.b = self.nl("KT1334-A-"), self.nl("KT1334-B-")
		_nhap(self.ct, self.a, self.kho, 1000)
		_nhap(self.ct, self.b, self.kho, 1000)
		self.ten = "Tart %s %s" % (chu_thu(), chu_thu())
		self.tra = {}

	def nl(self, dau):
		# Nhóm có thật của luật công thức, để cửa xác nhận dòng nhận mã.
		return _luu(frappe.get_doc({"doctype": "Item", "item_code": dau + chu_thu().upper(), "item_name": "Bột %s" % chu_thu(), "item_group": dx.NHOM_NL_CONG_THUC[0],
			"stock_uom": "Gram", "is_stock_item": 1, "is_purchase_item": 1, "include_item_in_manufacturing": 1})).name

	def ten_nl(self, ma):
		return frappe.db.get_value("Item", ma, "item_name")

	def gui(self, *mon):
		"""Bếp gửi một ảnh, máy đọc ra các món này."""
		from PIL import Image

		b = io.BytesIO()
		Image.effect_noise((200, 150), 40).convert("RGB").save(b, "JPEG")
		self.tra = {"mon": [dict({"anh": [1], "thu": True, "lay_o": ["Lab"]}, **m) for m in mon]}
		lo = M.nhan_anh([(b.getvalue(), "image/jpeg", "giay:" + frappe.generate_hash(length=16))], now_datetime())
		_DA_TAO.append((ANH, lo))
		for f in frappe.get_all("File", filters={"attached_to_name": lo}, pluck="name"):
			_DA_TAO.append(("File", f))
		M.doc_cho([lo])
		self.ghi_nho()
		return lo

	def ghi_nho(self):
		"""Bản ghi máy vừa sinh cho món của ca, để khung dọn và soát."""
		for m in frappe.get_all(M.DT_MON, filters={"ten_mon": ["like", self.ten + "%"]}, pluck="name"):
			if (M.DT_MON, m) not in _DA_TAO:
				_DA_TAO.append((M.DT_MON, m))
		for r in self.lan():
			for dt, n in [(LAN, r.name)] + [("Stock Entry", p) for p in M._json(r.phieu, {})]:
				if (dt, n) not in _DA_TAO:
					_DA_TAO.append((dt, n))

	def lan(self):
		mon = frappe.get_all(M.DT_MON, filters={"ten_mon": ["like", self.ten + "%"]}, pluck="name")
		return frappe.get_all(LAN, filters={"mon": ["in", mon or [""]]}, fields=["name", "mon", "lan", "trang_thai", "phieu", "dong", "lech", "loi_phieu", "vi_sao"],
			order_by="lan asc", limit_page_length=0)

	def phieu(self, lan):
		return [p for p in M._json(frappe.db.get_value(LAN, lan, "phieu"), {})]


@contextlib.contextmanager
def _canh():
	o = _Canh()
	with patch.object(M, "_goi_ai", lambda anh: o.tra), patch.object(M, "_het_luot", lambda: False), patch.object(M, "KHO_LAB", o.kho), \
			patch.object(M, "ten_dang_thu", lambda: frappe.get_all(M.DT_MON, filters={"ten_mon": ["like", o.ten + "%"]}, pluck="ten_mon")), patch.object(frappe.db, "commit", lambda *a, **k: None), \
			patch.object(frappe.db, "rollback", lambda *a, **k: None), patch.object(xuat_kho, "_duoc_xuat", lambda: True), patch.object(xuat_kho, "duoc_duyet", lambda: True):
		yield o


def _d(ten, so, chac=True):
	return {"ten": ten, "so": so, "dvt": "g", "chac": chac}


def _sl(p):
	return {d.item_code: flt(d.qty) for d in frappe.get_doc("Stock Entry", p).items}


@ca("v1343 thật: giấy thử thành một lần thử và một phiếu xuất nháp; chụp lại không ra phiếu thứ hai; kho ghi sổ thì trừ đúng số, Nợ chi phí / Có kho bằng nhau")
def _tron():
	with _canh() as o:
		a, b = o.ten_nl(o.a), o.ten_nl(o.b)
		to1 = {"ten": o.ten, "dong": [_d(a, "120"), _d(b, "1.500")], "nem": {"ngot": "Hơi ngọt"}, "chot": "Sửa tiếp"}
		lo = o.gui(to1)
		la("ảnh đã đọc", frappe.db.get_value(ANH, lo, "trang_thai"), T.ANH_XONG)
		ds = o.lan()
		la("một món, lần 1, không báo lỗi", [(r.lan, r.trang_thai, r.loi_phieu or "") for r in ds], [(1, T.DA_DOC, "")])
		if len(ds) != 1:
			return
		lan = ds[0].name
		la("lọc nhiều trạng thái và loại trừ", [[x["name"] for x in M.ds_mon(o.ten, trang_thai=v)["ds"]] for v in ("dat|bo", "dat|dang_thu", "!dang_thu")], [[], [ds[0].mon], []])
		dung("mã tờ đúng khuôn máy nhận", bool(T.RE_MA_TO.match(lan)))
		p = o.phieu(lan)
		la("một phiếu", len(p), 1)
		if not p:
			return
		se = frappe.get_doc("Stock Entry", p[0])
		la("nháp, mẫu thử, đúng kho, chưa có dòng chưa chắc", (se.docstatus, se.purpose, se.vgb_muc_dich_xuat, se.from_warehouse, _sl(se.name)),
			(0, "Material Issue", "rnd", o.kho, {o.a: 120.0}))
		la("nháp chưa trừ kho", _ton(o.a, o.kho), 1000.0)

		r = M.xac_dong(lan, 1, "1.500", ma=o.b, sl="150")
		la("người xác nhận rồi vào đúng phiếu đó", (_sl(p[0]), [x["ten"] for x in r["phieu"]]), ({o.a: 120.0, o.b: 150.0}, p))

		# Phiếu thử đã ghi sổ và phiếu mục đích khác, lập sau, không được đẩy phiếu thử còn chờ ra khỏi danh sách.
		da_ghi, khac = frappe.copy_doc(se), frappe.copy_doc(se)
		_luu(da_ghi).submit()
		khac.vgb_muc_dich_xuat = "marketing"
		_luu(khac)
		la("danh sách một dòng vẫn ra phiếu thử còn chờ", [x.name for x in xuat_noi_bo.ds_phieu(1, "rnd")], p)
		la("không lọc thì phiếu lập sau cùng đứng đầu", [x.name for x in xuat_noi_bo.ds_phieu(1)], [khac.name])
		da_ghi.reload()
		da_ghi.cancel()

		o.gui(dict(to1, ma_to=lan, dong=[_d(a, "110"), _d(b, "1.500")]))
		la("chụp lại cùng tờ: vẫn một lần, một phiếu, số mới", (len(o.lan()), o.phieu(lan), _sl(p[0])), (1, p, {o.a: 110.0, o.b: 150.0}))
		for so, ten in ((120, "giấy trùng số kho vừa sửa"), (130, "giấy đổi nữa")):
			nhap = frappe.get_doc("Stock Entry", p[0])
			next(x for x in nhap.items if x.item_code == o.a).qty = 120
			nhap.save(ignore_permissions=True)
			o.gui(dict(to1, ma_to=lan, dong=[_d(a, str(so)), _d(b, "150")]))
			la("kho sửa tay trên nháp, %s: giữ số của kho" % ten, _sl(p[0]), {o.a: 120.0, o.b: 150.0})
		nhap = frappe.get_doc("Stock Entry", p[0])
		next(x for x in nhap.items if x.item_code == o.a).qty = 110
		nhap.save(ignore_permissions=True)
		o.gui(dict(to1, ma_to=lan, dong=[_d(a, "110"), _d(b, "150")]))

		o.gui(to1)
		la("gửi lại mà không có mã, cùng ngày: để người xem, không tự thành lần 2, không ra phiếu", [(x.trang_thai, x.lan or 0, len(M._json(x.phieu, {}))) for x in o.lan() if x.name != lan],
			[(T.CHO_XEM, 0, 0)])

		xuat_noi_bo.ghi_so(p[0])
		se.reload()
		la("ghi sổ, trừ đúng số trên giấy", (se.docstatus, _ton(o.a, o.kho), _ton(o.b, o.kho)), (1, 890.0, 850.0))
		tien = round(-sum(x.stock_value_difference for x in frappe.get_all("Stock Ledger Entry", filters={"voucher_no": se.name, "is_cancelled": 0}, fields=["stock_value_difference"])), 2)
		la("giá trị xuất theo giá nhập 5.000", tien, 260 * 5000)
		gl = _gl("Stock Entry", se.name)
		la("Nợ tài khoản mẫu thử đúng giá trị xuất", _so(gl, se.items[0].expense_account), tien)
		dung("tài khoản 6278", str(frappe.db.get_value("Account", se.items[0].expense_account, "account_number")).startswith("627"))
		la("Có tài khoản kho đúng giá trị xuất", _so(gl, frappe.db.get_value("Warehouse", o.kho, "account")), -tien)
		dung("chi phí của Sonneto Lab", str(se.items[0].cost_center).startswith("Sonneto Lab"))

		o.gui(dict(to1, ma_to=lan, dong=[_d(a, "300"), _d(b, "150")]))
		la("đã ghi sổ mà gửi lại số khác: không đổi phiếu, không ra phiếu mới, có nêu ra", (_sl(p[0]), o.phieu(lan), "300" in (frappe.db.get_value(LAN, lan, "lech") or "")),
			({o.a: 110.0, o.b: 150.0}, p, True))
		dung("đã ghi sổ thì không bỏ tờ được", str(_la("Administrator", lambda: M.bo_to(lan))).startswith("CHẶN"))
		la("và không sửa dòng được", str(_la("Administrator", lambda: M.xac_dong(lan, 0, "120", ma=o.a, sl="5"))).startswith("CHẶN"), True)


@ca("v1343 thật: kho sửa số trên nháp thì giữ số của kho; kho bỏ phiếu thì máy không tự soạn lại; bỏ tờ thì nháp bỏ theo; in tờ lần 2 có số lần 1")
def _kho_sua():
	with _canh() as o:
		a, b = o.ten_nl(o.a), o.ten_nl(o.b)
		o.gui({"ten": o.ten, "dong": [_d(a, "120"), _d(b, "50")]})
		lan = o.lan()[0]
		p = o.phieu(lan.name)
		se = frappe.get_doc("Stock Entry", p[0])
		next(d for d in se.items if d.item_code == o.a).qty = 100
		se.save(ignore_permissions=True)
		o.gui({"ten": o.ten, "ma_to": lan.name, "dong": [_d(a, "130"), _d(b, "60")]})
		la("dòng kho đã sửa giữ nguyên, dòng kia theo giấy", _sl(p[0]), {o.a: 100.0, o.b: 60.0})
		dung("nêu ra chỗ giữ", "kho đã sửa" in (frappe.db.get_value(LAN, lan.name, "lech") or ""))

		to2 = M.in_to(lan.mon)
		o.ghi_nho()
		la("tờ lần 2", to2["lan"], 2)
		dung("in số lần 1 ở cột Lần trước", "130 g</td><td class='cc'></td>" in to2["html"])
		la("in lại đúng tờ đó, không nhảy số", (M.in_to(lan.mon, to2["ten"])["lan"], len(o.lan())), (2, 2))
		o.gui({"ten": "", "ma_to": to2["ten"], "dong": [_d(a, "90")]})
		la("giấy về đúng tờ 2, ra phiếu riêng", ([x.trang_thai for x in o.lan()], [_sl(x) for x in o.phieu(to2["ten"])]), ([T.DA_DOC] * 2, [{o.a: 90.0}]))

		chung_tu.danh_dau_huy(frappe.get_doc("Stock Entry", p[0]), "ca kiểm bỏ phiếu")
		o.gui({"ten": o.ten, "ma_to": lan.name, "dong": [_d(a, "140"), _d(b, "70")]})
		la("kho bỏ phiếu rồi: gửi lại giấy không ra phiếu mới", o.phieu(lan.name), p)
		M.soan_lai(lan.name)
		o.ghi_nho()
		la("người bấm Soạn lại thì có một phiếu mới", (len(o.phieu(lan.name)), _sl(o.phieu(lan.name)[-1])), (2, {o.a: 140.0, o.b: 70.0}))
		cuoi = o.phieu(lan.name)[-1]
		M.bo_to(lan.name)
		la("bỏ tờ: nháp bỏ theo, tờ còn để tra", (frappe.db.get_value("Stock Entry", cuoi, "vgb_huy"), frappe.db.get_value(LAN, lan.name, "trang_thai")), (1, T.DA_BO))


@ca("v1410 thật: lần thử chốt Đạt thì in được phiếu mẻ lớn; giấy bếp gửi về vào đúng phiếu, không ra phiếu xuất, không đổi số lần thử; người chọn kho mới có phiếu")
def _me_lon():
	with _canh() as o:
		a, b = o.ten_nl(o.a), o.ten_nl(o.b)
		to1 = {"ten": o.ten, "dong": [_d(a, "120"), _d(b, "50")], "chot": "Sửa tiếp", "ra_duoc": "6 cái", "lay_o": []}
		o.gui(to1)
		thu = o.lan()[0]
		dung("chưa chốt Đạt thì không in được", str(_la("Administrator", lambda: M.in_me_lon(thu.mon, 5))).startswith("CHẶN"))
		la("và không để lại phiếu rỗng", len(o.lan()), 1)
		o.gui(dict(to1, ma_to=thu.name, chot="Đạt"))
		r = M.in_me_lon(thu.mon, 5)
		o.ghi_nho()
		la("mẻ lớn 1, số đã nhân", (r["lan"], "<b>600 g</b>" in r["html"], "<b>250 g</b>" in r["html"]), (1, True, True))
		la("in lại ra đúng tờ cũ", (M.in_me_lon(thu.mon, in_lai=r["ten"])["html"] == r["html"], len(o.lan())), (True, 2))
		dung("cửa in tờ thử không nhận mã mẻ lớn", str(_la("Administrator", lambda: M.in_to(thu.mon, r["ten"]))).startswith("CHẶN"))
		o.gui({"ten": o.ten, "ma_to": r["ten"], "dong": [_d(a, "500"), _d(b, "251")], "ra_duoc": "29 cái", "chot": "Sửa tiếp", "lay_o": ["Lab"]})
		x = M.cac_lan(thu.mon)
		la("giấy vào đúng mẻ lớn, lần thử vẫn một", ([(m["lan"], m["nhan"], m["ra_duoc"]) for m in x["me_lon"]], len(x["ds"]), x["ket_luan"], x["me_cho"]), ([(1, 5.0, "29 cái")], 1, "dat", []))
		la("không tự ra phiếu xuất", o.phieu(r["ten"]), [])
		r2 = M.in_me_lon(thu.mon, 10)
		o.ghi_nho()
		la("mẻ sau theo chỗ bếp đã chỉnh", (r2["lan"], "<b>1.000 g</b>" in r2["html"], "<b>500 g</b>" in r2["html"]), (2, True, True))
		la("tờ thử kế tiếp vẫn là lần 2, in số lần thử 1", (lambda t: (t["lan"], "120 g</td>" in t["html"]))(M.in_to(thu.mon)), (2, True))
		o.ghi_nho()
		M.chon_kho(r["ten"], o.kho)
		o.ghi_nho()
		la("người chọn kho thì có một phiếu nháp đúng số", [_sl(p) for p in o.phieu(r["ten"])], [{o.a: 500.0, o.b: 251.0}])
		o.gui(dict(to1, ma_to=M.cac_lan(thu.mon)["to_cho"][0]["ten"], chot="Đạt"))
		la("R&D chốt công thức mới: phiếu chờ của công thức cũ có ghi là cũ", [(x["lan"], x["cu"]) for x in M.cac_lan(thu.mon)["me_cho"]], [(2, 1)])
		truoc = (len(M.cac_lan(thu.mon)["ds"]), M.in_me_lon(thu.mon, 5)["html"].count("<b>600 g</b>"))
		o.ghi_nho()
		o.gui({"ten": o.ten, "me_lon": True, "dong": [_d(a, "600"), _d(b, "250")], "ngay": "", "chot": "Đạt"})
		cho = [x for x in M.cho_xem()["to"] if x["ten_giay"] == o.ten and x["me_lon"]]
		la("phiếu mẻ lớn bị che mã nằm ở Chờ xem lại, số lần thử và số cần cân giữ nguyên", (len(cho), len(M.cac_lan(thu.mon)["ds"]), M.in_me_lon(thu.mon, 5)["html"].count("<b>600 g</b>")), (1,) + truoc)
		o.ghi_nho()
		dung("và không in lại được nữa", str(_la("Administrator", lambda: M.in_me_lon(thu.mon, in_lai=r2["ten"]))).startswith("CHẶN"))


@ca("v1343 thật: tờ chưa rõ món xếp tay được; máy đọc hỏng ba lần thì hiện ở Tờ chờ xem lại; hỏng phiếu thì lần thử vẫn còn")
def _cho_xem():
	with _canh() as o:
		a = o.ten_nl(o.a)
		lo = o.gui({"ten": "", "dong": [_d(a, "20")]})
		to = frappe.get_all(LAN, filters={"trang_thai": T.CHO_XEM, "anh": ["like", "%%%s%%" % frappe.db.get_value("File", {"attached_to_name": lo}, "name")]}, pluck="name")
		la("một tờ chờ xem, chưa có phiếu", (len(to), o.phieu(to[0]) if to else None), (1, []))
		_DA_TAO.extend((LAN, t) for t in to)
		r = M.xep_to(to[0], ten_moi=o.ten)
		o.ghi_nho()
		la("xếp vào món mới: lần 1, có phiếu", (r["ten"], [(x.lan, len(M._json(x.phieu, {}))) for x in o.lan()]), (to[0], [(1, 1)]))
		with patch.object(M, "_goi_ai", side_effect=RuntimeError("Máy chưa đọc được giấy này.")):
			lo = o.gui({"ten": "x"})
			la("hỏng lần đầu thì còn chờ đọc lại", frappe.db.get_value(ANH, lo, "trang_thai"), T.ANH_CHO)
			M.doc_cho([lo]), M.doc_cho([lo])
			la("ba lần thì dừng", frappe.db.get_value(ANH, lo, "trang_thai"), T.ANH_HONG)
			dung("hiện ở Tờ chờ xem lại", lo in [x["ten"] for x in M.cho_xem()["anh"]])
		with patch.object(xuat_noi_bo, "dung_nhap", side_effect=frappe.ValidationError("Kho giả đang khoá")):
			khac = "Flan %s %s" % (chu_thu(), chu_thu())
			o.gui({"ten": khac, "dong": [_d(a, "20")]})
		x = frappe.get_all(LAN, filters={"ten_giay": khac}, fields=["name", "mon", "trang_thai", "loi_phieu", "phieu"])
		_DA_TAO.extend([(LAN, y.name) for y in x] + [(M.DT_MON, y.mon) for y in x])
		la("lần thử vẫn còn, nói rõ chưa soạn được phiếu", [(y.trang_thai, y.phieu or "{}", "Kho giả đang khoá" in (y.loi_phieu or "")) for y in x], [(T.DA_DOC, "{}", True)])


@ca("v1343 thật: bếp xem được mà không sửa, không thấy tiền; Sales không mở được; ảnh giấy là tệp riêng tư")
def _quyen():
	bep, sales, ktt = _nguoi("bep1334", ["Bếp phó", "Stock User"]), _nguoi("sales1334", ["Sales User"]), _nguoi("gd1334", ["Giám đốc"])
	with _canh() as o:
		lo = o.gui({"ten": o.ten, "dong": [_d(o.ten_nl(o.a), "20")]})
		lan = o.lan()[0]
		with patch.object(xuat_kho, "duoc_duyet", lambda: False):
			r = _la(bep, lambda: M.mot_lan(lan.name))
			dung("bếp xem được", isinstance(r, dict))
			if isinstance(r, dict):
				la("không có tiền", ("tien" in r, r["xem_gia"]), (False, False))
			r = _la(bep, lambda: M.cac_lan(lan.mon))
			dung("danh sách lần thử cũng không có tiền", isinstance(r, dict) and "tien" not in r["ds"][0])
			for nhan, ham in (("danh sách", lambda: M.ds_mon()), ("một lần", lambda: M.mot_lan(lan.name)), ("ảnh", lambda: M.anh(lan.name, 1)), ("in", lambda: M.in_to(lan.mon))):
				dung("Sales không mở được " + nhan, str(_la(sales, ham)).startswith("CHẶN"))
			dung("Sales không mở thẳng bản ghi", not _la(sales, lambda: frappe.get_doc(LAN, lan.name).has_permission("read")))
			r = _la(ktt, lambda: M.mot_lan(lan.name))
			la("giám đốc thấy tiền theo giá kho", isinstance(r, dict) and "tien" in r, True)
		la("ảnh riêng tư", frappe.get_all("File", filters={"attached_to_name": lo}, pluck="is_private"), [1])


# Cài đặt kho và Cài đặt của tiệm là bản riêng của ca: bản thật không bị đọc hay ghi, khung so lại tabSingles sau từng ca.
nen.cai_dat_rieng_cho_tep(__name__, "Stock Settings", "Vagabond Settings")

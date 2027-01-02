# -*- coding: utf-8 -*-
"""v1042: app chạy được trên cả bản nền đang dùng lẫn bản Frappe, ERPNext mới.

Chạy thử bản nền mới ngày 25/12/2026 thấy ba chỗ hỏng:
- Frappe mới lọc thẻ HTML cả trong ô chứa JSON: mẫu tin Zalo mất "<ten_khach>".
- ERPNext mới tự điền ngày sản xuất là hôm nay rồi chặn nhận hàng quá hạn.
- ERPNext mới chặn Hoàn tất bằng mã thay thế khi lệnh chưa bật cho phép thay.
"""

import ast
import glob
import json
import os
from types import SimpleNamespace
from unittest.mock import patch

from vagabond import lo_hang as lh
from vagabond import lo_het_han as lhh
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KIEU_CHU = ("Data", "Small Text", "Text", "Long Text")

# Ô JSON mà phép quét mã không tự nối được với DocType (tên DocType nằm ở tệp khác).
O_THEM = (
	("Kiem Banh Dong", "kiem_dem_ghi"), ("Vagabond But Toan Tu Lap", "quyet_dinh"),
	("Vagabond Cai Dat Hop Thu", "form_khach"), ("Vagabond Cai Dat Nhan Su", "cong_viec"),
	("Vagabond Cai Dat Nhan Su", "muc_ho_so"), ("Vagabond Co Hoi", "nhat_ky"),
	("Vagabond De Xuat Cong Thuc", "anh_so"),
	("Vagabond Doi Chieu NCC", "ban_chup"), ("Vagabond Grab QC Nhap", "noi_dung"),
	("Vagabond Hoi Thoai", "goi_y"), ("Vagabond Hoi Thoai", "tl_trang_thai"),
	("Vagabond Ke Hoach MKT", "nhat_ky"), ("Vagabond So Don", "du_lieu"),
)
# Trường gắn thêm vào DocType của ERPNext: tệp khai và tên trường.
O_GAN_THEM = (
	("banh_si.py", "vgb_si_du_lieu"), ("coc_app.py", "vgb_lan_can_coc"), ("don_ve_erp.py", "vgb_don_dat"),
	("don_ve_erp.py", "vgb_ycsx_phan"), ("tam_ung_app.py", "vgb_nguon_ung"), ("thanh_toan_web.py", "vgb_tt_ma_gd"),
	("thiet_ke_rieng.py", "vgb_tkr_du_lieu"), ("uu_dai_ban.py", "vgb_ud_ban"),
)


def _co_json(nut):
	return any(isinstance(x, ast.Call) and ast.unparse(x.func).split(".")[-1] in ("dumps", "as_json") for x in ast.walk(nut))


def _o_ghi_json(ma_nguon):
	"""Tên các ô được gán thẳng một chuỗi JSON trong một tệp. THUẦN."""
	ra = set()
	for n in ast.walk(ast.parse(ma_nguon)):
		if isinstance(n, ast.Assign) and _co_json(n.value):
			for t in n.targets:
				if isinstance(t, ast.Attribute):
					ra.add(t.attr)
				elif isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant):
					ra.add(t.slice.value)
		elif isinstance(n, ast.Dict):
			ra |= {k.value for k, v in zip(n.keys, n.values) if isinstance(k, ast.Constant) and _co_json(v)}
		elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("set", "db_set", "set_value"):
			ra |= {a.value for a, b in zip(n.args, n.args[1:]) if isinstance(a, ast.Constant) and _co_json(b)}
	return ra


def _cac_o():
	ra = {}
	for p in glob.glob(os.path.join(GOI, "vagabond", "doctype", "*", "*.json")):
		with open(p, encoding="utf-8") as f:
			d = json.load(f)
		if isinstance(d, dict) and d.get("doctype") == "DocType":
			ra[d["name"]] = {x["fieldname"]: x for x in d.get("fields") or [] if x.get("fieldname")}
	return ra


@ca("v1042 mọi ô app lưu JSON đều tắt bộ lọc HTML, để chữ trong dấu < > không bị nền mới xoá")
def _o_json():
	cac_o, thieu, da_quet = _cac_o(), [], 0
	can = set(O_THEM)
	for p in glob.glob(os.path.join(GOI, "**", "*.py"), recursive=True):
		if os.sep + "khung" + os.sep in p:
			continue
		with open(p, encoding="utf-8") as f:
			ma = f.read()
		if "dumps" not in ma and "as_json" not in ma:
			continue
		ten_o = _o_ghi_json(ma)
		can |= {(dt, o) for dt, ds in cac_o.items() if dt in ma for o in ten_o if o in ds}
	for dt, o in sorted(can, key=str):
		x = cac_o[dt][o]
		if x["fieldtype"] not in KIEU_CHU:
			continue
		da_quet += 1
		if not x.get("ignore_xss_filter"):
			thieu.append("%s.%s" % (dt, o))
	dung("quét thấy đủ ô JSON", da_quet >= 70)
	la("ô JSON chưa đặt ignore_xss_filter", thieu, [])


@ca("v1042 phép quét ô JSON bắt được gán ô, khoá dict và set_value")
def _phep_quet():
	la("ba cách ghi", _o_ghi_json("d.a = json.dumps(x)\nm = {'b': json.dumps(y), 'k': 1}\nf.set_value('T', n, 'c', frappe.as_json(z))\nd.e = 'chu'"),
		{"a", "b", "c"})


@ca("v1042 trường JSON gắn thêm vào phiếu ERPNext cũng tắt bộ lọc HTML")
def _o_gan_them():
	for tep, ten in O_GAN_THEM:
		with open(os.path.join(GOI, tep), encoding="utf-8") as f:
			cay = ast.parse(f.read())
		thay = []
		for n in ast.walk(cay):
			if isinstance(n, ast.Dict):
				o = {k.value: v.value for k, v in zip(n.keys, n.values) if isinstance(k, ast.Constant) and isinstance(v, ast.Constant)}
			elif isinstance(n, ast.Call):
				o = {k.arg: k.value.value for k in n.keywords if isinstance(k.value, ast.Constant)}
			else:
				continue
			if o.get("fieldname") == ten:
				thay.append(o.get("ignore_xss_filter"))
		la("%s %s" % (tep, ten), thay, [1])


# ------------------------------------------------------------- ngày sản xuất của lô

def _lo(moi=True, han=None, nsx=None, nhan=False):
	"""Lô giả có đúng hai phép của ERPNext mới: tự điền ngày sản xuất, rồi so hạn dùng."""
	class Lo:
		name, item = "LO", "BOT"

		def is_new(self):
			return moi

		def set_expiry_date(self):
			pass

		def set_manufacturing_date(self):
			self.manufacturing_date = self.manufacturing_date or "2026-12-25"

		def kiem(self):
			self.set_manufacturing_date()
			if self.manufacturing_date and self.expiry_date and self.expiry_date < self.manufacturing_date:
				raise ValueError("Expiry Date must be after Manufacturing Date")

	b = Lo()
	b.expiry_date, b.manufacturing_date, b.flags = han, nsx, ({"vgb_hsd_thuc_te": True} if nhan else {})
	return b


@ca("v1042 nhận hàng quá hạn trên nền mới: lô vẫn tạo, không ghi ngày sản xuất máy đoán")
def _nhan_qua_han():
	for ten, b in (("theo nhãn", _lo(han="2026-12-20", nhan=True)), ("cửa khác", _lo(han="2026-12-20")),
			("lô đã lưu", _lo(moi=False, han="2026-12-20"))):
		lhh.mo_han_lo(b)
		b.kiem()
		la(ten + ": không bịa ngày sản xuất", b.manufacturing_date, None)
	for ten, b in (("nhãn còn hạn", _lo(han="2027-06-01", nhan=True)), ("lô đã lưu còn hạn", _lo(moi=False, han="2027-06-01"))):
		lhh.mo_han_lo(b)
		b.kiem()
		la(ten + ": cũng không bịa ngày sản xuất", b.manufacturing_date, None)


@ca("v1042 lô mới còn hạn giữ ngày ERPNext điền; ngày sản xuất người nhập sai vẫn bị chặn")
def _giu_kiem_goc():
	b = _lo(han="2027-01-10")
	lhh.mo_han_lo(b)
	b.kiem()
	la("ngày ERPNext điền", b.manufacturing_date, "2026-12-25")
	b = _lo(han="2026-12-20", nsx="2026-12-24", nhan=True)
	lhh.mo_han_lo(b)
	try:
		b.kiem()
	except ValueError:
		pass
	else:
		dung("ngày người nhập sai phải bị chặn", False)


@ca("v1042 ERPNext chưa có phép tự điền ngày sản xuất thì không thêm phép đó vào")
def _nen_cu():
	class Lo:
		def set_expiry_date(self):
			pass
	lhh.mo_han_lo(Lo())
	dung("không thêm", not hasattr(Lo, "set_manufacturing_date"))


# ------------------------------------------------------------- mã thay thế

class _PhieuMoi(SimpleNamespace):
	def validate_alternative_items(self):
		pass


def _phieu(lop=_PhieuMoi, purpose="Manufacture", dong=(("GOC", "THAY"),), **kw):
	return lop(purpose=purpose, work_order="LSX-1", docstatus=0,
		items=[{"original_item": g, "item_code": m} for g, m in dong], **kw)


def _chay(phieu, da_bat=0):
	ghi = []
	with patch.object(lh, "_cac_ma_thay_the", lambda ma: {"GOC": ["THAY"]}.get(ma, [])), \
			patch.object(lh.frappe.db, "get_value", lambda *a, **k: da_bat, create=True), \
			patch.object(lh.frappe.db, "set_value", lambda *a, **k: ghi.append((a, k)), create=True):
		lh.mo_lenh_cho_thay(phieu)
	return ghi


@ca("v1042 Hoàn tất bằng mã thay đã khai: máy bật cho phép thay trên đúng lệnh đó")
def _mo_lenh():
	la("bật một lần", _chay(_phieu()),
		[(("Work Order", "LSX-1", "allow_alternative_item", 1), {"update_modified": False})])
	la("dòng ghi mã gốc trùng chính nó không cản", len(_chay(_phieu(dong=(("GOC", "THAY"), ("GOC", "GOC"))))), 1)
	la("đã bật thì không ghi lại", _chay(_phieu(), da_bat=1), [])


@ca("v1042 cặp chưa khai, phiếu không phải sản xuất, phiếu không thay mã, nền cũ: không đụng lệnh")
def _khong_mo():
	la("cặp chưa khai", _chay(_phieu(dong=(("GOC", "LA"),))), [])
	la("lẫn một cặp chưa khai", _chay(_phieu(dong=(("GOC", "THAY"), ("GOC", "LA")))), [])
	la("không phải sản xuất", _chay(_phieu(purpose="Material Transfer")), [])
	la("không thay mã", _chay(_phieu(dong=((None, "GOC"), ("GOC", "GOC")))), [])
	la("nền cũ", _chay(_phieu(lop=SimpleNamespace)), [])
	p = _phieu()
	p.docstatus = 2
	la("phiếu đã huỷ", _chay(p), [])


# ------------------------------------------------------------- kho mặc định chung (v1400)

@ca("v1400 kho mặc định chung: nền mới đọc ở Công ty, nền đang dùng đọc ở cài đặt Kho, không hỏi ô đã bị xoá")
def _kho_mac_dinh():
	from types import SimpleNamespace as N

	from vagabond import lib

	def chay(co_o, cty="CT"):
		hoi = []

		def don(dt, o):
			hoi.append(dt)
			if dt not in co_o:
				raise ValueError("Field %s does not exist on %s" % (o, dt))
			return "KHO-CAI-DAT"
		gia = N(get_meta=lambda dt: N(has_field=lambda o: dt in co_o), db=N(get_single_value=don),
			get_cached_value=lambda dt, ten, o: hoi.append(dt) or {"CT": "KHO-CONG-TY"}.get(ten))
		cu, lib.frappe = lib.frappe, gia
		try:
			return lib.kho_mac_dinh_chung(cty), hoi
		finally:
			lib.frappe = cu
	la("nền đang dùng", chay({"Stock Settings"}), ("KHO-CAI-DAT", ["Stock Settings"]))
	la("nền mới", chay({"Company"}), ("KHO-CONG-TY", ["Company"]))
	la("nền mới, công ty khác chưa khai: để trống, không mượn kho công ty kia", chay({"Company"}, "CT2"), (None, ["Company"]))
	la("nền mới, chưa biết công ty", chay({"Company"}, None), (None, []))


@ca("v1400 không còn chỗ nào tự đọc kho mặc định ở cài đặt Kho, chỉ qua lib.kho_mac_dinh_chung")
def _mot_nguon_kho():
	con = []
	for p in glob.glob(os.path.join(GOI, "**", "*.py"), recursive=True):
		if os.sep + "khung" + os.sep in p:
			continue
		with open(p, encoding="utf-8") as f:
			ma = f.read()
		if "default_warehouse" not in ma or "Stock Settings" not in ma:
			continue
		for n in ast.walk(ast.parse(ma)):
			if isinstance(n, ast.Call) and [a.value for a in n.args[:1] if isinstance(a, ast.Constant)] == ["Stock Settings"] \
					and any(isinstance(a, ast.Constant) and a.value == "default_warehouse" for a in n.args):
				con.append(os.path.basename(p))
	la("chỗ tự đọc", con, [])

# -*- coding: utf-8 -*-
"""v930: trái cây tươi (Hàng cân) xin, đặt, nhận và nhận hoá đơn theo kí (anh Việt chọn A 21/12/2026).

Bẫy đã làm hỏng: một thùng trái cây không có số kí cố định. Cùng một món, đơn này khai 1 thùng = 9 kg,
đơn sau 1 thùng = 18 kg; nhà cung cấp giao thùng nhẹ hơn thì kho vẫn bấm "1 thùng", máy cộng tồn 18 kg;
hoá đơn ghi thùng bị ánh xạ thành 1 kí. Ca dưới chốt: món đánh dấu Hàng cân thì Thùng bị chặn ở phiếu
xin mua, đơn mua, phiếu nhập, hoá đơn mua; Kg và Gram đi qua; màn Nhận hàng không điền sẵn số đặt.

Dữ liệu giả.
"""
import json
import os
import subprocess
import sys
import types

from vagabond.khung.kiem_thu.nen import ca, la


def _hc():
	from vagabond import hang_can
	return hang_can


@ca("v930 hàng cân: Kg, Gram (mọi cách viết) là đơn vị cân; Thùng, Hộp, trống thì không")
def _dvt_can():
	hc = _hc()
	la("Kg", hc.la_dvt_can("Kg"), True)
	la("kg viết thường, có khoảng trắng", hc.la_dvt_can(" kg "), True)
	la("Gram", hc.la_dvt_can("Gram"), True)
	la("Thùng", hc.la_dvt_can("Thùng"), False)
	la("Hộp", hc.la_dvt_can("Hộp"), False)
	la("trống", hc.la_dvt_can(""), False)
	la("None", hc.la_dvt_can(None), False)


@ca("v930 hàng cân: chỉ dòng của món hàng cân ghi Thùng bị nêu, gom đủ mọi dòng sai theo thứ tự")
def _dong_sai():
	hc = _hc()
	dong = [
		{"idx": 1, "item_code": "TRAI-A", "item_name": "Trái A", "uom": "Thùng"},
		{"idx": 2, "item_code": "TRAI-A", "item_name": "Trái A", "uom": "Kg"},
		{"idx": 3, "item_code": "HOP-B", "item_name": "Hộp B", "uom": "Thùng"},
		{"idx": 4, "item_code": "TRAI-C", "item_name": "Trái C", "uom": "Rổ"},
		{"idx": 5, "item_code": "TRAI-C", "item_name": "Trái C", "uom": ""},
		{"idx": 6, "item_code": "", "uom": "Thùng"},
	]
	sai = hc.dong_sai(dong, {"TRAI-A", "TRAI-C"})
	la("dòng 1, 4, 5 sai; Kg và món không phải hàng cân đi qua", [s[0] for s in sai], [1, 4, 5])
	la("đơn vị trống ghi rõ", sai[2][3], "(trống)")
	la("không món nào hàng cân thì không dòng nào sai", hc.dong_sai(dong, set()), [])


@ca("v930 hàng cân: câu lỗi nêu từng dòng và việc phải làm đúng theo chứng từ")
def _cau_loi():
	hc = _hc()
	sai = [(1, "TRAI-A", "Trái A", "Thùng"), (4, "TRAI-C", "Trái C", "Rổ")]
	for dt, chu in (("Purchase Invoice", "xuất lại hoá đơn theo kí"), ("Purchase Receipt", "Cân hàng rồi nhập số kí"),
			("Purchase Order", "Đổi đơn vị các dòng trên sang Kg"), ("Material Request", "Chọn đơn vị Kg")):
		c = hc.cau_loi(dt, sai)
		la("%s: có việc phải làm" % dt, chu in c, True)
		la("%s: nêu đủ hai dòng" % dt, ("Dòng 1, món TRAI-A" in c, "Dòng 4, món TRAI-C" in c), (True, True))
		la("%s: không em dash" % dt, ("\u2014" in c) or ("\u2013" in c), False)


@ca("v930 hàng cân: đơn vị mua mặc định về Kg khi tích; chưa khai Kg mà kho không theo cân thì báo lỗi")
def _dvt_mua_mon():
	hc = _hc()
	la("không phải hàng cân: giữ nguyên", hc.dvt_mua_cho_mon(0, "Thùng", "Gram", ["Thùng"]), (None, ""))
	la("Thùng, đã khai Kg: về Kg", hc.dvt_mua_cho_mon(1, "Thùng", "Gram", ["Gram", "Kg", "Thùng"]), ("Kg", ""))
	la("Rổ, đã khai Kg: về Kg", hc.dvt_mua_cho_mon(1, "Rổ", "Gram", ["Rổ", "Kg"]), ("Kg", ""))
	la("đã Kg: giữ nguyên", hc.dvt_mua_cho_mon(1, "Kg", "Gram", ["Kg"]), (None, ""))
	la("trống, kho Gram chưa khai Kg: về Gram", hc.dvt_mua_cho_mon(1, "", "Gram", []), ("Gram", ""))
	la("kho Kg: về Kg", hc.dvt_mua_cho_mon(1, "Thùng", "Kg", ["Thùng"]), ("Kg", ""))
	moi, loi = hc.dvt_mua_cho_mon(1, "Thùng", "Cái", ["Thùng"])
	la("kho Cái chưa khai Kg: báo lỗi, không đổi", (moi, "Thêm dòng Kg" in loi), (None, True))


class _Dong(dict):
	def as_dict(self):
		return dict(self)


class _Doc(dict):
	def __init__(self, dt, items, **kw):
		super().__init__(**kw)
		self.doctype = dt
		self["items"] = [_Dong(x) for x in items]


def _frappe_gia(hang_can, co_o=True):
	"""Frappe giả đủ cho hang_can.kiem: meta có ô, get_all trả món hàng cân, throw ném lỗi."""
	f = types.ModuleType("frappe")

	class Loi(Exception):
		pass

	f.ValidationError = Loi

	def throw(msg, title=None):
		raise Loi(msg)

	f.throw = throw

	class Meta:
		def has_field(self, ten):
			return co_o

	f.get_meta = lambda dt: Meta()

	def get_all(dt, filters=None, pluck=None, **kw):
		ma = filters["name"][1]
		ra = [m for m in ma if m in hang_can]
		# Như Frappe thật: không truyền limit_page_length=0 thì chỉ trả 20 bản ghi đầu.
		return ra if kw.get("limit_page_length") == 0 else ra[:20]

	f.get_all = get_all
	return f, Loi


def _chay_kiem(doc, hang_can, co_o=True, action=None):
	f, Loi = _frappe_gia(hang_can, co_o)
	cu = sys.modules.get("frappe")
	sys.modules["frappe"] = f
	try:
		import importlib
		from vagabond import hang_can as goc
		# Nạp lại để `import frappe` trong tệp lấy đúng Frappe giả của ca này.
		hc = importlib.reload(goc)
		if action:
			doc._action = action
		try:
			hc.kiem(doc)
			return "qua"
		except Loi as e:
			return "chan: " + str(e)
	finally:
		if cu is None:
			sys.modules.pop("frappe", None)
		else:
			sys.modules["frappe"] = cu
		import importlib
		from vagabond import hang_can as goc
		importlib.reload(goc)


@ca("v930 hàng cân: kiem chặn Thùng trên phiếu xin mua, đơn mua, phiếu nhập, hoá đơn; chừa phiếu trả, sửa sau ghi sổ, điều chuyển")
def _kiem():
	thung = [{"idx": 1, "item_code": "TRAI-A", "item_name": "Trái A", "uom": "Thùng"},
		{"idx": 2, "item_code": "HOP-B", "item_name": "Hộp B", "uom": "Hộp"}]
	kg = [{"idx": 1, "item_code": "TRAI-A", "item_name": "Trái A", "uom": "Kg"},
		{"idx": 2, "item_code": "HOP-B", "item_name": "Hộp B", "uom": "Hộp"}]
	for dt, kw in (("Material Request", {"material_request_type": "Purchase"}), ("Purchase Order", {}),
			("Purchase Receipt", {}), ("Purchase Invoice", {})):
		r = _chay_kiem(_Doc(dt, thung, **kw), {"TRAI-A"})
		la("%s ghi Thùng: chặn, nêu dòng 1" % dt, (r.startswith("chan"), "Dòng 1, món TRAI-A" in r, "HOP-B" in r), (True, True, False))
		la("%s ghi Kg: qua" % dt, _chay_kiem(_Doc(dt, kg, **kw), {"TRAI-A"}), "qua")
	la("phiếu trả hàng ghi Thùng: qua", _chay_kiem(_Doc("Purchase Receipt", thung, is_return=1), {"TRAI-A"}), "qua")
	la("sửa sau ghi sổ (từ chối dòng phiếu xin cũ): qua",
		_chay_kiem(_Doc("Material Request", thung, material_request_type="Purchase"), {"TRAI-A"}, action="update_after_submit"), "qua")
	la("ghi sổ (submit) vẫn bị soi",
		_chay_kiem(_Doc("Purchase Invoice", thung), {"TRAI-A"}, action="submit").startswith("chan"), True)
	la("phiếu điều chuyển không qua nhà cung cấp: qua",
		_chay_kiem(_Doc("Material Request", thung, material_request_type="Material Transfer"), {"TRAI-A"}), "qua")
	la("món không đánh dấu: qua", _chay_kiem(_Doc("Purchase Order", thung), set()), "qua")
	nhieu = [{"idx": i + 1, "item_code": "TRAI-%02d" % i, "item_name": "Trái %d" % i, "uom": "Thùng"} for i in range(25)]
	r = _chay_kiem(_Doc("Purchase Order", nhieu), {"TRAI-%02d" % i for i in range(25)})
	la("đơn 25 món hàng cân ghi Thùng: nêu cả dòng thứ 25", ("Dòng 25, món TRAI-24" in r, "Dòng 21, món TRAI-20" in r), (True, True))
	la("site chưa có ô Hàng cân (trước migrate): qua, không nổ", _chay_kiem(_Doc("Purchase Order", thung), {"TRAI-A"}, co_o=False), "qua")


@ca("v930 hàng cân: hook gắn đủ năm chứng từ và danh mục Món, ô và gieo chạy sau khai ô")
def _hook():
	goc = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "hooks.py"))
	import ast
	cay = ast.parse(open(goc, encoding="utf-8").read())
	de = None
	af = None
	for n in cay.body:
		if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "doc_events":
			de = ast.literal_eval(n.value)
		if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "after_migrate":
			af = ast.literal_eval(n.value)

	def co(dt, su_kien, ham):
		v = (de.get(dt) or {}).get(su_kien) or []
		return ham in ([v] if isinstance(v, str) else v)

	K = "vagabond.hang_can.kiem"
	la("đủ chỗ gắn", [co("Material Request", "validate", K), co("Purchase Order", "validate", K),
		co("Purchase Receipt", "validate", K), co("Purchase Invoice", "before_submit", K),
		co("Item", "validate", "vagabond.hang_can.kiem_mon")], [True] * 5)
	la("gieo chạy sau truong_tu_them", af.index("vagabond.hang_can.gieo") > af.index("vagabond.truong_tu_them.dung"), True)
	from vagabond import hang_can
	o = hang_can.TRUONG_MOI["Item"][0]
	la("ô có insert_after và là Check", (o["fieldname"], o["fieldtype"], bool(o.get("insert_after"))), ("vgb_hang_can", "Check", True))
	tt = open(os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "truong_tu_them.py")), encoding="utf-8").read()
	la("truong_tu_them dựng ô hàng cân", "_dung_nhom(hang_can.TRUONG_MOI" in tt, True)


@ca("v930 màn Tạo phiếu, Nhận hàng: hàng cân xin theo Kg, không điền sẵn số đặt, nhãn nhắc cân (chạy cả app_bep.js)")
def _man():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "hang_can_930.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không nổ ngầm", (k.get("loi"), k.get("no_nen")), (None, []))
	la("Tạo phiếu: hàng cân chỉ Gram, Kg, mặc định Kg; hộp giữ Hộp", k.get("tao_phieu"),
		{"dvt": "Kg", "cf": 1000, "chon": "Gram,Kg", "hc": 1, "hop_dvt": "Hộp", "hop_chon": "Gram,Hộp"})
	la("nháp cũ ghi Thùng: về Kg", k.get("nhap_cu_thung"), "Kg")
	la("mẫu 3 Thùng: không thành 3 Kg, số lượng trống chờ gõ lại; mẫu Kg giữ số; món thường như cũ", k.get("mau_thung"),
		{"qty": 0, "dvt": "Kg", "bo": "Thùng", "hop_qty": 2, "hop_dvt": "Hộp", "kg_qty": 5, "kg_bo": ""})
	la("màn Tạo phiếu nhắc gõ lại số kí cho dòng mẫu Thùng", k.get("mau_nhan"), {"nhac": True, "loi": ""})
	la("Nhận hàng dòng ghi Gram: nhãn nói gram, dòng Kg nói kí", k.get("nhan_gram"),
		{"chua": 'Số gram cân thực nhận <b class="lbw">cân rồi gõ số gram</b>', "kg": 'Số kí cân thực nhận <b class="lbw">cân rồi gõ số kí</b>'})
	la("Nhận hàng từ đơn mua: hàng cân 0, hộp điền sẵn 4, nhãn nhắc cân", k.get("nhan_don"),
		{"trai": 0, "hop": 4, "nhan_can": True, "nhac": True, "hop_nhan": True})
	la("gõ số kí xong nhãn đổi đã cân", k.get("nhan_sau_can"), 'Số kí cân thực nhận <b class="lbw">đã cân</b>')
	la("phiếu nhập nháp Thu mua tạo: cùng luật", k.get("nhan_phieu"), {"trai": 0, "hop": 4, "nhan_can": True})
	la("dòng hàng cân chưa cân không gạch ngang; đã đếm mà 0 thì gạch; món thường 0 thì gạch", k.get("lam_mo"),
		{"chua_can": False, "dem_ma_0": True, "thuong_0": True, "dong_dau": False})

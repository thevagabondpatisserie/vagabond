# -*- coding: utf-8 -*-
"""v1356 (anh Việt 01/01/2027: "hoá đơn về tự gợi ý nối, mà khớp thì nối luôn").

Ca ở đây chốt phép thuần, cách xếp lượt nối và việc nhắc không bao giờ chặn ghi sổ. Nối thật,
điền mã đã học, sổ cái nằm ở khung/kiem_that/thu_tu_noi_1337.py. Dữ liệu giả.
"""

import contextlib
import os
import types
import unittest.mock as um

from vagabond import chon_phieu_nhap as cp, doi_chieu_mua as dc
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class D(dict):
	__getattr__ = dict.get


def _r(nhan, con, tien=0, **k):
	return dict(nhan=nhan, con_ngoai=con, amount=tien, **k)


@ca("v1356 phần đã lên hoá đơn đếm theo số lượng: đủ hàng mà hoá đơn rẻ hơn vẫn là 100, còn thiếu thì không bao giờ ra 100")
def _phan():
	la("hết hàng", cp.phan_da_hoa_don([_r(10, 0, 500), _r(5, 0, 100)]), 100.0)
	la("chưa có gì", cp.phan_da_hoa_don([_r(10, 10, 500)]), 0.0)
	la("nặng theo tiền của dòng", cp.phan_da_hoa_don([_r(10, 0, 300), _r(10, 10, 100)]), 75.0)
	la("phiếu giá 0 thì mỗi dòng một phần", cp.phan_da_hoa_don([_r(10, 0), _r(10, 10)]), 50.0)
	la("thiếu một chút vẫn là thiếu", cp.phan_da_hoa_don([_r(1000000, 1, 1000)]), 99.9)
	la("dòng quà giá 0 chưa lên hoá đơn vẫn là thiếu", cp.phan_da_hoa_don([_r(10, 0, 500), _r(1, 1, 0)]), 100.0)
	la("hoá đơn lấy quá tay", cp.phan_da_hoa_don([_r(10, -3, 500)]), 100.0)
	la("phiếu rỗng", cp.phan_da_hoa_don([]), 0.0)


@ca("v1356 gợi ý món theo phiếu nhập: phải cùng cả số lượng lẫn tiền, dòng còn nguyên; đơn vị khác vẫn nhận ra")
def _goi_y():
	a = _r(10, 10, 1000, item_code="A", qty=10, rate=100)
	thung = _r(24, 24, 960, item_code="B", qty=2, rate=480)
	la("khớp", cp.dong_cung_luong_tien(10, 1000, [a, thung], 1), [a])
	la("theo đơn vị trên phiếu", cp.dong_cung_luong_tien(2, 960, [a, thung], 1), [thung])
	la("theo đơn vị kho", cp.dong_cung_luong_tien(24, 960, [a, thung], 1), [thung])
	la("khác tiền", cp.dong_cung_luong_tien(10, 1200, [a], 1), [])
	la("khác lượng", cp.dong_cung_luong_tien(9, 1000, [a], 1), [])
	la("dòng đã bị hoá đơn khác lấy một phần", cp.dong_cung_luong_tien(10, 1000, [dict(a, con_ngoai=4)], 1), [])
	la("dòng hoá đơn 0 đồng thì không đoán", cp.dong_cung_luong_tien(10, 0, [dict(a, rate=0)], 1), [])


def _fr(**co):
	sau, xep, loi = [], [], []
	cos = dict(in_import=0, in_migrate=0, in_patch=0, in_install=0)
	cos.update(co)
	fr = types.SimpleNamespace(flags=types.SimpleNamespace(**cos), db=types.SimpleNamespace(after_commit=types.SimpleNamespace(add=sau.append)),
		enqueue=lambda ham, **k: xep.append((ham, k)), log_error=lambda *a, **k: loi.append(a), get_traceback=lambda: "vết")
	return fr, sau, xep, loi


@ca("v1356 hoá đơn về, phiếu nhập ghi sổ: chỉ xếp lượt nối SAU khi lưu xong, mỗi nhà cung cấp một lượt; hàng đợi hỏng không làm hỏng việc lưu")
def _xep():
	fr, sau, xep, loi = _fr()
	with um.patch.object(cp, "frappe", fr):
		cp.khi_co_hoa_don(D(docstatus=0, supplier="NCC A"))
		cp.khi_ghi_so_phieu(D(supplier="NCC A"))
		cp.khi_ghi_so_phieu(D(supplier="NCC B"))
		la("chưa lưu xong thì chưa xếp", (len(sau), xep), (3, []))
		for h in sau:
			h()
		la("đúng hàm, đúng nhà cung cấp", [(h, k["ncc"], k["deduplicate"]) for h, k in xep],
			[("vagabond.chon_phieu_nhap.tu_noi", x, True) for x in ("NCC A", "NCC A", "NCC B")])
		la("cùng nhà cung cấp cùng khoá", (xep[0][1]["job_id"] == xep[1][1]["job_id"], xep[0][1]["job_id"] == xep[2][1]["job_id"]), (True, False))
		sau[:] = []
		for d in (D(docstatus=1, supplier="A"), D(docstatus=0, is_return=1, supplier="A"), D(docstatus=0, update_stock=1, supplier="A"), D(docstatus=0)):
			cp.khi_co_hoa_don(d)
		cp.khi_ghi_so_phieu(D(is_return=1, supplier="A"))
		la("tờ đã ghi sổ, trả hàng, nhập thẳng kho, chưa có nhà cung cấp: không xếp", sau, [])

		def no(*a, **k):
			raise RuntimeError("hàng đợi tắt")
		fr.enqueue = no
		cp._xep("A")
		la("hàng đợi hỏng: ghi lỗi, không ném", len(loi), 1)
	for co in ("in_import", "in_migrate", "in_patch", "in_install"):
		fr, sau, _x, _l = _fr(**{co: 1})
		with um.patch.object(cp, "frappe", fr):
			cp.xep_tu_noi("A")
		la(co, sau, [])


@ca("v1356 một lúc chỉ một lượt nối: có lượt khác đang chạy thì bỏ lượt, không nối chồng; lấy được khoá thì đọc lại từ đầu")
def _khoa():
	from vagabond import minvoice_chung_tu as mc

	viec = []
	fr = types.SimpleNamespace(db=types.SimpleNamespace(has_column=lambda *a: True, commit=lambda: viec.append("đọc lại")))

	@contextlib.contextmanager
	def ban(ten, timeout=0, **k):
		raise mc.LockTimeoutError("bận")
		yield

	@contextlib.contextmanager
	def duoc(ten, timeout=0, **k):
		viec.append("khoá")
		yield
		viec.append("nhả")
	with um.patch.object(cp, "frappe", fr), um.patch.object(cp, "_tu_noi", lambda c, n: viec.append(("nối", c, n)) or ["x"]):
		with um.patch.object(mc, "filelock", ban):
			la("bận thì bỏ lượt", (cp.tu_noi(ncc="A"), viec), ([], []))
		with um.patch.object(mc, "filelock", duoc):
			la("được khoá", (cp.tu_noi(ncc="A"), viec), (["x"], ["khoá", "đọc lại", ("nối", None, "A"), "nhả"]))


@ca("v1356 ghi sổ tờ chưa nối: có phiếu khớp thì nhắc và ghi vết, không có thì im; lỗi gì cũng không chặn ghi sổ")
def _nhac():
	bao, vet, loi = [], [], []
	fr = types.SimpleNamespace(msgprint=lambda c, **k: bao.append(c), log_error=lambda *a, **k: loi.append(a), get_traceback=lambda: "vết")
	doc = types.SimpleNamespace(add_comment=lambda loai, c: vet.append(c))
	with um.patch.object(cp, "frappe", fr):
		with um.patch.object(cp, "phieu_khop_chua_noi", lambda d: ["PNK-GIẢ-1"]):
			cp.nhac_chua_noi(doc)
		la("nhắc một lần, có tên phiếu", (len(bao), len(vet), "PNK-GIẢ-1" in bao[0]), (1, 1, True))
		with um.patch.object(cp, "phieu_khop_chua_noi", lambda d: []):
			cp.nhac_chua_noi(doc)
		la("không có phiếu khớp thì im", (len(bao), loi), (1, []))

		def no(d):
			raise ValueError("hỏng")
		with um.patch.object(cp, "phieu_khop_chua_noi", no):
			cp.nhac_chua_noi(doc)
		la("lỗi thì ghi lại, không ném", (len(bao), len(loi)), (1, 1))


@ca("v1356 ghi nhớ sai: mã máy vừa điền chỉ được lưu khi cả tờ khớp; mã không qua kho thì không điền")
def _ghi_nho_sai():
	from vagabond import dung_lai_hddt, minvoice_chung_tu as mc

	luu = []

	class To(types.SimpleNamespace):
		def get(self, k, m=None):
			return getattr(self, k, m)

		def save(self):
			luu.append([d.item_code for d in self.items])

	class Dong(types.SimpleNamespace):
		def get(self, k, m=None):
			return getattr(self, k, m)

	def to():
		return To(name="HD-GIẢ", docstatus=0, supplier="NCC GIẢ", posting_date="2027-01-01", custom_minvoice_id="X", flags=types.SimpleNamespace(),
			items=[Dong(name="d1", idx=1, item_code="", item_name="Hàng giả", ten_hang_ncc="Hàng giả", qty=5, uom="Kg", conversion_factor=1, amount=5000)])
	doc = [to()]
	fr = types.SimpleNamespace(get_doc=lambda *a, **k: doc[0], ValidationError=ValueError, clear_last_message=lambda: None,
		db=types.SimpleNamespace(get_value=lambda *a, **k: "Kg"), flags=types.SimpleNamespace())
	with um.patch.object(cp, "frappe", fr), um.patch.object(cp, "nowdate", lambda: "2027-01-01"), \
			um.patch.object(dc, "_mst_cua_to", lambda d: "0000000000"), um.patch.object(dc, "_dieu_chinh", lambda t: {}), \
			um.patch.object(dc, "_ho_so_chi_theo_hd", lambda t: {}), um.patch.object(dc, "_khong_qua_kho", lambda ma: ma == "PHI"), \
			um.patch.object(dung_lai_hddt, "ten_ncc_cua_dong", lambda d: d.ten_hang_ncc), um.patch.object(cp, "phieu_con_hang", lambda n: {}), \
			um.patch.object(cp, "_dang_giu", lambda *a: set()), um.patch.object(cp, "bang_ma", lambda *a: {}), \
			um.patch.object(cp, "cham", lambda *a: ([], {"phieu": []})), um.patch.object(cp, "duoc_tu_noi", lambda *a: False):
		with um.patch.object(mc, "_tra_ma_hang", lambda *a: ("MON-SAI", "Kg", 1)):
			la("điền trên tay", (cp.noi_mot("HD-GIẢ"), doc[0].items[0].item_code), ([], "MON-SAI"))
			la("không khớp thì không lưu", luu, [])
		doc[0] = to()
		with um.patch.object(mc, "_tra_ma_hang", lambda *a: ("PHI", "Kg", 1)):
			la("mã không qua kho: để trống", (cp.noi_mot("HD-GIẢ"), doc[0].items[0].item_code, luu), ([], "", []))


@ca("v1356 thử phá: không nối được thì tờ trở về nguyên trạng, mã điền dở không ở lại")
def _lui_dang_do():
	viec = []
	db = types.SimpleNamespace(has_column=lambda *a: True, savepoint=lambda m: viec.append("mốc"), commit=lambda: viec.append("commit"),
		rollback=lambda save_point=None: viec.append("lùi" if save_point else "lùi hết"))
	def get_all(dt, **k):
		if dt == "Purchase Invoice":
			return [{"name": n, "supplier": "NCC GIẢ", "posting_date": "2027-01-01"} for n in ("HD-HỎNG", "HD-KHÔNG", "HD-ĐƯỢC")]
		return [{"parent": n, "item_code": "A", "item_name": "A", "qty": 1, "amount": 1, "pr_detail": ""} for n in ("HD-HỎNG", "HD-KHÔNG", "HD-ĐƯỢC")]
	fr = types.SimpleNamespace(db=db, get_all=get_all, generate_hash=lambda length=8: "x", clear_messages=lambda: None,
		get_traceback=lambda: "", log_error=lambda *a, **k: viec.append("ghi lỗi"))

	def noi(ten):
		viec.append(ten)
		if ten == "HD-HỎNG":
			raise ValueError("giả")
		return ["PN-GIẢ"] if ten == "HD-ĐƯỢC" else []
	with um.patch.object(cp, "frappe", fr), um.patch.object(cp, "nowdate", lambda: "2027-01-01"), um.patch.object(cp, "_co_huy", lambda: False), \
			um.patch.object(cp, "phieu_con_hang", lambda n: {"NCC GIẢ": [{"dong": [{"item_code": "A", "con_ngoai": 1}]}]}), \
			um.patch.object(cp, "bang_ma", lambda *a: {}), um.patch.object(cp, "_ten_da_hoc", lambda t: set()), um.patch.object(cp, "noi_mot", noi):
		ra = cp._tu_noi(None, None)
	la("chỉ tờ nối được mới tính", ra, [{"hd": "HD-ĐƯỢC", "phieu": ["PN-GIẢ"]}])
	la("tờ hỏng, tờ không nối đều lùi; lỗi ghi sau khi lùi", viec, ["mốc", "HD-HỎNG", "lùi", "ghi lỗi", "commit",
		"mốc", "HD-KHÔNG", "lùi", "commit", "mốc", "HD-ĐƯỢC", "commit"])


@ca("v1356 ghi nhớ sai đã xoá thì không sống lại: không lấy từ bảng học cũ, không học mã đang nằm sẵn trên tờ hay mã máy điền")
def _xoa_khong_song_lai():
	from vagabond import dung_lai_hddt as dl, minvoice_chung_tu as mc, quy_cach_ncc as qc

	def tra(bang):
		fr = types.SimpleNamespace(db=types.SimpleNamespace(exists=lambda *a: True,
			get_value=lambda dt, *a: "MON-CU" if dt == "Anh Xa Mat Hang NCC" else None))
		with um.patch.object(mc, "frappe", fr), um.patch.object(qc, "_anh_xa", lambda mst, truong, gt: bang if truong == "ten_ncc" else []), \
				um.patch.object(mc, "quy_doi_theo_ma", lambda *a: ("Kg", 1)):
			return mc._tra_ma_hang({"ten": "Hàng giả", "ma": None, "dvt": "Kg"}, "0000000000", "NCC GIẢ")
	la("đã xoá món: để trống, không lấy món cũ", tra([types.SimpleNamespace(item_code="")]), (None, "Kg", 1))
	la("tên chưa từng ghi ở bảng chính: vẫn dùng bảng cũ", tra([]), ("MON-CU", "Kg", 1))

	class To(dict):
		pass

	def to(ma, truoc=None, may=0):
		t = To(items=[{"item_code": ma, "ten_hang_ncc": "Hàng giả"}])
		t.flags = {"vgb_may_dien_ma": may}
		t.get_doc_before_save = lambda: truoc
		return t
	cu = {"items": [{"item_code": "MON-SAI", "ten_hang_ncc": "Hàng giả"}]}
	trong = {"items": [{"item_code": "", "ten_hang_ncc": "Hàng giả"}]}
	g = {"mst_doi_tac": "0000000000", "chi_tiet": [{"ten": "Hàng giả", "tchat": "1"}]}

	def hoc(t):
		ghi = []
		fr = types.SimpleNamespace(db=types.SimpleNamespace(get_value=lambda dt, k, o=None: "AX" if isinstance(k, dict) else "",
			set_value=lambda dt, ten, v: ghi.append(v["item_code"])), get_meta=lambda dt: types.SimpleNamespace(has_field=lambda f: False))
		with um.patch.object(dl, "frappe", fr):
			dl.hoc_ma_hang(t, g)
		return ghi
	la("lưu lại tờ nháp cũ còn mã sai: không học lại", hoc(to("MON-SAI", cu)), [])
	la("máy vừa dựng tờ: không học", hoc(to("MON-SAI")), [])
	la("máy vừa điền mã: không học", hoc(to("MON-SAI", trong, 1)), [])
	la("người vừa chọn cho dòng trống: học", hoc(to("MON-DUNG", trong)), ["MON-DUNG"])
	la("người đổi mã sai sang mã đúng: học", hoc(to("MON-DUNG", cu)), ["MON-DUNG"])

	def hai(ma2):
		return [{"name": "d1", "item_code": "MON-DUNG", "ten_hang_ncc": "Hàng giả"}, {"name": "d2", "item_code": ma2, "ten_hang_ncc": "Hàng giả"}]
	t = to("x", {"items": hai("MON-SAI")})
	t["items"] = hai("MON-DUNG")
	la("hai dòng cùng tên, người sửa dòng sau cho giống dòng đầu: học", hoc(t), ["MON-DUNG"])
	t = to("x", {"items": hai("MON-DUNG")})
	t["items"] = hai("MON-DUNG")
	la("hai dòng không ai đổi: không học", hoc(t), [])


@ca("v1356 lưu nháp kéo giá về hoá đơn gốc làm tiền hết khớp thì không nối, dù máy có điền mã hay không")
def _doi_so_luc_luu():
	from vagabond import doi_chieu_mua as dcm

	def chay(ma, gia_goc):
		class Obj(types.SimpleNamespace):
			def get(self, k, m=None):
				return getattr(self, k, m)

			def set(self, k, v):
				setattr(self, k, v)
		d = Obj(name="d1", idx=1, item_code=ma, item_name="Hàng giả", ten_hang_ncc="Hàng giả", qty=10, uom="Kg", conversion_factor=1, rate=10000, amount=100000)
		vet = []
		doc = Obj(name="HD-GIẢ", docstatus=0, supplier="NCC GIẢ", posting_date="2027-01-01", flags=types.SimpleNamespace(), items=[d],
			add_comment=lambda *a: vet.append("ghi chú"))

		def luu():
			d.rate = gia_goc
			d.amount = d.qty * gia_goc
		doc.save = luu
		phieu = {"name": "PN-GIẢ", "ngay": "2027-01-01", "tien": {"MON": 100000.0}, "dong": [{"name": "r1", "item_code": "MON"}]}

		def dien(t):
			if t.items[0].item_code:
				return 0
			t.items[0].item_code = "MON"
			return 1

		def noi(t, *a, **k):
			t.items[0].pr_detail = "r1"
			return {"chan_ghi_so": []}
		fr = types.SimpleNamespace(get_doc=lambda *a, **k: doc, flags=types.SimpleNamespace())
		with um.patch.object(cp, "frappe", fr), um.patch.object(cp, "nowdate", lambda: "2027-01-01"), um.patch.object(cp, "gan_ma_da_hoc", dien), \
				um.patch.object(dcm, "_dieu_chinh", lambda t: {}), um.patch.object(dcm, "_ho_so_chi_theo_hd", lambda t: {}), \
				um.patch.object(dcm, "_khong_qua_kho", lambda m: False), um.patch.object(dcm, "_noi", noi), um.patch.object(cp, "_dang_giu", lambda *a: set()), \
				um.patch.object(cp, "phieu_con_hang", lambda n: {"NCC GIẢ": [phieu]}), um.patch.object(cp, "bang_ma", lambda *a: {}), \
				um.patch.object(cp, "cham", lambda *a: ([phieu], {"phieu": ["PN-GIẢ"]})), um.patch.object(cp, "duoc_tu_noi", lambda *a: True):
			return cp.noi_mot("HD-GIẢ"), vet
	la("máy điền mã, giá giữ nguyên: nối", chay("", 10000), (["PN-GIẢ"], ["ghi chú"]))
	la("máy điền mã, lưu xong giá gấp đôi: không nối", chay("", 20000), ([], []))
	la("mã có sẵn, lưu xong giá gấp đôi: không nối", chay("MON", 20000), ([], []))


@ca("v1356 máy đổi mã theo phiếu lúc nối thì không lượt lưu nào được học mã đó; dòng khác người vừa chọn vẫn học (Codex #1415)")
def _doi_ma_khong_hoc():
	from vagabond import doi_chieu_mua as dcm, dung_lai_hddt as dl, hang_duoc_mua as hm

	g = {"mst_doi_tac": "0000000000", "chi_tiet": [{"ten": "Hàng giả", "tchat": "1"}, {"ten": "Hàng giả hai", "tchat": "1"}]}
	ghi = []

	def tao(x):
		ghi.append((x["ten_ncc"], x["item_code"]))
		return types.SimpleNamespace(flags=types.SimpleNamespace(), insert=lambda **k: None)
	fr_hoc = types.SimpleNamespace(get_doc=tao, db=types.SimpleNamespace(get_value=lambda *a, **k: None))

	class Dong(dict):
		"""Dòng chứng từ: có set, có flags riêng như Document."""
		__getattr__ = dict.get

		def __init__(self, **k):
			super().__init__(**k)
			object.__setattr__(self, "flags", {})

		def __setattr__(self, k, v):
			self[k] = v

		def set(self, k, v):
			self[k] = v

	class To(dict):
		__getattr__ = dict.get

	kho = {"name": "TO-GIẢ", "items": []}

	def doc_lai(*a, **k):
		t = To(name=kho["name"], docstatus=0, supplier="NCC GIẢ", posting_date="2027-01-01", items=[Dong(**d) for d in kho["items"]])
		for ten, v in (("flags", types.SimpleNamespace(get=lambda k: getattr(t.flags, k, None))), ("set", t.__setitem__), ("add_comment", lambda *a: None),
				("items", t["items"]), ("get_doc_before_save", lambda: {"items": [dict(d) for d in kho["items"]]})):
			object.__setattr__(t, ten, v)

		def luu():
			with um.patch.object(dl, "frappe", fr_hoc):
				dl.hoc_ma_hang(t, g)
			kho["items"] = [dict(d) for d in t["items"]]
		object.__setattr__(t, "save", luu)
		return t

	def dong(ten, ma):
		return {"name": ten, "item_code": ma, "item_name": ten, "ten_hang_ncc": ten, "qty": 10, "uom": "Kg", "stock_uom": "Kg", "rate": 10000, "amount": 100000}
	r = {"name": "r1", "item_code": "MA-CHUNG", "item_name": "Chung", "stock_uom": "Kg", "qty": 10, "conversion_factor": 1}
	nhom = {"MA-HANG": "MA-CHUNG", "MA-CHUNG": "MA-CHUNG"}

	def noi(t, *a, **k):
		with um.patch.object(hm, "ma_chung_cua", lambda m: {k: v for k, v in nhom.items() if k in m}), um.patch.object(hm, "ghep_ma_phieu", lambda con, *a: [(con[0], r)]):
			hm.doi_ma_theo_phieu(t["items"], [r])
		t["items"][0]["pr_detail"] = "r1"
		return {"chan_ghi_so": []}

	def dien(t):
		if t["items"][0]["item_code"]:
			return 0
		t["items"][0]["item_code"] = "MA-HANG"
		return 1

	def may(ma):
		kho["items"] = [dong("Hàng giả", ma)]
		del ghi[:]
		with um.patch.object(cp, "frappe", types.SimpleNamespace(get_doc=doc_lai, flags=types.SimpleNamespace())), um.patch.object(cp, "gan_ma_da_hoc", dien), \
				um.patch.object(dcm, "_dieu_chinh", lambda t: {}), um.patch.object(dcm, "_ho_so_chi_theo_hd", lambda t: {}), um.patch.object(dcm, "_noi", noi), \
				um.patch.object(cp, "_khop_het", lambda d: {"phieu": ["PN-GIẢ"]}), um.patch.object(cp, "_noi_du", lambda d: True), um.patch.object(cp, "_con_khop", lambda *a: True):
			return cp.noi_mot("TO-GIẢ"), kho["items"][0]["item_code"], list(ghi)
	la("máy điền mã theo hãng rồi đổi sang mã của phiếu: nối, không học", may(""), (["PN-GIẢ"], "MA-CHUNG", []))
	la("mã có sẵn, máy chỉ đổi: nối, không học", may("MA-HANG"), (["PN-GIẢ"], "MA-CHUNG", []))

	# Người bấm Nối phiếu, hay dựng lại tờ: không có cờ cả tờ, chỉ có dấu trên đúng dòng máy đổi.
	kho["items"] = [dong("Hàng giả", "MA-HANG"), dong("Hàng giả hai", "")]
	del ghi[:]
	t = doc_lai()
	noi(t)
	t["items"][1]["item_code"] = "MON-NGUOI-CHON"
	t.save()
	la("nối tay: dòng máy đổi không học, dòng người chọn thì học", ghi, [("Hàng giả hai", "MON-NGUOI-CHON")])

	# Dựng lại tờ theo hoá đơn gốc: mã máy tra ra thì đánh dấu, mã người đã gõ được giữ thì không.
	from vagabond import minvoice_chung_tu as mc

	def dung_lai(tra):
		t = doc_lai()
		t["items"][:] = [Dong(item_code="MON-GO", ten_hang_ncc="Hàng giả", uom="Kg", conversion_factor=1)]
		object.__setattr__(t, "set", lambda k, v: t["items"].__setitem__(slice(None), v) if k == "items" else t.__setitem__(k, v))

		def them(k, v):
			t["items"].append(Dong(**v))
			return t["items"][-1]
		object.__setattr__(t, "append", them)
		with um.patch.object(mc, "_tra_ma_hang", lambda *a: (tra, "Kg", 1)), um.patch.object(mc, "don_vi_theo_ma", lambda *a: ("Kg", 1)), \
				um.patch.object(dl, "_do_chinh_xac", lambda *a: (2, 0, 3)), um.patch.object(dl, "_dung_thue_tai_cho", lambda *a: None), \
				um.patch.object(mc, "bo_mau_thue_mat_hang", lambda d: None):
			dl._dung_dong_tai_cho(t, {"chi_tiet": [{"ten": "Hàng giả", "dvtinh": "Kg", "sluong": 2, "dgia": 1000, "thtien": 2000}], "tong_tien": 2000, "tien_thue": 0,
				"mst_doi_tac": "0000000000"})
		return [(d["item_code"], d.flags.get("vgb_ma_may")) for d in t["items"]]
	la("dựng lại, máy tra ra mã khác: đánh dấu", dung_lai("MA-MAY"), [("MA-MAY", "MA-MAY")])
	la("dựng lại, giữ mã người gõ: không đánh dấu", dung_lai(None), [("MON-GO", None)])

	# Nối một dòng vào hai phiếu, chạy `_noi` thật: dòng con chép từ dòng đầu, không mang dấu.
	kho["items"] = [dong("Hàng giả", "MA-HANG")]
	del ghi[:]
	t = doc_lai()

	def dat(k, v):
		t[k] = v
		object.__setattr__(t, k, v)

	def them(k, v):
		t["items"].append(Dong(**v))
		return t["items"][-1]
	object.__setattr__(t, "set", dat)
	object.__setattr__(t, "append", them)
	object.__setattr__(t["items"][0], "as_dict", lambda: dict(t["items"][0]))
	hai = [dict(r, name="r%d" % i, phieu="PN%d" % i, uom="Kg", hs=1, con=5, qty=5, rate=10000, nhan=5) for i in (1, 2)]

	def con_lai(t, *a):
		with um.patch.object(hm, "ma_chung_cua", lambda m: {k: v for k, v in nhom.items() if k in m}):
			hm.doi_ma_theo_phieu(t["items"], hai)
		return {"MA-CHUNG": hai}
	with um.patch.object(dcm, "_kho_con_lai", con_lai), um.patch.object(dcm, "_go_noi_cu", lambda *a: []), um.patch.object(dcm, "_gop_truoc_khi_noi", lambda *a: []), \
			um.patch.object(dcm, "_xep_theo_hang", lambda t, d, ds: ds), um.patch.object(dcm, "_do_chinh_xac_cua", lambda t: (2, 0, 3)), \
			um.patch.object(dcm, "_noi_tung_dong", lambda *a: {}):
		dcm._noi(t, ["PN1", "PN2"], True)
	t.save()
	la("một dòng chia hai phiếu: cả hai dòng mang mã phiếu, không học", ([(d["item_code"], d["qty"]) for d in t["items"]], ghi), ([("MA-CHUNG", 5), ("MA-CHUNG", 5)], []))

	kho["items"] = [dong("Hàng giả", "MA-HANG")]
	t = doc_lai()
	dl.ghi_ma_may(t["items"][0], "MA-MAY")
	t["items"][0]["item_code"] = "MON-DUNG"
	del ghi[:]
	t.save()
	la("máy đặt xong người đổi sang mã khác: học mã của người", ghi, [("Hàng giả", "MON-DUNG")])


@ca("v1356 nối dây: ba móc có thật, móc cũ còn nguyên; tin phiếu nhập chưa có hoá đơn đã gỡ hết")
def _day():
	g = {"__file__": os.path.join(GOI, "hooks.py")}
	src = open(g["__file__"], encoding="utf-8").read()
	exec(compile(src, "hooks.py", "exec"), g)
	for dt, sk, ham in (("Purchase Invoice", "after_insert", "khi_co_hoa_don"), ("Purchase Receipt", "on_submit", "khi_ghi_so_phieu"),
			("Purchase Invoice", "on_submit", "nhac_chua_noi")):
		la("%s %s" % (dt, sk), g["doc_events"][dt][sk].count("vagabond.chon_phieu_nhap." + ham), 1)
	dung("tin nhập kho còn", "vagabond.tin_kho.khi_ghi_so_phieu_nhap" in g["doc_events"]["Purchase Receipt"]["on_submit"])
	dung("nhịp mỗi giờ còn", any("vagabond.chon_phieu_nhap.tu_noi" in v for v in g["scheduler_events"]["cron"].values()))
	from vagabond import tin_gop
	from vagabond.khung.kiem_thu.thu_tin_kho_609 import tk as tin_kho
	from vagabond.khung.kiem_thu.thu_tin_zalo_604 import kz as kenh_zalo
	la("không còn lịch, hàm, mã tin", ("nhac_hang_ve_chua_hoa_don" in src, hasattr(tin_kho, "nhac_hang_ve_chua_hoa_don"),
		"tm_hang_ve_chua_hoa_don" in kenh_zalo.TIN, "tm_hang_ve_chua_hoa_don" in open(tin_gop.__file__, encoding="utf-8").read()), (False,) * 4)
	js = open(os.path.join(GOI, "public", "js", "cai_dat_loi_chung.js"), encoding="utf-8").read()
	dung("màn Cài đặt không còn ô tin này", "tm_hang_ve_chua_hoa_don" not in js)


@ca("v1356 màn gợi ý món: món có dòng phiếu nhập cùng lượng cùng tiền trong 30 ngày đứng trước món khác, phiếu xa hơn không được tính")
def _man_goi_y():
	dong = D(idx=1, name="d1", item_name="Tên hãng ghi", ten_hang_ncc="Tên hãng ghi", qty=10, amount=1000, description="")
	doc = types.SimpleNamespace(name="HD-GIẢ", supplier="NCC", company="CTY", posting_date="2026-12-20", items=[dong])
	phieu = [D(name="PN-MOI", posting_date="2026-12-21", dong=[_r(3, 3, 90, item_code="KHAC", item_name="Khác", qty=3, rate=30, uom="Kg")]),
		D(name="PN-GAN", posting_date="2026-12-18", dong=[_r(10, 10, 1000, item_code="DUNG", item_name="Đúng", qty=10, rate=100, uom="Kg")]),
		D(name="PN-XA", posting_date="2026-10-01", dong=[_r(10, 10, 1000, item_code="XA", item_name="Xa", qty=10, rate=100, uom="Kg")])]
	fr = um.MagicMock()
	fr.get_doc.return_value = doc
	fr.db.exists.return_value = None
	fr.get_all.return_value = []
	with um.patch.object(dc, "frappe", fr), um.patch.object(dc, "_kiem_quyen", lambda: None), um.patch.object(dc, "_mst_cua_to", lambda d: ""), \
			um.patch.object(dc, "_phieu_ung_vien", lambda d: phieu), um.patch.object(dc.dvt_mua, "mon_may_doan", lambda d: None):
		ds = dc.goi_y_mon("HD-GIẢ", 1)
	ds = ds["goi_y"]
	la("thứ tự", [x["item_code"] for x in ds][:1], ["DUNG"])
	dung("lý do nói tên phiếu", "PN-GAN" in ds[0]["vi_sao"])
	la("phiếu xa chỉ là món thường", [x["uu_tien"] for x in ds if x["item_code"] == "XA"], [1])

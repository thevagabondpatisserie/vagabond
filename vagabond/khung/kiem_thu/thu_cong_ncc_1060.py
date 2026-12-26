"""v1060 Cổng nhà cung cấp: bắt buộc đăng nhập bằng mã, công ty này không xem được công ty khác; Đơn mua hàng, Thanh toán,
Lịch nghỉ, quà đăng nhập lần đầu. Toàn dữ liệu giả. Chứng từ thật chạy ở bench (kiem_that/thu_cong_ncc_1060.py).
"""
import ast
import json
import os
import subprocess
import sys
import types
from unittest import mock

from vagabond import cong_ncc_muc_thuan as m
from vagabond import doi_chieu_ncc_thuan as t
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_doi_chieu_ncc_977 import GOI, _doc, _KhoGia


class _Kho(_KhoGia):
	def get(self, k):
		return self.d[k] if self._con(k) else None


def _nap():
	if "frappe.rate_limiter" not in sys.modules:
		sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
		sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)
	from vagabond import cong_ncc as cn
	return cn


class _Dong(dict):
	__getattr__ = dict.get
	__setattr__ = dict.__setitem__


@ca("v1060 phiên đăng nhập gắn cứng một công ty: chỉ có link, đổi phần đầu mã, hết hạn, đăng xuất, đổi email trên hồ sơ, gọi từ tên miền khác đều không đọc được gì")
def _phien():
	cn = _nap()
	kho, quyen = _Kho(), {("a@example.com", "NCC-A")}
	cong = {"aaaaaa1111": _Dong(name="aaaaaa1111", ncc="NCC-A", cong_ty="CT", lan_link=0), "bbbbbb2222": _Dong(name="bbbbbb2222", ncc="NCC-B", cong_ty="CT", lan_link=0)}
	req = types.SimpleNamespace(host="supplier.thevagabondpatisserie.com")
	fr = types.SimpleNamespace(cache=lambda: kho, local=types.SimpleNamespace(request=req), db=types.SimpleNamespace(get_value=lambda dt, ten, cot, as_dict=False: cong.get(ten) and _Dong(cong[ten])))
	with mock.patch.object(cn, "frappe", fr), mock.patch.object(cn, "_duoc_vao", lambda e, c: (e, c.ncc) in quyen):
		ma = cn.mo_phien(cong["aaaaaa1111"], "a@example.com")
		la("phiên đúng", (cn._cong(ma).ncc, cn._cong(ma).nguoi), ("NCC-A", "a@example.com"))
		dung("máy chủ không cất mã trần", all(ma not in str(k) + str(v) and ma[11:] not in str(k) + str(v) for k, v in kho.d.items()))
		la("chỉ có link, mã bịa, đổi sang công ty khác", [cn._cong(x) for x in ("aaaaaa1111", "aaaaaa1111-" + "0" * 40, "bbbbbb2222" + ma[10:], ma[:-1], "", None)], [None] * 6)
		for mien in ("app.thevagabondpatisserie.com", "order.thevagabondpatisserie.com", "thevagabondpatisserie.com", "hr.thevagabondpatisserie.com"):
			req.host = mien
			la("gọi từ %s" % mien, cn._cong(ma), None)
		req.host = "supplier.thevagabondpatisserie.com:443"
		quyen.clear()
		la("email bị gỡ khỏi hồ sơ thì phiên chết ngay", cn._cong(ma), None)
		quyen.add(("a@example.com", "NCC-A"))
		cong["aaaaaa1111"].lan_link = 1
		la("Thu mua đăng xuất mọi máy", cn._cong(ma), None)
		ma = cn.mo_phien(cong["aaaaaa1111"], "a@example.com")
		la("nhà cung cấp tự đăng xuất", (cn.dang_xuat(ma), cn._cong(ma)), ({"ok": 1}, None))
		ma = cn.mo_phien(cong["aaaaaa1111"], "a@example.com")
		kho.gio += cn.PHIEN_NGAY * 86400 + 1
		la("quá bảy ngày", cn._cong(ma), None)


@ca("v1060 mọi cửa của mục Đơn mua, Thanh toán, Lịch nghỉ: POST, giới hạn lượt, kiểm phiên trước tiên; không hàm nào ghi sổ hay sửa đơn")
def _cua():
	cay = ast.parse(_doc("cong_ncc_muc.py"))
	mo = [f for f in cay.body if isinstance(f, ast.FunctionDef) and any("whitelist" in ast.dump(d) for d in f.decorator_list)]
	la("sáu cửa", sorted(f.name for f in mo), ["don", "luu_lich", "tai_don", "thanh_toan", "tong", "tra_loi"])
	for f in mo:
		tt = " ".join(ast.unparse(d) for d in f.decorator_list)
		dung("%s: POST, có giới hạn lượt" % f.name, "methods=['POST']" in tt and "rate_limit(" in tt)
		than = [ast.unparse(x) for x in f.body if not (isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant))]
		la("%s kiểm phiên đầu tiên" % f.name, than[:2], ["c = _cong(ma)", "if not c:\n    return LINK_SAI"])
	for x in (".submit(", ".cancel(", "make_gl", "hen_lai(", 'set_value("Purchase'):
		dung("không có %s" % x, x not in _doc("cong_ncc_muc.py"))


@ca("v1060 mã số thuế: đơn vị phụ thuộc 13 số cùng pháp nhân với 10 số, căn cước 12 số để nguyên, rỗng là không biết")
def _mst():
	la("khoá", [t.khoa_mst(x) for x in ("0100000001", "0100000001-001", "0100000001001", "001000000001", "", None, "không có")], ["0100000001"] * 3 + ["001000000001", "", "", ""])


def _don(**k):
	return dict({"name": "D", "docstatus": 1, "status": "To Receive and Bill", "per_received": 0, "transaction_date": "2026-12-20", "vgb_huy": 0}, **k)


@ca("v1060 mỗi đơn vào đúng một nhóm; đơn cũ quá 14 ngày không bắt nhận bù; đơn đóng khi chưa giao là đã huỷ")
def _nhom():
	h = "2026-12-25"
	la("nhóm", [m.nhom_don(x, tl, h) for x, tl in ((_don(), None), (_don(), {"x": 1}), (_don(per_received=40), None), (_don(per_received=100), None), (_don(status="Completed", per_received=99), None),
		(_don(docstatus=2), None), (_don(vgb_huy=1), None), (_don(status="Closed"), None), (_don(status="Closed", per_received=30), None), (_don(transaction_date="2026-12-11"), None), (_don(transaction_date="2026-12-10"), None))],
		["cho", "giao", "giao", "xong", "xong", "huy", "huy", "huy", "xong", "cho", "giao"])


MON = [{"dong": "a", "ten": "Bơ mẫu", "dvt": "Kg", "sl": 10, "gia": 100, "con": 10}, {"dong": "b", "ten": "Sữa mẫu", "dvt": "Hộp", "sl": 5, "gia": 20, "con": 0}]


@ca("v1060 dấu của đơn đổi khi đổi lượng, giá, món, ngày hẹn gốc; nhận thêm hàng hay hẹn lại thì không đổi")
def _dau():
	d = {"name": "D", "hen_goc": "2026-12-28", "tong": 1100, "mon": MON}
	doi = lambda **k: dict(d, mon=[dict(MON[0], **k), MON[1]])
	goc = m.dau_don(d)
	dung("đổi", len({goc, m.dau_don(doi(sl=11)), m.dau_don(doi(gia=101)), m.dau_don(doi(ten="Bơ khác")), m.dau_don(dict(d, hen_goc="2026-12-29")), m.dau_don(dict(d, mon=MON[:1]))}) == 6)
	la("không đổi", {m.dau_don(doi(con=3, nhan=7)), m.dau_don(dict(d, hen="2026-12-30"))}, {goc})


@ca("v1060 ngày giao xin đổi và món thiếu: quá khứ, trùng hẹn, sớm hơn hẹn, số bằng hoặc lớn hơn phần chờ, món lạ, số âm đều hỏi lại; hết hàng là 0")
def _kiem():
	h = "2026-12-25"
	la("ngày được", m.kiem_ngay("2026-12-30", "2026-12-28", None, h), ("2026-12-30", None))
	la("ngày không được", [m.kiem_ngay(n, "2026-12-28", hl, h)[0] for n, hl in (("2026-12-24", None), ("2026-12-28", None), ("2026-12-30", "2026-12-30"), ("2026-12-26", None), ("", None), ("abc", None), ("2027-06-01", None))], [None] * 7)
	la("hết hàng và giao một phần", [m.kiem_thieu([{"dong": "a", "co": c}], MON)[0][0]["co"] for c in (0, 4.5, "2,5")], [0, 4.5, 2.5])
	la("không nhận", [m.kiem_thieu(x, MON)[0] for x in ([{"dong": "a", "co": 10}], [{"dong": "a", "co": -1}], [{"dong": "b", "co": 0}], [{"dong": "la", "co": 0}], [], None, "x", [{"dong": "a", "co": "nan"}], [{"dong": "a", "co": 1}, {"dong": "a", "co": 2}])], [None] * 9)
	la("câu", m.cau_tra_loi(m.THIEU, None, m.kiem_thieu([{"dong": "a", "co": 4.5}], MON)[0]), "Bơ mẫu: chỉ giao được 4,5 trên 10 Kg")


@ca("v1060 thanh toán: gom từng lần trả theo hoá đơn, trạng thái đúng cả khi lẻ xu; lịch nghỉ: để trống là xoá, ngược ngày hay quá dài thì hỏi lại")
def _tien_lich():
	g = m.gom_tra([dict(hd="H", ma="P2", loai_ct="Payment Entry", ngay="2026-12-02", tien=-300), dict(hd="H", ma="P1", loai_ct="Purchase Invoice", ngay="2026-12-01", tien=-100), dict(hd="H", ma="J", loai_ct="Journal Entry", ngay="2026-12-03", tien=0.001)])
	la("gom", [(x["ngay"], x["tien"], x["loai"]) for x in g["H"]], [("2026-12-01", 100, "Trừ hàng trả lại"), ("2026-12-02", 300, "Thanh toán")])
	la("trạng thái", [m.tt_hd(*x) for x in ((1000, 0), (1000, 0.3), (1000, 1000), (1000, 400), (-500, -500), (-500, 0))], ["xong", "xong", "chua", "mot_phan", "chua", "xong"])
	h = "2026-12-25"
	la("lịch được", m.kiem_lich("2027-02-03", "2027-02-14", "2027-01-31", h), (("2027-02-03", "2027-02-14", "2027-01-31"), None))
	la("xoá", m.kiem_lich("", None, "", h), ((None, None, None), None))
	la("không nhận", [m.kiem_lich(*x, h)[0] for x in (("2027-02-14", "2027-02-03", ""), ("2027-02-03", "", ""), ("2026-12-01", "2026-12-10", ""), ("2027-01-01", "2027-06-01", ""), ("2027-02-03", "2027-02-14", "2027-02-05"), ("2027-02-03", "2027-02-14", "x"))], [None] * 6)
	la("chạm kỳ nghỉ, tính cả hai đầu", [m.cham_nghi(x, "2027-02-03", "2027-02-14") for x in ("2027-02-02", "2027-02-03", "2027-02-14", "2027-02-15", None)], [False, True, True, False, False])


@ca("v1060 hai doctype mới chỉ quản trị đọc, chỉ mã app ghi được; mã quà có khoá duy nhất; chương trình quà dựng sẵn ở trạng thái tắt")
def _doctype():
	for d in ("vagabond_tra_loi_don_mua", "vagabond_qua_ncc"):
		j = json.loads(_doc("vagabond/doctype/%s/%s.json" % (d, d)))
		la("%s quyền" % d, j["permissions"], [{"read": 1, "report": 1, "role": "System Manager"}])
		la("%s field_order" % d, j["field_order"], [f["fieldname"] for f in j["fields"]])
		dung("%s chặn" % d, "vgb_cong_ncc" in _doc("vagabond/doctype/%s/%s.py" % (d, d)))
	la("khoá quà duy nhất", [f.get("unique") for f in j["fields"] if f["fieldname"] == "khoa"], [1])
	dung("dựng ở trạng thái tắt", '"bat": 0' in _doc("cong_ncc_muc.py"))


@ca("v1060 trang nhà cung cấp và khối trả lời trên màn Đơn mua hàng chạy thật bằng node")
def _node():
	k = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "cong_ncc_muc_1060.js")], capture_output=True, text=True, timeout=60)
	la("node", (k.stdout.strip()[-4:], k.stderr[-600:]), ("XONG", ""))


def _kho_bang(bang):
	"""frappe giả đọc bảng trong bộ nhớ và LỌC THẬT theo filters, để bỏ một điều kiện lọc là lộ ngay dòng của công ty khác."""
	so = {"=": lambda a, b: a == b, "!=": lambda a, b: a != b, ">": lambda a, b: a > b, "in": lambda a, b: a in b, "is": lambda a, b: bool(a) == (b == "set")}

	def khop(r, loc):
		return all(so[v[0]](r.get(k), v[1]) if isinstance(v, list) else r.get(k) == v for k, v in (loc or {}).items())

	def get_all(dt, filters=None, fields=None, pluck=None, limit_page_length=0, **k):
		return [r[pluck] if pluck else _Dong(r) for r in bang.get(dt, []) if khop(r, filters)][:limit_page_length or None]

	def exists(dt, loc):
		return bool(get_all(dt, loc if isinstance(loc, dict) else {"name": loc}))

	def get_value(dt, ten, cot, as_dict=False):
		r = (get_all(dt, {"name": ten}) or [None])[0]
		return r and (r if as_dict else r.get(cot))
	return types.SimpleNamespace(get_all=get_all, _dict=_Dong, db=types.SimpleNamespace(exists=exists, get_value=get_value))


@ca("v1060 email chỉ mở được đúng nhà cung cấp và đúng công ty của mình: email trùng hai mã số thuế, email chưa duyệt, email gõ tay lúc gửi thư đều không mở được")
def _quyen_vao():
	from vagabond import doi_chieu_ncc as dc
	cn = _nap()
	thu = {"NCC-A": "a@example.com", "NCC-B": "b@example.com", "NCC-C": "chung@example.com", "NCC-D": "chung@example.com", "NCC-A2": "nhom@example.com", "NCC-A3": "nhom@example.com"}
	mst = {"NCC-A": "0100000001", "NCC-B": "0100000002", "NCC-C": "0100000003", "NCC-D": "0100000004", "NCC-A2": "0100000005", "NCC-A3": "0100000005-001"}
	cong = [dict(name="c1", ncc="NCC-B", cong_ty="CT1", email="goi@example.com", xm_email="duyet@example.com", xm_duyet="ketoan"), dict(name="c2", ncc="NCC-D", cong_ty="CT1", email="", xm_email="chuaduyet@example.com", xm_duyet=None)]
	po = [dict(supplier=n, company="CT1", docstatus=1) for n in thu] + [dict(supplier="NCC-B", company="CT2", docstatus=1), dict(supplier="NCC-A", company="CT3", docstatus=0)]
	fr = _kho_bang({"Supplier": [dict(name=n, tax_id=x) for n, x in mst.items()], dc.DT_CONG: cong, "Purchase Order": po, "User": [dict(name="goi@example.com", enabled=1), dict(name="ql@example.com", enabled=1)]})
	fr.get_roles = lambda e: ["System Manager"] if e == "ql@example.com" else []
	thu_ncc = types.SimpleNamespace(ncc_co_email=lambda e: [n for n, x in thu.items() if x == e])
	xm = types.SimpleNamespace(email_ho_so=lambda n: [(thu[n], True)])
	with mock.patch.dict(sys.modules, {"vagabond.thu_ncc": thu_ncc}), mock.patch("vagabond.thu_ncc", thu_ncc, create=True), mock.patch.object(cn, "frappe", fr), mock.patch.object(cn, "xm", xm):
		vao = lambda e: [(c.ncc, c.cong_ty) for c in cn.cac_cong_cua(e)]
		la("đúng của mình, đơn nháp không tính", vao("a@example.com"), [("NCC-A", "CT1")])
		la("hai công ty mua", vao("b@example.com"), [("NCC-B", "CT1"), ("NCC-B", "CT2")])
		la("email nằm ở hai nhà cung cấp khác mã số thuế", (cn.ncc_theo_ho_so("chung@example.com")[1], vao("chung@example.com")), (True, []))
		la("hai hồ sơ cùng pháp nhân", vao("nhom@example.com"), [("NCC-A2", "CT1"), ("NCC-A3", "CT1")])
		la("Kế toán duyệt cho đúng một cặp", vao("duyet@example.com"), [("NCC-B", "CT1")])
		la("đề nghị chưa duyệt, email gõ lúc gửi thư, khách lạ", [vao(x) for x in ("chuaduyet@example.com", "goi@example.com", "khach@example.com")], [[], [], []])
		c = lambda n, ct: _Dong(ncc=n, cong_ty=ct)
		la("so đủ cả hai khoá", [cn._duoc_vao("duyet@example.com", c(*x)) for x in (("NCC-B", "CT1"), ("NCC-A", "CT1"), ("NCC-B", "CT2"))], [True, False, False])


@ca("v1060 hoá đơn ngoại tệ, công nợ theo dõi bằng VND: tổng, còn nợ, trạng thái cùng một đơn vị, không sinh khoản điều chỉnh giả")
def _ngoai_te():
	_nap()
	from vagabond import cong_ncc_muc as cm
	goc = dict(supplier="A", company="CT1", docstatus=1, is_opening="No", posting_date="2026-12-01", is_return=0)
	hd = [dict(goc, name="U1", bill_no="U1", currency="USD", grand_total=100, base_grand_total=2500000, outstanding_amount=2500000, credit_to="331"),
		dict(goc, name="U2", bill_no="U2", currency="USD", grand_total=40, base_grand_total=1000000, outstanding_amount=400000, credit_to="331"),
		dict(goc, name="U3", bill_no="U3", currency="USD", grand_total=10, base_grand_total=250000, outstanding_amount=10, credit_to="331U"),
		dict(goc, name="V1", bill_no="V1", currency="VND", grand_total=1000.6, rounded_total=1001, outstanding_amount=1001, credit_to="331")]
	fr = _kho_bang({"Purchase Invoice": hd, "Account": [dict(name="331", account_currency="VND"), dict(name="331U", account_currency="USD")]})
	fr.db.sql = lambda *a, **k: []
	so = {"A": [{"tien_te": "VND", "cuoi": 2901001}, {"tien_te": "USD", "cuoi": 10}]}
	with mock.patch.object(cm, "frappe", fr), mock.patch.object(cm.dc, "doc_so", lambda *a: so), mock.patch.object(cm, "nowdate", lambda: "2026-12-25"), mock.patch.object(cm, "_cong", lambda ma: _Dong(ncc="A", cong_ty="CT1")):
		k = cm.thanh_toan("p")
	la("từng tờ", [(x["ma"], x["tong"], x["con"], x["tien_te"], x["tt"], x["goc"]) for x in k["ds"]], [("U1", 2500000, 2500000, "VND", "chua", [100, "USD"]), ("U2", 1000000, 400000, "VND", "mot_phan", [40, "USD"]), ("U3", 10, 10, "USD", "chua", None), ("V1", 1001, 1001, "VND", "chua", None)])
	with mock.patch.object(cm, "frappe", fr), mock.patch.object(cm.dc, "doc_so", lambda *a: so), mock.patch.object(cm, "nowdate", lambda: "2026-12-25"), mock.patch.object(cm, "_cong", lambda ma: _Dong(ncc="A", cong_ty="CT1")), mock.patch.object(cm, "SO_HD", 1):
		cat = cm.thanh_toan("p")
	la("danh sách bị cắt: tổng vẫn cộng đủ mọi tờ còn nợ", (len(cat["ds"]), cat["het"], cat["tong"]), (1, 0, k["tong"]))
	la("tổng khớp sổ, không có điều chỉnh giả", [(x["tien_te"], x["con"], x["hoa_don"], x["khac"]) for x in k["tong"]], [("VND", 2901001, 2901001, 0), ("USD", 10, 10, 0)])


@ca("v1060 đơn mua, hoá đơn, tiền trả và kỳ đối chiếu chỉ lấy của đúng nhà cung cấp, đúng công ty; đơn nháp và phần giao dư không ra ngoài")
def _loc():
	_nap()
	from vagabond import cong_ncc as cn
	from vagabond import cong_ncc_muc as cm
	from vagabond import ncc_tra_loi as tl
	goc = dict(transaction_date="2026-12-20", schedule_date="2026-12-28", grand_total=1, currency="VND", status="To Receive and Bill", per_received=0, vgb_huy=0, vgb_du_tu_phieu="", owner="x")
	po = [dict(goc, name=n, supplier=s, company=c, docstatus=d, **k) for n, s, c, d, k in (("DUNG", "A", "CT1", 1, {}), ("NCC-KHAC", "B", "CT1", 1, {}), ("CTY-KHAC", "A", "CT2", 1, {}), ("NHAP", "A", "CT1", 0, {}))]
	po.append(dict(goc, name="GIAO-DU", supplier="A", company="CT1", docstatus=1, vgb_du_tu_phieu="PNK-1"))
	hd = [dict(name=n, supplier=s, company=c, docstatus=d, is_opening="No", bill_no=n, posting_date="2026-12-01", grand_total=5, outstanding_amount=5, currency="VND", is_return=0) for n, s, c, d in (("H1", "A", "CT1", 1), ("H2", "B", "CT1", 1), ("H3", "A", "CT2", 1), ("H4", "A", "CT1", 0))]
	fr, goi = _kho_bang({"Purchase Order": po, "Purchase Invoice": hd}), []
	fr.db.sql = lambda cau, bien=None, **k: goi.append((" ".join(cau.split()), bien)) or []
	so = []
	with mock.patch.object(cm, "frappe", fr), mock.patch.object(cn, "frappe", fr), mock.patch.object(cm, "ncc_tra_loi", types.SimpleNamespace(moi_nhat=lambda t, k=False: {}, hien=lambda r: None, COT_DON=tl.COT_DON, dau=lambda d, mon: "dau", dong_don=lambda ds: {}, DT=tl.DT)), \
			mock.patch.object(cm, "nowdate", lambda: "2026-12-25"), mock.patch.object(cm.dc, "doc_so", lambda *a: so.append(a) or {}), mock.patch.object(cm, "_cong", lambda ma: _Dong(ncc="A", cong_ty="CT1") if ma == "p" else None):
		c = _Dong(ncc="A", cong_ty="CT1")
		la("danh sách", [d["name"] for d in cm._cac_don(c)], ["DUNG"])
		la("gõ tay mã đơn", [bool(cm._mot_don(c, d["name"])[0]) for d in po], [True, False, False, False, False])
		la("dấu cũ thì không nhận trả lời", cm.tra_loi.__name__ and _cu(cm), "don_doi")
		la("hoá đơn", [x["so_hd"] for x in cm.thanh_toan("p")["ds"]], ["H1"])
		dung("tiền trả lọc đúng hai khoá", "party_type='Supplier' and party=%s and company=%s" in goi[-1][0] and goi[-1][1] == ("A", "CT1"))
		la("sổ cái đúng công ty và nhà cung cấp", (so[0][0], so[0][3]), ("CT1", "A"))
		cn._bb(c, "KY-1")
		dung("kỳ đối chiếu lọc đúng hai khoá", "name=%s and ncc=%s and cong_ty=%s" in goi[-1][0] and goi[-1][1][:3] == ("KY-1", "A", "CT1"))


def _cu(cm):
	with mock.patch.object(cm.ncc_tra_loi, "khoa_don", lambda d: True, create=True):
		return cm.tra_loi("p", don="DUNG", dau="dau-cu", loai="nhan", ten_nguoi="Trần Mẫu").get("ly_do")


@ca("v1060 Codex #1039: đơn đổi sau khi nhà cung cấp trả lời thì câu cũ hết hiệu lực ở màn Thu mua, không duyệt được; người khác sửa đơn đúng lúc chờ khoá cũng bị chặn")
def _het_hieu_luc():
	from vagabond import don_mua_cho, ncc_tra_loi as tl
	don = _Dong(name="D1", schedule_date="2026-12-28", grand_total=1100, docstatus=1, status="To Receive and Bill", per_received=0, transaction_date="2026-12-24", vgb_huy=0, vgb_hen_lai=None)
	mon = [dict(name="a", parent="D1", parenttype="Purchase Order", item_name="Bơ mẫu", qty=10, received_qty=0, uom="Kg", rate=110, amount=1100)]
	cau = _Dong(name="T1", don="D1", trang_thai=m.CHO_TM, loai=m.NGAY, ngay="2026-12-30", mon="[]", dau="")
	fr = _kho_bang({"Purchase Order": [don], "Purchase Order Item": mon, tl.DT: [cau]})
	khoa, doc = [], []
	thuong = fr.db.get_value

	def gv(dt, ten, cot, as_dict=False, for_update=False):
		if for_update:
			khoa.append(ten)
			return _Dong(thuong(dt, ten, cot, True), **sua)
		return _Dong(thuong(dt, ten, cot, True)) if as_dict else thuong(dt, ten, cot)
	fr.db.get_value, fr.throw = gv, _nem
	fr.get_doc = lambda dt, ten, **k: doc.append(dt) or (cau if dt == tl.DT else _Dong(add_comment=lambda *a: None))
	fr.utils, fr.session = types.SimpleNamespace(escape_html=str), types.SimpleNamespace(user="u")
	sua, hen = {}, []
	quyen = types.SimpleNamespace(chan_neu_khong_thu_mua=lambda v: None)
	with mock.patch.object(tl, "frappe", fr), mock.patch.object(tl, "nowdate", lambda: "2026-12-25"), mock.patch.object(tl, "now_datetime", lambda: "2026-12-25 10:00:00"), mock.patch.object(tl, "luu", lambda d, them=False: d), \
			mock.patch.dict(sys.modules, {"vagabond.quyen_phan_he": quyen}), mock.patch("vagabond.quyen_phan_he", quyen, create=True), mock.patch.object(don_mua_cho, "hen_lai", lambda *a: hen.append(a[:2])):
		cau["dau"] = tl.dau(don, tl.dong_don(["D1"])["D1"])
		la("đúng đơn: màn thấy", (list(tl.con_hieu_luc(["D1"])), tl.don_cho_xu(["D1"])), (["D1"], {"D1"}))
		for ten, bang, k, v in (("đổi số lượng", mon[0], "qty", 12), ("đổi giá", mon[0], "rate", 100), ("đổi ngày hẹn gốc", don, "schedule_date", "2026-12-29"), ("đơn huỷ", don, "docstatus", 2), ("đơn đóng", don, "status", "Closed"), ("đã nhận đủ", don, "per_received", 100)):
			cu, bang[k] = bang[k], v
			la("%s: màn không còn mời duyệt" % ten, tl.don_cho_xu(["D1"]), set())
			la("%s: bấm từ màn cũ bị chặn" % ten, _loi(tl.xu, "T1"), True)
			bang[k] = cu
		sua["grand_total"] = 1300
		la("người khác vừa sửa lúc chờ khoá", (tl.khoa_don("D1"), _loi(tl.xu, "T1")), (False, True))
		sua.clear()
		la("chưa ghi gì khi bị chặn", (cau.trang_thai, hen), (m.CHO_TM, []))
		tl.xu("T1", dong_y=1)
		la("đơn y nguyên thì duyệt được", (cau.trang_thai, hen), (m.DONG_Y, [("D1", "2026-12-30")]))


def _nem(cau, *a, **k):
	raise ValueError(cau)


def _loi(ham, *a):
	try:
		ham(*a)
	except ValueError:
		return True
	return False


@ca("v1060 hook tên miền chạy thật: supplier chặn đăng nhập, danh sách, tệp và ô cmd ở mọi đường; hàm của cổng đi tiếp; hr giữ như cũ")
def _hook():
	from vagabond.khung.kiem_thu.thu_ten_mien_605 import _chay_hook, _Req
	n, h = "supplier.thevagabondpatisserie.com", "hr.thevagabondpatisserie.com"
	dich = lambda *a, **k: getattr(_chay_hook(_Req(*a[:2], method="POST"), **k)[0], "code", None)
	la("chặn", [dich(n, d) for d in ("/api/method/login", "/api/resource/Supplier", "/api/method/vagabond.cong_ncc_khac.x", "/login", "/app", "/bep", "/banh", "/private/files/x.pdf")], [302] * 8)
	la("cửa của cổng, trang, tệp giao diện", [dich(n, d) for d in ("/", "/api/method/vagabond.cong_ncc.vao", "/api/method/vagabond.cong_ncc_muc.don", "/assets/vagabond/x.css")], [None] * 4)
	la("ô cmd", [dich(n, d, form={"cmd": "login"}) for d in ("/", "/api/method/vagabond.cong_ncc.vao")], [302] * 2)
	la("hr như cũ", (dich(h, "/api/method/ping"), dich(h, "/app")), (None, 302))


@ca("v1064 thư mã đăng nhập mang banner Đăng nhập cổng nhà cung cấp, thư mã xác nhận công nợ giữ banner Đối chiếu công nợ")
def _banner_ma():
	_nap()
	from vagabond import cong_ncc as cn
	from vagabond import thu_khung as k
	xm, thu = cn.xm, []
	fr = types.SimpleNamespace(sendmail=lambda **x: thu.append(x), db=types.SimpleNamespace(get_value=lambda *a: "Công ty Mẫu"),
		cache=lambda: types.SimpleNamespace(make_key=lambda x: x, delete=lambda *a: 1, set=lambda *a, **b: 1, getset=lambda *a: None, expire=lambda *a: 1))
	with mock.patch.object(xm, "frappe", fr), mock.patch.object(cn, "frappe", fr), mock.patch.object(k, "khung", lambda tieu, than, **x: k.khung_thuan(tieu, than, banner=x["banner"])), \
			mock.patch.object(cn, "cac_cong_cua", lambda e: [_Dong(ncc="A", cong_ty="CT1")]), mock.patch.object(cn, "_dem_vao", lambda *a: 1), mock.patch.object(cn, "_bam_vao", lambda *a: "bam"):
		cn.phat_ma_vao("a@example.com")
		xm.gui_thu_ma("a@example.com", "A", "123456")
	la("mỗi thư một banner", [["banner-%s.png" % b in x["message"] for b in ("dang_nhap_cong_ncc", "doi_chieu_cong_no")] for x in thu], [[True, False], [False, True]])

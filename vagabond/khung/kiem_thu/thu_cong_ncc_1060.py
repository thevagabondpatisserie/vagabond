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

# -*- coding: utf-8 -*-
"""v1253: khách sỉ trả công nợ thì đơn sỉ là đơn công nợ, kể cả đơn đặt trước khi bật.

Anh Việt 30/12/2026 17:17: "nếu như khách này là thuộc hệ công nợ" thì đơn không được đứng ở Chờ
chuyển khoản. Ca chốt:
  1. chỉ đơn trả trước đang chờ, chưa có phiếu thu nào (kể cả nháp) mới đổi;
  2. khớp tiền về TRƯỚC, đọc lại sau khoá rồi mới đổi; có phiếu giao thì thôi;
  3. bật cuối kỳ đổi mọi đơn đang mở, một đơn hỏng không kéo đơn khác; tắt thì không đổi gì;
  4. màn Đơn hàng: chữ công nợ, cờ chờ chốt ngày, đơn sỉ quá hạn vẫn hiện khi mở mặc định.
Sổ cái đối chiếu ở kiem_that/thu_si_cong_no_1253.py. Dữ liệu giả hết.
"""

import json
import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
_fr = sys.modules["frappe"]
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import banh_si as bs, so_don, so_don_thuan as t  # noqa: E402

HOM = "2026-12-30"


@ca("v1253 đơn nào đổi sang công nợ: khách cuối kỳ, trả trước, đang chờ tiền, chưa có phiếu thu; thiếu một điều là giữ nguyên")
def _duoc():
	ok = {"tra_truoc": 1, "trang_thai": "cho_tt", "phieu": []}
	la("đủ điều kiện", bs.sang_cong_no_duoc(1, ok), True)
	la("khách trả trước, hoặc ô trống", [bs.sang_cong_no_duoc(k, ok) for k in (0, None, "0")], [False] * 3)
	for ten, sai in (("đã là công nợ", {"tra_truoc": 0}), ("đủ tiền chờ giao", {"trang_thai": "cho_giao"}), ("đã giao", {"trang_thai": "da_giao"}),
			("đã huỷ", {"trang_thai": "da_huy"}), ("có phiếu nháp", {"phieu": [{"docstatus": 0}]}), ("có phiếu ghi sổ", {"phieu": [{"docstatus": 1}]})):
		la(ten, bs.sang_cong_no_duoc(1, dict(ok, **sai)), False)


@ca("v1253 ngày vào số Bếp của đơn chuyển sang công nợ: từ ngày chuyển, không lùi về ngày đặt; đơn công nợ từ đầu vẫn từ ngày đặt")
def _vao_bep():
	la("chuyển sau ngày đặt", bs.ngay_vao_bep(False, "2026-12-27 09:00:00", None, HOM), bs.ngay_iso(HOM))
	la("công nợ từ đầu", bs.ngay_vao_bep(False, "2026-12-27 09:00:00", None), bs.ngay_iso("2026-12-27"))
	la("trả trước không đọc ngày chuyển", bs.ngay_vao_bep(True, "2026-12-27 09:00:00", None, HOM), None)


class _Don:
	def __init__(self, cuoi_ky=1, tien_ve=False, phieu_giao=(), dl=None):
		self.cuoi_ky, self.tien_ve, self.phieu_giao, self.buoc, self.ghi = cuoi_ky, tien_ve, phieu_giao, [], {}
		self.dl = dl or {"giao": {"dia_chi": "1 Đường Giả"}}

	def chay(self):
		def gv(dt, n, k=None, **kw):
			if dt == "Customer":
				return self.cuoi_ky
			self.buoc.append("doc_khoa" if kw.get("for_update") else "doc_thuong")
			return _fr._dict(customer="KH-GIA", vgb_si_du_lieu=json.dumps(self.dl))

		def khop(n):
			self.buoc.append("khop")
			self.co = self.tien_ve

		def tom(n, khoa=False):
			self.buoc.append("tom_khoa" if khoa else "tom_thuong")
			return {"ma": "BSI-GIA", "tra_truoc": 1, "trang_thai": "cho_tt", "phieu": [{"docstatus": 0}] if self.tien_ve else [],
				"ngay_lam": "2026-12-31", "ngay_hen": "2027-01-01"}
		with mock.patch.object(bs, "_khoa_don", lambda n: self.buoc.append("khoa")), mock.patch.object(_fr.db, "get_value", gv), \
				mock.patch.object(bs, "khop_don", khop), mock.patch.object(bs, "tom_tat", tom), \
				mock.patch.object(bs, "_phieu_giao_cua", lambda n, khoa=False: self.phieu_giao), mock.patch.object(bs, "_hom_nay", lambda: HOM), \
				mock.patch.object(_fr.db, "set_value", lambda dt, n, v, *a, **k: self.ghi.update(v)), \
				mock.patch.object(_fr, "get_doc", lambda *a: _fr._dict(add_comment=lambda *b: self.buoc.append("ghi_chu"))), \
				mock.patch.object(bs, "_do_lai_giu_cho", lambda *n: self.buoc.append("giu_cho")), \
				mock.patch.object(bs.si_van_don, "dong_bo_kem", lambda n: self.buoc.append("van_don")):
			return bs.sang_cong_no("SO-GIA")


@ca("v1253 đổi một đơn: khoá, khớp tiền về, đọc lại sau khoá rồi mới ghi; giữ nguyên địa chỉ giao; tiền vừa về, có phiếu giao, khách trả trước thì không ghi gì")
def _mot_don():
	d = _Don()
	la("trả mã đơn", d.chay(), "BSI-GIA")
	la("đúng thứ tự", d.buoc, ["khoa", "doc_khoa", "khop", "tom_khoa", "ghi_chu", "giu_cho", "van_don"])
	la("cách trả", d.ghi["vgb_si_tt"], "Công nợ")
	la("giữ địa chỉ, thêm ngày chuyển", json.loads(d.ghi["vgb_si_du_lieu"]), {"giao": {"dia_chi": "1 Đường Giả"}, "cong_no_tu": HOM})
	for ten, x in (("tiền vừa về", _Don(tien_ve=True)), ("đã có phiếu giao", _Don(phieu_giao=("DN-1",))), ("khách trả trước", _Don(cuoi_ky=0))):
		la(ten, (x.chay(), x.ghi), ("", {}))


@ca("v1253 bật cuối kỳ: đổi mọi đơn đang mở, đơn hỏng không kéo đơn khác, có câu báo; tắt, hoặc chỉ đổi số Zalo thì không đụng đơn nào")
def _bat():
	loc, loi = [], []

	def mot(n):
		if n == "SO-2":
			raise RuntimeError("hỏng giả")
		return {"SO-1": "BSI-1", "SO-3": "BSI-3"}.get(n, "")

	def goi(**k):
		with mock.patch.object(bs, "_kiem_quyen_sales", lambda: None), mock.patch.object(_fr.db, "exists", lambda *a: True, create=True), \
				mock.patch.object(_fr.db, "set_value", lambda *a, **kw: None), mock.patch.object(_fr.db, "commit", lambda: None), \
				mock.patch.object(_fr.db, "rollback", lambda *a, **kw: None, create=True), mock.patch.object(_fr, "get_doc", lambda *a: _fr._dict(add_comment=lambda *b: None)), \
				mock.patch.object(_fr, "log_error", lambda *a, **kw: loi.append(a), create=True), mock.patch.object(_fr, "get_traceback", lambda: "", create=True), \
				mock.patch.object(_fr, "get_all", lambda dt, filters=None, **kw: loc.append(filters) or ["SO-1", "SO-2", "SO-3", "SO-4"]), \
				mock.patch.object(bs, "sang_cong_no", mot):
			return bs.luu_khach("KH-GIA", **k)
	kq = goi(cuoi_ky=1)
	la("hai đơn đổi", kq["don_cong_no"], ["BSI-1", "BSI-3"])
	dung("câu báo có mã", "2 đơn" in kq["nhac"] and "BSI-3" in kq["nhac"])
	la("một lỗi được ghi", len(loi), 1)
	la("chỉ đơn trả trước của đúng khách", (loc[0]["customer"], loc[0]["vgb_si_tt"], loc[0]["docstatus"]), ("KH-GIA", "Trả trước", 1))
	del loc[:]
	la("tắt cuối kỳ", (goi(cuoi_ky=0), loc), ({"ok": 1}, []))
	la("chỉ bật đặt web", (goi(dat_web=1), loc), ({"ok": 1}, []))


@ca("v1253 nhịp 5 phút: khách cuối kỳ thì đổi sang công nợ, khách còn lại chỉ khớp tiền; mỗi đơn đi đúng một đường")
def _nhip():
	di = []
	with mock.patch.object(_fr, "get_all", lambda dt, **k: ["KH-CK"] if dt == "Customer" else [{"name": "SO-1", "customer": "KH-CK"}, {"name": "SO-2", "customer": "KH-TT"}]), \
			mock.patch.object(bs, "sang_cong_no", lambda n: di.append(("cn", n))), mock.patch.object(bs, "khop_don", lambda n: di.append(("khop", n))), \
			mock.patch.object(_fr.db, "commit", lambda: None), mock.patch.object(bs.si_van_don, "quet", lambda: None):
		bs.quet()
	la("đúng đường", di, [("cn", "SO-1"), ("khop", "SO-2")])


@ca("v1253 màn Đơn hàng Madeleine: cờ công nợ, cờ chờ chốt ngày; đơn sỉ còn mở quá hạn vẫn hiện khi mở mặc định, đã giao hay xem ngày riêng thì không")
def _man():
	def d(ma, ngay, tt="cho_giao", lich="da_chot", tra=0):
		return {"name": "SO-" + ma, "ma": ma, "ngay_hen": ngay, "khach": "Quán Giả", "trang_thai": tt, "lich": lich, "lich_nhan": "Chờ xếp lịch",
			"nhan": "Chờ giao", "tra_truoc": tra, "tong": 81000, "dong": [{"ma": "M%d" % i, "ten": "Bánh %d" % i, "sl": i} for i in range(1, 7)]}
	ds = [d("A", "2026-12-31"), d("B", "2026-12-31", lich="cho_xep"), d("C", "2026-12-31", tt="cho_tt", tra=1), d("CU", "2026-12-01"), d("XONG", "2026-12-01", tt="da_giao")]
	from vagabond import si_van_don

	def doc(*a):
		with mock.patch.object(bs, "ds_don", lambda: {"rows": ds}), mock.patch.object(si_van_don, "chua_toi", lambda m: set()):
			return so_don._doc_si("2026-12-23", "2027-01-30", *a)
	r = {x["ma"]: x for x in doc(True)}
	la("mặc định: có đơn quá hạn còn mở, không có đơn đã giao", sorted(r), ["A", "B", "C", "CU"])
	la("xem khoảng ngày riêng: đúng khoảng", [x["ma"] for x in doc()], ["A", "B", "C"])
	la("công nợ", [r[k]["cong_no"] for k in "ABC"], [1, 1, 0])
	la("chờ chốt ngày", [r[k]["cho_xep"] for k in "ABC"], [0, 1, 0])
	la("đủ sáu món", [len(r["A"]["mon"]), sum(m["sl"] for m in r["A"]["mon"])], [6, 21])
	la("không báo thu tiền của khách công nợ", t.chot_thu(dict(r["A"], thu=None))["nhan_thu"], "Khách trả công nợ, không thu khi giao")
	la("đơn trả trước, đơn huỷ không ghi câu đó", [t.chot_thu(dict(r[k], thu=None, **x))["nhan_thu"] for k, x in (("C", {}), ("A", {"tt": "da_huy"}))], ["", ""])

"""v1066, trên ERPNext thật: bộ hồ sơ chứng từ của một kỳ, đọc tệp thật, nén thật.

Chứng từ và tệp do ca tự tạo rồi dời ngày sang năm 2098, nên khi chạy trên site thật kỳ đang xét chỉ có
bản ghi của ca. Bản vá chỉ chạy trên đúng dòng File của ca.
"""
import io
import zipfile
from unittest.mock import patch

import frappe
from frappe.utils import today

from vagabond import bao_cao, bo_ho_so as bo, ten_ho_so as th
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_bao_bi_1013 import _the_gioi
from vagabond.khung.kiem_that.thu_don_mua_1056 import _loi, _pdf
from vagabond.khung.kiem_that.thu_mua_hddt_227 import _luu, _nguon
from vagabond.khung.kiem_that.thu_thue_mua_1054 import _dung, _po

TU, DEN = "2098-12-01", "2098-12-31"


def _tep(dt, ma, ten):
	b = _pdf()
	return _luu(frappe.get_doc({"doctype": "File", "file_name": ten, "content": b, "is_private": 1,
		"attached_to_doctype": dt, "attached_to_name": ma})), b


def _don(ngay):
	w = _the_gioi()
	po = _po(w, _dung(w, 8), today())
	frappe.db.set_value("Purchase Order", po.name, "transaction_date", ngay)
	return po


def _tai(p):
	try:
		bo.tai(TU, DEN, p["nhom"], p["so"], p["dau"])
		return zipfile.ZipFile(io.BytesIO(frappe.local.response.filecontent)), frappe.local.response.filename
	finally:
		for k in ("filename", "filecontent", "type"):
			frappe.local.response.pop(k, None)


def _bang(z):
	from openpyxl import load_workbook

	ten = next(n for n in z.namelist() if n.startswith("danh-muc"))
	return [list(r) for r in load_workbook(io.BytesIO(z.read(ten))).active.iter_rows(values_only=True)]


@ca("v1066 thật: bộ của tháng có đúng tệp theo ngày chứng từ, ruột nguyên vẹn, ngày đầu và ngày cuối tháng đều vào; tờ hoá đơn bán ra không vào")
def _bo():
	dau, cuoi, sau = _don(TU), _don(DEN), _don("2099-01-01")
	f1, b1 = _tep("Purchase Order", dau.name, "scan 1.pdf")
	_tep("Purchase Order", cuoi.name, "scan 2.pdf")
	_tep("Purchase Order", sau.name, "scan 3.pdf")
	vao, ra = _nguon([], 0, 100000), _nguon([], 0, 100000)
	for h, loai in ((vao, "Đầu vào"), (ra, "Đầu ra")):
		frappe.db.set_value("MInvoice Invoice", h.name, {"ngay_lap": DEN, "loai": loai})
		_tep("MInvoice Invoice", h.name, "hd.pdf")
	kq = bao_cao.chay("BC20", ky="tuy_chon", tu=TU, den=DEN)
	la("danh mục", sorted((d["ma"], d["ten_loai"], d["giay"]) for d in kq["dong"]), sorted([(dau.name, "Đơn mua hàng", "Chứng từ khác"),
		(cuoi.name, "Đơn mua hàng", "Chứng từ khác"), (vao.name, "Hoá đơn điện tử đầu vào", "Hoá đơn")]))
	la("một phần", [(p["nhom"], p["so"], p["so_tep"]) for p in kq["bo_tep"]], [("mua-hang", 1, 3)])
	z, ten = _tai(kq["bo_tep"][0])
	la("tên bộ", ten, "ho-so_%s_%s_mua-hang_1.zip" % (TU, DEN))
	duong = "2098/12/Don-mua-hang/%s/%s" % (dau.name, frappe.db.get_value("File", f1.name, th.O_TEN))
	dung("đúng chỗ, đúng tên", duong in z.namelist())
	la("ruột nguyên vẹn", z.read(duong) == b1, True)
	b = _bang(z)
	la("bảng danh mục đủ dòng, không dòng lỗi", (len(b), [r[-1] for r in b[1:]]), (4, [None] * 3))
	la("bảng khớp tệp trong bộ", sorted(r[0] for r in b[1:]), sorted(n for n in z.namelist() if not n.startswith("danh-muc")))
	_tep("Purchase Order", dau.name, "them.pdf")
	dung("có tệp mới thì mời mở lại", "vừa có thay đổi" in _loi(lambda: _tai(kq["bo_tep"][0])))


@ca("v1066 thật: tệp mất trên máy chủ và tệp không được mở thì ghi vào danh mục, các tệp khác vẫn tải được")
def _hong():
	po = _don("2098-12-10")
	f1, _b = _tep("Purchase Order", po.name, "a.pdf")
	f2, _b = _tep("Purchase Order", po.name, "b.pdf")
	f3, _b = _tep("Purchase Order", po.name, "c.pdf")
	p = bao_cao.chay("BC20", ky="tuy_chon", tu=TU, den=DEN)["bo_tep"][0]
	frappe.db.set_value("File", f1.name, "file_url", "/private/files/kt1066-khong-co.pdf")
	Tep, goc = type(f2), type(f2).is_downloadable
	with patch.object(Tep, "is_downloadable", lambda s: False if s.name == f2.name else goc(s)):
		z, _ten = _tai(p)
	la("còn một tệp", len(z.namelist()), 2)
	loi = {r[0].rsplit("/", 1)[1]: r[-1] for r in _bang(z)[1:]}
	ten = lambda f: frappe.db.get_value("File", f.name, th.O_TEN)  # noqa: E731
	dung("tệp mất", "không đọc được" in loi[ten(f1)])
	dung("không có quyền", "không có quyền" in loi[ten(f2)])
	la("tệp lành", loi[ten(f3)], None)


@ca("v1066 thật: mọi loại chứng từ trong bộ đều đọc được trên cấu trúc thật; vai không phải kế toán bị chặn")
def _quyen():
	for _k, _t, loai in bo.NHOM:
		for dt, _ten, o in loai:
			if frappe.db.exists("DocType", dt):
				la(dt, len(bo._doc_loai(dt, o, "2097-01-01", "2097-01-31")[0]), 0)
	with patch.object(frappe, "get_roles", lambda *a: ["Vagabond Bao cao", "Purchase Manager"]):
		dung("chạy", "chỉ mở cho Kế toán" in _loi(lambda: bao_cao.chay("BC20")))
		dung("tải", "chỉ mở cho Kế toán" in _loi(lambda: bo.tai(TU, DEN, "mua-hang", 1, "x")))


@ca("v1066 thật: bản vá trả tệp hoá đơn điện tử về hàng đặt tên, nhịp quét đặt lại đúng loại và đối tác; chạy lại không đổi")
def _va():
	from vagabond.patches import v1066_ten_hoa_don_dien_tu as v

	hd = _nguon([], 0, 100000)
	f, _b = _tep("MInvoice Invoice", hd.name, "hd.pdf")
	frappe.db.set_value("File", f.name, {th.O_TEN: "X_chung-tu_1.pdf", th.O_LOAI: "chung-tu"})
	v.execute([f.name])
	la("quét lại", th.quet([f.name]), 1)
	ten = frappe.db.get_value("File", f.name, th.O_TEN)
	la("tên mới", ten, "%s_hoa-don_%s_1.pdf" % (hd.name, th.gon(hd.nguoi_mua_ban, th.DAI_DOI_TAC)))
	v.execute([f.name])
	la("chạy lại", frappe.db.get_value("File", f.name, th.O_TEN), ten)

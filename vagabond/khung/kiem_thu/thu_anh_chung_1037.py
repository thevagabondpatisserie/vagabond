# -*- coding: utf-8 -*-
"""v1040: một ảnh dùng cho nhiều chứng từ, mỗi chứng từ phải nhận đúng dòng tệp của mình.

25/12/2026: nhiều phiếu thanh toán nội bộ đính cùng một ảnh. Frappe tạo mỗi phiếu
một dòng File nhưng chung đường dẫn; mã cũ đọc một dòng (dòng mới nhất) nên mọi
phiếu lập trước báo "Biên nhận ... thuộc chứng từ khác", không mở, không duyệt,
không trả lại, không huỷ được. Dữ liệu trong ca là dữ liệu giả.
"""
import json
import pathlib
import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from vagabond import de_nghi_chi as dc
from vagabond import tep_dinh_kem as td
from vagabond.khung.kiem_thu.nen import ca, dung, la

ANH = "/private/files/vgbtep-anh-gia.jpg"


class D(dict):
	__getattr__ = dict.get
	__setattr__ = dict.__setitem__

	def is_new(self):
		return bool(self.get("moi"))


def _tep(ten, phieu="", nguoi="lap@vi-du.vn", o="", dt=None):
	return D(name=ten, file_url=ANH, file_name="vgbtep-anh-gia.jpg", owner=nguoi, is_private=1,
		attached_to_doctype=(dt or dc.DT) if phieu else "", attached_to_name=phieu, attached_to_field=o)


def _gia(kho, nguoi="lap@vi-du.vn", vai=()):
	"""Bảng File giả, xếp dòng MỚI NHẤT trước như Frappe v16."""
	def get_all(dt, filters=None, fields=None, pluck=None, **k):
		ra = [r for r in kho if all(
			r.get(c) == v for c, v in (filters or {}).items() if not isinstance(v, (list, tuple)))]
		return [r.get(pluck) for r in ra] if pluck else ra

	def get_value(dt, loc, *a, **k):
		if dt == dc.DT:
			return D(quy_tac_317=1, trang_thai=dc.TT_CHO_DUYET)
		return next(iter(get_all(dt, loc)), None)

	f = td.frappe
	return (
		patch.object(f, "get_all", get_all), patch.object(f.db, "get_value", get_value),
		patch.object(f, "session", SimpleNamespace(user=nguoi)),
		patch.object(td, "_vai", lambda: set(vai)), patch.object(dc, "_vai", lambda *a: set(vai)),
		patch.object(dc, "_kem_dm", lambda d: dict(d)),
	)


def _chay(kho, ham, **k):
	ps = _gia(kho, **k)
	for p in ps:
		p.start()
	try:
		return ham()
	finally:
		for p in ps:
			p.stop()


def _loi(ham):
	try:
		ham()
	except Exception as e:
		return str(e)
	return ""


def _phieu(ma, tt=dc.TT_CHO_DUYET, tep=(ANH,), **k):
	return D(name=ma, nguoi_tao="lap@vi-du.vn", loai_nghiep_vu=dc.NV_CHI_PHI, trang_thai=tt,
		cac_khoan=[D(tep=list(tep))], **k)


@ca("v1040 ba phiếu chung một ảnh: phiếu nào cũng soát qua, không chỉ phiếu lập sau cùng")
def _ba_phieu():
	kho = [_tep("F3", "P3"), _tep("F2", "P2"), _tep("F1", "P1")]
	for ma in ("P1", "P2", "P3"):
		p = _phieu(ma)
		def soat():
			with patch.object(dc.frappe, "get_doc", return_value=p):
				return dc._phieu_kiem_317(p)["_so_tep_phieu"]
		la("phiếu %s" % ma, _loi(lambda: la("đếm tệp", _chay(kho, soat, nguoi="duyet@vi-du.vn"), 1)), "")


@ca("v1040 ảnh chỉ thuộc phiếu khác, hoặc của người khác còn treo: vẫn chặn")
def _van_chan():
	def soat(p):
		return lambda: dc._phieu_kiem_317(p)
	moi = _phieu(None, dc.TT_NHAP, moi=1)
	dung("ảnh của phiếu khác", "thuộc chứng từ khác" in _loi(lambda: _chay([_tep("F1", "P1")], soat(moi))))
	dung("không có dòng tệp nào", "không tồn tại" in _loi(lambda: _chay([], soat(moi))))
	dung("tệp treo của người khác", "người tải" in _loi(
		lambda: _chay([_tep("F1", nguoi="khac@vi-du.vn")], soat(moi))))
	la("hai người cùng tải một ảnh: nhận dòng của mình dù người kia tải sau", _loi(
		lambda: _chay([_tep("F2", nguoi="khac@vi-du.vn"), _tep("F1")], soat(moi))), "")
	la("có dòng treo của mình thì nhận", _loi(
		lambda: _chay([_tep("F2", "P1"), _tep("F1")], soat(moi))), "")


@ca("v1040 biên nhận hỏng: vẫn xem, trả lại, huỷ được; duyệt và gửi lại thì chặn")
def _duong_ra():
	kho = [_tep("F1", "P1")]
	cu = _phieu("P9")
	def soat(tt, **k):
		p = _phieu("P9", tt)
		def chay():
			with patch.object(dc.frappe, "get_doc", return_value=cu):
				return dc._phieu_kiem_317(p, **k)
		return _loi(lambda: _chay(kho, chay))
	la("mở xem", soat(dc.TT_CHO_DUYET, chi_xem=True), "")
	la("trả lại", soat(dc.TT_TRA_LAI), "")
	la("huỷ", soat(dc.TT_HUY), "")
	dung("duyệt sang kế toán vẫn chặn", "thuộc chứng từ khác" in soat(dc.TT_CHO_KE_TOAN))
	dung("gửi duyệt lại vẫn chặn", "thuộc chứng từ khác" in soat(dc.TT_TRA_LAI, gui=True))
	cu.cac_khoan = [D(tep=[])]
	dung("nhét ảnh phiếu khác vào lúc trả lại vẫn chặn", "thuộc chứng từ khác" in soat(dc.TT_TRA_LAI))


@ca("v1040 buộc tệp: lấy dòng treo của mình dù dòng mới nhất thuộc phiếu khác, không cướp dòng của phiếu khác")
def _buoc():
	ghi = []
	def gan(kho, o="tep_dinh_kem"):
		ghi[:] = []
		with patch.object(td.frappe.db, "set_value", lambda dt, ten, gt, **k: ghi.append((ten, gt["attached_to_name"])), create=True):
			return _chay(kho, lambda: td.gan_vao(dc.DT, "P2", o, [ANH]))
	la("trả đường dẫn", gan([_tep("F2", "P1"), _tep("F1")]), [ANH])
	la("đúng dòng treo", ghi, [("F1", "P2")])
	la("đã buộc rồi thì thôi", (gan([_tep("F3", "P3"), _tep("F2", "P2", o="tep_dinh_kem")]), ghi), ([ANH], []))
	dung("chỉ có dòng của phiếu khác thì chặn", "đang thuộc chứng từ P1" in _loi(lambda: gan([_tep("F1", "P1")])))
	gan([_tep("F2"), _tep("F1", "P2", o="o_khac")], o="o_unc")
	la("ảnh đã ở ô khác, tải lại vào ô này thì buộc dòng mới", ghi, [("F2", "P2")])


@ca("v1040 gỡ ảnh đang soạn: gỡ đúng một dòng treo, ảnh ở phiếu khác và khoản khác còn nguyên")
def _go():
	xoa = []
	def go(kho, **k):
		xoa[:] = []
		with patch.object(td.frappe, "delete_doc", lambda dt, ten, **kk: xoa.append(ten), create=True):
			return _loi(lambda: _chay(kho, lambda: td.go_ra(ANH), **k))
	la("không lỗi", go([_tep("F3"), _tep("F2", "P1"), _tep("F1")]), "")
	la("một dòng treo", xoa, ["F3"])
	dung("chỉ còn dòng của phiếu thì không gỡ", "đã gắn vào chứng từ" in go([_tep("F2", "P1")]) and not xoa)
	dung("dòng treo của người khác thì không gỡ", "người tải" in go([_tep("F1", nguoi="khac@vi-du.vn")]) and not xoa)


@ca("v1040 nhắc phiếu khác dùng cùng ảnh: người lập chỉ thấy phiếu của mình, bỏ phiếu đã huỷ")
def _nhac():
	hoi = []
	def get_all(dt, filters=None, pluck=None, **k):
		if dt == "File":
			la("không tính chính nó", filters["attached_to_name"], ["!=", "P2"])
			return ["P1"]
		hoi.append(filters)
		return [D(name="P1", ten_khoan_chi="Thưởng giả", tong_tien=500000, so_tien=500000, trang_thai=dc.TT_CHO_DUYET)]
	for vai, rieng in ((set(), "lap@vi-du.vn"), (set(dc.VAI_KE_TOAN), None)):
		with patch.object(dc.frappe, "get_all", get_all), patch.object(dc, "_vai", lambda *a: vai), \
				patch.object(dc.frappe, "session", SimpleNamespace(user="lap@vi-du.vn")):
			ra = dc._phieu_chung_anh(_phieu("P2"))
		la("một phiếu", [(r["ma"], r["tien"]) for r in ra], [("P1", 500000)])
		la("bỏ phiếu huỷ", hoi[-1]["trang_thai"], ["!=", dc.TT_HUY])
		la("lọc người lập", hoi[-1].get("nguoi_tao"), rieng)
	la("phiếu không ảnh thì không hỏi", dc._phieu_chung_anh(_phieu("P2", tep=())), [])


@ca("v1040 màn phiếu (Codex #1013): mục nhắc chỉ in 3 phiếu, phần còn lại bấm mới mở, không mất phiếu nào")
def _nhac_gon():
	tep = pathlib.Path(dc.__file__).parent / "public/js/bep/16-mua-hang.js"
	ma = """var s=require('fs').readFileSync(process.argv[1],'utf8');
var i=s.indexOf('function ttnbKhoiTrung('),j=s.indexOf('\\nasync function ttnbCt(');
var h=String,money=String;eval(s.slice(i,j));
process.stdout.write(JSON.stringify([0,3,12].map(function(n){var ds=[];for(var k=1;k<=n;k++)ds.push({ma:'P'+k+'_',ten:'T',tien:1});
var t=ttnbKhoiTrung(ds),mo=t.split('<details>')[0],dem=function(x){return (x.match(/data-ttnbtrung=/g)||[]).length;};
return [dem(mo),dem(t),(t.match(/Xem thêm \\d+ phiếu/)||[''])[0]];})));"""
	r = subprocess.run(["node", "-e", ma, str(tep)], capture_output=True, text=True, timeout=30)
	if r.returncode:
		raise AssertionError(r.stderr[-800:])
	la("số dòng đang mở, tổng số dòng, chữ nút", json.loads(r.stdout),
		[[0, 0, ""], [3, 3, ""], [3, 12, "Xem thêm 9 phiếu"]])

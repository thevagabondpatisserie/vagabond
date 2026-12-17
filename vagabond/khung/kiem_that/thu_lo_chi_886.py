"""v886 Lô chi MB trên ERPNext thật: ô UNC cả lô nhận tệp zip UNC của BIZ MBBank.

Anh Việt 17/12/2026: kế toán bấm "Đính UNC cả lô" chọn tệp zip tải từ BIZ
MBBank thì màn báo "Tệp nặng quá 12 MB", không đính được. Ca chứng minh trên
ERPNext thật:
  - lô đã có bảng kết quả MB: đính zip thì zip thành UNC cả lô, máy đính đúng
    từng tờ vào từng hồ sơ; đính lại không đính thêm;
  - lô chưa có bảng: zip chỉ được lưu, không tờ nào vào hồ sơ; tải bảng kết
    quả (PDF) sau thì máy đính từ zip đã lưu;
  - zip mang tờ khác số tham chiếu lô thì từ chối cả tệp, không đính gì;
  - zip không có tờ UNC nào thì từ chối.

Cách ly: hồ sơ, hoá đơn, ngân hàng, tệp GIẢ của ca (theo ca v848); dòng thời
gian lô bị chặn trong ca; phép kiểm cuối chứng minh bản ghi thật giữ nguyên.
"""
import io
import json
import zipfile

import frappe
from unittest.mock import patch

from vagabond import lo_chi as lc
from vagabond.khung.kiem_that.nen import ca, la, dung, cong_ty
from vagabond.khung.kiem_that.thu_lo_chi_848 import (_bang_chu, _ho_so_chung, _khoa_pdf, _lo_da_xuat, _nap,
	_pdf_gia, _ref_gia, _tep_gia, _unc_chu)
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _ngan_hang_gia


def _dinh(lo, ten_tep, chu):
	"""Bấm Đính UNC cả lô với một tệp của ca; _chu_pdf trả chữ theo tệp."""
	theo_khoa = {_khoa_pdf(b): c for b, c in chu.items()}
	with patch.object(lc, "_chu_pdf", lambda b: chu.get(b) or theo_khoa.get(_khoa_pdf(b), "")), patch.object(lc, "_vet", lambda *a, **k: None):
		return lc.dinh_unc_lo(lo["ma"], json.dumps([ten_tep]))


def _dung_lo(tien, khoa):
	tk_ba = _ngan_hang_gia(cong_ty())
	cap = [_ho_so_chung(tk_ba, t, unc=False) for t in tien]
	lo = _lo_da_xuat([h.name for _hd, h in cap])
	ref = _ref_gia()
	ft = ["2688%010d" % (khoa * 10 + i) for i in range(len(tien))]
	chu = {}
	z = io.BytesIO()
	with zipfile.ZipFile(z, "w") as zz:
		for (_hd, h), t, f in zip(cap, tien, ft):
			b = _pdf_gia("unc886-" + h.name)
			chu[b] = _unc_chu(ref, h.name, t, f)
			zz.writestr("99990001_FT%s.pdf" % f, b)
	bang = _pdf_gia("bang886-" + lo["ma"])
	chu[bang] = _bang_chu(ref, [(h.name, t, True, f) for (_hd, h), t, f in zip(cap, tien, ft)])
	return cap, lo, ref, ft, chu, z.getvalue(), bang


def _so_unc_mb(cap):
	from vagabond.tra_tien_app import ds_unc_tho

	return [sum(1 for x in ds_unc_tho(h.name) if (x.file_name or "").startswith("UNC-MB-")) for _hd, h in cap]


@ca("v886 lô chi (anh Việt 17/12): đính tệp zip UNC của MB ở ô UNC cả lô khi lô đã có bảng kết quả: zip là UNC cả lô, máy đính đúng từng tờ vào hồ sơ; đính lại không đính thêm")
def _zip_sau_bang():
	truoc = _dem_that()
	tien = [1370000, 2515000]
	cap, lo, _ref, ft, chu, z, bang = _dung_lo(tien, 1)
	man = _nap(lo, [_tep_gia("Ket qua giao dich - 886.pdf", bang)], chu)
	la("bảng trước, chưa đính tờ nào", (man["nap"]["thanh_cong"], man["nap"]["unc_moi"]), (2, 0))
	t = _tep_gia("unc-886.zip", z)
	man = _dinh(lo, t, chu)
	la("đính zip: hai tờ vào hồ sơ", (man["nap"]["unc_moi"], man["nap"]["chua_ref"], man["nap"]["unc_bo"]), (2, 0, []))
	la("zip là UNC cả lô", frappe.db.get_value(lc.DT, lo["ma"], "unc_lo_tep"), t)
	la("mỗi hồ sơ đúng một tờ MB", _so_unc_mb(cap), [1, 1])
	from vagabond.tra_tien_app import ds_unc_tho
	for (_hd, h), f in zip(cap, ft):
		dung("%s đúng tờ FT của mình" % h.name, all((x.file_name or "").startswith("UNC-MB-FT%s-" % f) for x in ds_unc_tho(h.name)))
	man = _dinh(lo, _tep_gia("unc-886-lai.zip", z), chu)
	la("đính lại không đính thêm", (man["nap"]["unc_moi"], _so_unc_mb(cap)), (0, [1, 1]))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v886 lô chi: đính zip UNC khi lô chưa có bảng kết quả MB thì chỉ lưu, không tờ nào vào hồ sơ; tải bảng kết quả sau thì máy đính từ zip đã lưu")
def _zip_truoc_bang():
	truoc = _dem_that()
	tien = [1380000, 2525000]
	cap, lo, _ref, _ft, chu, z, bang = _dung_lo(tien, 2)
	t = _tep_gia("unc-886-truoc.zip", z)
	man = _dinh(lo, t, chu)
	la("lưu zip, báo chưa có bảng", (man["nap"]["chua_ref"], man["nap"]["so_to"], man["nap"]["unc_moi"]), (1, 2, 0))
	la("zip là UNC cả lô", frappe.db.get_value(lc.DT, lo["ma"], "unc_lo_tep"), t)
	la("chưa tờ nào vào hồ sơ", _so_unc_mb(cap), [0, 0])
	man = _nap(lo, [_tep_gia("Ket qua giao dich - 886b.pdf", bang)], chu)
	la("tải bảng: máy đính từ zip đã lưu", (man["nap"]["thanh_cong"], man["nap"]["unc_moi"], man["nap"]["unc_bo"]), (2, 2, []))
	la("mỗi hồ sơ đúng một tờ MB", _so_unc_mb(cap), [1, 1])
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v886 lô chi: zip có tờ khác số tham chiếu lô thì từ chối cả tệp; zip không có tờ UNC nào cũng từ chối; zip lệch đã lưu không chặn việc tải bảng")
def _zip_sai():
	truoc = _dem_that()
	tien = [1390000]
	cap, lo, _ref, ft, chu, z, bang = _dung_lo(tien, 3)
	# zip lệch số tham chiếu đính lúc chưa có bảng: được lưu (chưa so được)
	z_khac = io.BytesIO()
	with zipfile.ZipFile(z_khac, "w") as zz:
		b = _pdf_gia("unc886-khac-" + cap[0][1].name)
		chu[b] = _unc_chu(_ref_gia(), cap[0][1].name, tien[0], ft[0])
		zz.writestr("99990001_FT%s.pdf" % ft[0], b)
	_dinh(lo, _tep_gia("unc-886-khac.zip", z_khac.getvalue()), chu)
	man = _nap(lo, [_tep_gia("Ket qua giao dich - 886c.pdf", bang)], chu)
	la("bảng vẫn lưu, zip lệch bị bỏ", (man["nap"]["thanh_cong"], man["nap"]["unc_moi"]), (1, 0))
	dung("báo zip đã đính lệch số tham chiếu", any("số tham chiếu" in x for x in man["nap"]["unc_bo"]))
	la("không tờ nào vào hồ sơ", _so_unc_mb(cap), [0])
	# đính zip lệch khi đã có bảng: từ chối cả tệp
	frappe.db.savepoint("ca886")
	try:
		_dinh(lo, _tep_gia("unc-886-khac-2.zip", z_khac.getvalue()), chu)
		dung("zip khác số tham chiếu bị từ chối", False)
	except frappe.ValidationError as e:
		frappe.db.rollback(save_point="ca886")
		dung("báo tờ không mang số tham chiếu lô", "số tham chiếu" in str(e))
	la("vẫn không tờ nào vào hồ sơ", _so_unc_mb(cap), [0])
	# zip không có tờ UNC MB
	z_rong = io.BytesIO()
	with zipfile.ZipFile(z_rong, "w") as zz:
		zz.writestr("ghi-chu.txt", b"khong phai unc")
	frappe.db.savepoint("ca886")
	try:
		_dinh(lo, _tep_gia("unc-886-rong.zip", z_rong.getvalue()), chu)
		dung("zip không có tờ UNC bị từ chối", False)
	except frappe.ValidationError as e:
		frappe.db.rollback(save_point="ca886")
		dung("báo không có tờ uỷ nhiệm chi", "không có tờ uỷ nhiệm chi" in str(e))
	# zip đúng thì đính được
	man = _dinh(lo, _tep_gia("unc-886-dung.zip", z), chu)
	la("zip đúng đính một tờ", (man["nap"]["unc_moi"], _so_unc_mb(cap)), (1, [1]))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


def _dinh_to(lo, ds, zip_ten, chu):
	"""Bấm Đính UNC cả lô như màn v889: trình duyệt đã giải nén, gửi từng tờ."""
	theo_khoa = {_khoa_pdf(b): c for b, c in chu.items()}
	with patch.object(lc, "_chu_pdf", lambda b: chu.get(b) or theo_khoa.get(_khoa_pdf(b), "")), patch.object(lc, "_vet", lambda *a, **k: None):
		return lc.dinh_unc_lo(lo["ma"], json.dumps(ds), zip_ten=zip_ten)


@ca("v889 lô chi (anh Việt 17/12: zip 12 MB bị máy chủ trả 413): trình duyệt gửi từng tờ, máy chủ gộp thành zip UNC cả lô kể cả khi zip vượt trần tải lên, đính đúng tờ vào hồ sơ, xoá tờ tạm; tờ của chứng từ khác bị từ chối")
def _to_le():
	from frappe.core.api import file as api_file
	from vagabond.khung.kiem_that.nen import _DA_TAO

	truoc = _dem_that()
	tien = [1410000, 2535000]
	cap, lo, _ref, ft, chu, z, bang = _dung_lo(tien, 4)
	_nap(lo, [_tep_gia("Ket qua giao dich - 889.pdf", bang)], chu)
	to = []
	with zipfile.ZipFile(io.BytesIO(z)) as zz:
		for i in zz.infolist():
			to.append(_tep_gia(i.filename, zz.read(i)))
	# Tờ đã gắn chứng từ khác: từ chối, không gộp gì.
	frappe.db.set_value("File", to[0], {"attached_to_doctype": "Vagabond Ho So TT", "attached_to_name": cap[0][1].name}, update_modified=False)
	frappe.db.savepoint("ca889")
	try:
		_dinh_to(lo, to, "UNC_LO_889.zip", chu)
		dung("tờ của chứng từ khác bị từ chối", False)
	except frappe.ValidationError as e:
		frappe.db.rollback(save_point="ca889")
		dung("báo tờ không phải tờ vừa tải", "không phải tờ bạn vừa tải" in str(e))
	frappe.db.set_value("File", to[0], {"attached_to_doctype": None, "attached_to_name": None}, update_modified=False)
	la("chưa tờ nào vào hồ sơ", _so_unc_mb(cap), [0, 0])
	# Trần tải lên của site nhỏ hơn zip gộp: tệp do máy chủ ghi vẫn lưu được.
	with patch.object(api_file, "get_max_file_size", lambda: 100):
		man = _dinh_to(lo, to, "UNC_LO_889.zip", chu)
	la("đính hai tờ", (man["nap"]["unc_moi"], man["nap"]["chua_ref"], _so_unc_mb(cap)), (2, 0, [1, 1]))
	ten_zip = frappe.db.get_value(lc.DT, lo["ma"], "unc_lo_tep")
	_DA_TAO.append(("File", ten_zip))
	g = frappe.get_doc("File", ten_zip)
	la("UNC cả lô là zip gộp gắn vào lô", (g.file_name.startswith("UNC_LO_889"), g.attached_to_doctype, g.attached_to_name, g.is_private), (True, lc.DT, lo["ma"], 1))
	with zipfile.ZipFile(io.BytesIO(lc._byte_tep(g))) as zz:
		# Tên tờ có thể mang đuôi mã băm Frappe dán khi trùng tên tệp đã có
		# (bench lượt 2): so đúng nội dung từng tờ, không so tên.
		goc = zipfile.ZipFile(io.BytesIO(z))
		la("zip gộp đủ tờ, đúng từng byte", sorted(zz.read(n) for n in zz.namelist()), sorted(goc.read(n) for n in goc.namelist()))
	la("tờ tạm đã xoá", [frappe.db.exists("File", n) for n in to], [None] * len(to))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)

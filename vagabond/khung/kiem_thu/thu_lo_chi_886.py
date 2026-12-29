# -*- coding: utf-8 -*-
"""v886 Lô chi MB: ô UNC cả lô nhận tệp zip UNC của BIZ MBBank.

Anh Việt 17/12/2026: bấm "Đính UNC cả lô" chọn tệp zip tải từ BIZ MBBank thì
màn báo "Tệp nặng quá 12 MB nên máy không nhận". Zip UNC cả lô (mỗi lệnh một
tờ) thường quá 12 MB.

Ca chốt:
  - màn thật (hanh_vi/unc_lo_zip_886.js): bấm nút, chọn zip 13 MB thì tải lên
    và gọi đính; zip quá 30 MB, PDF quá 12 MB chặn trên màn; màn và máy chủ
    (kiem_zip_unc_lo) cùng một giới hạn;
  - _unc_lo_tu_zip: lô có số tham chiếu thì đính đúng tờ vào đúng hồ sơ; chưa
    có thì chỉ lưu, không đính; tờ lệch số tham chiếu hay zip không có tờ UNC
    thì từ chối, không đính tờ nào.
Dữ liệu trong ca là dữ liệu giả.
"""

import io
import os
import subprocess
import zipfile
from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import lo_chi as lc  # noqa: E402

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MB = 1024 * 1024


@ca("v886 giới hạn tệp ô UNC cả lô: zip tới 30 MB nhận, quá thì từ chối; PDF vẫn 12 MB")
def _gioi_han():
	la("zip 13 MB nhận", lc.kiem_zip_unc_lo("UNC_LO.ZIP", 13 * MB), "")
	la("zip đúng 30 MB nhận", lc.kiem_zip_unc_lo("unc.zip", 30 * MB), "")
	dung("zip 31 MB từ chối", "quá 30 MB" in lc.kiem_zip_unc_lo("unc.zip", 31 * MB))
	dung("zip rỗng từ chối", "rỗng" in lc.kiem_zip_unc_lo("unc.zip", 0))
	dung("tệp pdf không qua đường zip", "không phải tệp zip" in lc.kiem_zip_unc_lo("unc.pdf", MB))
	la("la_zip", [lc.la_zip(x) for x in ("a.zip", " A.ZIP ", "a.pdf", "zip", None)], [True, True, False, False, False])


@ca("v886, v889 màn (Codex #843; zip 12 MB bị máy chủ trả 413): giải nén trên máy, gửi từng tờ; nạp thật 01-khung-app.js và 19-ho-so-tt.js, bấm Đính UNC cả lô chọn zip 13 MB thì tải lên và gọi đính; zip 31 MB, PDF 13 MB chặn trên màn; chưa có bảng thì báo cách tải bảng (hanh_vi/unc_lo_zip_886.js)")
def _man():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "unc_lo_zip_886.js")],
		capture_output=True, text=True, timeout=120)
	dung("bộ hành vi chạy đạt:\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0)
	dung("đủ 37 ca", "37 ca dat, 0 ca hong" in r.stdout)


@ca("v886 màn và máy chủ cùng một giới hạn zip UNC cả lô")
def _cung_so():
	import re

	with open(os.path.join(GOI, "public", "js", "bep", "19-ho-so-tt.js"), encoding="utf-8") as f:
		m = re.search(r"\nvar LC_ZIP_UNC_LO_MB = (\d+);", f.read())
	la("cùng số", int(m.group(1)) if m else None, lc.ZIP_UNC_LO_TOI_DA_MB)
	with open(os.path.join(GOI, "public", "js", "bep", "19-ho-so-tt.js"), encoding="utf-8") as f:
		js = f.read()
	so = {k: int(re.search(r"\nvar %s = (\d+);" % k, js).group(1)) for k in ("LC_ZIP_TOI_DA_TO", "LC_PDF_TOI_DA_MB", "LC_ZIP_GIAI_TOI_DA_MB")}
	la("giới hạn tờ giải nén trên máy trùng máy chủ", so, {"LC_ZIP_TOI_DA_TO": lc.ZIP_TOI_DA_TEP,
		"LC_PDF_TOI_DA_MB": lc.PDF_TOI_DA_BYTE // MB, "LC_ZIP_GIAI_TOI_DA_MB": lc.ZIP_TOI_DA_BYTE // MB})


def _zip(ds):
	z = io.BytesIO()
	with zipfile.ZipFile(z, "w") as zz:
		for ten, b in ds:
			zz.writestr(ten, b)
	return z.getvalue()


def _chay(lo, b, chu, ref):
	"""Gọi _unc_lo_tu_zip với tệp zip b; ghi lại các tờ được đính."""
	dinh = []
	f = SimpleNamespace(file_name="unc-gia.zip", name="F-GIA")
	with patch.object(lc, "_byte_tep", lambda _f: b), \
			patch.object(lc, "_chu_pdf", lambda x: chu.get(x, "")), \
			patch.object(lc, "_kq_mb", lambda _lo: {"ref": ref, "dong": []} if ref else {}), \
			patch.object(lc, "_lo_cua_ref", lambda r: {ref: {lo.name}} if ref else {}), \
			patch.object(lc, "_dinh_unc_mb", lambda hs, ten, bb, ft, ma: dinh.append((hs, ft)) or True):
		ra = lc._unc_lo_tu_zip(lo, f)
	return ra, dinh


def _lo():
	dong = [SimpleNamespace(ho_so="APP-261299-000901", so_tien=1500000), SimpleNamespace(ho_so="APP-261299-000902", so_tien=2750000)]
	return SimpleNamespace(name="LC-261299-001", dong=dong, get=lambda k, d=None: None)


def _unc(ref, so, tien, ft):
	return "ỦY NHIỆM CHI\n(Payment Order)\n%s\nVAGABOND APP 261299 %s THANH TOAN\n%s VND\nFT%s" % (ref, so, "{:,.0f}".format(tien), ft)


REF = "202612999900000001"


@ca("v886 _unc_lo_tu_zip: lô có số tham chiếu thì đính đúng tờ vào đúng hồ sơ; chưa có thì chỉ lưu; tờ lệch hay zip rỗng thì từ chối")
def _tu_zip():
	b1, b2 = b"%PDF-gia-1", b"%PDF-gia-2"
	chu = {b1: _unc(REF, "000901", 1500000, "26880000000001"), b2: _unc(REF, "000902", 2750000, "26880000000002")}
	z = _zip([("99990001_FT26880000000001.pdf", b1), ("99990001_FT26880000000002.pdf", b2)])
	ra, dinh = _chay(_lo(), z, chu, REF)
	la("đính đúng tờ vào đúng hồ sơ", sorted(dinh), [("APP-261299-000901", "FT26880000000001"), ("APP-261299-000902", "FT26880000000002")])
	la("tóm tắt", (ra["unc_moi"], ra["so_to"], ra["chua_ref"], ra["unc_bo"]), (2, 2, 0, []))
	ra, dinh = _chay(_lo(), z, chu, "")
	la("chưa có số tham chiếu: chỉ lưu, không đính", (ra["chua_ref"], ra["so_to"], ra["unc_moi"], dinh), (1, 2, 0, []))
	chu_lech = dict(chu)
	chu_lech[b2] = _unc("202612999900000002", "000902", 2750000, "26880000000002")
	try:
		_chay(_lo(), z, chu_lech, REF)
		dung("tờ lệch số tham chiếu bị từ chối", False)
	except fr.ValidationError as e:
		dung("báo số tham chiếu", "số tham chiếu" in str(e))
	try:
		_chay(_lo(), _zip([("ghi-chu.txt", b"x")]), chu, REF)
		dung("zip không có tờ UNC bị từ chối", False)
	except fr.ValidationError as e:
		dung("báo không có tờ uỷ nhiệm chi", "không có tờ uỷ nhiệm chi" in str(e))
	chu_lt = dict(chu)
	chu_lt[b2] = _unc(REF, "000902", 2700000, "26880000000002")
	ra, dinh = _chay(_lo(), z, chu_lt, REF)
	la("tờ lệch tiền không đính, báo lại", (len(dinh), len(ra["unc_bo"])), (1, 1))


@ca("v889 tên tệp zip UNC cả lô gộp lại: bỏ đường dẫn, luôn đuôi .zip, rỗng thì theo mã lô")
def _ten_zip():
	la("giữ tên", lc.ten_zip_unc_lo("UNC_LC-261299-001.zip", "LC-1"), "UNC_LC-261299-001.zip")
	la("bỏ đường dẫn", lc.ten_zip_unc_lo("C:\\tai ve\\unc.ZIP", "LC-1"), "unc.ZIP")
	la("thêm đuôi", lc.ten_zip_unc_lo("unc", "LC-1"), "unc.zip")
	la("rỗng", lc.ten_zip_unc_lo("  ", "LC-1"), "UNC-lo-LC-1.zip")


@ca("v889 Codex #847: giới hạn tờ giải nén giữ như đường zip máy chủ (mỗi tờ 8 MB, tổng 80 MB, 200 tờ), không áp trần zip 30 MB lên dữ liệu chưa nén")
def _gioi_han_to():
	tong, loi = 0, []
	for i in range(8):
		loi.append(lc.kiem_to_unc_lo(8, "to%d.pdf" % i, 4 * MB, tong))
		tong += 4 * MB
	la("tám tờ 4 MB (32 MB) nhận", loi, [""] * 8)
	dung("tờ 9 MB từ chối", "quá 8 MB" in lc.kiem_to_unc_lo(1, "to.pdf", 9 * MB, 0))
	dung("tổng quá 80 MB từ chối", "quá 80 MB" in lc.kiem_to_unc_lo(30, "to.pdf", 3 * MB, 78 * MB))
	dung("201 tờ từ chối", "quá 200" in lc.kiem_to_unc_lo(201, "to.pdf", MB, 0))


@ca("v889 Codex #847 vòng 2: Tải kết quả từ MB cộng dồn giới hạn qua mọi tờ lẻ trình duyệt gửi (21 tờ 4 MB, tờ 9 MB, quá 205 tờ bị từ chối)")
def _gom_mb():
	nho = [("bang.pdf", b"%PDF-bang"), ("to1.pdf", b"%PDF-1"), ("unc.zip", _zip([("a.pdf", b"%PDF-a"), ("b.pdf", b"%PDF-b")]))]
	la("bảng, tờ lẻ và zip nhỏ nhận đủ", [t for t, _b in lc._gom_pdf_mb(nho)], ["bang.pdf", "to1.pdf", "a.pdf", "b.pdf"])
	to4 = b"%PDF" + b"x" * (4 * MB - 4)
	for ten, ds, cau in (
		("21 tờ 4 MB (84 MB)", [("t%d.pdf" % i, to4) for i in range(21)], "quá 80 MB"),
		("một tờ 9 MB", [("to.pdf", b"%PDF" + b"x" * (9 * MB))], "quá 8 MB"),
		("206 tờ", [("t%d.pdf" % i, b"%PDF-n") for i in range(206)], "hơn 205"),
	):
		try:
			lc._gom_pdf_mb(ds)
			dung(ten + " bị từ chối", False)
		except fr.ValidationError as e:
			dung(ten + ": báo " + cau, cau in str(e))
	la("205 tờ nhỏ nhận", len(lc._gom_pdf_mb([("t%d.pdf" % i, b"%PDF-n") for i in range(205)])), 205)


@ca("v889 bench #847: tệp zip gộp do máy chủ ghi không chịu trần tải lên kể cả trên Frappe v16 chưa có cờ skip_file_size_check")
def _bo_tran():
	class Tep:
		def __init__(self):
			self.flags = SimpleNamespace()

		def check_max_file_size(self):
			raise fr.ValidationError("File size exceeded")

	g = Tep()
	lc._bo_tran_tai_len(g, 12 * MB)
	la("hàm kiểm của đúng tệp này trả cỡ tệp, không nổ", g.check_max_file_size(), 12 * MB)
	dung("vẫn đặt cờ cho Frappe nhánh mới", g.flags.skip_file_size_check is True)
	try:
		Tep().check_max_file_size()
		dung("tệp khác vẫn chịu trần", False)
	except fr.ValidationError:
		dung("tệp khác vẫn chịu trần", True)


@ca("v889 Codex #847 vòng 3: Tải kết quả từ MB đọc dần từng tệp, vượt trần thì dừng, không đọc các tệp sau vào bộ nhớ")
def _gom_mb_doc_dan():
	da_doc = []
	to8 = b"%PDF" + b"x" * (8 * MB - 4)
	tep = {"F%d" % i: SimpleNamespace(name="F%d" % i, file_name="t%d.pdf" % i, owner="ketoan@gia.vn", attached_to_doctype=None, attached_to_name=None) for i in range(12)}

	def doc(f):
		da_doc.append(f.name)
		return to8

	lo = SimpleNamespace(name="LC-261299-001")
	with patch.object(fr, "get_doc", lambda dt, ten: tep[ten]), patch.object(lc, "_byte_tep", doc), \
			patch.object(fr, "session", SimpleNamespace(user="ketoan@gia.vn")):
		try:
			lc._gom_pdf_mb(lc._tep_cua_lo(sorted(tep, key=lambda k: int(k[1:])), lo))
			dung("12 tờ 8 MB bị từ chối", False)
		except fr.ValidationError as e:
			dung("báo quá 80 MB", "quá 80 MB" in str(e))
	la("dừng ở tờ thứ 11 (vượt 80 MB), không đọc tờ 12", len(da_doc), 11)

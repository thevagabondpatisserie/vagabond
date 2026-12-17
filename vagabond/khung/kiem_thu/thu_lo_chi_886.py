# -*- coding: utf-8 -*-
"""v886 Lô chi MB: ô UNC cả lô nhận tệp zip UNC của BIZ MBBank.

Anh Việt 17/12/2026: bấm "Đính UNC cả lô" chọn tệp zip tải từ BIZ MBBank thì
màn báo "Tệp nặng quá 12 MB nên máy không nhận". Zip UNC cả lô (mỗi lệnh một
tờ) thường quá 12 MB.

Ca chốt:
  - màn (lcKiemTepUncLo) và máy chủ (kiem_zip_unc_lo) cùng một giới hạn zip
    30 MB; PDF, ảnh vẫn 12 MB; ô chọn tệp nhận zip;
  - _unc_lo_tu_zip: lô có số tham chiếu thì đính đúng tờ vào đúng hồ sơ; chưa
    có thì chỉ lưu, không đính; tờ lệch số tham chiếu hay zip không có tờ UNC
    thì từ chối, không đính tờ nào.
Dữ liệu trong ca là dữ liệu giả.
"""

import io
import json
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


@ca("v886 màn: lcKiemTepUncLo cùng số với máy chủ, zip 13 MB không còn bị chặn 12 MB, ô chọn tệp nhận zip")
def _man():
	js = r"""
const fs = require('fs'), vm = require('vm');
const src = fs.readFileSync(process.argv[1], 'utf8');
function layHam(ten) {
  let dau = src.indexOf('\nfunction ' + ten + '('); dau += 1;
  const i = src.indexOf('{', dau); let sau = 0;
  for (let j = i; j < src.length; j++) { if (src[j] === '{') sau++; else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); } }
}
const a = src.indexOf('\nvar LC_ZIP_UNC_LO_MB = ');
const bien = src.slice(a + 1, src.indexOf('\n', a + 1));
const ctx = vm.createContext({});
vm.runInContext(bien + '\n' + layHam('lcKiemTepUncLo') + '\n' + layHam('lcChonTepUncLo'), ctx);
const MB = 1048576, k = ctx.lcKiemTepUncLo;
console.log(JSON.stringify({
  so: ctx.LC_ZIP_UNC_LO_MB,
  zip13: k('UNC lo.zip', 13 * MB), zip31: k('UNC lo.zip', 31 * MB), pdf13: k('a.pdf', 13 * MB), pdf5: k('a.pdf', 5 * MB),
  nut: src.indexOf("var fu = await lcChonTepUncLo();") >= 0 && src.indexOf("lcKiemTepUncLo(fu.name, fu.size)") >= 0,
  accept: /inp\.accept = '[^']*\.zip/.test(layHam('lcChonTepUncLo'))
}));
"""
	r = subprocess.run(["node", "-e", js, os.path.join(GOI, "public", "js", "bep", "19-ho-so-tt.js")],
		capture_output=True, text=True, timeout=60)
	dung("node chạy được: " + r.stderr[-500:], r.returncode == 0)
	if r.returncode:
		return
	o = json.loads(r.stdout)
	la("cùng một giới hạn với máy chủ", o["so"], lc.ZIP_UNC_LO_TOI_DA_MB)
	la("zip 13 MB không bị chặn", o["zip13"], "")
	dung("zip 31 MB bị chặn", "quá 30 MB" in o["zip31"])
	dung("pdf 13 MB vẫn bị chặn, câu chỉ sang zip", "12 MB" in o["pdf13"] and "zip" in o["pdf13"])
	la("pdf 5 MB nhận", o["pdf5"], "")
	dung("nút Đính UNC cả lô dùng ô chọn và phép kiểm mới", o["nut"])
	dung("ô chọn tệp nhận zip", o["accept"])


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
			patch.object(lc, "_kq_mb", lambda _lo: {"ref": ref} if ref else {}), \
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

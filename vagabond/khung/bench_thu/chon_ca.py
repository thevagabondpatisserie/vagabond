"""Chọn mô đun ca bench liên quan tới diff của PR (#1120). Phép thuần, không cần Frappe.

Chỉ để chạy SỚM vài ca cho người viết biết lỗi trước. Không thay hai lượt đầy đủ:
chọn sót thì ca đó vẫn đỏ ở lượt một như cũ.
"""

import ast
import json
import re
import subprocess
from pathlib import Path

CA_THAT = "vagabond/khung/kiem_that/"
# Khung của bộ ca, không phải ca. cua.py đổi ở gần như mọi PR vì mỗi bộ ca thêm một dòng.
KHONG_PHAI_CA = {"__init__", "nen", "cua", "cach_ly_thuan"}


def ten_mo_dun(duong):
	"""vagabond/a/b.py thành vagabond.a.b; __init__.py thành tên gói."""
	ten = duong[:-3].replace("/", ".")
	return ten[:-9] if ten.endswith(".__init__") else ten


def tham_chieu(nguon):
	"""Mọi mô đun vagabond.* mà một tệp ca nhắc tới: import ở bất kỳ tầng nào và chuỗi
	dạng "vagabond.x.y" (patch, frappe.get_attr, frappe.call)."""
	ra = set()
	for nut in ast.walk(ast.parse(nguon)):
		if isinstance(nut, ast.Import):
			ra.update(a.name for a in nut.names)
		elif isinstance(nut, ast.ImportFrom) and nut.module and not nut.level:
			ra.add(nut.module)
			ra.update("%s.%s" % (nut.module, a.name) for a in nut.names)
		elif isinstance(nut, ast.Constant) and isinstance(nut.value, str):
			ra.update(re.findall(r"\bvagabond(?:\.\w+)+", nut.value))
	return {t for t in ra if t.startswith("vagabond.")}


# Tệp có ca chỉ xanh khi ca khác chạy trước (thử từng tệp một mình trên bench 30/12/2026: 353/355 tệp
# tự đứng được). Chạy sớm thì đỏ oan nên để hai lượt đầy đủ kiểm. Sửa ca cho tự đứng được thì gỡ tên ở đây.
CA_CAN_THU_TU = {"thu_noi_tien_don_1124", "thu_tk_rieng_1145"}


def chon(tep_doi, nguon_ca, ten_doctype=None):
	"""Danh sách tên mô đun ca (không có tiền tố gói), ca của chính PR đứng trước.

	tep_doi: đường dẫn tệp đổi trong PR. nguon_ca: {tên mô đun ca: mã nguồn}.
	ten_doctype: {đường dẫn tệp trong thư mục doctype: tên doctype}.
	"""
	ten_doctype = ten_doctype or {}
	doi = set(tep_doi)
	nguon_ca = {m: v for m, v in nguon_ca.items() if m not in CA_CAN_THU_TU}
	cua_pr = sorted(m for m in nguon_ca if CA_THAT + m + ".py" in doi)
	mo_dun = {ten_mo_dun(t) for t in doi
		if t.startswith("vagabond/") and t.endswith(".py") and not t.startswith("vagabond/khung/")}
	bang = {ten_doctype[t] for t in doi if t in ten_doctype}
	lien_quan = []
	for m in sorted(set(nguon_ca) - set(cua_pr)):
		nguon = nguon_ca[m]
		tc = tham_chieu(nguon)
		trung = sum(1 for d in mo_dun if d in tc or any(t.startswith(d + ".") for t in tc))
		trung += sum(1 for b in bang if '"%s"' % b in nguon or "'%s'" % b in nguon)
		if trung:
			lien_quan.append((-trung, m))
	return cua_pr + [m for _, m in sorted(lien_quan)]


def doc_nguon_ca(goc):
	return {p.stem: p.read_text(encoding="utf-8") for p in sorted((Path(goc) / CA_THAT).glob("*.py"))
		if p.stem not in KHONG_PHAI_CA}


def doc_ten_doctype(goc, tep_doi):
	ra = {}
	for t in tep_doi:
		p = Path(t)
		if "/doctype/" not in t:
			continue
		js = Path(goc) / p.parent / (p.parent.name + ".json")
		if js.exists():
			ra[t] = json.loads(js.read_text(encoding="utf-8")).get("name")
	return {t: n for t, n in ra.items() if n}


def tep_doi_cua(goc, nen="origin/main", dau="HEAD"):
	"""Tệp đổi từ chỗ rẽ nhánh tới `dau`, không tính phần main đi trước."""
	def git(*a):
		return subprocess.run(["git", "-C", str(goc), *a], check=True, capture_output=True, text=True).stdout
	cho_re = git("merge-base", nen, dau).strip()
	return [t for t in git("diff", "--name-only", "--no-renames", "-z", cho_re, dau).split("\0") if t]

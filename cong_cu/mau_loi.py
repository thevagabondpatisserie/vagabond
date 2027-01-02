"""Sổ mẫu lỗi chạy được (#1120): Claude, Codex và CI cùng đọc docs/van-hanh-agent/mau-loi.json.

	python3 cong_cu/mau_loi.py            mẫu nào áp cho phần đang sửa, đọc gì, chạy ca nào
	python3 cong_cu/mau_loi.py --chay     chạy luôn các ca khung của những mẫu đó (vài giây)
	python3 cong_cu/mau_loi.py --thu-do   đưa lỗi cũ trở lại trên bản chép riêng: ca phải đỏ, bỏ lỗi ra phải xanh
	python3 cong_cu/mau_loi.py --kiem     sổ có đúng khuôn không, ca ghi trong sổ còn không

Thêm --tat-ca để lấy mọi mẫu, --nen <SHA> để chỉ định nền so sánh, --tep a.py,b.py để hỏi trước khi sửa. Cách thêm mẫu: docs/van-hanh-agent/so-mau-loi.md.
Đỏ (mã 1) khi: sổ sai khuôn, ca đã ghi trong sổ bị gỡ, ca đỏ, hoặc đưa lỗi trở lại mà ca vẫn xanh.
Đoạn mã dùng để đưa lỗi trở lại không còn khớp thì chỉ nhắc: mã đổi hợp lệ không bị chặn vì sổ.
"""

import ast
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO = "docs/van-hanh-agent/mau-loi.json"
SO_LOAI = "docs/van-hanh-agent/so-mau-loi.md"
CA_KHUNG = "vagabond/khung/kiem_thu/"
CA_THAT = "vagabond/khung/kiem_that/"
NGUON = "https://github.com/thevagabondpatisserie/vagabond/"
KHOA = {"ma", "loai", "ten", "ap_dung", "sai", "dung", "chung_cu", "ca", "dua_loi_lai"}
# Sửa các tệp này thì mọi mẫu phải được thử lại: chính bộ kiểm đang đổi.
TEP_BO_KIEM = (SO, "cong_cu/mau_loi.py", CA_KHUNG + "thu_mau_loi_1120.py", CA_KHUNG + "nen.py")
TRAN_GIAY = 180


# ---------------------------------------------------------------- phép thuần

def doc_loai(chu):
	"""Số các loại trong mục H8 của sổ chữ."""
	return {int(x) for x in re.findall(r"^(\d+)\. ", chu.split("H8. SỔ MẪU LỖI", 1)[-1], re.M)}


def doc_ten_ca(chu):
	"""Tên các ca đăng ký bằng @ca("...") trong một tệp."""
	ra = []
	for x in ast.walk(ast.parse(chu)):
		if isinstance(x, ast.FunctionDef):
			for d in x.decorator_list:
				if isinstance(d, ast.Call) and getattr(d.func, "id", getattr(d.func, "attr", "")) == "ca" and d.args and isinstance(d.args[0], ast.Constant):
					ra.append(d.args[0].value)
	return ra


def kiem_so(so, loai, doc):
	"""Trả (lỗi, nhắc). doc(tệp) trả nội dung tệp, None nếu không có."""
	loi, nhac, da = [], [], set()
	for m in so:
		ma = str(m.get("ma"))
		thieu = sorted(k for k in KHOA if not m.get(k))
		la = sorted(set(m) - KHOA)
		if thieu or la:
			loi.append("%s: thiếu %s, khoá lạ %s" % (ma, thieu, la))
			continue
		if not re.fullmatch(r"ML-\d{3}", ma) or ma in da:
			loi.append("%s: mã phải dạng ML-001 và không trùng" % ma)
		da.add(ma)
		if m["loai"] not in loai:
			loi.append("%s: loại %s không có trong mục H8" % (ma, m["loai"]))
		if not m["ap_dung"].get("tep"):
			loi.append("%s: ap_dung.tep phải có ít nhất một tệp" % ma)
		for bt in m["ap_dung"].get("chu") or []:
			try:
				re.compile(bt)
			except re.error as e:
				loi.append("%s: biểu thức %r sai: %s" % (ma, bt, e))
		if any(not str(u).startswith(NGUON) for u in m["chung_cu"]):
			loi.append("%s: chứng cứ phải là link trong repo này" % ma)
		if not any(c["tep"].startswith(CA_KHUNG) for c in m["ca"]):
			loi.append("%s: phải có ít nhất một ca khung để chạy được trong vài giây" % ma)
		for c in m["ca"]:
			chu = doc(c["tep"]) if c["tep"].startswith((CA_KHUNG, CA_THAT)) else None
			if chu is None:
				loi.append("%s: không có tệp ca %s" % (ma, c["tep"]))
			elif doc_ten_ca(chu).count(c["ten"]) != 1:
				loi.append("%s: %s không còn đúng một ca tên: %s" % (ma, c["tep"], c["ten"]))
		d = m["dua_loi_lai"]
		if (doc(d["tep"]) or "").count(d["tu"]) != 1:
			nhac.append("%s: đoạn mã để đưa lỗi trở lại không còn khớp đúng một chỗ ở %s, cập nhật dua_loi_lai" % (ma, d["tep"]))
	return loi, nhac


def chon(so, doi):
	"""Mẫu áp cho diff. doi: {tệp: các dòng thêm bớt}. Khớp theo tệp, hoặc theo chữ trong mã app."""
	if any(t in TEP_BO_KIEM for t in doi):
		return list(so)
	ma_app = "\n".join(v for t, v in doi.items() if t.startswith("vagabond/") and not t.startswith("vagabond/khung/"))
	ra = []
	for m in so:
		canh = list(m["ap_dung"]["tep"]) + [c["tep"] for c in m["ca"]]
		if any(fnmatch.fnmatch(t, mau) for t in doi for mau in canh) or any(re.search(b, ma_app) for b in m["ap_dung"].get("chu") or []):
			ra.append(m)
	return ra


def tach_diff(chu):
	"""{tệp: các dòng thêm bớt} từ git diff -U0 --no-renames."""
	ra, tep, than = {}, None, False
	for dong in chu.split("\n"):
		if dong.startswith("diff --git "):
			tep, than = dong.split(" b/", 1)[-1], False
			ra[tep] = ""
		elif dong.startswith("@@"):
			than = True
		elif than and tep and dong[:1] in ("+", "-"):
			ra[tep] += dong[1:] + "\n"
	return ra


def tep_pham_vi(so, pham_vi):
	"""Phạm vi nhận việc có thể là thư mục: mở ra các tệp mà sổ có nhắc. Trả {tệp: ""} như diff chưa có dòng nào."""
	ra = {p: "" for p in pham_vi}
	for m in so:
		for t in m["ap_dung"]["tep"]:
			if any(t.startswith(p.rstrip("/") + "/") for p in pham_vi):
				ra[t] = ""
	return ra


def ca_khung(cac_mau):
	"""Các (tệp, tên) ca khung của những mẫu này, không lặp."""
	ra = []
	for m in cac_mau:
		for c in m["ca"]:
			k = (c["tep"], c["ten"])
			if c["tep"].startswith(CA_KHUNG) and k not in ra:
				ra.append(k)
	return ra


def loi_nhan(m):
	that = [c for c in m["ca"] if c["tep"].startswith(CA_THAT)]
	ra = ["%s (loại %s) %s" % (m["ma"], m["loai"], m["ten"]), "  Sai:  " + m["sai"], "  Đúng: " + m["dung"],
		"  Từ:   " + ", ".join(m["chung_cu"]), "  Ca khung: " + "; ".join(t for _, t in ca_khung([m]))]
	return "\n".join(ra + ["  Ca bench: %s (%s)" % (c["ten"], c["tep"]) for c in that])


# ---------------------------------------------------------------- chạm máy

# Chạy đúng các ca nêu tên trong một tiến trình riêng. Mã 0 xanh, 1 ca đỏ, 3 không tìm đủ ca.
_CHAY = """
import importlib, json, sys
sys.path.insert(0, sys.argv[1])
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
can = [tuple(x) for x in json.loads(sys.argv[2])]
for t in sorted({t for t, _ in can}):
	importlib.import_module(t[:-3].replace("/", "."))
ten = [t for _, t in can]
nen.CA[:] = [c for c in nen.CA if c[0] in ten]
if sorted(c[0] for c in nen.CA) != sorted(ten):
	sys.exit(3)
sys.exit(1 if nen.chay_het(im=1) else 0)
"""


def chay_ca(goc, can):
	r = subprocess.run([sys.executable, "-B", "-c", _CHAY, goc, json.dumps(can)], cwd=goc, capture_output=True, text=True, timeout=TRAN_GIAY)
	return r.returncode, (r.stdout + r.stderr).strip()


def doc_tep(goc):
	def doc(tep):
		try:
			with open(os.path.join(goc, tep), encoding="utf-8") as f:
				return f.read()
		except OSError:
			return None
	return doc


def chep_rieng(goc, dich):
	"""Chép phần mã sang thư mục tạm. Mã thật không bị đụng, kể cả khi lượt thử bị ngắt giữa chừng."""
	# cong_cu đi kèm: ca quét chữ dùng chung phép đọc của chot_chan.
	for g in [g for g in ("vagabond", "cong_cu") if os.path.isdir(os.path.join(goc, g))]:
		shutil.copytree(os.path.join(goc, g), os.path.join(dich, g), ignore=shutil.ignore_patterns("__pycache__", "node_modules", "*.jpg", "*.jpeg", "*.png", "*.webp", "*.woff2", "*.mp4", "*.pdf"))


def thu_do(goc, m):
	"""Trả (đạt, câu nói). Đạt khi bản hiện tại xanh và đưa lỗi trở lại thì đỏ do ca, không phải do vỡ mã."""
	can, d = ca_khung([m]), m["dua_loi_lai"]
	with tempfile.TemporaryDirectory(prefix="mau_loi_") as tam:
		chep_rieng(goc, tam)
		tep = os.path.join(tam, d["tep"])
		with open(tep, encoding="utf-8") as f:
			goc_chu = f.read()
		if goc_chu.count(d["tu"]) != 1:
			return True, "bỏ qua, đoạn mã đưa lỗi trở lại không còn khớp (đã nhắc)"
		ma, ra = chay_ca(tam, can)
		if ma:
			return False, "ca đang đỏ khi chưa đưa lỗi vào:\n" + ra[-1500:]
		with open(tep, "w", encoding="utf-8") as f:
			f.write(goc_chu.replace(d["tu"], d["thanh"]))
		ma, ra = chay_ca(tam, can)
	if ma != 1 or "nổ giữa chừng" in ra or "HỎNG" not in ra:
		return False, "đưa lỗi trở lại mà ca không đỏ đúng cách (mã %s):\n%s" % (ma, ra[-1500:])
	return True, "đưa lỗi trở lại thì ca đỏ, bỏ ra thì xanh"


def lay_doi(goc, nen_sha):
	sys.path.insert(0, os.path.join(goc, "cong_cu"))
	import chot_chan
	nen_sha = chot_chan._tim_nen(nen_sha)
	r = subprocess.run(["git", "-c", "core.quotepath=off", "diff", "-U0", "--no-renames", "--no-ext-diff", nen_sha], cwd=goc, capture_output=True, text=True, errors="replace", check=True)
	moi = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files", "-o", "--exclude-standard"], cwd=goc, capture_output=True, text=True, check=True).stdout.split("\n")
	doi = tach_diff(r.stdout)
	doi.update({t: doc_tep(goc)(t) or "" for t in moi if t.endswith((".py", ".js", ".json", ".md"))})
	return doi


def main(ts):
	nen_sha = ts[ts.index("--nen") + 1] if "--nen" in ts else None
	doc = doc_tep(GOC)
	so = json.loads(doc(SO))
	loi, nhac = kiem_so(so, doc_loai(doc(SO_LOAI)), doc)
	for x in nhac:
		print("NHẮC  " + x)
	for x in loi:
		print("HỎNG  " + x)
	if loi:
		return 1
	if "--kiem" in ts:
		print("Sổ mẫu lỗi: %d mẫu, đúng khuôn, ca còn đủ." % len(so))
		return 0
	if "--tep" in ts:
		mau = chon(so, tep_pham_vi(so, ts[ts.index("--tep") + 1].split(",")))
	else:
		mau = so if "--tat-ca" in ts else chon(so, lay_doi(GOC, nen_sha))
	if not mau:
		print("Sổ mẫu lỗi: không mẫu nào chạy được áp cho phần này. Vẫn tự rà theo mục H8.")
		return 0
	print("Sổ mẫu lỗi: %d mẫu áp cho phần đang sửa.\n" % len(mau))
	print("\n\n".join(loi_nhan(m) for m in mau) + "\n")
	hong = 0
	if "--chay" in ts:
		ma, ra = chay_ca(GOC, ca_khung(mau))
		print(ra)
		hong += bool(ma)
	if "--thu-do" in ts:
		for m in mau:
			dat, cau = thu_do(GOC, m)
			print("%s  %s: %s" % ("ĐẠT  " if dat else "HỎNG ", m["ma"], cau))
			hong += not dat
	return 1 if hong else 0


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))

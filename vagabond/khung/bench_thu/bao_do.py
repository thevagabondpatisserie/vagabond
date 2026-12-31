"""Đo giờ từng ca bench và báo ca đỏ NGAY khi nó đỏ (#1120). Không cần Frappe để nạp.

Trước đây kết quả chỉ in một cục sau khi xong cả lượt, nên ca đỏ ở phút thứ hai cũng
phải chờ tới hết lượt mới thấy. Tệp này bọc từng ca từ bên ngoài, không sửa nen.py.
"""

import functools
import json
import os
import re
import time
from contextlib import contextmanager
from pathlib import Path

_MOI_TRUONG = re.compile(
	r"\b(1205|1213|2002|2003|2006|2013)\b.*(Lock wait|Deadlock|connect|gone away|Lost connection)"
	r"|Lock wait timeout|Deadlock found|ConnectionRefused|ConnectionReset|redis\.exceptions"
	r"|No space left on device|MemoryError", re.I | re.S)


def phan_loai(loi):
	"""Gợi ý nguyên nhân để người đọc biết nhìn đâu trước. Không quyết định thay người."""
	chu = "\n".join(str(x) for x in loi or ())
	if _MOI_TRUONG.search(chu):
		return "môi trường hoặc tranh khoá"
	tep = re.findall(r'File "([^"]+)", line \d+', chu)
	if tep:
		cuoi = next((t for t in reversed(tep) if "/vagabond/" in t), "")
		if "/khung/" in cuoi:
			return "ca kiểm ném lỗi"
		return "mã ném lỗi"
	if "hệ ném lỗi" in chu:
		return "mã ném lỗi"
	if "¦ mong" in chu:
		return "kết quả khác kỳ vọng: mã sai hoặc kỳ vọng cũ, phải đọc cả hai"
	return "chưa phân loại"


def _thoat(chu, thuoc_tinh=False):
	"""Thoát ký tự theo cú pháp lệnh workflow của GitHub, để chữ trong lỗi không thành lệnh."""
	chu = str(chu).replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
	return chu.replace(":", "%3A").replace(",", "%2C") if thuoc_tinh else chu


def tep_cua(mo_dun):
	return str(mo_dun or "").replace(".", "/") + ".py"


def dong_bao(ten, mo_dun, loi, giay_tu_dau):
	"""Một dòng ::error của GitHub: hiện ngay trong log và gắn vào tệp ca kiểm trên PR."""
	than = "%s\nPhân loại gợi ý: %s\nĐỏ sau %.0f giây kể từ đầu bước.\n%s" % (
		ten, phan_loai(loi), giay_tu_dau, "\n".join(str(x) for x in loi)[-3000:])
	return "::error file=%s,title=%s::%s" % (
		_thoat(tep_cua(mo_dun), True), _thoat("Ca bench đỏ: " + ten[:90], True), _thoat(than))


class SoGio:
	"""Sổ giờ của một bước: mỗi ca một dòng, nhớ ca đỏ đầu tiên."""

	def __init__(self, dong_ho=time.monotonic, in_ra=print):
		self.dong_ho, self.in_ra = dong_ho, in_ra
		self.dau = dong_ho()
		self.dong = []
		self.da_bao = set()

	def ghi(self, luot, ten, mo_dun, giay, loi, bo_qua=False):
		tu_dau = self.dong_ho() - self.dau
		self.dong.append({"luot": luot, "ca": ten, "mo_dun": str(mo_dun).rsplit(".", 1)[-1],
			"giay": round(giay, 3), "do": bool(loi), "bo_qua": bo_qua, "tu_dau": round(tu_dau, 1)})
		if loi and ten not in self.da_bao:
			self.da_bao.add(ten)
			self.in_ra(dong_bao(ten, mo_dun, loi, tu_dau), flush=True)

	def bo_qua(self):
		return [d["ca"] for d in self.dong if d["bo_qua"]]

	def theo_mo_dun(self, luot):
		ra = {}
		for d in self.dong:
			if d["luot"] == luot and not d["bo_qua"]:
				ra[d["mo_dun"]] = ra.get(d["mo_dun"], 0) + d["giay"]
		return {m: round(g, 2) for m, g in sorted(ra.items(), key=lambda x: -x[1])}


@contextmanager
def theo_doi(nen, so, luot, chi=None, tran_giay=None):
	"""Bọc nen.CA trong lúc chạy, xong trả đúng danh sách cũ.

	chi: hàm (tên, hàm ca) -> bool, chỉ giữ ca được chọn, nguyên thứ tự.
	tran_giay: quá ngân sách thì ca còn lại không chạy và được ghi là bỏ qua. Chỉ bước chạy
	sớm được dùng; hai lượt đầy đủ không bao giờ đặt trần.
	"""
	goc = list(nen.CA)
	dau = so.dong_ho()

	def boc(ten, ham):
		@functools.wraps(ham)
		def chay():
			t = so.dong_ho()
			if tran_giay is not None and t - dau > tran_giay:
				so.ghi(luot, ten, ham.__module__, 0, None, bo_qua=True)
				return
			no = None
			try:
				ham()
			except Exception as e:
				import traceback
				no = "nổ giữa chừng:\n" + traceback.format_exc()
				raise e
			finally:
				so.ghi(luot, ten, ham.__module__, so.dong_ho() - t, list(nen._LOI) + ([no] if no else []))
		return chay

	nen.CA[:] = [(ten, boc(ten, ham)) for ten, ham in goc if chi is None or chi(ten, ham)]
	try:
		yield
	finally:
		nen.CA[:] = goc


def ca_do(kq):
	return [d["ca"] for d in kq.get("ket_qua") or () if not d.get("dat")]


def lien_ket():
	m = os.environ
	if not m.get("GITHUB_RUN_ID"):
		return ""
	return "%s/%s/actions/runs/%s" % (m.get("GITHUB_SERVER_URL", "https://github.com"),
		m.get("GITHUB_REPOSITORY", ""), m["GITHUB_RUN_ID"])


def _o(chu):
	return str(chu).replace("|", "\\|").replace("\n", " ").replace("<", "&lt;")


def tom_tat(ten_buoc, so, loi_theo_ca, cach_chay_lai):
	"""Bảng tóm tắt Markdown: ca đỏ đầu, phân loại, cách chạy lại, tệp ca chậm nhất."""
	ra = ["### " + ten_buoc, ""]
	do = [d for d in so.dong if d["do"]]
	if do:
		ra += ["Ca đỏ đầu tiên: **%s** (`%s`), sau %.0f giây." % (_o(do[0]["ca"]), do[0]["mo_dun"], do[0]["tu_dau"]), "",
			"| Ca đỏ | Tệp | Lượt | Gợi ý |", "|---|---|---|---|"]
		thay = {}
		for d in do:
			thay.setdefault((d["ca"], d["mo_dun"]), []).append(str(d["luot"]))
		for (ca, m), luot in thay.items():
			ra.append("| %s | `%s` | %s | %s |" % (_o(ca[:160]), m, ", ".join(luot), phan_loai(loi_theo_ca.get(ca))))
		ra += ["", "Chạy lại riêng các tệp này trên bench thử: `%s`" % cach_chay_lai(sorted({d["mo_dun"] for d in do}))]
	else:
		ra.append("Không có ca đỏ.")
	if so.bo_qua():
		ra += ["", "Hết giờ dành cho bước sớm, %d ca liên quan để lại cho lượt đầy đủ." % len(so.bo_qua())]
	luot_dau = so.dong[0]["luot"] if so.dong else None
	cham = list(so.theo_mo_dun(luot_dau).items())[:10]
	if cham:
		ra += ["", "Tệp ca chậm nhất: " + ", ".join("`%s` %.1f giây" % x for x in cham)]
	if lien_ket():
		ra += ["", "[Lượt chạy](%s)" % lien_ket()]
	return "\n".join(ra) + "\n"


def cach_chay_lai(mo_dun):
	return "VGB_CA_SOM=%s ../env/bin/python -m vagabond.khung.bench_thu.chay_som" % ",".join(mo_dun)


def luu(tep, ten, so, noi_dung):
	"""Ghi số đo vào bằng chứng, in gọn vào log và đưa bảng lên trang tóm tắt của lượt chạy."""
	(Path(tep) / ("gio-%s.json" % ten)).write_text(
		json.dumps(so.dong, ensure_ascii=False, indent=1), encoding="utf-8")
	for luot in dict.fromkeys(d["luot"] for d in so.dong):
		print("Giờ theo tệp ca, %s: %s" % (luot, json.dumps(so.theo_mo_dun(luot), ensure_ascii=False)), flush=True)
	noi = os.environ.get("GITHUB_STEP_SUMMARY")
	if noi:
		with open(noi, "a", encoding="utf-8") as f:
			f.write(noi_dung + "\n")

"""THUẦN (không import frappe): phép cách ly ca kiểm tích hợp khỏi dữ liệu thật (#793 P0).

Tầng khung (`khung/kiem_thu`) nạp được tệp này mà không cần Frappe, nên mọi phép
quyết định nằm ở đây; `nen.py` chỉ gắn chúng vào Frappe thật.

Ba việc:
1. `moi_truong_thu(conf)`: chỉ chạy bộ kiểm tích hợp khi site đã được đánh dấu là site
   thử (`vagabond_bench_thu` trong site_config). Chưa xác định được môi trường thì
   chặn TRƯỚC lần ghi đầu tiên.
2. `doi_singles(...)`: chuyển mọi câu SQL đọc, ghi `tabSingles` của một Cài đặt sang
   tên giả riêng của ca, để ca không đọc, không ghi dòng Cài đặt thật (loại 15).
3. `singles_bi_ghi(...)`: nhận ra câu ghi `tabSingles` và Cài đặt nào bị ghi, để khung
   dọn bộ đệm của đúng Cài đặt đó sau ca (điểm lưu lùi được dòng, không lùi Redis).
"""

import hashlib
import re

KHOA_SITE_THU = "vagabond_bench_thu"

_GHI = re.compile(r"^\s*(insert|update|delete|replace)\b", re.I)
_BO_CHU_THICH = re.compile(r"/\*.*?\*/|--[^\n]*", re.S)


def moi_truong_thu(conf):
	"""(được chạy, lý do). `conf` là site_config dạng dict (frappe.conf).

	Chỉ nhận giá trị bật rõ ràng (1, True, "1"). Chuỗi rỗng, 0, thiếu khoá đều là
	CHƯA xác định, không phải site thử."""
	v = (conf or {}).get(KHOA_SITE_THU)
	if v in (1, True, "1", "true", "True"):
		return True, ""
	return False, ("Bộ kiểm tích hợp chỉ chạy trên site thử có %s=1 trong site_config. "
		"Site này chưa được xác định là site thử nên không ghi gì." % KHOA_SITE_THU)


def _cau(query):
	cau = query.decode() if isinstance(query, bytes) else str(query)
	return _BO_CHU_THICH.sub(" ", cau).strip()


def cham_singles(query):
	cau = _cau(query).lower()
	return "tabsingles" in cau or re.search(r"\bsingles\b", cau) is not None


def la_cau_ghi(query):
	return _GHI.match(_cau(query)) is not None


def ten_gia(ten):
	"""Tên giả cố định của một Cài đặt trong ca: không trùng doctype thật nào."""
	return "%s ~ca-kiem" % ten


def _doi_gia_tri(v, ban_do):
	if isinstance(v, str):
		return ban_do.get(v, v)
	if isinstance(v, (list, tuple)):
		return type(v)(_doi_gia_tri(x, ban_do) for x in v)
	if isinstance(v, dict):
		return {k: _doi_gia_tri(x, ban_do) for k, x in v.items()}
	return v


def doi_singles(query, values, ban_do):
	"""Câu chạm `tabSingles` thì đổi tên Cài đặt thật sang tên giả, cả ở tham số lẫn
	chữ viết thẳng trong câu (frappe.qb dựng câu có giá trị nằm sẵn trong chuỗi).
	Câu không chạm `tabSingles` giữ nguyên tuyệt đối."""
	if not ban_do or not cham_singles(query):
		return query, values
	q = query.decode() if isinstance(query, bytes) else query
	for that, gia in ban_do.items():
		for nhay in ("'", '"'):
			q = q.replace("%s%s%s" % (nhay, that, nhay), "%s%s%s" % (nhay, gia, nhay))
	return q, _doi_gia_tri(values, ban_do)


def singles_bi_ghi(query, values, cac_singles):
	"""Tập Cài đặt (doctype Single) có tên xuất hiện trong một câu GHI `tabSingles`."""
	if not cham_singles(query) or not la_cau_ghi(query):
		return set()
	cau = _cau(query)
	ra = set()

	def gom(v):
		if isinstance(v, str):
			if v in cac_singles:
				ra.add(v)
		elif isinstance(v, (list, tuple, set)):
			for x in v:
				gom(x)
		elif isinstance(v, dict):
			for x in v.values():
				gom(x)
	gom(values)
	for ten in cac_singles:
		if ("'%s'" % ten) in cau or ('"%s"' % ten) in cau:
			ra.add(ten)
	return ra


def dau_singles(dong):
	"""Dấu vân tay của toàn bộ tabSingles (danh sách (doctype, field, value)), không phụ
	thuộc thứ tự đọc. So trước và sau một ca để chứng minh Cài đặt thật giữ nguyên."""
	h = hashlib.sha256()
	for d in sorted(tuple("" if x is None else str(x) for x in r) for r in (dong or ())):
		h.update(repr(d).encode())
	return h.hexdigest()


def singles_lech(truoc, sau):
	"""Doctype nào có dòng tabSingles khác nhau giữa hai lần đọc."""
	def gom(dong):
		ra = {}
		for r in dong or ():
			ra.setdefault(str(r[0]), set()).add(tuple("" if x is None else str(x) for x in r[1:]))
		return ra
	a, b = gom(truoc), gom(sau)
	return sorted(dt for dt in set(a) | set(b) if a.get(dt) != b.get(dt))


def hong_vi_doi_ngay(loi, mat_diem_luu, ngay_truoc, ngay_sau):
	"""Ca hỏng mà trong lúc chạy đã sang ngày mới, và khung vẫn lùi được sạch: chạy lại được. Không đổi ngày thì đỏ là đỏ."""
	return bool(loi) and not mat_diem_luu and str(ngay_truoc) != str(ngay_sau)


# Mô đun có ca dùng kết nối riêng và ghi thật trên bench thử.
MO_DUN_KET_NOI_RIENG = ("thu_quyen_hieu_luc",)


def xep_ca(ds):
	"""Ca dùng kết nối riêng chạy trước, các ca khác giữ nguyên thứ tự.

	Giữa các ca chỉ lùi về điểm lưu, khoá dòng còn giữ tới hết lượt. Ca mở kết
	nối khác mà chạy sau sẽ chờ khoá tới hết giờ."""
	return sorted(ds, key=lambda c: c[1].__module__.rsplit(".", 1)[-1] not in MO_DUN_KET_NOI_RIENG)

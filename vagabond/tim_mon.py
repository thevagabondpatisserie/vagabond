# -*- coding: utf-8 -*-
"""v1022 (tên tệp ca kiểm giữ 1014) Ô chọn mã hàng trên Desk tìm theo TỪNG CHỮ và nhận chính tả cũ.

VÌ SAO TỆP NÀY TỒN TẠI (Kế toán báo 24/12/2026)
-----------------------------------------------
Bản v994 đổi tên bán thành phẩm, sửa "Pitaschio" thành "Pistachio". Kế toán
mở công thức, gõ "pitaschio" vẫn ra món nhờ phần mô tả cũ còn chữ sai, nhưng
gõ tiếp "pitaschio s" thì trống trơn. Ô chọn của ERPNext so CẢ CHUỖI người gõ
với từng ô (LIKE "%pitaschio s%"): chữ phải đứng liền nhau đúng thứ tự trong
một ô. Tên mới viết "Pistachio sponge", mô tả cũ viết "Pitaschio Biscuit
Sponge", nên không ô nào chứa nguyên chuỗi đó.

CÁCH CHỮA: thay hai hàm tìm mã hàng của ERPNext bằng hàm của Vagabond:
- erpnext.controllers.queries.item_query: ô chọn mã hàng ở phiếu mua, bán, kho;
- erpnext.manufacturing.doctype.bom.bom.item_query: bảng nguyên liệu công thức.

VÌ SAO PHẢI THAY Ở ĐẦU MỖI LƯỢT GỌI (bench 24/12/2026): ô chọn gọi
frappe.desk.search.search_link với `query` là đường dẫn hàm ERPNext. Frappe
16.36 (bản trên site) đọc hàm đó bằng frappe.get_attr mà KHÔNG đi qua
override_whitelisted_methods; Frappe mới hơn mới đi qua. Nên hook before_request
`gan_vao_erpnext` đặt hàm Vagabond vào đúng tên đó của mô đun ERPNext, giữ hàm gốc
trong _GOC để gọi lại. hooks.py vẫn khai override_whitelisted_methods cho bản
Frappe mới.

Hàm gốc vẫn chạy y nguyên, giữ mọi bộ lọc, quyền, thứ tự của ERPNext. Chỉ khi
người gõ NHIỀU chữ, hoặc gõ một chữ quen sai trong ten_btp.SUA_CHU, máy mới tìm
thêm: lấy chữ dài nhất (cả cách viết đúng lẫn sai) hỏi hàm gốc, rồi giữ những
mã mà mỗi chữ gõ là đầu một chữ ở bất kỳ ô nào, không cần liền nhau, không
phân biệt dấu. Mã
khớp nguyên chuỗi như trước vẫn đứng đầu.

Tệp có hai phần:
- phép THUẦN (không chạm Frappe): gap, tach_chu, bien_the, khop_het, gop;
- hai hàm whitelist tim_mon, tim_mon_bom gọi hàm gốc qua gop.
"""

import copy
import re
import unicodedata

# Số dòng tối đa xin hàm gốc cho mỗi chữ khi tìm thêm.
SO_DONG_TIM_THEM = 300


# ------------------------------------------------------------ phần thuần


def gap(s):
	"""THUẦN: chữ thường, bỏ dấu tiếng Việt (cả đ), gộp khoảng trắng."""
	t = str(s if s is not None else "").lower().replace("đ", "d")
	t = unicodedata.normalize("NFKD", t)
	t = "".join(c for c in t if not unicodedata.combining(c))
	return " ".join(t.split())


def _sua_chu():
	from vagabond.ten_btp import SUA_CHU
	return {gap(k): gap(v) for k, v in SUA_CHU.items()}


def tach_chu(txt):
	"""THUẦN: các chữ người gõ, đã gập, bỏ trùng, giữ thứ tự."""
	ra = []
	for w in re.split(r"[^0-9a-z]+", gap(txt)):
		if w and w not in ra:
			ra.append(w)
	return ra


def bien_the(chu, sua=None):
	"""THUẦN: các cách viết coi như nhau của một chữ (đúng và quen sai)."""
	sua = _sua_chu() if sua is None else sua
	ra = [chu]
	for sai, dung in sua.items():
		if chu == sai and dung not in ra:
			ra.append(dung)
		if chu == dung and sai not in ra:
			ra.append(sai)
	return ra


def can_tim_them(cac_chu, sua=None):
	"""THUẦN: gõ nhiều chữ, hoặc một chữ có cách viết khác, thì mới tìm thêm."""
	if len(cac_chu) > 1:
		return True
	return bool(cac_chu) and len(bien_the(cac_chu[0], sua)) > 1


def _chu_hang(hang):
	if isinstance(hang, dict):
		o = hang.values()
	elif isinstance(hang, (list, tuple)):
		o = hang
	else:
		o = [hang]
	return gap(" ".join(str(x) for x in o if x is not None))


def ma_hang(hang):
	"""THUẦN: mã của một dòng kết quả (dòng là list, tuple hay dict)."""
	if isinstance(hang, dict):
		return hang.get("name") or hang.get("item_code") or hang.get("value")
	if isinstance(hang, (list, tuple)):
		return hang[0] if hang else None
	return hang


def khop_het(cac_chu, hang, sua=None):
	"""THUẦN: mỗi chữ người gõ (một trong các cách viết) là ĐẦU của một chữ nào đó
	trong dòng, ở bất kỳ ô nào. So đầu chữ, không so giữa chữ: gõ "pistachio s"
	thì "s" phải là đầu chữ "sponge", không khớp chữ "s" nằm trong "paste"."""
	cac = re.split(r"[^0-9a-z]+", _chu_hang(hang))
	return all(any(c.startswith(b) for b in bien_the(w, sua) for c in cac if c) for w in cac_chu)


def gop(goi, txt, start, page_len, sua=None):
	"""THUẦN với `goi(txt, start, page_len)` là hàm tìm gốc đã gắn sẵn bộ lọc.

	Gõ một chữ thường: trả đúng kết quả của hàm gốc. Còn lại: mã khớp nguyên
	chuỗi đứng trước (như ERPNext), sau đó tới mã có đủ mọi chữ, rồi mới cắt
	trang theo start, page_len.
	"""
	start = int(start or 0)
	page_len = int(page_len or 0)
	cac_chu = tach_chu(txt)
	if not can_tim_them(cac_chu, sua):
		return goi(txt, start, page_len)

	ket, da_co = [], set()

	def them(hang):
		m = ma_hang(hang)
		if m in da_co:
			return
		da_co.add(m)
		ket.append(hang)

	for h in goi(txt, 0, start + page_len) or []:
		them(h)
	doc = max(cac_chu, key=len)
	for b in bien_the(doc, sua):
		for h in goi(b, 0, SO_DONG_TIM_THEM) or []:
			if khop_het(cac_chu, h, sua):
				them(h)
	if page_len <= 0:
		return ket[start:]
	return ket[start:start + page_len]


def gop_hang(ket, goi, cac_ma, start, page_len):
	"""THUẦN: nối các mã khớp theo hãng vào SAU kết quả tìm theo tên, rồi cắt trang.

	`ket` là kết quả từ đầu tới hết trang đang xem. Mỗi mã hỏi lại hàm gốc bằng chính
	mã đó, nên bộ lọc và quyền của ô chọn vẫn áp như tìm thường."""
	het = start + page_len if page_len > 0 else 0
	ket = list(ket or [])
	da_co = {ma_hang(h) for h in ket}
	for ma in cac_ma:
		if het and len(ket) >= het:
			break
		if ma in da_co:
			continue
		ket.extend([h for h in goi(ma, 0, SO_DONG_TIM_THEM) or [] if ma_hang(h) == ma][:1])
	return ket[start:het] if het else ket[start:]


# ------------------------------------------------------------ phần chạm hệ

try:
	import frappe
except ImportError:  # khung kiểm không có Frappe: chỉ dùng phần thuần
	frappe = None


def _tim_ca_hang(goi, txt, start, page_len):
	"""Tìm theo tên như gop, thêm mã khớp theo ô Thương hiệu (tim_kiem.ma_theo_hang)."""
	from vagabond import tim_kiem

	cac_ma = tim_kiem.ma_theo_hang(txt) if len(gap(txt)) > 1 else []
	if not cac_ma:
		return gop(goi, txt, start, page_len)
	start, page_len = int(start or 0), int(page_len or 0)
	return gop_hang(gop(goi, txt, 0, start + page_len if page_len > 0 else 0), goi, cac_ma, start, page_len)


def _vo(ham):
	"""Gắn whitelist và kiểm ô tìm như hàm gốc của ERPNext."""
	if frappe is None:
		return ham
	kiem = getattr(frappe, "validate_and_sanitize_search_inputs", None)
	if callable(kiem):
		ham = kiem(ham)
	return frappe.whitelist()(ham)


# Hàm gốc của ERPNext, giữ lại lúc thay (gan_vao_erpnext) để hàm Vagabond gọi lại.
# KHÔNG import lại theo tên sau khi đã thay: lúc đó tên trỏ về chính hàm Vagabond,
# gọi là đệ quy không dừng.
_GOC = {}


def _goc_chung():
	if "chung" not in _GOC:
		from erpnext.controllers import queries
		f = queries.item_query
		_GOC["chung"] = getattr(f, "_vgb_goc", f)
	return _GOC["chung"]


def _goc_bom():
	if "bom" not in _GOC:
		from erpnext.manufacturing.doctype.bom import bom
		f = bom.item_query
		_GOC["bom"] = getattr(f, "_vgb_goc", f)
	return _GOC["bom"]


@_vo
def tim_mon(doctype, txt, searchfield, start, page_len, filters, as_dict=False):
	"""Thay erpnext.controllers.queries.item_query (ô chọn mã hàng chung)."""
	goc = _goc_chung()

	def goi(t, s, n):
		return goc(doctype, t, searchfield, s, n, copy.deepcopy(filters), as_dict=as_dict)

	return _tim_ca_hang(goi, txt, start, page_len)


@_vo
def tim_mon_bom(doctype, txt, searchfield, start, page_len, filters):
	"""Thay erpnext.manufacturing.doctype.bom.bom.item_query (bảng nguyên liệu công thức)."""
	goc = _goc_bom()

	def goi(t, s, n):
		return goc(doctype, t, searchfield, s, n, copy.deepcopy(filters))

	return _tim_ca_hang(goi, txt, start, page_len)


def thay_ham(mo_dun, ten, moi, nhan):
	"""Đặt `moi` vào mo_dun.ten một lần, giữ hàm gốc. THUẦN (chỉ gán thuộc tính).

	Gọi lại nhiều lần không đổi gì thêm. Trả True khi vừa thay."""
	cu = getattr(mo_dun, ten)
	if cu is moi or getattr(cu, "_vgb_goc", None) is not None:
		return False
	_GOC.setdefault(nhan, cu)
	moi._vgb_goc = cu
	setattr(mo_dun, ten, moi)
	return True


def gan_vao_erpnext():
	"""Hook before_request: thay hai hàm tìm mã hàng của ERPNext (xem đầu tệp).

	Nuốt mọi lỗi: hỏng ở đây là hỏng MỌI lượt gọi của site. Thay không được thì ô
	chọn chạy hàm gốc của ERPNext như trước, ghi Error Log một lần mỗi tiến trình."""
	if _GOC.get("_da_gan"):
		return
	try:
		from erpnext.controllers import queries
		from erpnext.manufacturing.doctype.bom import bom
		thay_ham(queries, "item_query", tim_mon, "chung")
		thay_ham(bom, "item_query", tim_mon_bom, "bom")
		_GOC["_da_gan"] = True
	except Exception:
		_GOC["_da_gan"] = True
		try:
			frappe.log_error(frappe.get_traceback(), "vagabond: thay hàm tìm mã hàng")
		except Exception:
			pass

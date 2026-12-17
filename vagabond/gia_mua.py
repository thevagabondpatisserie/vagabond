# -*- coding: utf-8 -*-
"""Một nguồn giá mua cho mọi màn của Thu mua (#825).

Anh Việt chốt 16/12/2026: "cái gì bị lệch thì cũng nên sửa lại, kể cả mấy cái
bảng giá". Đo trên site cùng ngày, trước khi sửa, có BỐN chỗ tự đọc giá mua:

  - màn Bảng giá mua (bang_gia.py) đọc và GHI bảng "Standard Buying";
  - Kế hoạch mua hàng (ke_hoach_mua._don_vi) đọc "Standard Buying", dòng sửa
    sau cùng thắng, bỏ qua hạn và đơn vị;
  - Gom yêu cầu mua (gom_mua._gia_anh) đọc Item.last_purchase_rate rồi ĐẶT
    giá đó vào đơn mua;
  - Giá vốn tạm tính (gia_von_tam) đọc "Bảng giá nhập".

Mà Cài đặt mua hàng của site đặt bảng giá mua mặc định là "Bảng giá nhập": đơn
mua, phiếu nhập, hoá đơn mua của ERPNext tự lấy giá từ bảng đó. "Standard
Buying" không chứng từ nào đọc; số dòng trên đó gần như chỉ là lần nhập đầu
tháng 7, không ai sửa sau tháng 8. Nghĩa là Thu mua khai giá trên màn Bảng giá
mua thì đơn mua không thấy, và Kế hoạch mua hàng tính tiền theo giá tháng 7.

Tệp này là chỗ DUY NHẤT trả lời "giá mua một đơn vị kho của món này hôm nay là
bao nhiêu, lấy từ đâu":

  1. bảng giá mua mặc định trong Cài đặt mua hàng (Bảng giá nhập), dòng đang
     áp dụng hôm nay, đổi về đơn vị kho bằng hệ số quy đổi của món;
  2. không có dòng nào dùng được thì Item.last_purchase_rate (ERPNext đã lưu
     theo đơn vị kho, trước thuế);
  3. vẫn không có thì là chưa có giá (None), không bao giờ là 0 đ.

Và là chỗ DUY NHẤT ghi một dòng vào bảng đó (`ghi_gia`), dùng chung cho hoá
đơn mua (bang_gia_nhap) và cho màn Bảng giá mua.

Phần THUẦN ở trên, ca kiểm ở khung/kiem_thu/thu_gia_mua_884.py.
"""

import frappe
from frappe.utils import flt, nowdate

# Tên bảng mặc định khi Cài đặt mua hàng để trống. Site đang đặt đúng tên này.
BANG_GIA_MAC_DINH = "Bảng giá nhập"

NGUON_BANG = "Bảng giá nhập"
# Cột Item Price mà chon_gia_ap_dung cần (Codex #838 vòng 2: thiếu `modified`
# thì dòng cùng ngày ghi sau không thắng). Mọi chỗ đọc giá đi qua doc_bang.
COT_GIA = ["item_code", "price_list_rate", "uom", "valid_from", "valid_upto", "customer", "supplier", "batch_no",
	"modified"]
NGUON_LAN_CUOI = "Giá mua lần cuối"


# ------------------------------------------------------------------ THUẦN


def chon_gia_ap_dung(dong, dvt, hom_nay, he_so=None):
	"""Chọn MỘT giá đang áp dụng (theo đơn vị kho) trong các dòng Item Price
	của một mã. THUẦN.

	Codex #483 vòng 1: một mã có thể có nhiều dòng (hết hạn, tương lai, giá
	riêng khách hoặc nhà cung cấp, theo lô, đơn vị khác). Bỏ dòng gắn khách,
	nhà cung cấp, lô; chỉ dòng còn hiệu lực hôm nay.

	Codex #483 vòng 2: Bảng giá nhập ghi giá theo đơn vị MUA của hoá đơn
	(100.000 mỗi Kg cho mã tính kho bằng Gram). `he_so` là {đơn vị: số đơn vị
	kho}; dòng khác đơn vị kho mà có hệ số thì đổi về giá một đơn vị kho, không
	có hệ số thì bỏ.

	#825 (16/12/2026): thứ tự chọn là dòng CÓ ghi đơn vị trước dòng không ghi,
	rồi `valid_from` MỚI NHẤT, rồi dòng ghi sau cùng (`modified`), rồi mới tới
	"đúng đơn vị kho" hơn "phải đổi".
	Bản cũ xếp "đúng đơn vị kho" lên trước ngày, nên khi một món vừa có dòng
	Gram cũ (lần nhập đầu) vừa có dòng Kg mới (hoá đơn tuần này) thì máy lấy
	giá cũ. Đo trên site 16/12: 244 món đang như vậy.
	"""
	hn = str(hom_nay)[:10]
	hop = []
	for p in dong or []:
		if p.get("customer") or p.get("supplier") or p.get("batch_no"):
			continue
		u = p.get("uom")
		gia = flt(p.get("price_list_rate"))
		if gia <= 0:
			continue
		hang = 2 if u else 0
		if u and dvt and u != dvt:
			hs = flt((he_so or {}).get(u))
			if hs <= 0:
				continue
			gia, hang = gia / hs, 1
		tu = str(p.get("valid_from") or "")[:10]
		den = str(p.get("valid_upto") or "")[:10]
		if (tu and tu > hn) or (den and den < hn):
			continue
		# Codex #838: cùng ngày thì dòng ghi SAU CÙNG (modified) thắng, để giá
		# Thu mua vừa khai theo Kg không bị dòng Gram cùng ngày lấn.
		hop.append((1 if u else 0, tu, str(p.get("modified") or ""), hang, gia))
	if not hop:
		return None
	hop.sort(reverse=True)
	return hop[0][-1]


def gia_mot_ma(dong, dvt, hom_nay, he_so=None, gia_lan_cuoi=None):
	"""(giá một đơn vị kho, nguồn) của một mã. THUẦN.

	Bảng giá mua mặc định trước, giá mua lần cuối sau. Không có thì (None, "")
	chứ không phải 0: "chưa có giá" và "giá 0 đ" là hai chuyện khác nhau."""
	g = chon_gia_ap_dung(dong, dvt, hom_nay, he_so)
	if g is not None:
		return g, NGUON_BANG
	if gia_lan_cuoi is not None and flt(gia_lan_cuoi) > 0:
		return flt(gia_lan_cuoi), NGUON_LAN_CUOI
	return None, ""


def theo_don_vi(gia_kho, he_so):
	"""Giá một đơn vị kho -> giá một đơn vị mua (1 đơn vị mua = he_so đơn vị
	kho). None giữ nguyên None. THUẦN."""
	if gia_kho is None:
		return None
	hs = flt(he_so)
	return flt(gia_kho) * (hs if hs > 0 else 1.0)


def dang_ke(gia_cu, gia_moi, nguong=0.005):
	"""Giá có thật sự đổi không, hay chỉ là sai số làm tròn. THUẦN.

	Không có phép này thì mỗi lần ghi sổ một tờ hoá đơn là một dòng ghi chú
	mới trên bảng giá dù giá y hệt, và sau ba tháng không ai đọc nổi lịch
	sử của một món nào nữa.
	"""
	try:
		a = float(gia_cu or 0)
		b = float(gia_moi or 0)
	except (TypeError, ValueError):
		return False
	return abs(a - b) > float(nguong)


# ------------------------------------------------------- phần cần Frappe


def bang_gia_mua():
	"""Bảng giá mua mà đơn mua, phiếu nhập, hoá đơn mua của ERPNext tự đọc."""
	try:
		v = frappe.db.get_single_value("Buying Settings", "buying_price_list")
	except Exception:
		v = None
	return v or BANG_GIA_MAC_DINH


def _theo_lo(doctype, truong, gia_tri, fields, them=None, lo=300):
	gia_tri = [x for x in dict.fromkeys(gia_tri or []) if x]
	ra = []
	for i in range(0, len(gia_tri), lo):
		loc = {truong: ["in", gia_tri[i:i + lo]]}
		loc.update(them or {})
		ra += frappe.get_all(doctype, filters=loc, fields=fields, limit_page_length=0)
	return ra


def doc_bang(cac_ma, bang=None, hom_nay=None, dvt=None):
	"""Mã -> giá một đơn vị kho đang áp dụng trong MỘT bảng giá (không lùi về
	giá mua lần cuối). `dvt` là {mã: đơn vị kho}; thiếu thì đọc từ Item."""
	cac_ma = [m for m in dict.fromkeys(cac_ma or []) if m]
	if not cac_ma:
		return {}
	bang = bang or bang_gia_mua()
	hom_nay = hom_nay or nowdate()
	if dvt is None:
		dvt = {i.get("name"): i.get("stock_uom") for i in _theo_lo("Item", "name", cac_ma, ["name", "stock_uom"])}
	theo_ma = {}
	for p in _theo_lo("Item Price", "item_code", cac_ma,
			COT_GIA,
			them={"price_list": bang}):
		theo_ma.setdefault(p.get("item_code"), []).append(p)
	he_so = {}
	for c in _theo_lo("UOM Conversion Detail", "parent", list(theo_ma), ["parent", "uom", "conversion_factor"],
			them={"parenttype": "Item"}):
		he_so.setdefault(c.get("parent"), {})[c.get("uom")] = flt(c.get("conversion_factor"))
	ra = {}
	for ma, dong in theo_ma.items():
		g = chon_gia_ap_dung(dong, dvt.get(ma), hom_nay, he_so.get(ma))
		if g is not None:
			ra[ma] = g
	return ra


def gia_kho(cac_ma, hom_nay=None):
	"""Mã -> {"gia": giá một đơn vị kho hoặc None, "nguon": chữ nguồn}.

	Mọi màn cần giá mua (Bảng giá mua, Gom yêu cầu mua, Kế hoạch mua hàng) gọi
	hàm này, không tự đọc Item Price hay last_purchase_rate nữa."""
	cac_ma = [m for m in dict.fromkeys(cac_ma or []) if m]
	if not cac_ma:
		return {}
	mon = {i.get("name"): i for i in _theo_lo("Item", "name", cac_ma, ["name", "stock_uom", "last_purchase_rate"])}
	bang = doc_bang(cac_ma, hom_nay=hom_nay, dvt={m: (mon.get(m) or {}).get("stock_uom") for m in cac_ma})
	ra = {}
	for ma in cac_ma:
		if ma in bang:
			ra[ma] = {"gia": bang[ma], "nguon": NGUON_BANG}
			continue
		cuoi = flt((mon.get(ma) or {}).get("last_purchase_rate"))
		ra[ma] = {"gia": cuoi, "nguon": NGUON_LAN_CUOI} if cuoi > 0 else {"gia": None, "nguon": ""}
	return ra


def _bi_lan_cung_ngay(ma_hang, bang, dvt, ngay, moc):
	"""Có dòng giá chung khác đơn vị, cùng `valid_from`, ghi sau `moc` không."""
	return bool(frappe.get_all("Item Price", filters={"item_code": ma_hang, "price_list": bang, "uom": ["!=", dvt],
		"valid_from": ngay, "modified": [">", moc], "supplier": ["is", "not set"], "customer": ["is", "not set"],
		"batch_no": ["is", "not set"]}, fields=["name"], limit_page_length=1))


def ghi_gia(ma_hang, dvt, gia, ngay, ghi_chu_sua, ghi_chu_them):
	"""Đặt giá một món theo MỘT đơn vị trong bảng giá mua mặc định.

	Khoá dòng là (món, bảng, đơn vị), CHỈ dòng giá chung (không gắn nhà cung
	cấp, khách, lô): cùng khoá với dòng hoá đơn mua tự ghi. Hai câu ghi chú
	nhận `%(cu)s`, `%(moi)s`, `%(dvt)s`. Trả 'sua', 'them', 'xac_nhan' (giá như
	cũ, chỉ đưa lại vào hiệu lực) hoặc '' (không đổi gì).

	Codex #838 (cùng một loại: giá vừa lưu phải là giá được đọc lại):
	  - dòng riêng nhà cung cấp, khách, lô không bị sửa thay dòng chung;
	  - giá như cũ mà `valid_from` cũ hơn `ngay` thì dời `valid_from` về `ngay`
	    (Thu mua xác nhận lại giá Kg khi dòng Gram mới hơn đang lấn);
	  - dòng đã hết hạn (`valid_upto` trước `ngay`) thì bỏ hạn kết thúc;
	  - cùng ngày nhiều đơn vị thì chon_gia_ap_dung lấy dòng ghi sau cùng; xác
	    nhận lại giá cùng ngày mà dòng đơn vị khác ghi sau đang lấn thì chạm
	    lại dòng (vòng 2).
	"""
	bang = bang_gia_mua()
	ngay = str(ngay)[:10]
	# Codex #840: chỉ xét dòng đã có hiệu lực tại mốc khai (ngày khai, không sớm
	# hơn hôm nay). Dòng giá tương lai (áp dụng từ tháng sau) không phải dòng
	# đang được đọc: khai giá hôm nay bằng giá tương lai vẫn phải ghi dòng hôm nay.
	moc = max(ngay, str(nowdate())[:10])
	co = [r for r in frappe.get_all("Item Price", filters={"item_code": ma_hang, "price_list": bang, "uom": dvt,
		"supplier": ["is", "not set"], "customer": ["is", "not set"], "batch_no": ["is", "not set"]},
		fields=["name", "price_list_rate", "valid_from", "valid_upto", "modified"],
		order_by="valid_from desc, modified desc", limit_page_length=0)
		if not r.get("valid_from") or str(r.get("valid_from"))[:10] <= moc][:1]
	if co:
		r = co[0]
		cu = flt(r.get("price_list_rate"))
		tu = str(r.get("valid_from") or "")[:10]
		den = str(r.get("valid_upto") or "")[:10]
		het_han = bool(den) and den < ngay
		if not dang_ke(cu, gia):
			# Codex #838 vòng 2: cùng ngày mà dòng đơn vị khác ghi SAU đang lấn
			# thì vẫn chạm lại dòng này (modified mới) để giá vừa xác nhận thắng.
			if (tu and tu > ngay) and not het_han:
				return ""
			if tu == ngay and not het_han and not _bi_lan_cung_ngay(ma_hang, bang, dvt, ngay, r.get("modified")):
				return ""
			doi = {"valid_from": max(tu, ngay) if tu else ngay}
			if het_han:
				doi["valid_upto"] = None
			frappe.db.set_value("Item Price", r.get("name"), doi)
			return "xac_nhan"
		doc = frappe.get_doc("Item Price", r.get("name"))
		doc.price_list_rate = gia
		doc.valid_from = ngay
		if het_han or (den and den < ngay):
			doc.valid_upto = None
		doc.flags.ignore_permissions = True
		doc.save()
		doc.add_comment("Comment", ghi_chu_sua % {"cu": cu, "moi": gia, "dvt": dvt})
		return "sua"
	doc = frappe.get_doc({
		"doctype": "Item Price",
		"item_code": ma_hang,
		"price_list": bang,
		"uom": dvt,
		"price_list_rate": gia,
		"valid_from": ngay,
		"buying": 1,
	})
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	doc.add_comment("Comment", ghi_chu_them % {"cu": "", "moi": gia, "dvt": dvt})
	return "them"

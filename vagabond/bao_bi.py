# -*- coding: utf-8 -*-
"""v1013: thông tin mua bao bì, lời dặn nhà cung cấp, vướng lúc nhận hàng (anh Việt duyệt 24/12/2026).

Mùa nào Kho cũng phải tách tay hộp và đế vì nhà cung cấp đóng lồng vào nhau, mà Thu mua
không biết để dặn. Một hộp quà còn nhiều phần: hộp lớn, hộp con, đế, túi, thiệp, mỗi phần
một bộ phận giữ. Tệp này giữ bốn việc, không việc nào có màn riêng:

  1. Mã bao bì ghi: là phần nào, thuộc bộ nào, mấy cái một bộ, ai giữ, đóng thùng thế nào,
     nhà cung cấp làm mất mấy ngày, đặt ít nhất bao nhiêu (màn Danh mục sản phẩm).
  2. Gom yêu cầu mua: đặt theo bộ, nhắc hạn đặt, lời dặn đi theo dòng đơn mua, bản in.
  3. Nhập kho: Kho thấy giao cho ai, báo vướng cho MỌI phiếu, MỌI mặt hàng.
  4. Kiểm bánh theo mùa: tổng kết mùa vừa xong.

Mã bao bì theo mùa có năm trong tên nên mỗi mùa là mã mới. Vì vậy lời dặn và vướng nhớ theo
nhà cung cấp và phần của bộ, còn mã mùa mới chép thông tin của mã mùa trước.

Ô "Đặt ít nhất" cố ý không dùng `min_order_qty` của ERPNext: ô chuẩn đó CHẶN lưu đơn mua khi
đặt ít hơn, ở đây chỉ được nhắc. "Làm mất mấy ngày" dùng ô chuẩn `lead_time_days`.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import json
import re

import frappe
from frappe.utils import add_days, cint, flt, getdate, nowdate

from vagabond.bo_phan_chung import DT_BO_PHAN

NHOM = "Bao bì"
PHAN = ["Hộp lớn", "Hộp con", "Đế, khay", "Túi", "Thiệp, tem"]
THUNG_RIENG, LONG_BO = "Thùng riêng", "Lồng sẵn cả bộ"
DONG_THUNG = [THUNG_RIENG, LONG_BO]
CAU_DONG = {
	THUNG_RIENG: "Đóng thùng riêng, ghi tên hàng và số lượng ngoài thùng.",
	LONG_BO: "Lồng sẵn thành bộ.",
}
PHAI_TACH, KHAC = "Đóng chung, phải tách", "Khác"
VUONG = ["Móp, hư", "Thiếu", "Sai hàng, khác mẫu", "Gần hết hạn", PHAI_TACH, KHAC]
# Mùa cách nhau một năm, cộng một tháng vì Tết và Trung thu tính theo lịch âm.
SO_NGAY_NHO = 400
# Bao bì đặt trước mùa bán, nên tổng kết đọc cả phiếu về trong khoảng này trước ngày bán.
SO_NGAY_TRUOC_MUA = 90

O_PHAN, O_BO, O_SO, O_GIU, O_DONG, O_IT = ("vgb_bb_phan", "vgb_bb_bo", "vgb_bb_so", "vgb_bb_giu", "vgb_bb_dong",
	"vgb_bb_it_nhat")
# Mã bánh dùng bao bì này, cách nhau dấu phẩy (30/12/2026): công thức bánh thường chỉ có cup, không có hộp.
O_BANH = "vgb_bb_banh"
# Có người đã lưu khung Thông tin mua, kể cả lưu trống: từ đó không điền lại số mùa trước.
O_DA_KHAI = "vgb_bb_da_khai"
O_DAN, O_GIAO, O_VUONG, O_VUONG_GHI = "vgb_dan_ncc", "vgb_giao_cho", "vgb_vuong", "vgb_vuong_ghi"
# khoá trên màn -> ô trên Item
O_ITEM = {"phan": O_PHAN, "bo": O_BO, "so": O_SO, "giu": O_GIU, "dong": O_DONG, "ngay": "lead_time_days", "it_nhat": O_IT,
	"banh": O_BANH}

_CHI_BAO_BI = "eval:doc.item_group=='%s'" % NHOM


def _o_dong(chi_doc):
	return [
		{"fieldname": O_DAN, "label": "Lời dặn nhà cung cấp", "fieldtype": "Small Text", "insert_after": "description",
			"read_only": chi_doc, "description": "Cách đóng gói, in trên đơn đặt hàng gửi nhà cung cấp."},
		{"fieldname": O_GIAO, "label": "Giao cho", "fieldtype": "Link", "options": DT_BO_PHAN, "insert_after": O_DAN,
			"read_only": chi_doc, "description": "Bộ phận giữ hàng này. Kho thấy khi nhận hàng."},
	]


TRUONG_MOI = {
	"Item": [
		{"fieldname": O_PHAN, "label": "Là phần nào của bộ", "fieldtype": "Select", "options": "\n" + "\n".join(PHAN),
			"insert_after": "lead_time_days", "depends_on": _CHI_BAO_BI},
		{"fieldname": O_BO, "label": "Thuộc bộ", "fieldtype": "Data", "insert_after": O_PHAN, "depends_on": _CHI_BAO_BI,
			"description": "Các phần cùng tên bộ được đặt chung theo số bộ ở Gom yêu cầu mua."},
		{"fieldname": O_SO, "label": "Mấy cái một bộ", "fieldtype": "Float", "insert_after": O_BO, "depends_on": _CHI_BAO_BI},
		{"fieldname": O_GIU, "label": "Ai giữ", "fieldtype": "Link", "options": DT_BO_PHAN, "insert_after": O_SO,
			"depends_on": _CHI_BAO_BI},
		{"fieldname": O_DONG, "label": "Nhà cung cấp đóng thùng", "fieldtype": "Select",
			"options": "\n" + "\n".join(DONG_THUNG), "insert_after": O_GIU, "depends_on": _CHI_BAO_BI},
		{"fieldname": O_IT, "label": "Đặt ít nhất", "fieldtype": "Float", "insert_after": O_DONG, "depends_on": _CHI_BAO_BI,
			"description": "Theo đơn vị kho. Chỉ nhắc ở Gom yêu cầu mua, không chặn đơn mua."},
		{"fieldname": O_BANH, "label": "Dùng cho bánh", "fieldtype": "Small Text", "insert_after": O_IT, "depends_on": _CHI_BAO_BI, "read_only": 1,
			"description": "Chọn ở app, màn Danh mục sản phẩm. Hệ thống dựa vào đây để tính nên đặt thêm bao nhiêu."},
		{"fieldname": O_DA_KHAI, "label": "Đã khai thông tin mua", "fieldtype": "Check", "insert_after": O_BANH, "hidden": 1,
			"read_only": 1, "no_copy": 1},
	],
	"Purchase Order Item": _o_dong(0),
	"Purchase Receipt Item": _o_dong(1),
	"Purchase Receipt": [
		{"fieldname": O_VUONG, "label": "Hàng có vấn đề lúc nhận", "fieldtype": "Data", "insert_after": "supplier_delivery_note",
			"allow_on_submit": 1, "no_copy": 1, "description": "Kho chọn lúc nhập kho. Thu mua thấy khi đặt lại nhà cung cấp này."},
		{"fieldname": O_VUONG_GHI, "label": "Ghi rõ vấn đề", "fieldtype": "Small Text", "insert_after": O_VUONG,
			"allow_on_submit": 1, "no_copy": 1},
	],
}


# ================================================================== THUẦN


def _gon(v):
	return " ".join(str(v or "").split())


def _chuan(v):
	from vagabond.danh_muc import chuan_ten
	return chuan_ten(v)


_CHU_PHAN = (
	("Hộp con", ("hop con", "hop nho", "hop le", "hop trong")),
	("Hộp lớn", ("hop lon", "hop ngoai", "vo hop", "hop qua")),
	("Đế, khay", ("de", "khay", "lot")),
	("Túi", ("tui",)),
	("Thiệp, tem", ("thiep", "tem", "nhan", "decal")),
)


def phan_tu_ten(ten):
	"""Đoán phần của bộ theo chữ đầu của tên. Không chắc thì rỗng, để người chọn. THUẦN."""
	t = _chuan(ten)
	for phan, chu in _CHU_PHAN:
		if any(t == c or t.startswith(c + " ") for c in chu):
			return phan
	return ""


_MUA = (("trung thu", "trung_thu"), ("giang sinh", "noel"), ("noel", "noel"), ("christmas", "noel"), ("valentine", "valentine"),
	("halloween", "halloween"), ("ba trang", "ba_trang"), ("doan ngo", "ba_trang"), ("tet", "tet"),
	# Bánh chỉ bán dịp Giáng sinh, tên hộp và túi thường ghi tên bánh chứ không ghi mùa.
	("panettone", "noel"), ("buche", "noel"))


def mua_cua(ten, nam=None):
	"""(mùa, năm) đọc từ tên: "Hộp con Tết 2027" ra ("tet", 2027). Không có mùa thì None.
	Tên không ghi năm thì lấy `nam`; vẫn không có thì None. "Tết Trung thu" là Trung thu. THUẦN."""
	t = " %s " % _chuan(ten)
	mua = next((k for chu, k in _MUA if " %s " % chu in t), "")
	m = re.search(r" (20\d\d) ", t)
	n = int(m.group(1)) if m else cint(nam)
	return (mua, n) if mua and n else None


def _bo_nam(ten):
	return _gon(re.sub(r"\b20\d\d\b", " ", _chuan(ten)))


def ma_mua_truoc(ten, cac_ma):
	"""Mã cùng tên của mùa gần nhất trước đó: tên giống hệt sau khi bỏ năm, năm nhỏ hơn. THUẦN.
	cac_ma: [{name, item_name}]. Tên không có năm hay không có mã nào thì None."""
	goc, m = _bo_nam(ten), re.search(r"\b(20\d\d)\b", str(ten or ""))
	if not goc or not m:
		return None
	hop = []
	for r in cac_ma or []:
		k = re.search(r"\b(20\d\d)\b", str(r.get("item_name") or ""))
		if k and int(k.group(1)) < int(m.group(1)) and _bo_nam(r.get("item_name")) == goc:
			hop.append((int(k.group(1)), r["name"], r))
	return max(hop, key=lambda x: x[:2])[2] if hop else None


def doi_nam(bo, ten):
	"""Tên bộ của mùa trước đổi sang năm của mã mới: "Hộp Tết 2026" ra "Hộp Tết 2027". THUẦN."""
	m = re.search(r"\b20\d\d\b", str(ten or ""))
	return re.sub(r"\b20\d\d\b", m.group(0), str(bo or "")) if m else str(bo or "")


def ds_banh(v):
	"""Danh sách mã bánh từ ô Dùng cho bánh, bỏ trùng, giữ thứ tự. THUẦN."""
	return list(dict.fromkeys(x.strip() for x in str(v or "").split(",") if x.strip()))


def doc_khai(v, bo_phan, co_ma=None):
	"""Thông tin mua gửi lên thành {ô của Item: giá trị}, kèm câu lỗi. Khoá không gửi thì không đụng
	tới; gửi rỗng là xoá. bo_phan: tập mã bộ phận đang dùng. co_ma(danh sách mã): tập mã hàng có thật. THUẦN."""
	if isinstance(v, str):
		try:
			v = json.loads(v or "{}")
		except (ValueError, TypeError):
			return None, "Thông tin mua bao bì gửi lên không đọc được. Tải lại màn rồi thử lại."
	if not isinstance(v, dict):
		return None, "Thông tin mua bao bì gửi lên không đọc được. Tải lại màn rồi thử lại."
	ra = {}
	for k, o in O_ITEM.items():
		if k not in v:
			continue
		x = v[k]
		if k in ("so", "ngay", "it_nhat"):
			if x is None or str(x).strip() == "":
				ra[o] = 0
				continue
			try:
				so = float(x)
			except (TypeError, ValueError):
				so = -1
			if not 0 <= so < 1e9 or (k == "ngay" and (so != int(so) or so > 365)):
				return None, {"so": "Số cái một bộ chưa đúng.", "ngay": "Số ngày làm phải là số nguyên từ 0 tới 365.",
					"it_nhat": "Số đặt ít nhất chưa đúng."}[k]
			ra[o] = int(so) if k == "ngay" else so
			continue
		if k == "banh":
			ds = ds_banh(",".join(str(y) for y in x) if isinstance(x, (list, tuple)) else x)
			la = [m for m in ds if m not in co_ma(ds)] if ds and co_ma else []
			if la:
				return None, "Bánh %s không có trong danh mục. Tải lại màn rồi chọn lại." % la[0]
			ra[o] = ",".join(ds)
			continue
		x = _gon(x)
		if k == "phan" and x and x not in PHAN:
			return None, "Phần của bộ không có trong danh sách. Tải lại màn rồi chọn lại."
		if k == "dong" and x and x not in DONG_THUNG:
			return None, "Cách đóng thùng không có trong danh sách. Tải lại màn rồi chọn lại."
		if k == "giu" and x and x not in bo_phan:
			return None, "Bộ phận giữ hàng không còn dùng. Chọn lại bộ phận."
		ra[o] = x[:140]
	return ra, ""


def chon_dan(dong_thung, lan_truoc, tung_phai_tach):
	"""Lời dặn điền sẵn cho một dòng mua. THUẦN.

	Câu Thu mua tự viết ở đơn trước (cùng nhà cung cấp, cùng phần) thắng. Câu đơn trước mà là
	câu hệ thống tự điền thì bỏ qua, theo ô Nhà cung cấp đóng thùng đang khai trên mã. Mã chưa
	khai mà Kho từng báo phải tách với nhà này thì dặn đóng thùng riêng."""
	cu = _gon(lan_truoc)
	if cu and cu not in CAU_DONG.values():
		return cu
	if dong_thung in CAU_DONG:
		return CAU_DONG[dong_thung]
	return CAU_DONG[THUNG_RIENG] if tung_phai_tach else ""


def doc_dan(dong, bo_phan, ncc_nhom=""):
	"""Lời dặn, bộ phận nhận trong các dòng chốt. Trả ({(nhà cung cấp, mã): (dặn, giao)}, lỗi). Dòng
	không gửi `dan` (màn bản cũ, hay mua của nhà khác mà chưa sửa) thì đơn mua tự điền. THUẦN."""
	ra = {}
	for x in dong or []:
		ma = _gon((x or {}).get("ma"))
		if not ma or "dan" not in x:
			continue
		giao = _gon(x.get("giao"))
		if giao and giao not in bo_phan:
			return None, "Bộ phận nhận hàng của món %s không còn dùng. Chọn lại bộ phận." % ma
		ra[(_gon(x.get("ncc")) or ncc_nhom, ma)] = (_gon(x.get("dan"))[:300], giao)
	return ra, ""


def doc_vuong(vuong, ghi):
	"""Vướng Kho báo thành (chuỗi lưu, ghi rõ, lỗi). Có chữ mà chưa chọn loại thì là Khác. THUẦN."""
	if isinstance(vuong, str):
		vuong = vuong.split(";")
	chon = [_gon(x) for x in vuong or [] if _gon(x)]
	la_ = [x for x in chon if x not in VUONG]
	if la_:
		return "", "", "Loại vấn đề \"%s\" không có trong danh sách. Tải lại màn rồi chọn lại." % la_[0]
	ghi = _gon(ghi)[:300]
	if ghi and not chon:
		chon = [KHAC]
	return "; ".join(x for x in VUONG if x in chon), ghi, ""


def gom_vuong(phieu):
	"""{nhà cung cấp: [{loai, lan, ngay, ghi}]}, loại báo nhiều lần đứng trước. THUẦN.
	phieu: MỚI NHẤT TRƯỚC [{supplier, posting_date, vgb_vuong, vgb_vuong_ghi}]."""
	ra = {}
	for p in phieu or []:
		for loai in [_gon(x) for x in str(p.get(O_VUONG) or "").split(";") if _gon(x)]:
			o = ra.setdefault(p["supplier"], {}).setdefault(loai, {"loai": loai, "lan": 0,
				"ngay": str(p.get("posting_date") or ""), "ghi": ""})
			o["lan"] += 1
			o["ghi"] = o["ghi"] or _gon(p.get(O_VUONG_GHI))
	return {n: sorted(sorted(ds.values(), key=lambda x: x["ngay"], reverse=True), key=lambda x: -x["lan"]) for n, ds in ra.items()}


def thuoc_mua(cac_ten, mua, trong_mua):
	"""Phiếu nhập có thuộc mùa đang tổng kết không. THUẦN.
	Có bao bì của mùa này là có. Không có thì chỉ tính khi phiếu về đúng mùa bán và không mang
	bao bì của mùa khác (hộp Tết về giữa mùa Noel không phải chuyện của Noel)."""
	cua = {mua_cua(t) for t in cac_ten or []} - {None}
	return mua in cua if cua else bool(trong_mua)


def _n(v):
	v = flt(v)
	chu = "{:,.0f}".format(v) if abs(v - round(v)) < 1e-6 else "{:,.2f}".format(v)
	return chu.replace(",", " ").replace(".", ",").replace(" ", ".")


def dong_tong_ket(vuong, giao, ton):
	"""Các dòng của thẻ Tổng kết. THUẦN.

	vuong: [{ncc, loai, lan, ghi, bao_bi}]; giao: [{ten, dat, can, tre}] số ngày; ton: [{ten, dvt, nhan, con}].
	xong = hệ thống tự nhớ cho mùa sau; còn lại là việc phải chốt khi họp."""
	ra = []
	for v in vuong or []:
		tach = v["loai"] == PHAI_TACH and v.get("bao_bi")
		ra.append({"tua": "%s: %s" % (v["ncc"], v["loai"].lower()),
			"phu": "Kho báo %d lần%s" % (v["lan"], ". " + v["ghi"] if v.get("ghi") else ""),
			"nhan": "Đã thành lời dặn" if tach else "Cần chốt khi họp", "xong": 1 if tach else 0})
	for g in sorted(giao or [], key=lambda x: -x["tre"]):
		if g["tre"] > 0:
			ra.append({"tua": "%s về trễ %d ngày" % (g["ten"], g["tre"]),
				"phu": "Đặt trước %d ngày, thực tế cần %d ngày" % (g["dat"], g["can"]), "nhan": "Mùa sau nhắc sớm hơn", "xong": 1})
	for t in sorted(ton or [], key=lambda x: -flt(x["con"])):
		if flt(t["con"]) > 0 and flt(t["nhan"]) > 0:
			ra.append({"tua": "Còn dư %s %s %s" % (_n(t["con"]), str(t["dvt"]).lower(), t["ten"]),
				"phu": "Đã nhận %s, trong kho còn %s" % (_n(t["nhan"]), _n(t["con"])), "nhan": "Cần chốt khi họp", "xong": 0})
	return ra


def gom_lich_giao(dong):
	"""{mã: {dat, can, tre}} theo số ngày, lấy lần giao lâu nhất của mã. THUẦN.
	dong: [{ma, dat_ngay, hen, ve}] với `ve` là ngày nhận sau cùng của dòng đơn mua."""
	ra = {}
	for d in dong or []:
		if not (d.get("dat_ngay") and d.get("ve")):
			continue
		dat, ve = getdate(d["dat_ngay"]), getdate(d["ve"])
		hen = getdate(d["hen"]) if d.get("hen") else ve
		o = {"dat": max((hen - dat).days, 0), "can": max((ve - dat).days, 0), "tre": max((ve - hen).days, 0)}
		if d["ma"] not in ra or o["can"] > ra[d["ma"]]["can"]:
			ra[d["ma"]] = o
	return ra


def chen_vao_mau_in(html):
	"""Mẫu in đơn mua thêm lời dặn dưới tên hàng. Đã có thì giữ nguyên; không thấy đúng một chỗ
	thì None, không đoán. THUẦN. Chạy sau ten_hang_ncc.chen_vao_mau_in."""
	from vagabond.ten_hang_ncc import DUOI_MOI, O_HANG, O_IN
	html = str(html or "")
	if O_DAN in html:
		return html
	them = ("{%% if row.%s %%}<br><i>{{ row.%s | e }}</i>{%% endif %%}"
		"{%% if row.%s %%}<br><i>Ghi ngoài thùng: giao {{ row.%s.replace(' - ' ~ (frappe.db.get_value('Company', "
		"doc.company, 'abbr') or ''), '') | e }}</i>{%% endif %%}</td>") % (
		O_DAN, O_DAN, O_GIAO, O_GIAO)
	for neo in (DUOI_MOI, "{{ row.%s | e }}</b>{%% endif %%}</td>" % O_HANG, O_IN):
		if html.count(neo) == 1:
			return html.replace(neo, neo[:-len("</td>")] + them)
	return None


# ============================================================ PHẦN CHẠM HỆ


def _bo_phan():
	from vagabond.bo_phan_chung import ds_bo_phan
	return [{"ma": x["ma"], "ten": x["ten"]} for x in ds_bo_phan()]


def _ma_bo_phan():
	return {x["ma"] for x in _bo_phan()}


def _co_ma(ds):
	return set(frappe.get_all("Item", filters={"name": ["in", ds]}, pluck="name", limit_page_length=0))


def cai_dat():
	"""Danh sách cho khung Thông tin mua bao bì (danh_muc.cai_dat, gom_mua.ds)."""
	bo = frappe.db.sql("""select distinct %s from `tabItem` where item_group = %%s and ifnull(%s, '') != '' and disabled = 0
		order by 1""" % (O_BO, O_BO), NHOM)
	return {"nhom": NHOM, "phan": PHAN, "dong": DONG_THUNG, "bo_phan": _bo_phan(), "bo": [r[0] for r in bo],
		"banh": _banh_mua()}


def _banh_mua():
	"""Bánh của các mùa chưa hết, để chọn ở ô Dùng cho bánh."""
	from vagabond import nen_dat
	return nen_dat.banh_dang_mua()


def ten_banh(ds):
	"""{mã: tên} các bánh đã khai, kể cả bánh của mùa đã qua."""
	return dict(frappe.get_all("Item", filters={"name": ["in", ds]}, fields=["name", "item_name"], as_list=True, limit_page_length=0)) if ds else {}


def lich_giao(cac_ma):
	"""Số ngày đặt trước, số ngày thực tế, số ngày trễ của từng mã (gom_lich_giao)."""
	if not cac_ma:
		return {}
	return gom_lich_giao(frappe.db.sql("""select poi.item_code as ma, po.transaction_date as dat_ngay,
			poi.schedule_date as hen, max(pr.posting_date) as ve
		from `tabPurchase Order Item` poi
		join `tabPurchase Order` po on po.name = poi.parent and po.docstatus = 1
		join `tabPurchase Receipt Item` pri on pri.purchase_order_item = poi.name
		join `tabPurchase Receipt` pr on pr.name = pri.parent and pr.docstatus = 1 and ifnull(pr.is_return, 0) = 0
		where poi.item_code in %(ma)s
		group by poi.name, poi.item_code, po.transaction_date, poi.schedule_date""", {"ma": tuple(cac_ma)}, as_dict=True))


def _doc_ma(cac_ma):
	"""{mã: dòng Item} với các ô thông tin mua."""
	if not cac_ma:
		return {}
	return {r.name: r for r in frappe.get_all("Item", filters={"name": ["in", list(cac_ma)]},
		fields=["name", "item_name", "item_group", "stock_uom", O_DA_KHAI] + list(O_ITEM.values()), limit_page_length=0)}


def _ra_man(r):
	return {k: (r.get(o) or (0 if k in ("so", "ngay", "it_nhat") else "")) for k, o in O_ITEM.items()}


def goi_y(ten, bo_qua=None):
	"""Thông tin điền sẵn cho một mã bao bì: chép mã cùng tên của mùa trước, số ngày làm lấy số
	lớn hơn giữa ô đã khai và lần giao thật. Không có mã mùa trước thì chỉ đoán phần theo tên."""
	ra = {"phan": phan_tu_ten(ten), "tu": ""}
	cu = ma_mua_truoc(ten, frappe.get_all("Item", filters={"item_group": NHOM, "name": ["!=", bo_qua or ""]},
		fields=["name", "item_name"], limit_page_length=0))
	if not cu:
		return ra
	r = _doc_ma([cu["name"]])[cu["name"]]
	v = _ra_man(r)
	v["phan"] = v["phan"] or ra["phan"]
	v["bo"] = doi_nam(v["bo"], ten)
	v["ngay"] = max(cint(v["ngay"]), min(cint((lich_giao([r.name]).get(r.name) or {}).get("can")), 365))
	if v["giu"] and v["giu"] not in _ma_bo_phan():
		v["giu"] = ""
	con = {b["ma"] for b in _banh_mua()} if v["banh"] else set()
	v["banh"] = ",".join(b for b in ds_banh(v["banh"]) if b in con)
	return dict(v, tu=r.item_name)


@frappe.whitelist()
def xem(item_code):
	"""Thông tin mua của một mã bao bì đã có; mã chưa khai lần nào thì điền gợi ý, chưa lưu gì."""
	from vagabond import danh_muc
	danh_muc._kiem_quyen()
	r = _doc_ma([item_code]).get(item_code)
	if not r or r.item_group != NHOM:
		frappe.throw("Mã này không thuộc nhóm %s." % NHOM)
	co = _ra_man(r)
	# Mã đã khai thì ô trống là do người khai bỏ trống, không điền lại số mùa trước lên đó. Khai trên
	# Desk không có dấu O_DA_KHAI nên vẫn xét thêm các ô.
	da_khai = cint(r.get(O_DA_KHAI)) or any(r.get(o) for o in (O_PHAN, O_BO, O_SO, O_GIU, O_DONG, O_IT, O_BANH))
	gy = {} if da_khai else goi_y(r.item_name, r.name)
	them = {k: gy[k] for k in co if not co[k] and gy.get(k)}
	return {"ma": r.name, "ten": r.item_name, "dvt": r.stock_uom, "v": dict(co, **them), "ten_banh": ten_banh(ds_banh(dict(co, **them)["banh"])),
		"tu": gy["tu"] if them else "", "cai": cai_dat()}


@frappe.whitelist(methods=["POST"])
def luu(item_code, bao_bi):
	"""Lưu thông tin mua của một mã bao bì đã có. Chỉ đụng các ô thông tin mua, không lưu lại cả mã."""
	from vagabond import danh_muc
	danh_muc._kiem_quyen()
	if not danh_muc._duoc_tao():
		frappe.throw("Chỉ Kế toán, Thu mua hoặc giám đốc sửa được thông tin mua của mã hàng.")
	if frappe.db.get_value("Item", item_code, "item_group") != NHOM:
		frappe.throw("Mã này không thuộc nhóm %s." % NHOM)
	o, loi = doc_khai(bao_bi, _ma_bo_phan(), _co_ma)
	if loi:
		frappe.throw(loi)
	if o:
		cu = frappe.db.get_value("Item", item_code, list(o) + [O_DA_KHAI], as_dict=True)
		doi = {k: v for k, v in o.items() if (cu.get(k) or (0 if isinstance(v, (int, float)) else "")) != v}
		if doi or not cint(cu.get(O_DA_KHAI)):
			# Gói riêng: set_value tự thêm modified, modified_by vào gói truyền vào.
			frappe.db.set_value("Item", item_code, dict(doi, **{O_DA_KHAI: 1}))
		if doi:
			nhan = {f["fieldname"]: f["label"] for f in TRUONG_MOI["Item"]}
			nhan["lead_time_days"] = "Làm mất mấy ngày"
			frappe.get_doc("Item", item_code).add_comment("Info", "Sửa thông tin mua bao bì: " + frappe.utils.escape_html(
				"; ".join("%s: %s" % (nhan[k], doi[k] if doi[k] not in ("", 0) else "bỏ trống") for k in doi)))
	return {"ok": 1, "ma": item_code}


def khai_cho_ma_moi(bao_bi):
	"""{ô: giá trị} cho danh_muc.mo_ma, sai thì chặn trước khi cấp số."""
	o, loi = doc_khai(bao_bi or {}, _ma_bo_phan(), _co_ma)
	if loi:
		frappe.throw(loi)
	return dict(o, **{O_DA_KHAI: 1}) if o else o


# ------------------------------------------------------------ đặt hàng


def vuong_cua_ncc(cac_ncc):
	"""Vướng Kho đã báo với từng nhà cung cấp trong SO_NGAY_NHO ngày (gom_vuong)."""
	cac_ncc = [n for n in cac_ncc or [] if n]
	if not cac_ncc:
		return {}
	return gom_vuong(frappe.get_all("Purchase Receipt", filters={"supplier": ["in", cac_ncc], "docstatus": 1, "is_return": 0,
		O_VUONG: ["is", "set"], "posting_date": [">=", add_days(nowdate(), -SO_NGAY_NHO)]},
		fields=["supplier", "posting_date", O_VUONG, O_VUONG_GHI], order_by="posting_date desc, creation desc", limit_page_length=0))


def dan_dien_san(cap, vuong=None):
	"""{(nhà cung cấp, mã): (lời dặn, bộ phận nhận)}. cap: [(nhà cung cấp, mã)]."""
	cap = sorted({(n or "", m) for n, m in cap or [] if m})
	ncc = sorted({n for n, _m in cap if n})
	item = _doc_ma({m for _n, m in cap})
	if vuong is None:
		vuong = vuong_cua_ncc(ncc)
	cu = {}
	for r in (frappe.db.sql("""select po.supplier, poi.item_code, it.%s as phan, poi.%s as dan
			from `tabPurchase Order Item` poi join `tabPurchase Order` po on po.name = poi.parent
			join `tabItem` it on it.name = poi.item_code
			where po.docstatus = 1 and po.supplier in %%(ncc)s and po.transaction_date >= %%(tu)s and ifnull(poi.%s, '') != ''
			order by po.transaction_date desc, po.creation desc, poi.idx""" % (O_PHAN, O_DAN, O_DAN),
			{"ncc": tuple(ncc), "tu": add_days(nowdate(), -SO_NGAY_NHO)}, as_dict=True) if ncc else []):
		cu.setdefault((r.supplier, "ma", r.item_code), r.dan)
		if r.phan:
			cu.setdefault((r.supplier, "phan", r.phan), r.dan)
	dang_dung, ra = _ma_bo_phan(), {}
	for n, m in cap:
		it = item.get(m) or {}
		tach = it.get("item_group") == NHOM and any(v["loai"] == PHAI_TACH for v in vuong.get(n) or [])
		truoc = cu.get((n, "ma", m)) or (it.get(O_PHAN) and cu.get((n, "phan", it.get(O_PHAN)))) or ""
		giao = it.get(O_GIU) or ""
		ra[(n, m)] = (chon_dan(it.get(O_DONG), truoc, tach), giao if giao in dang_dung else "")
	return ra


def gan_gom(nhom):
	"""Gắn thông tin mua vào từng món, vướng cũ vào từng nhóm của Gom yêu cầu mua. Trả phần chung:
	{cai: danh sách chọn, bo: {tên bộ: [các phần]}}."""
	vuong = vuong_cua_ncc([g["ncc"] for g in nhom])
	dan = dan_dien_san([(g["ncc"], m["ma"]) for g in nhom for m in g["mon"]], vuong)
	item = _doc_ma({m["ma"] for g in nhom for m in g["mon"]})
	for g in nhom:
		g["vuong"] = vuong.get(g["ncc"]) or []
		for m in g["mon"]:
			it = item.get(m["ma"]) or {}
			m["dan"], m["giao"] = dan.get((g["ncc"], m["ma"]), ("", ""))
			m["lam_ngay"], m["it_nhat"] = cint(it.get("lead_time_days")), flt(it.get(O_IT))
			m["bb"] = {"phan": it.get(O_PHAN) or "", "bo": it.get(O_BO) or "", "so": flt(it.get(O_SO))} if it.get("item_group") == NHOM else None
	try:
		from vagabond import nen_dat

		nen_dat.gan_mon([m for g in nhom for m in g["mon"]])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_bi: số nên đặt")
	bo = {}
	ten_bo = sorted({m["bb"]["bo"] for g in nhom for m in g["mon"] if m["bb"] and m["bb"]["bo"]})
	for r in frappe.get_all("Item", filters={"item_group": NHOM, O_BO: ["in", ten_bo], "disabled": 0},
			fields=["name", "item_name", O_BO], order_by="item_name asc", limit_page_length=0) if ten_bo else []:
		bo.setdefault(r[O_BO], []).append({"ma": r.name, "ten": r.item_name})
	return {"cai": cai_dat(), "bo": bo}


def dien_don_mua(doc, method=None):
	"""Đơn mua MỚI, mọi đường lập: dòng chưa có lời dặn, bộ phận nhận thì điền sẵn. Dòng Thu mua đã
	xem ở Gom yêu cầu mua (flags.vgb_dan_xong) giữ đúng ý họ, kể cả để trống; đơn sửa lại từ đơn đã
	huỷ (amended_from) cũng vậy. Hỏng thì bỏ qua,
	không chặn việc mua hàng."""
	if cint(doc.get("docstatus")) != 0 or not doc.get("supplier") or not doc.is_new() or doc.get("amended_from"):
		return
	xong = doc.flags.get("vgb_dan_xong") or ()
	trong = [r for r in doc.get("items") or [] if r.get("item_code") and r.item_code not in xong
		and not (r.get(O_DAN) or r.get(O_GIAO))]
	if not trong:
		return
	try:
		dan = dan_dien_san([(doc.supplier, r.item_code) for r in trong])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_bi: điền đơn mua")
		return
	for r in trong:
		d, g = dan.get((doc.supplier, r.item_code), ("", ""))
		if d:
			r.set(O_DAN, d)
		if g:
			r.set(O_GIAO, g)


# ------------------------------------------------------------ nhận hàng


def dat_vuong(pr, vuong, ghi):
	"""Ghi vướng Kho báo lên phiếu nhập trước khi ghi sổ."""
	v, g, loi = doc_vuong(vuong, ghi)
	if loi:
		frappe.throw(loi)
	pr.set(O_VUONG, v)
	pr.set(O_VUONG_GHI, g)


# ------------------------------------------------------------ tổng kết mùa


@frappe.whitelist()
def tong_ket(mua):
	"""Thẻ Tổng kết của một mùa ở Kiểm bánh theo mùa: vướng lúc nhận, bao bì về trễ, bao bì còn dư."""
	from vagabond.ban_hang import _kiem_quyen
	from vagabond.mua_vu import DT
	_kiem_quyen()
	mv = frappe.db.get_value(DT, mua, ["name", "ten_mua", "tu_ngay", "den_ngay"], as_dict=True)
	if not mv:
		frappe.throw("Không tìm thấy mùa vụ này.")
	khoa = mua_cua(mv.ten_mua, getdate(mv.den_ngay).year)
	tu = getdate(add_days(mv.tu_ngay, -SO_NGAY_TRUOC_MUA))
	item = {r.name: r for r in frappe.get_all("Item", filters={"item_group": NHOM}, fields=["name", "item_name", "stock_uom"],
		limit_page_length=0)}
	cua_mua = [m for m, r in item.items() if khoa and mua_cua(r.item_name) == khoa]

	phieu = frappe.get_all("Purchase Receipt", filters={"docstatus": 1, "is_return": 0, O_VUONG: ["is", "set"],
		"posting_date": ["between", [tu, getdate(mv.den_ngay)]]}, fields=["name", "supplier", "supplier_name", "posting_date",
		O_VUONG, O_VUONG_GHI], order_by="posting_date desc, creation desc", limit_page_length=0)
	hang = {}
	for r in frappe.get_all("Purchase Receipt Item", filters={"parent": ["in", [p.name for p in phieu]]},
			fields=["parent", "item_code"], limit_page_length=0) if phieu else []:
		hang.setdefault(r.parent, []).append(r.item_code)
	giu = [p for p in phieu if thuoc_mua([item[m].item_name for m in hang.get(p.name, []) if m in item], khoa,
		getdate(p.posting_date) >= getdate(mv.tu_ngay))]
	ten_ncc = {p.supplier: p.supplier_name or p.supplier for p in giu}
	# Phiếu có bao bì mới thành lời dặn tự điền (dan_dien_san chỉ dặn cho mã bao bì).
	co_bb = {(p.supplier, x.strip()) for p in giu if any(m in item for m in hang.get(p.name, [])) for x in p[O_VUONG].split(";")}
	vuong = [dict(v, ncc=ten_ncc[n], bao_bi=(n, v["loai"]) in co_bb) for n, ds in gom_vuong(giu).items() for v in ds]

	giao = [dict(v, ten=item[m].item_name) for m, v in lich_giao(cua_mua).items()]
	ton = []
	if cua_mua:
		ts = {"ma": tuple(cua_mua)}
		con = dict(frappe.db.sql("select item_code, sum(actual_qty) from `tabBin` where item_code in %(ma)s group by item_code", ts))
		for m, sl in frappe.db.sql("""select pri.item_code, sum(pri.stock_qty) from `tabPurchase Receipt Item` pri
				join `tabPurchase Receipt` pr on pr.name = pri.parent
				where pr.docstatus = 1 and pri.item_code in %(ma)s group by pri.item_code""", ts):
			ton.append({"ten": item[m].item_name, "dvt": item[m].stock_uom, "nhan": flt(sl), "con": flt(con.get(m))})
	return {"mua": mv.name, "ten": mv.ten_mua, "tu": str(tu), "den": str(mv.den_ngay), "so_bao_bi": len(cua_mua),
		"dong": dong_tong_ket(vuong, giao, ton)}


def them_vao_mau_in(ten=None):
	"""after_migrate, sau ten_hang_ncc.them_vao_mau_in: đơn đặt hàng gửi nhà cung cấp in lời dặn."""
	from vagabond.ten_hang_ncc import MAU_IN_DON_MUA
	ten = ten or MAU_IN_DON_MUA
	try:
		cu = frappe.db.get_value("Print Format", ten, "html")
		if not cu or "vgb_giay_don_mua" in cu:
			return 0  # v1322: thân mẫu nằm trong mã nguồn (don_dat_hang.py)
		moi = chen_vao_mau_in(cu)
		if moi is None:
			frappe.log_error("Mẫu in %s không còn đúng một ô tên món, chưa chèn được lời dặn." % ten, "bao_bi: mẫu in đơn mua")
			return 0
		if moi == cu:
			return 0
		frappe.db.set_value("Print Format", ten, "html", moi)
		frappe.clear_cache(doctype="Print Format")
		return 1
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_bi: mẫu in đơn mua")
		return 0

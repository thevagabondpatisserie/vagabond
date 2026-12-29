# -*- coding: utf-8 -*-
"""Chứng cứ của một đơn hàng tặng (v1180, anh Việt chọn "Sửa trọn cụm" 29/12/2026).

Anh Việt 29/12: "anh cũng duyệt mù mờ ấy mà, bản thân anh cũng không biết đó có phải đơn tặng hay không".
Máy kiểm sẵn từng mục rồi chia màn duyệt thành hai nhóm: Đủ chứng cứ, và Cần xem kèm đúng lý do cần xem.

- Mỗi mục trả `dat`: 1 đạt, 0 chưa đạt, None CHƯA ĐỌC ĐƯỢC. Chưa đọc được không bao giờ là đạt.
- Máy chỉ CHIA NHÓM, không tự duyệt. Người duyệt vẫn là Giám đốc.
- Dấu chứng cứ ghi lúc duyệt, riêng với dấu vân cũ: đơn đã duyệt trước bản này không bị bắt duyệt lại.
"""

import hashlib
import json

# Mức để xếp vào Cần xem. Không chặn gì, chỉ để Giám đốc nhìn kỹ hơn.
NGAY_TAN_SUAT = 90
TOI_DA_NGUOI_NHAN = 2   # người nhận đã được tặng từ 2 đơn trong 90 ngày thì đơn này cần xem
TOI_DA_NGUOI_XIN = 15   # người xin đã xin từ 15 đơn
TOI_DA_TIEN = 2000000
NGAY_DON_GOC = 30       # đơn gốc của đền bù: đơn mua của đúng khách trong 30 ngày trước

TEN = {
	"ly_do": "Lý do và người nhận",
	"quan_ly": "Quản lý duyệt",
	"tien": "Không có tiền khách trả",
	"loai": "Chứng cứ theo loại tặng",
	"gia": "Giá từng món",
	"tan_suat": "Số lần tặng trong 90 ngày",
	"gia_tri": "Giá trị đơn",
}


def _vnd(x):
	return "{:,.0f}".format(float(x or 0)).replace(",", ".")


def _muc(k, dat, cau):
	return {"k": k, "ten": TEN[k], "dat": dat, "cau": cau}


def gia_dong(dong, gia_diem, gia_chung, bo_qua=(), khong_tra=False):
	"""Xét giá từng dòng với bảng giá máy chủ. THUẦN.

	dong: [{item_code, item_name, rate, combo, he_so}]. khong_tra: nguồn có giá riêng theo khách (khách sỉ).
	Trả (dat, câu): lệch giá là 0; combo, món chưa có giá, giá riêng của khách là None."""
	lech, chua = [], []
	for d in dong or []:
		ma = str(d.get("item_code") or "")
		if ma in bo_qua:
			continue
		ten = d.get("item_name") or ma
		g = 0 if (khong_tra or d.get("combo") or float(d.get("he_so") or 1) != 1) else gia_dung(ma, gia_diem, gia_chung)
		if not g:
			chua.append(ten)
		elif abs(float(d.get("rate") or 0) - g) > 0.5:
			lech.append("%s ghi %s đ, bảng giá %s đ" % (ten, _vnd(d.get("rate")), _vnd(g)))
	if lech:
		return 0, "Giá khác bảng giá: " + "; ".join(lech[:3]) + ("; ..." if len(lech) > 3 else "")
	if chua:
		return None, "Giá chưa xác minh: " + ", ".join(chua[:3]) + (", ..." if len(chua) > 3 else "")
	return 1, "Khớp bảng giá"


def gia_dung(ma, gia_diem, gia_chung):
	"""Giá bán của một món: giá riêng của điểm, không có thì giá chung. Không biết thì 0. THUẦN."""
	if ma in (gia_diem or {}):
		return float(gia_diem[ma] or 0)
	return float((gia_chung or {}).get(ma) or 0)


def xet(d):
	"""Bảy mục chứng cứ của một đơn tặng. THUẦN. d gồm:

	ly_do_du, cau_ly_do: đã chọn lý do có sẵn và điền phần kèm;
	loai, ma_ly_do, so_anh (None: chưa đọc được), don_goc (tên đơn, "" không thấy, None chưa đọc được), khach_that;
	ql_tt, ql, nguoi_xin, ql_khop (đơn không đổi sau khi quản lý duyệt), qua_dot (quà theo đợt), ql_gd (Giám đốc tự lập);
	tien (tiền khách đã trả, None chưa đọc được); gia (dat, câu); lan_nhan, lan_xin (None chưa đọc được); tong."""
	ra = [_muc("ly_do", 1 if d.get("ly_do_du") else 0, d.get("cau_ly_do") or "")]

	if d.get("qua_dot"):
		ra.append(_muc("quan_ly", 1, "Quà theo đợt đã duyệt"))
	elif d.get("ql_gd"):
		ra.append(_muc("quan_ly", 1, "Giám đốc tự lập"))
	elif d.get("ql_tt") != "Quản lý đã duyệt":
		ra.append(_muc("quan_ly", 0, "Chưa có quản lý nào duyệt cho giao"))
	elif not d.get("ql") or d.get("ql") == d.get("nguoi_xin"):
		ra.append(_muc("quan_ly", 0, "Người xin và người duyệt là một"))
	elif not d.get("ql_khop"):
		ra.append(_muc("quan_ly", 0, "Đơn đã đổi sau khi quản lý duyệt"))
	else:
		ra.append(_muc("quan_ly", 1, "Quản lý khác người xin đã duyệt"))

	t = d.get("tien")
	if t is None:
		ra.append(_muc("tien", None, "Chưa đọc được sao kê, chưa biết khách có trả tiền không"))
	elif t > 0:
		ra.append(_muc("tien", 0, "Khách đã trả %s đ cho đơn này" % _vnd(t)))
	else:
		ra.append(_muc("tien", 1, "Không thấy khoản nào khách trả"))

	ra.append(_loai(d))
	ra.append(_muc("gia", *(d.get("gia") or (None, "Giá chưa xác minh"))))
	ra.append(_tan_suat(d))
	tong = float(d.get("tong") or 0)
	ra.append(_muc("gia_tri", 1 if tong <= TOI_DA_TIEN else 0,
		"%s đ" % _vnd(tong) + ("" if tong <= TOI_DA_TIEN else ", trên mức %s đ một đơn" % _vnd(TOI_DA_TIEN))))
	return ra


def _loai(d):
	lo = d.get("loai")
	if lo == "den_bu":
		if d.get("so_anh") is None:
			return _muc("loai", None, "Chưa đọc được ảnh chứng minh")
		if not d.get("so_anh"):
			return _muc("loai", 0, "Đền bù mà chưa có ảnh chứng minh")
		if not d.get("khach_that"):
			return _muc("loai", None, "Đơn đứng tên khách lẻ, không tìm được đơn gốc")
		if d.get("don_goc") is None:
			return _muc("loai", None, "Chưa đọc được đơn gốc")
		if not d.get("don_goc"):
			return _muc("loai", 0, "Khách không có đơn mua nào trong %d ngày trước" % NGAY_DON_GOC)
		return _muc("loai", 1, "Có ảnh, đơn mua gần nhất %s" % d["don_goc"])
	if lo == "khac":
		return _muc("loai", 0, "Loại Khác: đọc lý do trước khi duyệt")
	if not d.get("ly_do_du"):
		return _muc("loai", 0, "Chưa đủ tên người nhận, chương trình hoặc đối tác")
	return _muc("loai", 1, "Đủ theo loại tặng")


def _tan_suat(d):
	nhan, xin = d.get("lan_nhan"), d.get("lan_xin")
	if xin is not None and xin >= TOI_DA_NGUOI_XIN:
		return _muc("tan_suat", 0, "Người xin đã xin %d đơn tặng khác trong %d ngày" % (xin, NGAY_TAN_SUAT))
	if d.get("ma_ly_do") == "N1" and xin is not None:
		return _muc("tan_suat", 1, "Thử món, kiểm mẻ")
	if nhan is None or xin is None:
		return _muc("tan_suat", None, "Đơn đứng tên khách lẻ, không đếm được người nhận" if not d.get("khach_that") else "Chưa đếm được")
	if nhan >= TOI_DA_NGUOI_NHAN:
		return _muc("tan_suat", 0, "Người nhận đã được tặng %d đơn khác trong %d ngày" % (nhan, NGAY_TAN_SUAT))
	return _muc("tan_suat", 1, "Người nhận %d đơn khác, người xin %d đơn khác" % (nhan, xin))


def ket(muc):
	"""{du, can_xem: [câu]}. Đủ chỉ khi MỌI mục đạt. THUẦN."""
	thieu = [m["cau"] for m in muc or [] if m["dat"] != 1]
	return {"du": 1 if muc and not thieu else 0, "can_xem": thieu, "muc": muc or []}


def dem_lan(don, cung):
	"""(người nhận đã được tặng mấy đơn khác, người xin đã xin mấy đơn khác) trong 90 ngày tính tới ngày đơn. THUẦN.

	don: {name, customer, nguoi_xin, ngay (date), khach_that}; cung: các đơn tặng còn hiệu lực cùng dạng."""
	nhan = xin = 0
	for r in cung or []:
		if r["name"] == don["name"] or not 0 <= (don["ngay"] - r["ngay"]).days <= NGAY_TAN_SUAT:
			continue
		nhan += 1 if r["customer"] == don["customer"] else 0
		xin += 1 if don["nguoi_xin"] and r["nguoi_xin"] == don["nguoi_xin"] else 0
	return (nhan if don["khach_that"] else None), (xin if don["nguoi_xin"] else None)


def dau(khach, loai, ma_ly_do, ly_do, quan_ly, anh, dong):
	"""Dấu chứng cứ nằm TRÊN tờ đơn lúc Giám đốc duyệt. THUẦN. dong: [(mã món, số lượng, giá)]."""
	tho = json.dumps([khach or "", loai or "", ma_ly_do or "", ly_do or "", quan_ly or "", sorted(anh or []),
		sorted([str(a), "%.3f" % float(b or 0), "%.2f" % float(c or 0)] for a, b, c in dong or [])], ensure_ascii=False)
	return "c1:" + hashlib.sha1(tho.encode("utf-8")).hexdigest()


def goi_dau(dau_to, tien, vuot):
	"""Dấu trên tờ kèm hai thứ đổi NGOÀI tờ: tiền khách đã trả và có vượt số lần tặng không, như lúc duyệt. THUẦN."""
	return "%s|%s|%d" % (dau_to, "?" if tien is None else "%d" % round(tien), 1 if vuot else 0)


def doi_tren_to(goi, dau_to):
	"""Chứng cứ trên tờ đã đổi sau khi duyệt? Đơn duyệt trước v1180 không có dấu thì không. THUẦN."""
	return bool(goi) and str(goi).split("|")[0] != dau_to


def doi_ngoai_to(goi, tien, vuot):
	"""(phải duyệt lại, câu) do tiền hay số lần tặng đổi từ lúc duyệt; câu rỗng là không đổi. THUẦN.

	Chỉ tính phần XẤU ĐI: Giám đốc đã duyệt khi thấy khoản tiền đó hay lúc sao kê chưa đọc được thì không hỏi lại.
	Đang không đọc được sao kê là việc tạm thời: chưa ghi sổ, nhưng quyết định duyệt còn nguyên."""
	p = str(goi or "").split("|")
	if len(p) != 3:
		return False, ""
	if p[1] != "?":
		if tien is None:
			return False, "Chưa đọc lại được sao kê để chắc khách không trả tiền cho đơn tặng này. Thử ghi sổ lại sau ít phút."
		if round(tien) > int(p[1]):
			return True, "Sau khi duyệt, khách đã trả thêm %s đ cho đơn này. Kiểm lại: khách có trả tiền thì đổi phương thức thanh toán." % _vnd(tien - int(p[1]))
	if vuot and p[2] == "0":
		return True, "Sau khi duyệt, người nhận hoặc người xin đã vượt số lần tặng trong %d ngày. Giám đốc xem lại." % NGAY_TAN_SUAT
	return False, ""


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402
from frappe.utils import add_days, flt, getdate  # noqa: E402

SI = "Sales Invoice"
O_DON = ["name", "docstatus", "company", "customer", "posting_date", "grand_total", "owner", "vgb_quay", "custom_nguon",
	"custom_pancake_id", "custom_pancake_display_id", "vgb_ma_tham_chieu", "vgb_phieu_qua", "vgb_tang_loai", "vgb_tang_ly_do",
	"vgb_tang_ma_ly_do", "vgb_tang_ql_tt", "vgb_tang_ql", "vgb_tang_ql_nguoi_xin", "vgb_tang_ql_dau"]


class DoiSauDuyet(frappe.ValidationError):
	"""Chứng cứ xấu đi sau khi Giám đốc duyệt: đơn phải về Chờ duyệt."""


def _thu(ten, ham, mac_dinh):
	"""Đọc một nguồn; hỏng thì ghi nhật ký và trả giá trị "chưa đọc được", không để cả màn hỏng theo."""
	try:
		return ham()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "chung_cu_tang: " + ten)
		return mac_dinh


def _tien(don):
	"""{tên đơn: tiền khách đã trả}: sao kê khớp mã đơn, phiếu thu gắn đơn, cọc và số dư đã trừ, dòng thu tay.
	Bốn nguồn kể cùng một khoản tiền nên lấy số lớn nhất, không cộng dồn."""
	from vagabond.ban_hang import _sepay_theo_don, cfg

	ten = [d.name for d in don]
	nguon = [dict.fromkeys(ten, 0.0) for _ in range(4)]
	# Mã hiển thị là mã khách chuyển khoản ghi; đơn VGB mang mã ở custom_pancake_id.
	ma_cua = {d.name: {str(m).strip().upper() for m in (d.custom_pancake_display_id, d.custom_pancake_id) if str(m or "").strip()} for d in don}
	sao_ke = _sepay_theo_don(cfg().pancake_shop_id, sorted(set().union(*ma_cua.values())) if ma_cua else [], nem=True)
	for n, ma in ma_cua.items():
		dem = {}  # hai mã cùng trỏ một nhóm giao dịch thì chỉ cộng một lần
		for m in ma:
			o = sao_ke.get(m)
			if o and tuple(o["gd"]) not in dem:
				dem[tuple(o["gd"])] = flt(o["nhan"])
		nguon[0][n] += sum(dem.values())
	for r in frappe.get_all("Payment Entry Reference", filters={"reference_doctype": SI, "reference_name": ["in", ten], "docstatus": ["<", 2]},
			fields=["reference_name", "allocated_amount"], limit_page_length=0):
		nguon[1][r.reference_name] += flt(r.allocated_amount)
	for r in frappe.get_all("Sales Invoice Advance", filters={"parent": ["in", ten], "parenttype": SI},
			fields=["parent", "allocated_amount"], limit_page_length=0):
		nguon[2][r.parent] += flt(r.allocated_amount)
	for r in frappe.get_all("Vagabond Dong Thanh Toan", filters={"parent": ["in", ten], "parenttype": SI, "pt": ["!=", "Hàng tặng"]},
			fields=["parent", "so_tien"], limit_page_length=0):
		nguon[3][r.parent] += flt(r.so_tien)
	return {n: max(o[n] for o in nguon) for n in ten}


def _tan_suat_cua(don):
	from vagabond.khach_hang import la_khach_gop

	ds = [{"name": d.name, "customer": d.customer, "nguoi_xin": d.vgb_tang_ql_nguoi_xin or d.owner, "ngay": getdate(d.posting_date),
		"khach_that": not la_khach_gop(d.customer)} for d in don]
	khach = sorted({x["customer"] for x in ds if x["khach_that"]})
	xin = sorted({x["nguoi_xin"] for x in ds if x["nguoi_xin"]})
	cung = frappe.get_all(SI, filters={"vgb_pt_thanh_toan": "Hàng tặng", "docstatus": ["<", 2], "vgb_huy": 0,
		"vgb_tang_duyet": ["!=", "Từ chối"],
		"posting_date": ["between", [add_days(min(x["ngay"] for x in ds), -NGAY_TAN_SUAT), max(x["ngay"] for x in ds)]]},
		or_filters=[["customer", "in", khach or [""]], ["vgb_tang_ql_nguoi_xin", "in", xin or [""]], ["owner", "in", xin or [""]]],
		fields=["name", "customer", "posting_date", "vgb_tang_ql_nguoi_xin", "owner"], limit_page_length=0)
	cung = [{"name": r.name, "customer": r.customer, "nguoi_xin": r.vgb_tang_ql_nguoi_xin or r.owner, "ngay": getdate(r.posting_date)} for r in cung]
	return {x["name"]: dem_lan(x, cung) for x in ds}


def _don_goc(don):
	"""{tên đơn đền bù: đơn mua gần nhất của đúng khách trong 30 ngày trước}."""
	from vagabond.khach_hang import la_khach_gop

	bu = [d for d in don if d.vgb_tang_loai == "den_bu" and not la_khach_gop(d.customer)]
	if not bu:
		return {}
	mua = frappe.get_all(SI, filters={"customer": ["in", sorted({d.customer for d in bu})], "docstatus": ["<", 2], "vgb_huy": 0, "is_return": 0,
		"posting_date": ["between", [add_days(min(getdate(d.posting_date) for d in bu), -NGAY_DON_GOC), max(getdate(d.posting_date) for d in bu)]]},
		fields=["name", "customer", "posting_date", "vgb_pt_thanh_toan", "custom_pancake_display_id"],
		order_by="posting_date desc, creation desc", limit_page_length=0)
	ra = {}
	for d in bu:
		ra[d.name] = next((("#" + r.custom_pancake_display_id) if r.custom_pancake_display_id else r.name for r in mua
			if r.customer == d.customer and r.name != d.name and r.vgb_pt_thanh_toan != "Hàng tặng"
			and 0 <= (getdate(d.posting_date) - getdate(r.posting_date)).days <= NGAY_DON_GOC), "")
	return ra


def gia_cua_don(d, dong):
	"""(giá riêng của điểm, giá chung, nguồn có giá riêng theo khách). Một nguồn cho lúc lưu và lúc kiểm."""
	from vagabond import banh_si, diem_ban

	diem = diem_ban.gia_rieng_cua_quay(d.get("vgb_quay"))
	return diem, diem_ban.doc_gia_chung(dong, diem), str(d.get("custom_nguon") or "").strip() == banh_si.NGUON


def doc(ten):
	"""{tên đơn: {du, can_xem, muc}}. Đọc một lượt cho cả danh sách."""
	from vagabond import hang_tang as ht
	from vagabond.ban_hang import DAU_COMBO
	from vagabond.khach_hang import la_khach_gop
	from vagabond.phi_giao import MA_PHI_GIAO

	ten = [t for t in ten or [] if t]
	if not ten:
		return {}
	don = frappe.get_all(SI, filters={"name": ["in", ten], "vgb_pt_thanh_toan": ht.PT_TANG}, fields=O_DON, limit_page_length=0)
	if not don:
		return {}
	mon = {}
	for r in frappe.get_all("Sales Invoice Item", filters={"parent": ["in", [d.name for d in don]], "parenttype": SI},
			fields=["parent", "item_code", "item_name", "qty", "rate", "description", "conversion_factor"], limit_page_length=0):
		mon.setdefault(r.parent, []).append({"item_code": r.item_code, "item_name": r.item_name, "qty": r.qty, "rate": r.rate,
			"combo": DAU_COMBO in str(r.description or ""), "he_so": r.conversion_factor})
	tien = _thu("tiền khách trả", lambda: _tien(don), {})
	lan = _thu("số lần tặng", lambda: _tan_suat_cua(don), {})
	goc = _thu("đơn gốc", lambda: _don_goc(don), None)
	anh = _thu("ảnh", lambda: ht.dem_anh([d.name for d in don]), {})
	ra = {}
	for d in don:
		dong = mon.get(d.name, [])
		bang = _thu("giá", lambda: gia_cua_don(d, dong), None)
		gia = gia_dong(dong, bang[0], bang[1], (MA_PHI_GIAO,), bang[2]) if bang else None
		ly, cau = ht.ly_do_du(d.vgb_tang_ma_ly_do, d.vgb_tang_ly_do)
		nhan, xin = lan.get(d.name, (None, None))
		ra[d.name] = ket(xet({
			"ly_do_du": ly, "cau_ly_do": cau, "loai": d.vgb_tang_loai, "ma_ly_do": d.vgb_tang_ma_ly_do, "so_anh": anh.get(d.name),
			"don_goc": None if goc is None else goc.get(d.name, ""), "khach_that": not la_khach_gop(d.customer),
			"ql_tt": d.vgb_tang_ql_tt, "ql": d.vgb_tang_ql, "nguoi_xin": d.vgb_tang_ql_nguoi_xin,
			"ql_khop": not ht.can_duyet_lai(d.vgb_tang_ql_dau, ht.dau_van(flt(d.grand_total), [{"ma": x["item_code"], "so_luong": x["qty"]} for x in dong])),
			"qua_dot": bool(d.vgb_phieu_qua),
			"ql_gd": d.vgb_tang_ql_tt == ht.QL_KHONG_CAN and bool(d.vgb_tang_ql) and d.vgb_tang_ql == d.vgb_tang_ql_nguoi_xin,
			"tien": tien.get(d.name), "gia": gia, "lan_nhan": nhan, "lan_xin": xin, "tong": d.grand_total}))
	return ra


def ngoai_to(name):
	"""(tiền khách đã trả hoặc None, có vượt số lần tặng không) của MỘT đơn, đọc lại lúc này."""
	don = frappe.get_all(SI, filters={"name": name}, fields=O_DON, limit_page_length=1)
	if not don:
		return None, False
	tien = _thu("tiền khách trả", lambda: _tien(don), {}).get(name)
	nhan, xin = _thu("số lần tặng", lambda: _tan_suat_cua(don), {}).get(name, (None, None))
	return tien, (nhan or 0) >= TOI_DA_NGUOI_NHAN or (xin or 0) >= TOI_DA_NGUOI_XIN

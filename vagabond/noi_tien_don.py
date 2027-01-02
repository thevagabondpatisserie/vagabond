# -*- coding: utf-8 -*-
"""Nối tiền chuyển khoản KHÔNG mang mã vào đúng đơn ERP (v1128, #1102).

Anh Việt 27/12/2026: "Đã chuyển khoản rồi thì phải thấy tiền ngay chứ nhỉ?", "làm sao để máy hỗ trợ triệt để
con người nhất có thể trong công đoạn thanh toán này". Hồi dùng Pancake mỗi đơn một số tài khoản ảo nên khách
sửa nội dung vẫn khớp; đơn ERP dùng một tài khoản ảo chung, khách xoá mã khỏi nội dung là máy không thấy tiền.

Máy chỉ tự nối khi CHẮC (chon): đúng số còn thiếu, tiền về sau lúc lên đơn trong 48 giờ, đúng một đơn hợp với
đúng một khoản, và không chứng từ nào khác đang chờ cùng số tiền. Còn phân vân thì để người xem, không đoán.

Dấu nối nằm ở MỘT nơi: ô vgb_don_noi của dòng sao kê.
  - ban_hang._sepay_theo_don đọc ô này cùng với mã trong nội dung, nên ghi tiền lên đơn, soát lúc ghi sổ, đối
    soát đều thấy như khoản có mã. Không có đường ghi sổ mới: hoá đơn vẫn qua cửa chốt đang chạy.
  - doi_soat_sepay.chu_cua_giao_dich báo dòng này đã có chủ, nên không chứng từ khác nào nhận.
  - v1145: khoản vào số tài khoản riêng của đơn (tk_rieng) thì số đó chỉ thẳng ra đơn, không cần đoán theo số tiền.
  - Gỡ thì ghi DA_GO: khoản lại thành chưa có chủ, máy không tự nối lại.
"""

import datetime
import re

from vagabond import ma_bill, ma_don_chat

BT = "Bank Transaction"
O = "vgb_don_noi"
DA_GO = "-"
GIO_TU_NOI = 48     # tự nối: tiền về trong 48 giờ kể từ lúc lên đơn
GIO_CANH_TRANH = 7 * 24  # đơn lên trong 7 ngày, cùng số tiền thì vẫn tính là có thể của đơn đó
PHUT_CHO = 10       # chờ các bộ khớp theo mã chạy trước
SAI_SO = 1
# Nội dung mang bất kỳ mã chứng từ nào của tiệm thì không phải khoản "không mã": để bộ khớp của mã đó lo.
RE_MA_KHAC = re.compile(r"(?<![0-9A-Z])(?:VGB|WOO|WO-?|CHT|TKR|BSI|TIEC-?|DNTT|PCN|PTHD-?|HD-?|DW-?|CN-?|SO-?|SI-?)[0-9][0-9A-Z]{2,}|S\d+O\d+T|(?<![0-9A-Z])(?:%s)(?![0-9A-Z])|(?<![0-9A-Z])QR(?![0-9A-Z])|HOP ?DONG" % ma_bill.RE_MA.pattern, re.I)

# Ngân hàng giữ hay bỏ dấu ngăn tuỳ nơi (DNTT-26-12-00001, DNTT 26 12 00001): dò thêm trên bản chỉ còn chữ và số, và
# mã phiếu công nợ đời cũ CN + 6 ký tự, vì cong_no._sepay_theo_ma_cn vẫn nhận mã đó (Codex #1103).
RE_MA_LIEN = re.compile(r"DNTT|PTHD[0-9]{5}|VGBPQ[0-9]{5}|%s|%s|HDBH?[0-9]{6}|(?:BSI|TKR)[0-9]{6}|DW[0-9]{9}|WO[0-9]{11}" % (ma_don_chat.MAU, ma_don_chat.MAU_SO_DON))
RE_MA_CN_CU = re.compile(r"(?<![0-9A-Z])CN[0-9A-Z]{6}(?![0-9A-Z])", re.I)

TRUONG_MOI = {
	BT: [{"fieldname": O, "label": "Đơn ERP được nối", "fieldtype": "Data", "insert_after": "vgb_ma_sepay", "read_only": 1, "allow_on_submit": 1,
		"no_copy": 1, "search_index": 1, "description": "Khoản chuyển khoản không ghi mã đơn, máy nối vào đơn này theo số tiền và giờ. Dấu - là đã có người gỡ."},
		{"fieldname": "vgb_gio_gd", "label": "Giờ giao dịch", "fieldtype": "Datetime", "insert_after": O, "read_only": 1, "allow_on_submit": 1,
		"no_copy": 1, "description": "Giờ ngân hàng ghi trên giao dịch. Khác giờ tạo dòng khi sao kê được nạp bù."}],
}


def _lien(s):
	return re.sub(r"[^0-9A-Z]", "", str(s or "").upper())


def khong_ma(mo_ta):
	"""Nội dung không mang mã chứng từ nào của tiệm. THUẦN."""
	s = str(mo_ta or "")
	return not (RE_MA_KHAC.search(s) or RE_MA_CN_CU.search(s) or RE_MA_LIEN.search(_lien(s)))


def khong_ma_so_rieng(mo_ta, stk, ma):
	"""Khoản vào số riêng `stk` của đơn `ma`: nội dung có mang mã chứng từ KHÁC không. THUẦN.

	Bỏ ra trước: chính số tài khoản, chữ QR app ngân hàng tự ghi, và mã của đơn bị khách sửa
	(xoá bớt phần cuối, chen khoảng trắng)."""
	from vagabond.doi_soat_ck import dau_tk

	s = str(mo_ta or "").upper()
	for x in (re.escape(dau_tk(stk) or stk), r"(?<![0-9A-Z])QR(?![0-9A-Z])"):
		s = re.sub(x, " ", s)
	for n in range(len(ma), 3, -1):
		s = re.sub(r"(?<![0-9A-Z])%s(?![0-9A-Z])(?![^0-9A-Z]*E?[0-9])" % "[^0-9A-Z]*".join(ma[:n]), " ", s)
	return khong_ma(s)


def cach_tra(ghi_chu):
	"""Cách trả Sales chọn ở thẻ Tạo đơn, đọc từ dòng "Thanh toán: ..." của ghi chú đơn. Không có dòng đó là rỗng. THUẦN."""
	m = re.search(r"^\s*Thanh toán:\s*(.+?)\s*$", str(ghi_chu or ""), re.M)
	return m.group(1) if m else ""


def luc_ve(gio, ngay, tao):
	"""Tiền thật sự về lúc nào. THUẦN. Dòng nạp bù có giờ tạo là lúc nạp, không phải lúc tiền về (Codex #1103).
	Không có giờ ngân hàng thì lấy lúc muộn nhất có thể, để khoản vẫn được tính khi xét phân vân; có tự nối hay không
	thì hỏi chac_sau."""
	if gio:
		return min(gio, tao)
	if ngay and ngay < tao.date():
		return datetime.datetime.combine(ngay, datetime.time(23, 59, 59))
	return tao


def chac_sau(g, d):
	"""Chắc chắn tiền về sau lúc lên đơn. THUẦN. Khoản chỉ có ngày (g["ngay"], sao kê nạp từ tệp) thì ngày ngân hàng phải
	sau hẳn ngày lên đơn: cùng ngày có thể là tiền về trước đơn (Codex #1104)."""
	if g.get("co_gio"):
		return g["luc"] >= d["luc"]
	return bool(g.get("ngay")) and g["ngay"] > d["luc"].date()


def _gio(g, d):
	return (g["luc"] - d["luc"]).total_seconds() / 3600.0


def _cung(g, d):
	return abs(float(g["tien"]) - float(d["con"])) <= SAI_SO and 0 <= _gio(g, d) <= GIO_CANH_TRANH


def chon(dons, gds):
	"""Các cặp chắc chắn {tên dòng sao kê: mã đơn}. THUẦN.

	dons  mọi đơn còn thiếu tiền [{ma, con, luc, tu}]; tu=0 (chọn cách trả khác, đã trả một phần) thì máy không tự
	      nối nhưng vẫn tính là một đường có thể.
	gds   mọi khoản chưa có chủ, không mang mã, vào tài khoản ảo chung [{name, tien, luc, co_gio, ngay}]"""
	ra = {}
	for g in gds or []:
		hop = [d for d in dons or [] if _cung(g, d)]
		if len(hop) != 1 or not hop[0]["tu"] or _gio(g, hop[0]) > GIO_TU_NOI or not chac_sau(g, hop[0]):
			continue
		if len([x for x in gds if _cung(x, hop[0])]) == 1:
			ra[g["name"]] = hop[0]["ma"]
	return ra


def bo_khoan(o, gd):
	"""Phần cần sửa để đơn thôi tính khoản `gd`. THUẦN. None khi đơn không có khoản đó."""
	cu = dict((o or {}).get("bank_payments") or {})
	if gd not in cu:
		return None
	cu.pop(gd)
	return {"bank_payments": cu, "payment_purchase_histories": [x for x in o.get("payment_purchase_histories") or [] if x.get("transaction_id") != gd]}


# ------------------------------------------------------------- chạm Frappe

import frappe  # noqa: E402
from frappe.utils import add_to_date, cint, flt, get_datetime, getdate, now_datetime  # noqa: E402

QUYEN_GO = ("Sales User", "Sales Manager", "System Manager", "VGB - Quản lý cửa hàng", "Accounts User", "Accounts Manager")


def co_o():
	"""Ô do after_migrate thêm; trước khi có ô thì mọi nơi đọc như cũ."""
	kiem = getattr(frappe.db, "has_column", None)
	return bool(kiem and kiem(BT, O) is True and kiem(BT, "vgb_gio_gd") is True)


def chu_cua(ds_gd, bo_qua_hoa_don=None, khoa=False):
	"""{mã người hỏi: "đơn VGB..."} cho các dòng đã nối vào đơn ERP. Hỏi bằng tên dòng hoặc số tham chiếu.
	Hoá đơn của chính đơn đó thì không tính là chủ khác. khoa: người gọi đã khoá các dòng, đọc bản hiện tại."""
	muon = sorted({str(x or "").strip() for x in ds_gd or []} - {""})
	if not muon or not co_o():
		return {}
	hang = list(frappe.db.sql("select name, reference_number, {0} don from `tabBank Transaction` where name in %(ds)s and ifnull({0}, '') not in ('', '-'){1}".format(
		O, " order by name for update" if khoa else ""), {"ds": tuple(muon)}, as_dict=True))
	if not khoa:
		hang += list(frappe.db.sql("select name, reference_number, {0} don from `tabBank Transaction` where {0} like 'VGB%%' and reference_number in %(ds)s".format(O),
			{"ds": tuple(muon)}, as_dict=True))
	minh = str(frappe.db.get_value("Sales Invoice", bo_qua_hoa_don, "custom_pancake_display_id") or "") if hang and bo_qua_hoa_don else ""
	ra = {}
	for r in hang:
		if r.don == minh:
			continue
		for k in (r.name, r.reference_number):
			if k in muon:
				ra.setdefault(k, "đơn %s" % r.don)
	return ra


def _don_thieu(chi=None):
	"""Mọi đơn ERP còn thiếu tiền lên trong 7 ngày cộng khoảng quét, trừ đơn huỷ và đơn đã ghi sổ hoá đơn."""
	import json

	from vagabond import cua_don
	from vagabond import so_don_erp_thuan as t
	from vagabond import thanh_toan_web as tw

	loc = {"trang_thai": ["not in", list(t.DA_HUY)], "creation": [">=", add_to_date(now_datetime(), days=-10)], "cu_nguyen": 0}
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	elif cua_don.doc_pancake():
		loc["name"] = [">=", "A"]  # bản chép đơn cũ chưa bàn giao
	ra = []
	for r in frappe.get_all(cua_don.DT, filters=loc, fields=["name", "creation", "phai_tra", "da_tra", "du_lieu"], limit_page_length=0):
		if r.phai_tra - r.da_tra <= 0.5 or frappe.db.exists("Sales Invoice", {"custom_pancake_id": r.name, "docstatus": 1}):
			continue
		# Đơn khách tự đặt ở trang bánh có sổ thu riêng: chỉ tự nối khi sổ đó cũng đang chờ chuyển khoản đúng số này.
		web = tw.ten_cua_don(r.name)
		cach = cach_tra(json.loads(r.du_lieu or "{}").get("note"))
		ra.append({"ma": r.name, "con": flt(r.phai_tra) - flt(r.da_tra), "luc": get_datetime(r.creation),
			"tu": 1 if (not web or tw.cho_ck(web, flt(r.phai_tra) - flt(r.da_tra))) and flt(r.da_tra) <= 0 and (not cach or cach.startswith("Chuyển khoản")) else 0})
	return ra


def _tk_chung(mo_ta):
	"""Khoản này có vào đúng tài khoản mà mã QR của đơn ERP dùng không."""
	from vagabond import tai_khoan
	from vagabond.tk_rieng import so_trong

	return bool(so_trong(mo_ta, [(tai_khoan.tk_cho("Pancake") or {}).get("stk")]))


def _luc_ve(r):
	return luc_ve(get_datetime(r.vgb_gio_gd) if r.vgb_gio_gd else None, getdate(r.date) if r.date else None, get_datetime(r.creation))


def _khoan_troi(chi=None, so=None):
	"""Tiền về 3 ngày nay vào tài khoản chung, không mang mã, chưa ai nhận và chưa bị gỡ.
	so: lấy khoản vào các số riêng này thay cho tài khoản chung."""
	from vagabond.tk_rieng import so_trong

	def nhan(r):
		if so is not None:
			return so_trong(r.description, so)
		return _tk_chung(r.description) and khong_ma("%s %s" % (r.description or "", r.reference_number or ""))

	loc = {"docstatus": ["<", 2], "deposit": [">", 0], "creation": [">=", add_to_date(now_datetime(), days=-3)]}
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	ds = [r for r in frappe.get_all(BT, filters=loc, fields=["name", "deposit", "creation", "date", "vgb_gio_gd", "description", "reference_number", O, "vgb_ma_sepay"], limit_page_length=0)
		if not r.get(O) and not r.get("vgb_ma_sepay") and nhan(r)]
	return [{"name": r.name, "tien": flt(r.deposit), "luc": _luc_ve(r), "tao": get_datetime(r.creation), "co_gio": 1 if r.vgb_gio_gd else 0,
		"ngay": getdate(r.date) if r.date else None, "reference_number": r.reference_number, "stk": so_trong(r.description, so) if so else "", "noi_dung": r.description,
		"mo_ta": "%s %s" % (r.description or "", r.reference_number or "")} for r in ds]


def _cap(dons, gds):
	"""Các cặp chắc chắn, sau khi bỏ khoản đã có chủ: tiền đã gắn cho bill hay phiếu khác thì không còn làm phân vân
	khoản cùng số tiền còn lại (Codex #1103). Chỉ hỏi chủ của khoản hợp số với một đơn. _noi vẫn hỏi lại chủ trong khoá."""
	from vagabond import doi_soat_sepay as dss

	gds = [g for g in gds if any(_cung(g, d) for d in dons)]
	if len(gds) > 1:
		ma = sorted({str(x) for g in gds for x in (g["name"], g.get("reference_number")) if x})
		co = set(dss.chu_cua_giao_dich(ma))
		co.update(frappe.get_all("Sales Invoice", filters={"docstatus": ["<", 2], "vgb_huy": 0, "vgb_ma_tham_chieu": ["in", ma]}, pluck="vgb_ma_tham_chieu", limit_page_length=0))
		gds = [g for g in gds if g["name"] not in co and g.get("reference_number") not in co]
	return chon(dons, gds)


def _phieu_dat_cho(gd):
	"""Phiếu đặt trả trước (bánh sỉ, thiết kế riêng, đơn chat cũ) đang chờ đúng số này: QR của chúng phát thẳng từ
	phiếu đặt, không có yêu cầu thanh toán hay hoá đơn để dò."""
	from vagabond import ung_truoc_don as utd
	from vagabond.banh_si import PT_TRA_TRUOC

	o_ma = [o for o in ("vgb_si_ma", "vgb_tkr_ma", "vgb_cht_ma") if frappe.db.has_column("Sales Order", o)]
	for o in o_ma:
		cot = ["name", "grand_total", "rounded_total", o] + {"vgb_si_ma": ["vgb_si_tt"], "vgb_tkr_ma": ["vgb_tkr_coc"]}.get(o, [])
		for so in frappe.get_all("Sales Order", filters={o: ["is", "set"], "docstatus": 1, "grand_total": [">=", gd["tien"] - 1000],
				"creation": ["between", [add_to_date(gd["luc"], days=-60), gd["luc"]]]}, fields=cot, limit_page_length=0):
			if o == "vgb_si_ma" and so.vgb_si_tt != PT_TRA_TRUOC:
				continue
			phieu = utd.ds_phieu(so.name)
			cho = [utd.con_phai_thu(flt(so.rounded_total) or flt(so.grand_total), phieu)]
			if o == "vgb_tkr_ma":
				cho.append(utd.con_phai_thu(so.vgb_tkr_coc, phieu))
			if any(x > 0 and abs(x - gd["tien"]) <= SAI_SO for x in cho):
				return "phiếu đặt %s" % so.get(o)
	return ""


def _no_cho(gd):
	"""Khách trả công nợ, hợp đồng, báo giá có thể chuyển vào tài khoản chung mà không ghi mã (Codex #1103). Các số này
	không giới hạn 2 ngày như bill: phiếu và tờ nợ chờ thu bao lâu cũng tính. Đọc số còn thu bằng phép của chính cong_no."""
	from vagabond import cong_no

	def dung_so(x):
		return flt(x) > 0 and abs(flt(x) - gd["tien"]) <= SAI_SO

	mo_ta = _lien(gd.get("mo_ta"))
	mo = [frappe.get_doc("Vagabond Cong No", n) for n in frappe.get_all("Vagabond Cong No", filters={"trang_thai": ["in", list(cong_no.TRANG_THAI_CON_NO)]},
		pluck="name", limit_page_length=0)]
	da_ve = cong_no._sepay_theo_ma_cn([p.ma_phieu for p in mo])[0]  # một lượt cho mọi phiếu, vì phép này đọc cả bảng sao kê
	for p in mo:
		ma = _lien(p.ma_phieu)
		if (ma and ma in mo_ta) or dung_so(flt(p.tong_tien) - cong_no._da_nhan_phieu(p, da_ve.get(str(p.ma_phieu or "").strip().upper()))):
			return "phiếu công nợ %s" % p.ma_phieu
	# Khách nợ chưa có phiếu: trả một tờ, hay trả gọn cả số đang nợ.
	theo_khach = {}
	for h in cong_no.hd_con_doi():
		if dung_so(h["con_doi"]):
			return "hoá đơn công nợ %s" % h["name"]
		k = h.get("vgb_khach_no") or h.get("customer") or ""
		theo_khach[k] = theo_khach.get(k, 0) + flt(h["con_doi"])
	for k, tien in theo_khach.items():
		if dung_so(tien):
			return "tổng công nợ của khách %s" % k
	for p in frappe.get_all("Vagabond Thu Hop Dong", filters={"trang_thai": "Cho thu"}, fields=["name", "so_tien", "da_thu"], limit_page_length=0):
		if dung_so(p.so_tien) or dung_so(flt(p.so_tien) - flt(p.da_thu)):
			return "phiếu thu hợp đồng %s" % p.name
	# Mã QR trên báo giá thu tiền cọc, không khai cọc thì thu cả tờ (bao_gia dựng điều khoản thanh toán).
	for b in frappe.get_all("Bao Gia Ban Hang", filters={"la_mau": 0, "trang_thai": ["not in", ["Khách từ chối", "Hết hiệu lực"]],
			"creation": [">=", add_to_date(gd["luc"], days=-90)]}, fields=["name", "dat_coc_tien", "tong_cong"], limit_page_length=0):
		if dung_so(flt(b.dat_coc_tien) or flt(b.tong_cong)):
			return "báo giá %s" % b.name
	return ""


def _don_web_cho(gd):
	"""Đơn trang bánh chưa thu đủ, chưa có trong sổ đơn ERP (WEBORDER, đơn chưa đẩy được) đang chờ đúng số này."""
	from vagabond import cua_don
	from vagabond import thanh_toan_web as tw

	for ten in frappe.get_all(tw.DT, filters={"trang_thai": ["!=", "Da huy"], "creation": ["between", [add_to_date(gd["luc"], days=-7), gd["luc"]]]},
			pluck="name", limit_page_length=0):
		d = tw._doc(ten)
		if d.vgb_tt_trang_thai == tw.ttt.TT_DA_THU or cua_don.la_ma(d.pancake_id) or tw.ttt.chuan_pt(d.thanh_toan) not in tw.QUET_CACH:
			continue
		if abs(flt(tw.ttt.so_tien_online(d, tw._snap(d))) - flt(d.vgb_tt_da_thu) - gd["tien"]) <= SAI_SO:
			return "đơn web %s" % ten
	return ""


def _qr_cu_don_khac(gd, ma=""):
	"""Đơn VGB khác đã từng phát mã QR đúng số này mà chưa trả số đó: khách dùng điểm hay Sales sửa đơn thì số còn thu đổi,
	nhưng khách có thể vẫn chuyển theo mã cũ. Tính cả yêu cầu đã đóng, bỏ đơn đã huỷ."""
	from vagabond import cua_don

	khac = {y.ma_don for y in frappe.get_all("Vagabond Yeu Cau TT", filters={"so_tien": ["between", [gd["tien"] - SAI_SO, gd["tien"] + SAI_SO]],
		"creation": ["between", [add_to_date(gd["luc"], hours=-GIO_CANH_TRANH), gd["luc"]]]}, fields=["ma_don"], limit_page_length=0)
		if cua_don.la_ma(y.ma_don) and y.ma_don != ma}
	for d in frappe.get_all(cua_don.DT, filters={"name": ["in", sorted(khac)], "trang_thai": ["not in", list(cua_don.t.DA_HUY)]},
			fields=["name", "da_tra"], limit_page_length=0) if khac else []:
		if flt(d.da_tra) < gd["tien"] - SAI_SO:
			return "mã QR cũ của đơn %s" % d.name
	return ""


def _hoa_don_giu(gd):
	"""Hoá đơn bán đã gắn khoản này bằng số tham chiếu hay tên dòng."""
	giu = frappe.get_all("Sales Invoice", filters={"docstatus": ["<", 2], "vgb_huy": 0,
		"vgb_ma_tham_chieu": ["in", [x for x in (gd["name"], gd.get("reference_number")) if x]]}, pluck="name", limit_page_length=1)
	return "hoá đơn %s đã gắn khoản này" % giu[0] if giu else ""


def _noi_khac_cho(gd, ma=""):
	"""Chứng từ ngoài sổ đơn ERP đang chờ đúng số tiền này: có thì không tự nối. Trả câu nói rõ là gì."""
	from vagabond import cua_don, pt_ck
	from vagabond import thanh_toan_nhieu as ttn
	from vagabond.ban_hang import _diem_cua_bill
	from vagabond.tai_khoan import tk_cho

	khac = _hoa_don_giu(gd) or _qr_cu_don_khac(gd, ma) or _phieu_dat_cho(gd) or _don_web_cho(gd) or _no_cho(gd)
	if khac:
		return khac
	tu, den = add_to_date(gd["luc"], days=-2), add_to_date(gd["luc"], days=1)
	khoang = ["between", [gd["tien"] - SAI_SO, gd["tien"] + SAI_SO]]
	for y in frappe.get_all("Vagabond Yeu Cau TT", filters={"tinh_trang": "Cho thanh toan", "so_tien": khoang, "creation": ["between", [tu, den]]}, fields=["ma_don"], limit_page_length=0):
		if not cua_don.la_ma(y.ma_don):
			return "yêu cầu thanh toán của đơn %s" % y.ma_don
	hd = frappe.get_all("Sales Invoice", filters={"docstatus": ["<", 2], "grand_total": [">=", gd["tien"] - SAI_SO], "creation": ["between", [tu, den]]},
			fields=["name", "grand_total", "custom_pancake_display_id", "vgb_huy", "vgb_pt_thanh_toan", "vgb_ma_tham_chieu", "vgb_gd_sepay"], limit_page_length=0)
	# Bill chia nhiều cách trả thì chỉ chờ phần chuyển khoản, dù cách trả chính ghi là tiền mặt.
	bang = ttn.bang_dong_cua([s.name for s in hd]) if hd else {}
	for s in hd:
		dong = bang.get(s.name)
		if abs(ttn.so_can_ck(dong, s.grand_total) - gd["tien"]) > SAI_SO:
			continue
		if cua_don.la_ma(s.custom_pancake_display_id) or cint(s.vgb_huy) or s.vgb_ma_tham_chieu or s.vgb_gd_sepay:
			continue
		if not dong and s.vgb_pt_thanh_toan and not pt_ck.la_ck(s.vgb_pt_thanh_toan):
			continue
		diem = _diem_cua_bill(frappe.get_doc("Sales Invoice", s.name)) or ""
		if not diem or not cint((tk_cho("", diem) or {}).get("rieng")):
			return "hoá đơn %s" % s.name
	return ""


def _vet(ma, chu):
	from vagabond.don_erp import _vet as v

	v(ma, chu)


def quet(chi_don=None, chi_gd=None, ngay=None):
	"""Nối mọi cặp chắc chắn. Gọi cuối cua_don.quet_tien (mỗi 5 phút). chi_*: chỉ xét bản ghi của ca kiểm.
	ngay: đơn sắp huỷ (v1149), khoản vừa về của đơn đó nối luôn, không chờ PHUT_CHO: huỷ rồi thì không còn lượt nào nối nữa."""
	if not co_o():
		return 0
	return quet_so_rieng(chi_don, chi_gd) + _quet_chung(chi_don, chi_gd, ngay)


def _ghi_cap(ma, noi):
	"""Chạy một phép nối trong giao dịch riêng. noi: hàm trả 1 khi đã nối."""
	try:
		frappe.db.commit()  # ảnh chụp mới cho lượt đọc lại sau khoá
		ra = noi()
		frappe.db.commit()
		_ghi_web(ma)
		return ra
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Sổ đơn ERP: nối tiền không mang mã", message=frappe.get_traceback())
		return 0


def quet_so_rieng(chi_don=None, chi_gd=None):
	"""v1145 Khoản vào số riêng của đơn mà nội dung không còn mã: nối ngay, không chờ PHUT_CHO vì không phải đoán."""
	from vagabond import tk_rieng

	so = tk_rieng.so_da_cap(chi_don)
	gds = _khoan_troi(chi_gd, so=so) if so else []
	ra = 0
	for g in gds:
		ma = tk_rieng.chon_don(g, tk_rieng.tung_cam(g["stk"], chi_don))
		if ma and khong_ma_so_rieng(g["noi_dung"], g["stk"], ma):
			ra += _ghi_cap(ma, lambda g=g, ma=ma: _noi_so_rieng(ma, g, chi_don))
	return ra


def _noi_so_rieng(ma, g, chi_don=None):
	from vagabond import cua_don, tk_rieng
	from vagabond import ung_truoc_don as utd

	h = _khoa_cap(ma, g, chua_tra=False)
	if not h or tk_rieng.chon_don(g, tk_rieng.tung_cam(g["stk"], chi_don)) != ma:
		return 0
	if frappe.db.get_value(BT, g["name"], O, for_update=True) or utd.chu_trong_khoa([h]) or _hoa_don_giu(g):
		return 0
	frappe.db.set_value(BT, g["name"], O, ma, update_modified=False)
	cua_don._ghi_tien(ma, [g["name"]])
	_vet(ma, "Máy nhận khoản chuyển khoản %s về lúc %s theo số tài khoản riêng của đơn, nội dung không ghi mã đơn." % (
		cua_don.t.vnd(g["tien"]), g["luc"].strftime("%H:%M %d/%m")))
	return 1


def _quet_chung(chi_don=None, chi_gd=None, ngay=None):
	gds = _khoan_troi(chi_gd)
	if not gds:
		return 0
	# Lập cặp trên MỌI khoản trôi rồi mới bỏ khoản vừa về: hai khoản cùng số tiền thì khoản mới cũng làm phân vân.
	cap, cu = _cap(_don_thieu(chi_don), gds), add_to_date(now_datetime(), minutes=-PHUT_CHO)
	ra = 0
	for g in gds:
		if g["name"] not in cap or (g["tao"] > cu and cap[g["name"]] != ngay):
			continue
		ra += _ghi_cap(cap[g["name"]], lambda g=g: _noi(cap[g["name"]], g, chi_don, chi_gd))
	return ra


def _khoa_cap(ma, g, chua_tra=True):
	"""Khoá đơn rồi khoá dòng sao kê, trả dòng sao kê nếu đơn còn thiếu đúng số này và khoản còn nguyên."""
	from vagabond import cua_don
	from vagabond import ung_truoc_don as utd

	frappe.db.sql("select name from `tab%s` where name=%%s for update" % cua_don.DT, (ma,))
	d = frappe.db.get_value(cua_don.DT, ma, ["phai_tra", "da_tra", "trang_thai"], as_dict=True, for_update=True)
	h = utd.khoa_dong_sao_ke([g["name"]]).get(g["name"])
	if not d or not h or d.trang_thai in cua_don.t.DA_HUY or (chua_tra and flt(d.da_tra) > 0) or abs(flt(d.phai_tra) - flt(d.da_tra) - g["tien"]) > SAI_SO:
		return None
	if cint(h.docstatus) == 2 or (h.unallocated_amount is not None and flt(h.unallocated_amount) < flt(h.deposit) - 0.5):
		return None
	return h


def _noi(ma, g, chi_don=None, chi_gd=None):
	"""Khoá đơn, khoá dòng sao kê, rồi đọc lại MỌI điều đã dùng để chọn cặp (chủ, số còn thiếu, cách trả, đơn và khoản
	khác cùng số) trên bản hiện tại, còn đúng cặp đó mới ghi."""
	from vagabond import cua_don
	from vagabond import ung_truoc_don as utd

	h = _khoa_cap(ma, g)
	if not h:
		return 0
	if _cap(_don_thieu(chi_don), _khoan_troi(chi_gd)).get(g["name"]) != ma:
		return 0
	if frappe.db.get_value(BT, g["name"], O, for_update=True) or utd.chu_trong_khoa([h]) or _noi_khac_cho(g, ma):
		return 0
	frappe.db.set_value(BT, g["name"], O, ma, update_modified=False)
	cua_don._ghi_tien(ma, [g["name"]])
	_vet(ma, "Máy nối khoản chuyển khoản %s về lúc %s, nội dung không ghi mã đơn: đúng số còn thiếu và không đơn nào khác chờ cùng số tiền." % (
		cua_don.t.vnd(g["tien"]), g["luc"].strftime("%H:%M %d/%m")))
	return 1


def _ghi_web(ma):
	"""Đơn từ trang bánh: ghi khoản vừa nối vào sổ thu của đơn web, để biên nhận của khách thôi đòi tiền. Hỏng thì nhịp
	5 phút của trang bánh làm lại (khop_ck đọc dong_da_noi)."""
	from vagabond import thanh_toan_web as tw

	ten = tw.ten_cua_don(ma)
	if ten:
		tw.khop_ck(ten)


def dong_da_noi(ma):
	"""Dòng sao kê đã nối vào đơn, cho sổ thu của trang bánh."""
	from vagabond import cua_don

	if not cua_don.la_ma(ma) or not co_o():
		return []
	return frappe.get_all(BT, filters={O: ma, "docstatus": ["<", 2]}, fields=["name", "description", "deposit", "withdrawal", "reference_number"],
		order_by="name", limit_page_length=0)


def cua_don_nay(ma):
	"""Các khoản đã nối theo số tiền của một đơn, cho bảng xem đơn."""
	if not co_o():
		return []
	return [{"gd": r.name, "tien": int(flt(r.deposit)), "luc": _luc_ve(r).strftime("%H:%M %d/%m")}
		for r in frappe.get_all(BT, filters={O: ma, "docstatus": ["<", 2]}, fields=["name", "deposit", "creation", "date", "vgb_gio_gd"], order_by="creation", limit_page_length=0)]


def gio_ve(gd):
	"""{dòng sao kê: giờ tiền về} theo giờ ngân hàng ghi, cho lịch sử thanh toán của đơn."""
	if not gd:
		return {}
	o = ["name", "creation", "date"] + (["vgb_gio_gd"] if co_o() else [])
	return {r.name: str(_luc_ve(r))[:16] for r in frappe.get_all(BT, filters={"name": ["in", list(gd)]}, fields=o, limit_page_length=0)}


def _mo_lai_yeu_cau(ma, con):
	"""Gỡ khoản nối nhầm thì link khách đang giữ phải trả tiền lại được: mở lại yêu cầu mới nhất đúng số còn thu."""
	for y in frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": ma, "tinh_trang": ["!=", "Da huy"]}, fields=["name", "so_tien", "tinh_trang"],
			order_by="creation desc", limit_page_length=1):
		if con > 0 and y.tinh_trang == "Da thanh toan" and abs(flt(y.so_tien) - con) <= SAI_SO:
			frappe.db.set_value("Vagabond Yeu Cau TT", y.name, {"tinh_trang": "Cho thanh toan", "tra_luc": None})


@frappe.whitelist(methods=["POST"])
def go(ma=None, gd=None):
	"""Khoản máy nối không phải của đơn này: gỡ ra, đơn lại còn thu, máy không tự nối lại khoản đó."""
	from vagabond import cua_don, don_erp

	if not set(QUYEN_GO) & set(frappe.get_roles()):
		frappe.throw("Chỉ Sales, quản lý cửa hàng và kế toán gỡ được khoản tiền của đơn.", frappe.PermissionError)
	from vagabond import thanh_toan_web as tw

	# Khoá sổ thu trang bánh trước, cùng thứ tự với khop_ck (đơn web rồi dòng sao kê) để hai bên không chờ nhau.
	web = tw.ten_cua_don(str(ma or "").strip().upper(), khoa=True)
	r, _o = don_erp._doc(ma, khoa=True)
	if frappe.db.exists("Sales Invoice", {"custom_pancake_id": r.name, "docstatus": 1}):
		frappe.throw("Hoá đơn của đơn %s đã ghi sổ nên không gỡ tiền được. Báo kế toán." % r.name, title="Chưa gỡ được")
	gd = str(gd or "").strip()
	if frappe.db.get_value(BT, gd, O, for_update=True) != r.name:
		frappe.throw("Khoản này không còn nối với đơn %s. Mở lại đơn để xem bản mới." % r.name, title="Chưa gỡ được")
	tien = flt(frappe.db.get_value(BT, gd, "deposit"))
	frappe.db.set_value(BT, gd, O, DA_GO, update_modified=False)
	o = cua_don.sua(r.name, lambda o: bo_khoan(o, gd))
	if web:
		tw.bo_khoan(web, gd)
	_mo_lai_yeu_cau(r.name, flt(o.get("con_thu")))
	_vet(r.name, "Gỡ khoản chuyển khoản %s máy đã nối: không phải tiền của đơn này." % cua_don.t.vnd(tien))
	return dict(don_erp._xem(r.name), loi_nhan="Đã gỡ %s khỏi đơn %s." % (cua_don.t.vnd(tien), r.name))

"""v1060 Cổng nhà cung cấp: Đơn mua hàng, Thanh toán, Lịch nghỉ, Quà đăng nhập lần đầu (anh Việt chọn 25/12/2026).

Mọi hàm mở đầu bằng cong_ncc._cong(ma): phiên đăng nhập gắn cứng một nhà cung cấp và một công ty. Mọi câu đọc đều lọc
theo đúng hai khoá đó, mã đơn gõ tay của nhà cung cấp khác thì trả không thấy.
- Không ghi sổ, không sửa đơn mua. Câu trả lời của nhà cung cấp là bản ghi riêng (ncc_tra_loi.py).
- Không đưa ra ngoài: đơn nháp, đơn máy soạn cho phần giao dư, ghi chú nội bộ, bộ phận nhận.
- Quà: mỗi pháp nhân một mã, phát theo chương trình QUA-NCC-LAN-DAU. Chương trình tắt thì không phát, không hiện.
"""
import json

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import add_days, cint, flt, now_datetime, nowdate

from vagabond import cong_ncc_muc_thuan as m
from vagabond import doi_chieu_ncc as dc
from vagabond import doi_chieu_ncc_thuan as t
from vagabond import don_mua_cho, ncc_tra_loi
from vagabond.cong_ncc import KHONG_THAY, LINK_SAI, _chu, _cong
from vagabond.cong_no_ncc import tong_theo_so

DT_QUA = "Vagabond Qua NCC"
CTKM_NCC = "QUA-NCC-LAN-DAU"
MAU_IN = "Vagabond - Đơn đặt hàng"
SO_DON = 500
SO_HD = 1000


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=300, seconds=600)
def tong(ma=None):
	"""Mở cổng: tên, các mục có gì, quà."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	frappe.db.set_value(dc.DT_CONG, c.name, "lan_cuoi", now_datetime(), update_modified=False)
	return {"ok": 1, "cong": c.name, "ten": frappe.db.get_value("Supplier", c.ncc, "supplier_name") or "", "cong_ty": frappe.db.get_value("Company", c.cong_ty, "company_name") or c.cong_ty,
		"email": c.nguoi, "cho": sum(d["nhom"] == m.CHO for d in _cac_don(c)), "co_ky": int(bool(frappe.db.exists(dc.DT, {"ncc": c.ncc, "cong_ty": c.cong_ty, "trang_thai": ["!=", t.LAP]}))),
		"lich": ncc_tra_loi.lich_nghi(c.ncc, c.cong_ty), "qua": _qua(c)}


# ------------------------------------------------------------- đơn mua hàng

def _loc_don(c, **them):
	"""Đúng nhà cung cấp, đúng công ty, đã duyệt. Phần giao dư máy soạn cho kho không phải đơn đặt."""
	return dict({"supplier": c.ncc, "company": c.cong_ty, "docstatus": [">", 0]}, **them)


def _ghep(d, mon, tl):
	"""Một đơn cho trang. tl: câu trả lời mới nhất, chỉ tính khi đúng dấu của đơn lúc này."""
	x = {"name": d.name, "ngay": str(d.transaction_date or ""), "hen_goc": str(d.schedule_date or ""), "hen": don_mua_cho.hen_hieu_luc(d.schedule_date, d.vgb_hen_lai) or "",
		"tong": flt(d.grand_total), "tien_te": d.currency or "VND", "nhan": flt(d.per_received), "mon": mon}
	x["dau"] = ncc_tra_loi.dau(d, mon)
	dung = tl if tl and tl.dau == x["dau"] else None
	x.update({"nhom": m.nhom_don(d, dung, nowdate()), "tra_loi": ncc_tra_loi.hien(dung), "da_doi": int(bool(tl) and not dung)})
	return x


def _cac_don(c):
	ds = [d for d in frappe.get_all("Purchase Order", filters=_loc_don(c), fields=ncc_tra_loi.COT_DON, order_by="transaction_date desc, creation desc", limit_page_length=SO_DON) if not (d.vgb_du_tu_phieu or "").strip()]
	ten = [d.name for d in ds]
	mon, tl = ncc_tra_loi.dong_don(ten), ncc_tra_loi.moi_nhat(ten)
	return [_ghep(d, mon.get(d.name, []), tl.get(d.name)) for d in ds]


def _mot_don(c, don, khoa=False):
	d = frappe.get_all("Purchase Order", filters=_loc_don(c, name=str(don or "")[:140]), fields=ncc_tra_loi.COT_DON)
	if not d or (d[0].vgb_du_tu_phieu or "").strip():
		return None, None
	return d[0], _ghep(d[0], ncc_tra_loi.dong_don([d[0].name]).get(d[0].name, []), ncc_tra_loi.moi_nhat([d[0].name], khoa).get(d[0].name))


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=300, seconds=600)
def don(ma=None):
	"""Đơn mua của đúng nhà cung cấp và công ty này, mới nhất trước."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	ds = _cac_don(c)
	return {"ok": 1, "ds": ds, "het": int(len(ds) < SO_DON), "hom_nay": nowdate(), "xa_nhat": add_days(nowdate(), don_mua_cho.HEN_LAI_TOI_DA)}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=60, seconds=600)
def tra_loi(ma=None, don=None, dau=None, loai=None, ngay=None, mon=None, ghi_chu=None, ten_nguoi=None):
	"""Nhận đơn, xin ngày giao khác, hoặc báo món không giao đủ. Đơn mua không đổi gì tới khi Thu mua đồng ý."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	if not _mot_don(c, don)[0]:
		return KHONG_THAY
	giu_nguyen = ncc_tra_loi.khoa_don(don)
	d, x = _mot_don(c, don, khoa=True)
	if x["nhom"] not in (m.CHO, m.GIAO):
		return {"ok": 0, "ly_do": "don_dong", "don": x}
	if not giu_nguyen or not dau or str(dau) != x["dau"]:
		return {"ok": 0, "ly_do": "don_doi", "don": x}
	ten, ghi, loai = _chu(ten_nguoi, 100), str(ghi_chu or "").strip()[:500], {"nhan": m.NHAN, "ngay": m.NGAY, "thieu": m.THIEU}.get(loai)
	if not loai:
		return {"ok": 0, "ly_do": "chon_lai"}
	if len(ten) < 2:
		return {"ok": 0, "ly_do": "thieu_ten"}
	n, ds, loi = None, [], None
	if loai == m.NGAY:
		n, loi = m.kiem_ngay(ngay, d.schedule_date, d.vgb_hen_lai, nowdate())
	elif loai == m.THIEU:
		try:
			ds, loi = m.kiem_thieu(json.loads(mon) if isinstance(mon, str) else mon, x["mon"])
		except ValueError:
			loi = "Chọn món không giao đủ."
	if loi:
		return {"ok": 0, "ly_do": "sai", "cau": loi}
	cu, mon_luu = x["tra_loi"], json.dumps(ds, ensure_ascii=False)
	if cu and cu["loai"] == loai and cu["ngay"] == (n or "") and cu["mon"] == ds and cu["ghi_chu"] == ghi and cu["trang_thai"] in (m.DA_NHAN, m.CHO_TM):
		return {"ok": 1, "don": x}  # bấm hai lần
	for r in frappe.db.get_values(ncc_tra_loi.DT, {"don": d.name, "trang_thai": m.CHO_TM}, ["name"], as_dict=True, for_update=True):
		frappe.db.set_value(ncc_tra_loi.DT, r.name, "trang_thai", m.DA_THAY)
	r = ncc_tra_loi.luu(frappe.get_doc({"doctype": ncc_tra_loi.DT, "don": d.name, "cong": c.name, "ncc": c.ncc, "cong_ty": c.cong_ty, "loai": loai, "dau": x["dau"], "ngay": n, "mon": mon_luu,
		"ghi_chu": ghi, "ten_nguoi": ten, "email": c.nguoi, "luc": now_datetime(), "trang_thai": m.DA_NHAN if loai == m.NHAN else m.CHO_TM}), True)
	cau = m.cau_tra_loi(loai, n, ds)
	frappe.get_doc("Purchase Order", d.name).add_comment("Comment", frappe.utils.escape_html("Nhà cung cấp trả lời trên Cổng nhà cung cấp: %s. Người trả lời: %s.%s" % (cau, ten, " " + ghi if ghi else "")))
	if loai != m.NHAN:
		ncc_tra_loi.bao("Nhà cung cấp %s" % ("xin đổi ngày giao" if loai == m.NGAY else "báo thiếu món"), c.ncc, ["Đơn %s, hẹn %s" % (d.name, t.ngay_vn(x["hen"])), cau[:300]] + ([ghi[:200]] if ghi else []),
			"ncc_don:%s" % r.name, d.name, d.owner)
	return {"ok": 1, "don": _mot_don(c, d.name)[1]}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def tai_don(ma=None, don=None):
	"""Tờ đơn đặt hàng PDF, đúng mẫu Thu mua vẫn gửi qua email."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	d, _x = _mot_don(c, don)
	if not d:
		return KHONG_THAY
	import base64
	f = frappe.attach_print("Purchase Order", d.name, print_format=MAU_IN if frappe.db.exists("Print Format", MAU_IN) else None)
	return {"ok": 1, "ten": "don-dat-hang-%s.pdf" % d.name, "tep": base64.b64encode(f["fcontent"]).decode()}


# ------------------------------------------------------------- thanh toán

@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=120, seconds=600)
def thanh_toan(ma=None):
	"""Từng hoá đơn đã ghi sổ: đã trả ngày nào, còn lại bao nhiêu. Tổng còn phải trả lấy từ sổ cái, cùng nguồn với đối chiếu công nợ."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	loc = {"supplier": c.ncc, "company": c.cong_ty, "docstatus": 1, "is_opening": ["!=", "Yes"]}
	hd = frappe.get_all("Purchase Invoice", filters=loc,
		fields=["name", "bill_no", "bill_date", "posting_date", "grand_total", "rounded_total", "base_grand_total", "base_rounded_total", "outstanding_amount", "currency", "credit_to", "is_return"], order_by="posting_date desc, creation desc", limit_page_length=SO_HD)
	tra = m.gom_tra(frappe.db.sql("""select against_voucher_no hd, voucher_no ma, voucher_type loai_ct, min(posting_date) ngay, sum(amount_in_account_currency) tien from `tabPayment Ledger Entry`
		where party_type='Supplier' and party=%s and company=%s and against_voucher_type='Purchase Invoice' and delinked=0 and voucher_no!=against_voucher_no
		group by against_voucher_no, voucher_no, voucher_type""", (c.ncc, c.cong_ty), as_dict=True))
	so = dc.doc_so(c.cong_ty, "%s-01-01" % nowdate()[:4], nowdate(), c.ncc).get(c.ncc) or []
	# Còn nợ và từng lần trả ghi theo tiền tệ tài khoản công nợ, không phải tiền tệ hoá đơn: cả màn dùng một đơn vị đó.
	# Danh sách có trần SO_HD tờ, còn TỔNG chưa trả phải cộng đủ mọi tờ còn nợ, kể cả tờ cũ ngoài danh sách.
	no = frappe.get_all("Purchase Invoice", filters=dict(loc, outstanding_amount=["!=", 0]), fields=["credit_to", "outstanding_amount"], limit_page_length=0)
	tk = {a.name: a.account_currency for a in frappe.get_all("Account", filters={"name": ["in", list({h.credit_to for h in hd + no}) or [""]]}, fields=["name", "account_currency"], limit_page_length=0)}
	con = {}
	for h in hd:
		h.account_currency = tk.get(h.credit_to) or "VND"
		h.tong = flt(tong_theo_so(h))
	for h in no:
		tt = tk.get(h.credit_to) or "VND"
		con[tt] = round(con.get(tt, 0) + flt(h.outstanding_amount), 2)
	tong = {k["tien_te"]: k["cuoi"] for k in so}
	return {"ok": 1, "luc": str(now_datetime())[:16], "het": int(len(hd) < SO_HD),
		"tong": [{"tien_te": k, "con": tong.get(k, 0), "hoa_don": con.get(k, 0), "khac": round(tong.get(k, 0) - con.get(k, 0), 2)} for k in sorted(set(tong) | set(con), key=lambda x: (x != "VND", x))],
		"ds": [{"so_hd": h.bill_no or "", "ma": h.name, "ngay": str(h.bill_date or h.posting_date), "tong": h.tong, "con": flt(h.outstanding_amount), "tien_te": h.account_currency,
			"goc": [flt(h.grand_total), h.currency] if h.currency != h.account_currency else None, "tra_hang": cint(h.is_return),
			"tt": m.tt_hd(h.tong, h.outstanding_amount), "tra": tra.get(h.name, [])} for h in hd]}


# ------------------------------------------------------------- lịch nghỉ

@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)
def luu_lich(ma=None, tu=None, den=None, chot=None, ghi=None, ten_nguoi=None):
	"""Kỳ nghỉ sắp tới của nhà cung cấp. Để trống hai ngày là xoá."""
	c = _cong(ma)
	if not c:
		return LINK_SAI
	ten = _chu(ten_nguoi, 100)
	if len(ten) < 2:
		return {"ok": 0, "ly_do": "thieu_ten"}
	x, loi = m.kiem_lich(tu, den, chot, nowdate())
	if loi:
		return {"ok": 0, "ly_do": "sai", "cau": loi}
	moi = {"nghi_tu": x[0], "nghi_den": x[1], "nghi_chot": x[2], "nghi_ghi": str(ghi or "").strip()[:300] if x[0] else ""}
	cd = frappe.get_doc(dc.DT_CONG, c.name, for_update=True)
	if {k: str(cd.get(k) or "") for k in moi} != {k: str(v or "") for k, v in moi.items()}:
		cd.update(dict(moi, nghi_luc=now_datetime(), nghi_nguoi=ten))
		dc.luu(cd)
		cd.add_comment("Comment", frappe.utils.escape_html("Nhà cung cấp %s. Người báo: %s." % ("báo nghỉ từ %s đến hết %s" % (t.ngay_vn(x[0]), t.ngay_vn(x[1])) if x[0] else "xoá lịch nghỉ", ten)))
		ncc_tra_loi.bao("Nhà cung cấp báo lịch nghỉ" if x[0] else "Nhà cung cấp xoá lịch nghỉ", c.ncc, (["Nghỉ từ %s đến hết %s" % (t.ngay_vn(x[0]), t.ngay_vn(x[1]))] if x[0] else []) +
			(["Nhận đơn đến hết %s" % t.ngay_vn(x[2])] if x[2] else []) + ([moi["nghi_ghi"][:200]] if moi["nghi_ghi"] else []), "ncc_nghi:%s:%s" % (c.name, cd.nghi_luc))
	return {"ok": 1, "lich": ncc_tra_loi.lich_nghi(c.ncc, c.cong_ty)}


# ------------------------------------------------------------- quà đăng nhập lần đầu

def _qua(c):
	"""Mã quà của pháp nhân này, chưa có thì phát. Lỗi phát quà không được làm hỏng việc vào cổng."""
	frappe.db.savepoint("vgb_qua_ncc")
	try:
		return _phat_qua(c)
	except frappe.QueryDeadlockError:
		raise
	except Exception:
		frappe.db.rollback(save_point="vgb_qua_ncc")
		frappe.log_error(title="Cổng nhà cung cấp: chưa phát được quà", message="%s\n%s" % (c.ncc, frappe.get_traceback()))
		return None


def _phat_qua(c):
	"""Khoá dòng chương trình rồi mới đọc và đếm: hai người cùng công ty vào cùng lúc vẫn một mã, và không vượt trần."""
	from vagabond import khuyen_mai
	from vagabond.xac_minh_ncc import cua_tiem
	km = frappe.db.get_value("Vagabond CTKM", CTKM_NCC, "bat")
	if not cint(km):
		return None
	mst = t.khoa_mst(frappe.db.get_value("Supplier", c.ncc, "tax_id"))
	km = frappe.db.sql("select name, ten, bat, gia_tri, tu_ngay, den_ngay, vi_han_ngay, so_lan_toi_da from `tabVagabond CTKM` where name=%s for update", CTKM_NCC, as_dict=True)[0]
	if mst:
		cu = frappe.db.sql("select voucher from `tab%s` where khoa=%%s for update" % DT_QUA, ("%s:%s" % (CTKM_NCC, mst),), as_dict=True)
		if cu:
			return _hien_qua(cu[0].voucher, km)
	if not cint(km.bat) or not khuyen_mai._hop_thoi_gian(km)[0] or cua_tiem(c.nguoi, "") or mst in {t.khoa_mst(x) for x in frappe.get_all("Company", pluck="tax_id")} - {""}:
		return None
	if not frappe.db.exists("Purchase Order", {"supplier": c.ncc, "docstatus": 1}):
		return None
	if cint(km.so_lan_toi_da) and cint(frappe.db.sql("select count(*) from `tab%s` where ctkm=%%s lock in share mode" % DT_QUA, CTKM_NCC)[0][0]) >= cint(km.so_lan_toi_da):
		return None
	if not mst:
		return {"thieu_mst": 1, "gia_tri": flt(km.gia_tri)}
	ten = frappe.db.get_value("Supplier", c.ncc, "supplier_name") or c.ncc
	han = add_days(nowdate(), cint(km.vi_han_ngay) or m.QUA_HAN_NGAY)
	so = khuyen_mai._sinh_ma_moi(1)[0]
	frappe.get_doc({"doctype": "Vagabond Voucher", "ma": so, "ctkm": CTKM_NCC, "ten_ctkm": km.ten, "trang_thai": "Chua dung", "han_dung": han, "gui_cho": ten[:140], "email_nhan": c.nguoi,
		"ghi_chu": "Quà đăng nhập Cổng nhà cung cấp lần đầu."}).insert(ignore_permissions=True)
	ncc_tra_loi.luu(frappe.get_doc({"doctype": DT_QUA, "khoa": "%s:%s" % (CTKM_NCC, mst), "ctkm": CTKM_NCC, "ncc": c.ncc, "email": c.nguoi, "voucher": so, "luc": now_datetime()}), True)
	return _hien_qua(so, km)


def _hien_qua(ma, km):
	v = frappe.db.get_value("Vagabond Voucher", ma, ["ma", "trang_thai", "han_dung"], as_dict=True)
	if not v:
		return None
	tt = "da_dung" if v.trang_thai == "Da dung" else "het" if v.trang_thai == "Da huy" or v.han_dung and str(v.han_dung) < nowdate() else "con"
	return {"ma": v.ma, "gia_tri": flt(km.gia_tri), "han": str(v.han_dung or ""), "tt": tt}


def dam_bao_ctkm():
	"""Dựng chương trình quà, để TẮT. Kế toán chốt cách xuất hoá đơn rồi bật ở màn Khuyến mãi. Trả True khi vừa dựng."""
	if frappe.db.exists("Vagabond CTKM", CTKM_NCC):
		return False
	frappe.get_doc({"doctype": "Vagabond CTKM", "ma_ctkm": CTKM_NCC, "ten": "Quà nhà cung cấp đăng nhập lần đầu", "cach_thuc": "Giam tong hoa don", "bat": 0, "uu_tien": 10, "cong_don": 0,
		"kieu_giam": "So tien", "gia_tri": 100000, "pham_vi": "Ca hoa don", "doi_tuong": "Moi khach", "cach_ma": "Ma dung mot lan", "vi_han_ngay": m.QUA_HAN_NGAY, "so_lan_toi_da": 250, "nguoi_tao": "Administrator",
		"ghi_chu": "Mỗi nhà cung cấp (theo mã số thuế) một mã, tự phát lần đầu vào Cổng nhà cung cấp. Bật chương trình thì máy mới phát. Tắt thì mã đã phát cũng không dùng được."}).insert(ignore_permissions=True)
	return True

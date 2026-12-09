"""v673 ca TÍCH HỢP (Codex #589, gộp vào #590): cấn trừ hoá đơn phí đối tác theo đối soát.

Tầng khung chốt phép đặt phí bằng bản giả. Tầng này hỏi điều bản giả không trả lời:
Frappe có THẬT SỰ lưu được phiếu chỉ có dòng tài khoản chờ (bảng Hoá đơn bán rỗng),
ERPNext ghi sổ đúng Nợ 331 / Có 131 / Có tài khoản chờ, công nợ hai bên về đúng số,
sửa tay phân bổ trên phiếu bị chặn ở lưu thật, và huỷ phiếu thì bút toán đảo, công
nợ hồi lại. Mọi thứ lùi về điểm lưu (nen.py); tệp bảng kê căn cứ dọn trên đĩa.
Chỉ thay phép tra tài khoản khai cho hình thức thanh toán (cấu hình), không thay sổ.

v765 (Codex #701, luật bench #592): phép đọc dòng đối soát và phiếu cấn trừ cùng kỳ
của can_tru_phi lọc về ĐÚNG nguồn và phiếu của ca (_cach_ly), để phí, phân bổ và
bút toán không phụ thuộc đối soát thật trong tháng; ca chốt sổ cái, phiếu cấn trừ
và công nợ hoá đơn ngoài ca giữ nguyên.
"""
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import flt, get_first_day, today

from vagabond import can_tru_phi as P
from vagabond import thu_tien
from vagabond.khung.kiem_that.he_so_252 import _luu
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _app, _mon, _nen
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua

DT = "grab"  # đơn thử của _app mang nguồn GrabFood, phương thức phải khớp nguồn đơn
PT = P.DOI_TAC[DT][3]


def _tk_cho(ct):
	cha = frappe.db.get_value("Account", {"company": ct, "root_type": "Asset", "is_group": 1}, "name", order_by="lft desc")
	dung("có nhóm tài sản", bool(cha))
	return _luu(frappe.get_doc(dict(doctype="Account", company=ct, account_name="KT673 Chờ tiền về đối tác " + frappe.generate_hash(length=6),
		parent_account=cha, account_currency="VND", is_group=0))).name


@contextmanager
def _cau_hinh(tk, pt=PT):
	goc = thu_tien.tk_tien_thu
	with patch.object(thu_tien, "tk_tien_thu", lambda ct, x: (tk, None) if x == pt else goc(ct, x)):
		yield


class _Ca(object):
	"""Nguồn đối soát và phiếu cấn trừ của riêng ca."""

	def __init__(self):
		self.nguon, self.phieu = set(), set()


@contextmanager
def _cach_ly(ca_):
	"""Lọc _dong, _phieu_khac của can_tru_phi về bản ghi của ca; chốt bản ghi thật giữ nguyên."""
	goc_dong, goc_phieu = P._dong, P._phieu_khac
	truoc = _ngoai_ca(ca_)
	with patch.object(P, "_dong", lambda *a, **k: [d for d in goc_dong(*a, **k) if d.nguon in ca_.nguon]), \
			patch.object(P, "_phieu_khac", lambda *a, **k: [x for x in goc_phieu(*a, **k) if x.name in ca_.phieu]):
		yield
	la("phiếu cấn trừ, sổ cái, hoá đơn ngoài ca giữ nguyên", _ngoai_ca(ca_), truoc)


def _ngoai_ca(ca_):
	"""Ảnh chụp bản ghi thật mà luồng cấn trừ có thể chạm: phiếu cấn trừ ngoài ca, số dòng sổ cái
	của bút toán ngoài ca, tổng công nợ hoá đơn bán, hoá đơn mua đang mở."""
	phieu = sorted((x.name, x.docstatus, str(x.modified)) for x in frappe.get_all(P.DT, fields=["name", "docstatus", "modified"],
		limit_page_length=0) if x.name not in ca_.phieu)
	bt = {x.but_toan for x in frappe.get_all(P.DT, filters={"name": ["in", list(ca_.phieu) or [""]]}, fields=["but_toan"]) if x.but_toan}
	gl = frappe.db.sql("""select count(*) from `tabGL Entry` where voucher_type='Journal Entry' and is_cancelled=0
		and voucher_no not in %(bt)s""", dict(bt=tuple(bt) or ("",)))[0][0]
	return phieu, int(gl)


def _ncc():
	ncc = frappe.get_doc(dict(doctype="Supplier", supplier_name="NCC phí đối tác kiểm 673 " + frappe.generate_hash(length=8),
		supplier_group=frappe.db.get_value("Supplier Group", {"is_group": 0}, "name"), supplier_type="Company", tax_id="KIEM673"))
	return _luu(ncc).name


def _nguon_dong(ct, dong, dt=DT):
	n = _luu(frappe.get_doc(dict(doctype="Vagabond Doi Soat Nguon", company=ct, nhom="Tiền bán", vendor=P.DOI_TAC[dt][1],
		tu_ngay=str(get_first_day(today())), den_ngay=today(), trang_thai="Đã nhận", kenh_nhan="Tải tay",
		xac_nhan_luc=frappe.utils.now_datetime())))
	for loai, phi, si in dong:
		_luu(frappe.get_doc(dict(doctype="Vagabond Doi Soat Dong", nguon=n.name, company=ct, nhom="Tiền bán",
			vendor=P.DOI_TAC[dt][1], khoa="KT673-" + frappe.generate_hash(length=12), ngay=today(), loai=loai,
			ma_don="KT673-" + frappe.generate_hash(length=6), phi=phi, sales_invoice=si or None)))
	return n.name


def _si(ct):
	tk = _nen()[1]
	si = _app(ct, [dict(item_code=_mon(tk), qty=1, rate=1000000)])
	si.vgb_tam_tinh = 0
	si.vgb_pt_thanh_toan = PT
	si.save(ignore_permissions=True)
	si.submit()
	si.reload()
	frappe.db.set_value("Sales Invoice", si.name, "custom_hddt_so", "KIEM-673")
	return si


def _gl(je):
	return sorted((x.account, x.party or "", flt(x.debit), flt(x.credit)) for x in frappe.get_all("GL Entry",
		filters={"voucher_type": "Journal Entry", "voucher_no": je, "is_cancelled": 0}, fields=["account", "party", "debit", "credit"]))


def _don_tep(phieu):
	for f in frappe.get_all("File", filters={"file_url": phieu.can_cu}, pluck="name"):
		frappe.delete_doc("File", f, ignore_permissions=True, force=True)


@ca("v673 thật (Codex #589): phiếu hỗn hợp Nợ 331 / Có 131 / Có tài khoản chờ: lập, sửa tay bị chặn, xác nhận ghi sổ đúng, huỷ đảo và hồi công nợ")
def _hon_hop():
	ct = _nen()[0]
	tk = _tk_cho(ct)
	si = _si(ct)
	g = int(flt(si.outstanding_amount))
	ca_ = _Ca()
	ca_.nguon.add(_nguon_dong(ct, [("ban", 200000, si.name), ("ban", g, None)]))
	pi = _hoa_don_mua(g + 200000, _ncc())
	tu, den = str(get_first_day(today())), today()
	phieu = None
	try:
		with _cau_hinh(tk), _cach_ly(ca_):
			dx = P.de_xuat(hoa_don=pi.name, doi_tac=DT, loai="don", tu=tu, den=den)
			dung("đề xuất lập được: %s" % dx.get("ly_do"), dx.get("lap_duoc"))
			kq = P.lap(hoa_don=pi.name, doi_tac=DT, loai="don", tu=tu, den=den)
			phieu = frappe.get_doc(P.DT, kq["name"])
			_DA_TAO.append((phieu.doctype, phieu.name))
			ca_.phieu.add(phieu.name)
			la("phiếu: Có SI đúng dư 131", [(x.hoa_don, flt(x.so_tien)) for x in phieu.ban], [(si.name, float(g))])
			la("phiếu: Có tài khoản chờ phần còn lại", [(x.tai_khoan, flt(x.so_tien)) for x in phieu.tk], [(tk, 200000.0)])
			dung("ghi nguồn phí", bool(phieu.nguon_phi))
			# Desk sửa tay phân bổ: dời 1 đồng từ tài khoản sang hoá đơn bán.
			sua = frappe.get_doc(P.DT, phieu.name)
			sua.ban[0].so_tien = g + 1
			sua.tk[0].so_tien = 199999
			try:
				sua.save(ignore_permissions=True)
				dung("sửa tay phân bổ phải bị chặn", False)
			except frappe.ValidationError as e:
				dung("chặn vì khác cách tính theo đối soát", "khác cách tính" in str(e))
			kq = P.xac_nhan(phieu.name)
			la("đã cấn trừ", kq["trang_thai"], "Đã cấn trừ")
			_DA_TAO.append(("Journal Entry", kq["but_toan"]))
			la("sổ cái ba dòng", _gl(kq["but_toan"]), sorted([(pi.credit_to, pi.supplier, float(g + 200000), 0.0),
				(si.debit_to, si.customer, 0.0, float(g)), (tk, "", 0.0, 200000.0)]))
			pi.reload(); si.reload()
			la("331 hết nợ", flt(pi.outstanding_amount), 0.0)
			la("131 hết dư", flt(si.outstanding_amount), 0.0)
			phieu = frappe.get_doc(P.DT, phieu.name)
			phieu.cancel()
			pi.reload(); si.reload()
			la("huỷ: bút toán đảo", frappe.db.get_value("Journal Entry", kq["but_toan"], "docstatus"), 2)
			la("huỷ: 331 hồi lại", flt(pi.outstanding_amount), float(g + 200000))
			la("huỷ: 131 hồi lại", flt(si.outstanding_amount), float(g))
	finally:
		if phieu:
			_don_tep(phieu)


@ca("v673 thật (Codex #589): phí quảng cáo không còn hoá đơn bán nào: phiếu CHỈ có tài khoản chờ lưu được, ghi sổ Nợ 331 / Có tài khoản chờ, huỷ hoàn nguyên")
def _chi_tk():
	ct = _nen()[0]
	tk = _tk_cho(ct)
	ca_ = _Ca()
	ca_.nguon.add(_nguon_dong(ct, [("phi_ky", 300000, None)]))
	pi = _hoa_don_mua(300000, _ncc())
	tu, den = str(get_first_day(today())), today()
	phieu = None
	try:
		with _cau_hinh(tk), _cach_ly(ca_):
			kq = P.lap(hoa_don=pi.name, doi_tac=DT, loai="ky", tu=tu, den=den)
			phieu = frappe.get_doc(P.DT, kq["name"])
			_DA_TAO.append((phieu.doctype, phieu.name))
			ca_.phieu.add(phieu.name)
			la("không dòng hoá đơn bán", len(phieu.ban), 0)
			la("một dòng tài khoản chờ", [(x.tai_khoan, flt(x.so_tien)) for x in phieu.tk], [(tk, 300000.0)])
			kq = P.xac_nhan(phieu.name)
			la("đã cấn trừ", kq["trang_thai"], "Đã cấn trừ")
			_DA_TAO.append(("Journal Entry", kq["but_toan"]))
			la("sổ cái", _gl(kq["but_toan"]), sorted([(pi.credit_to, pi.supplier, 300000.0, 0.0), (tk, "", 0.0, 300000.0)]))
			pi.reload()
			la("331 hết nợ", flt(pi.outstanding_amount), 0.0)
			phieu = frappe.get_doc(P.DT, phieu.name)
			phieu.cancel()
			pi.reload()
			la("huỷ: 331 hồi lại", flt(pi.outstanding_amount), 300000.0)
	finally:
		if phieu:
			_don_tep(phieu)


@ca("v765 thật (Codex #701): phí beFood theo đối soát beFood: phiếu lập từ dòng nguồn beFood, tài khoản chờ của hình thức BeFood; ghi sổ Nợ 331 / Có tài khoản chờ BeFood đúng số; nguồn Grab cùng kỳ không lọt vào; huỷ hoàn nguyên")
def _befood():
	ct = _nen()[0]
	tk = _tk_cho(ct)
	tk_grab = _tk_cho(ct)
	ca_ = _Ca()
	ca_.nguon.add(_nguon_dong(ct, [("ban", 150000, None), ("ban", 100000, None)], dt="befood"))
	ca_.nguon.add(_nguon_dong(ct, [("ban", 777000, None)]))  # nguồn Grab cùng kỳ của ca: không được tính cho beFood
	pi = _hoa_don_mua(250000, _ncc())
	tu, den = str(get_first_day(today())), today()
	phieu = None
	try:
		with _cau_hinh(tk, P.DOI_TAC["befood"][3]), _cau_hinh(tk_grab), _cach_ly(ca_):
			dx = P.de_xuat(hoa_don=pi.name, doi_tac="befood", loai="don", tu=tu, den=den)
			dung("đề xuất lập được: %s" % dx.get("ly_do"), dx.get("lap_duoc"))
			kq = P.lap(hoa_don=pi.name, doi_tac="befood", loai="don", tu=tu, den=den)
			phieu = frappe.get_doc(P.DT, kq["name"])
			_DA_TAO.append((phieu.doctype, phieu.name))
			ca_.phieu.add(phieu.name)
			la("phiếu mang sàn BeFood", phieu.san, "BeFood")
			la("không hoá đơn bán, một dòng tài khoản chờ BeFood đúng phí đối soát beFood", (len(phieu.ban), [(x.tai_khoan, flt(x.so_tien)) for x in phieu.tk]),
				(0, [(tk, 250000.0)]))
			kq = P.xac_nhan(phieu.name)
			la("đã cấn trừ", kq["trang_thai"], "Đã cấn trừ")
			_DA_TAO.append(("Journal Entry", kq["but_toan"]))
			la("sổ cái: Nợ 331, Có tài khoản chờ BeFood", _gl(kq["but_toan"]), sorted([(pi.credit_to, pi.supplier, 250000.0, 0.0), (tk, "", 0.0, 250000.0)]))
			pi.reload()
			la("331 hết nợ", flt(pi.outstanding_amount), 0.0)
			phieu = frappe.get_doc(P.DT, phieu.name)
			phieu.cancel()
			pi.reload()
			la("huỷ: bút toán đảo, 331 hồi lại", (frappe.db.get_value("Journal Entry", kq["but_toan"], "docstatus"), flt(pi.outstanding_amount)), (2, 250000.0))
	finally:
		if phieu:
			_don_tep(phieu)

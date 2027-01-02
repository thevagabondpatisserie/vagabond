"""Thuế suất bán ra và ký hiệu hoá đơn theo NGÀY, một nguồn cho mọi đường (v1020).

Nghị quyết 204/2025/QH15 giảm thuế GTGT còn 8% tới hết 31/12/2026. Từ
01/01/2027, chưa có văn bản gia hạn thì hàng của tiệm trở lại 10%. Sang năm
mới, hai số năm trong ký hiệu hoá đơn cũng đổi (1C26... thành 1C27...).

Vì sao không sửa mẫu thuế từng món:
- hơn nghìn món đang gắn mẫu 8%, sửa lúc nửa đêm là có tờ đúng tờ sai;
- tờ bán 31/12 ghi sổ hay xuất hoá đơn sau 0h vẫn phải là 8%;
- khách trả hàng của tờ 2026 trong năm 2027 phải theo 8% của tờ gốc;
- có gia hạn thì phải quay lại 8% ngay, không sửa lại nghìn món lần nữa.

Nên mẫu thuế giữ nguyên, máy đổi mức 8 thành 10 lúc TÍNH, theo ngày trên
chứng từ. Hạn 8% là một ô ngày ở Cài đặt, Cuối ngày. Giá bán đã gồm thuế nên
khách trả đúng số cũ; chỉ phần tách tiền hàng và tiền thuế thay đổi.

Ngày quyết định THUẾ là ngày bán (posting_date). Ngày quyết định KÝ HIỆU là
ngày lập hoá đơn gửi m-invoice. Tờ bán 31/12 bị kéo ngày lập sang 01/01 vì
vậy mang 8% và ký hiệu 27.
"""
import datetime
import json
import re

HAN_8_LUAT = datetime.date(2026, 12, 31)
MUC_GIAM = 8.0
MUC_THUONG = 10.0
TRUONG_HAN = "vgb_thue_8_den_het"
TRUONG_CO = "vgb_thue_10"
TRUONG_GOC = "vgb_thue_goc"

_RE_KY_HIEU = re.compile(r"^(\d?[A-Z])(\d{2})([A-Z]{3})$")


# ------------------------------------------------------------------ phần thuần

def doc_ngay(v):
	"""date, datetime hay chuỗi ISO về date. Trống hoặc không đọc được: None."""
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	try:
		return datetime.date.fromisoformat(str(v or "")[:10])
	except ValueError:
		return None


def han_hop_le(v):
	"""Hạn 8% đang dùng. Trống, hỏng, hay sớm hơn hạn của luật thì lấy hạn luật.

	Không cho lùi trước 31/12/2026: lùi là tờ tháng 12 bị tính 10%."""
	d = doc_ngay(v)
	return d if d and d > HAN_8_LUAT else HAN_8_LUAT


def het_8(ngay, han):
	"""Ngày này đã qua hạn 8% chưa. Không có ngày thì coi như chưa."""
	d = doc_ngay(ngay)
	return bool(d and d > han)


def doi_muc(muc, doi):
	"""8 thành 10 khi đã hết hạn. 0, 5, 10 và mức không chịu thuế giữ nguyên."""
	try:
		so = float(muc)
	except (TypeError, ValueError):
		return muc
	return MUC_THUONG if doi and so == MUC_GIAM else muc


def doi_bang_mon(chuoi, doi):
	"""item_tax_rate (JSON {tài khoản: mức}) sau khi đổi mức."""
	bang = json.loads(chuoi) if isinstance(chuoi, str) and chuoi else (chuoi or {})
	if not doi or not bang:
		return chuoi
	return json.dumps({k: doi_muc(v, doi) for k, v in bang.items()})


def doi_dong_thue(muc, goc, doi):
	"""(mức, mức gốc) mới của một dòng thuế đầu phiếu.

	Nhớ mức gốc để phiếu nháp lùi ngày về tháng 12, hay được gia hạn, thì trở
	lại 8%. Dòng 10% do người khai (mức gốc 0) không bao giờ bị hạ."""
	muc, goc = float(muc or 0), float(goc or 0)
	if doi:
		return (MUC_THUONG, MUC_GIAM) if muc == MUC_GIAM else (muc, goc if muc == MUC_THUONG else 0.0)
	if goc == MUC_GIAM and muc == MUC_THUONG:
		return MUC_GIAM, 0.0
	return muc, 0.0


def doi_to_bao_gia(to, doi):
	"""Đổi mức thuế trên cả tờ báo giá: mức chung, phí giao, từng dòng. THUẦN.

	to là tài liệu Frappe hoặc dict gửi cho app. Trả True nếu có mức nào đổi.
	Mức gốc nhớ ở ô thue_goc, thue_phi_goc, nên dời ngày giao qua lại vẫn đúng."""
	khac = False
	for o, muc, goc in [(to, "thue_pt", "thue_goc"), (to, "thue_phi_giao_pt", "thue_phi_goc")] + [
			(d, "thue_pt", "thue_goc") for d in to.get("dong") or []]:
		cu = float(o.get(muc) or 0)
		moi, nho = doi_dong_thue(cu, o.get(goc), doi)
		khac = khac or moi != cu
		if isinstance(o, dict):
			o[muc], o[goc] = moi, nho
		else:
			o.set(muc, moi)
			o.set(goc, nho)
	return khac


def doi_chu(chu, tu, den):
	"""Đổi con số phần trăm trong mô tả dòng thuế: "VAT 8%" thành "VAT 10%"."""
	return re.sub(r"(?<![\d.,])%d(\s?%%)" % int(tu), r"%d\1" % int(den), str(chu or ""))


def ky_hieu_theo_ngay(ky_hieu, ngay):
	"""Thay hai số năm trong ký hiệu bằng năm của ngày lập hoá đơn.

	"1C26MPV" lập ngày 01/01/2027 là "1C27MPV"; hai chiều, nên Cài đặt để năm
	nào cũng ra đúng. Chuỗi không đúng khuôn thì trả nguyên."""
	s = str(ky_hieu or "").strip()
	m, d = _RE_KY_HIEU.match(s.upper()), doc_ngay(ngay)
	return "%s%02d%s" % (m.group(1), d.year % 100, m.group(3)) if m and d else s


def cung_dai(a, b):
	"""Hai ký hiệu cùng dải hoá đơn, chỉ có thể khác số mẫu đứng đầu và NĂM.
	C26MPV với 1C27MPV cùng dải; C26MPV với C26MVO thì không."""
	def bo_nam(x):
		s = str(x or "").strip().upper()
		m = _RE_KY_HIEU.match(s)
		return (m.group(1)[-1], m.group(3)) if m else s
	return bool(str(a or "").strip()) and bo_nam(a) == bo_nam(b)


def khac_nam(ky_hieu, ngay):
	"""Ký hiệu có năm, ngày có thật, và hai năm khác nhau. Số hoá đơn đánh lại
	từ 1 mỗi năm nên số trùng mà khác năm là hai tờ khác nhau."""
	m, d = _RE_KY_HIEU.match(str(ky_hieu or "").strip().upper()), doc_ngay(ngay)
	return bool(m and d and int(m.group(2)) != d.year % 100)


def tinh_lai_goi(dd, doi):
	"""Tính lại tiền hàng, tiền thuế trên gói gửi m-invoice của phiếu KHÔNG đi
	luồng VND từng dòng. Tiền khách trả từng dòng giữ nguyên."""
	if not doi:
		return
	dong = [d for nhom in dd.get("details") or [] for d in nhom.get("data") or []]
	if not any(doi_muc(d.get("ma_thue"), True) != d.get("ma_thue") for d in dong):
		return
	for d in dong:
		if doi_muc(d.get("ma_thue"), True) == d.get("ma_thue"):
			continue
		tong = d.get("inv_TotalAmount") or 0
		hang = round(tong / (1 + MUC_THUONG / 100))
		sl = float(d.get("inv_quantity") or 0)
		d.update(ma_thue=int(MUC_THUONG), inv_TotalAmountWithoutVat=hang, inv_vatAmount=tong - hang,
			inv_unitPrice=round(hang / sl, 2) if sl else hang)
	dd["inv_TotalAmountWithoutVat"] = sum(d.get("inv_TotalAmountWithoutVat") or 0 for d in dong)
	dd["inv_vatAmount"] = sum(d.get("inv_vatAmount") or 0 for d in dong)


# ------------------------------------------------------------- phần chạm Frappe

def han_8():
	"""Hạn 8% khai ở Cài đặt, Cuối ngày. Đọc hỏng thì theo hạn của luật: việc
	ghi sổ và xuất hoá đơn không bao giờ đứng vì ô này."""
	import frappe
	try:
		return han_hop_le(frappe.db.get_single_value("Vagabond Settings", TRUONG_HAN))
	except Exception:
		return HAN_8_LUAT


def dau_10():
	"""Ngày đầu tiên bán ra theo 10%, dạng ISO."""
	return str(han_8() + datetime.timedelta(days=1))


def muc_theo_ngay(muc, ngay=None):
	"""Mức thuế bán ra của một ngày; không truyền ngày là hôm nay."""
	from frappe.utils import nowdate
	return doi_muc(muc, het_8(ngay or nowdate(), han_8()))


def muc_dong_theo_ngay(muc, goc, ngay=None):
	"""(mức, mức gốc) của một dòng theo ngày bán, đổi được cả hai chiều: dòng
	báo giá giao năm sau là 10% (gốc 8), hoá đơn lập trong tháng 12 vẫn là 8%."""
	from frappe.utils import nowdate
	return doi_dong_thue(muc, goc, het_8(ngay or nowdate(), han_8()))


def _ky_hieu_cai_dat():
	import frappe
	return str(frappe.db.get_single_value("MInvoice Phat Hanh Settings", "ky_hieu") or "").strip()


def tom_tat_cai_dat():
	"""Phần Thuế và ký hiệu trên màn Cài đặt cuối ngày."""
	from frappe.utils import add_days, nowdate
	han = han_8()
	tu = doc_ngay(add_days(han, 1))
	try:
		ky = _ky_hieu_cai_dat()
	except Exception:
		ky = ""
	nam = doc_ngay(nowdate()).year
	return {"den": str(han), "tu_10": str(tu), "ky_nay": ky_hieu_theo_ngay(ky, nowdate()),
		"nam_sau": nam + 1, "ky_sau": ky_hieu_theo_ngay(ky, "%d-01-01" % (nam + 1))}


def luu_han_8(ngay):
	"""Ghi hạn 8% mới, có vết. Bên gọi đã kiểm quyền quản lý hoặc kế toán."""
	import frappe
	d = doc_ngay(ngay)
	if d is None:
		frappe.throw("Chọn ngày cuối cùng còn áp dụng thuế 8%.")
	if d < HAN_8_LUAT:
		frappe.throw("Thuế 8% được áp dụng tới hết 31/12/2026, không lùi sớm hơn ngày đó được.")
	cu = han_8()
	if d == cu:
		return
	frappe.db.set_single_value("Vagabond Settings", TRUONG_HAN, str(d))
	from vagabond.ban_hang import _ghi_vet_cai_dat
	_ghi_vet_cai_dat("Thuế 8%% áp dụng đến hết ngày: %s thành %s" % (cu.strftime("%d/%m/%Y"), d.strftime("%d/%m/%Y")))


def xet_ky_hieu(ds, can):
	"""m-invoice đã mở dải can chưa. ds là danh sách ký hiệu m-invoice trả về."""
	can = str(can or "").strip().upper()
	return bool(can) and any(str(x or "").strip().upper()[-6:] == can[-6:] for x in ds or [])


def _kiem_ky_hieu():
	"""Ruột của ban_hang.kiem_ky_hieu_hddt. Không gửi hoá đơn, không ghi gì."""
	import frappe
	from vagabond.ban_hang import QUYEN_SUA_NGAY, _kiem_quyen_ban
	_kiem_quyen_ban()
	if not QUYEN_SUA_NGAY & set(frappe.get_roles()):
		frappe.throw("Chỉ quản lý hoặc kế toán mới kiểm được ký hiệu hoá đơn.")
	from frappe.integrations.utils import make_get_request
	from vagabond.hddt_cho_xuat import _cai_dat_minvoice, _dang_nhap_minvoice
	base, hdr, loi = _dang_nhap_minvoice(_cai_dat_minvoice()[0])
	if loi:
		frappe.throw("Chưa kiểm được: " + loi)
	try:
		r = make_get_request(base + "/api/Invoice68/GetTypeInvoiceSeries?Type=1", headers=hdr)
		ds = [x.get("value") for x in r["data"]]
	except Exception as e:
		frappe.throw("m-invoice chưa trả danh sách ký hiệu (%s). Thử lại sau ít phút." % str(e)[:120])
	tt = tom_tat_cai_dat()
	return {"nam_sau": tt["nam_sau"], "ky_nay": tt["ky_nay"], "ky_sau": tt["ky_sau"],
		"co_nay": int(xet_ky_hieu(ds, tt["ky_nay"])), "co_sau": int(xet_ky_hieu(ds, tt["ky_sau"]))}


def ngay_tinh_thue(doc):
	"""Ngày quyết định thuế của một chứng từ chưa ghi sổ. THUẦN.

	Đơn mua lấy ngày cần hàng ở đầu đơn; đầu đơn còn trống (ERPNext điền sau
	khi tính tiền) thì lấy ngày sớm nhất trên dòng hàng, đúng cách ERPNext điền."""
	dong = [str(d.get("schedule_date"))[:10] for d in doc.get("items") or [] if d.get("schedule_date")]
	return (doc.get("posting_date") or doc.get("delivery_date") or doc.get("schedule_date")
		or (min(dong) if dong else None) or doc.get("transaction_date"))


def phai_doi(doc):
	"""Chứng từ này tính theo mức sau hạn (True) hay còn 8% (False).

	- đã ghi sổ: giữ đúng cách đã ghi, không theo Cài đặt mới;
	- trả hàng, điều chỉnh của một tờ: theo tờ gốc, dù lập năm sau;
	- phiếu đặt, đơn mua: theo ngày giao;
	- còn lại: theo ngày bán.
	"""
	import frappe
	if doc.get("docstatus") == 1 and getattr(doc, "_action", None) != "submit":
		return bool(doc.get(TRUONG_CO))
	if doc.get("is_return") or doc.get("is_debit_note"):
		if doc.get("return_against"):
			return bool(frappe.db.get_value(doc.doctype, doc.get("return_against"), TRUONG_CO))
	return het_8(ngay_tinh_thue(doc), han_8())


def dat_dau(doc):
	"""Đổi mức các dòng thuế đầu phiếu. Trả True là tính theo mức sau hạn, False là
	còn 8%, None là chứng từ không có ô này.

	Gọi TRƯỚC khi lõi nạp mức từng món: món không khai mẫu thuế lấy mức của chính
	dòng đầu phiếu, nạp trước khi dòng này trở lại 8% là món đứng ở 10%."""
	if not doc.meta.has_field(TRUONG_CO):
		return None
	doi = phai_doi(doc)
	doc.set(TRUONG_CO, int(doi))
	for t in doc.get("taxes") or []:
		if t.get("charge_type") != "On Net Total" or not t.meta.has_field(TRUONG_GOC):
			continue
		cu = float(t.get("rate") or 0)
		moi, goc = doi_dong_thue(cu, t.get(TRUONG_GOC), doi)
		if moi != cu:
			t.rate = moi
			t.description = doi_chu(t.get("description"), cu, moi)
		t.set(TRUONG_GOC, goc)
	return doi


def dat_dong(doc, doi):
	"""Đổi mức trên từng món, ngay SAU khi lõi nạp lại mức từ mẫu của món
	(update_item_tax_map), trước mọi phép tính tiền."""
	if doi is None:
		return
	for d in doc.get("items") or []:
		d.item_tax_rate = doi_bang_mon(d.get("item_tax_rate"), doi)


TRUONG_MOI = {
	"Vagabond Settings": [
		{
			"fieldname": "vgb_thue_8_den_het", "label": "Thuế GTGT 8% áp dụng đến hết ngày", "fieldtype": "Date",
			"insert_after": "minvoice_ma_thue",
			"description": "Để trống là 31/12/2026 theo Nghị quyết 204/2025/QH15. Có văn bản gia hạn thì đổi ngày này.",
		},
	],
	"Sales Invoice": [
		{
			"fieldname": TRUONG_CO, "label": "Thuế 8% đã đổi thành 10% theo ngày", "fieldtype": "Check",
			"read_only": 1, "hidden": 1, "no_copy": 1, "insert_after": "taxes_and_charges",
		},
	],
	"Sales Order": [
		{
			"fieldname": TRUONG_CO, "label": "Thuế 8% đã đổi thành 10% theo ngày", "fieldtype": "Check",
			"read_only": 1, "hidden": 1, "no_copy": 1, "insert_after": "taxes_and_charges",
		},
	],
	"Sales Taxes and Charges": [
		{
			"fieldname": TRUONG_GOC, "label": "Mức thuế trước khi đổi theo ngày", "fieldtype": "Float",
			"read_only": 1, "hidden": 1, "insert_after": "rate",
		},
	],
	"Purchase Order": [
		{
			"fieldname": TRUONG_CO, "label": "Thuế 8% đã đổi thành 10% theo ngày", "fieldtype": "Check",
			"read_only": 1, "hidden": 1, "no_copy": 1, "insert_after": "taxes_and_charges",
		},
	],
	"Purchase Receipt": [
		{
			"fieldname": TRUONG_CO, "label": "Thuế 8% đã đổi thành 10% theo ngày", "fieldtype": "Check",
			"read_only": 1, "hidden": 1, "no_copy": 1, "insert_after": "taxes_and_charges",
		},
	],
	"Purchase Taxes and Charges": [
		{
			"fieldname": TRUONG_GOC, "label": "Mức thuế trước khi đổi theo ngày", "fieldtype": "Float",
			"read_only": 1, "hidden": 1, "insert_after": "rate",
		},
	],
}

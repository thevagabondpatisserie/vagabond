"""Hoá đơn bán từ 01/01/2027: doanh thu tách 5112, 5113 và phải thu ghi thẳng theo kênh 1311 tới 1317.

Kế toán trưởng trả lời 30/12/2026, anh Việt chọn "Cố cả hai trước 1/1" cùng ngày.

Doanh thu
---------
Tài khoản nằm trên TỪNG DÒNG hoá đơn (income_account), đặt lúc lưu, nên trả hàng chép đúng tài khoản tờ gốc.
Thứ tự: khai riêng ở Món, khai riêng ở Nhóm hàng (ô Tài khoản doanh thu mặc định của ERPNext), bảng dưới đây.

Phải thu theo kênh
------------------
Hoá đơn khách trả qua Grab, Shopee, thẻ... thì khách đã trả xong, người còn nợ tiệm là đối tác. Từ ngày bật,
dòng Nợ của khách ghi sang tài khoản khai ở Hình thức thanh toán, KHÔNG kèm khách: tiền đối tác chuyển về và
phí cấn trừ cũng đang ghi Có tài khoản đó không kèm đối tượng, nên một tài khoản tự khớp hai vế.
Dư còn nợ của hoá đơn thành 0, hai ô trên hoá đơn giữ tài khoản và số tiền để đảo, tính lại đúng như lúc ghi.

- Chỉ phần còn phải thu SAU khi trừ khoản khách ứng trước đi theo kênh.
- Đơn có bảng nhiều dòng thanh toán: thanh_toan_nhieu đã lập phiếu thu vào đúng tài khoản kênh, không ghi lần hai.
- Trả hàng đơn thẻ, OnePay: tiệm nợ KHÁCH nên giữ Có 131, phiếu chi hoàn tiền cấn vào đó như trước. Trả hàng
  đơn ứng dụng giao đồ ăn: ứng dụng trừ thẳng tiền tiệm nên theo tài khoản tờ gốc, trừ tờ do luồng Hoàn tiền lập.
- Tờ gốc 2026 đã nằm 131 thì trả hàng năm 2027 vẫn 131.

Không chặn ghi sổ (luật 23/12/2026): tài khoản chưa khai hay hỏng thì ghi 131, 5111 như cũ và ghi nhật ký lỗi.
Tắt nhanh: xoá ngày ở Cài đặt; tờ đã ghi giữ nguyên.
"""

import frappe
from frappe.utils import cint, flt

from vagabond import xuat_khong_chan

SI = "Sales Invoice"
O_DT_TU = "vgb_tach_doanh_thu_tu"
O_PT_TU = "vgb_phai_thu_kenh_tu"
O_TK = "vgb_tk_doi_tac"
O_TIEN = "vgb_tien_doi_tac"
LECH = 0.5

# Tiền của hai hình thức này cùng do một đối tác giữ: Grab Dine-Out khai tài khoản riêng là ngân hàng nên phải
# mượn tài khoản chờ của GrabFood.
PT_CHUNG = {"Grab Dine-Out": "GrabFood"}
# Khách trả hàng thì ứng dụng trừ tiền tiệm, không ai chi lại cho khách.
UNG_DUNG_GIAO = ("GrabFood", "Grab Dine-Out", "ShopeeFood", "GreenSM Food", "BeFood")

DT_HANG_MUA, DT_TU_LAM, DT_DICH_VU = "5111", "5112", "5113"
DT_QUAN_LY = (DT_HANG_MUA, DT_TU_LAM, DT_DICH_VU)
# Nhóm cha áp cho mọi nhóm con. Không có ở đây là hàng mua về bán lại, 5111.
NHOM = {
	"Thành phẩm Bánh": DT_TU_LAM, "Thành phẩm Nước": DT_TU_LAM, "Khuyến mãi dạng Combo": DT_TU_LAM, "Sản xuất": DT_TU_LAM,
	"Event - Catering": DT_DICH_VU, "Dịch vụ Bán hàng": DT_DICH_VU, "Khoá học Sonneto": DT_DICH_VU,
}
# Bánh nằm trong nhóm dịch vụ: Bánh thiết kế riêng, Bánh test.
MON = {"BAEV00001": DT_TU_LAM, "DVBH00013": DT_TU_LAM}

TRUONG_MOI = {
	SI: [
		dict(fieldname=O_TK, label="Phải thu của đối tác", fieldtype="Link", options="Account", read_only=1, no_copy=1,
			depends_on="eval:doc.%s" % O_TK, insert_after="debit_to", ignore_user_permissions=1,
			description="Khách đã trả qua đối tác. Phần tiền này ghi Nợ tài khoản đối tác, không ghi Nợ khách."),
		dict(fieldname=O_TIEN, label="Tiền đối tác giữ", fieldtype="Currency", options="Company:company:default_currency",
			read_only=1, no_copy=1, depends_on="eval:doc.%s" % O_TK, insert_after=O_TK),
	],
	"Vagabond Settings": [
		dict(fieldname=O_DT_TU, label="Tách doanh thu 5112, 5113 từ ngày", fieldtype="Date", insert_after="vgb_dung_chuyen_quay",
			description=("Hoá đơn bán ghi từ ngày này: bánh, nước tự làm vào 5112; tiệc, dịch vụ vào 5113; hàng mua về bán lại "
				"vào 5111. Muốn đổi một món hay một nhóm thì khai Tài khoản doanh thu ở Món hoặc Nhóm hàng. Để trống là tắt.")),
		dict(fieldname=O_PT_TU, label="Phải thu ghi theo kênh từ ngày", fieldtype="Date", insert_after=O_DT_TU,
			description=("Hoá đơn bán ghi từ ngày này, khách trả qua Grab, Shopee, thẻ, OnePay...: ghi Nợ thẳng tài khoản khai "
				"ở Hình thức thanh toán (1311 tới 1317), không treo nợ khách. Để trống là tắt.")),
	],
}


# ------------------------------------------------------------ phần thuần


def so_doanh_thu(ma, cac_nhom):
	"""Số tài khoản doanh thu của một món; cac_nhom từ nhóm của món lên các nhóm cha. THUẦN."""
	if ma in MON:
		return MON[ma]
	return next((NHOM[n] for n in cac_nhom or [] if n in NHOM), DT_HANG_MUA)


def chon_tk_dong(dang, bat, rieng, so, tk_so, mac_dinh):
	"""Tài khoản doanh thu của một dòng. THUẦN.

	dang: đang ghi trên dòng; rieng: khai ở Món hoặc Nhóm hàng; tk_so: {số: tên tài khoản}.
	Kế toán tự chọn tài khoản khác ba tài khoản máy quản thì giữ. Ngày ghi sổ lùi về trước mốc thì trả về mặc định."""
	quan = {tk_so.get(s) for s in DT_QUAN_LY} | {mac_dinh, rieng, "", None}
	if dang not in quan:
		return dang
	if not bat:
		return mac_dinh if dang and dang in (tk_so.get(DT_TU_LAM), tk_so.get(DT_DICH_VU)) and mac_dinh else dang
	return rieng or tk_so.get(so) or dang


def phan_doi_tac(con_no, la_tra, tong, goc=0, da_tra=0):
	"""Số tiền có dấu ghi vào tài khoản đối tác: bán là phần còn phải thu; trả hàng là số âm, không quá phần tờ gốc
	còn lại. THUẦN."""
	if la_tra:
		so = min(abs(flt(tong)), max(0.0, flt(goc) - abs(flt(da_tra))))
		return -so if so > LECH else 0.0
	return flt(con_no) if flt(con_no) > LECH else 0.0


def chia_dong_no(dong, tk_khach, khach, tk, so):
	"""Chuyển `so` (có dấu) từ dòng Nợ của khách sang tài khoản đối tác không kèm đối tượng. THUẦN.

	Trả danh sách mới, hoặc None khi không có dòng khách nào đủ lớn cùng chiều."""
	for i, d in enumerate(dong):
		no = flt(d.get("debit")) - flt(d.get("credit"))
		if d.get("account") != tk_khach or d.get("party") != khach or no * so <= 0 or abs(no) < abs(so) - LECH:
			continue
		het = abs(no - so) <= LECH
		phan = no if het else so
		moi = frappe._dict(d)
		moi.update(account=tk, party_type=None, party=None, against_voucher=None, against_voucher_type=None, due_date=None)
		_dat_no(moi, phan)
		if het:
			return dong[:i] + [moi] + dong[i + 1:]
		con = frappe._dict(d)
		_dat_no(con, no - phan)
		return dong[:i] + [con, moi] + dong[i + 1:]
	return None


def _dat_no(d, so):
	for hau in ("", "_in_account_currency", "_in_transaction_currency"):
		d["debit" + hau] = so
		d["credit" + hau] = 0.0


# ------------------------------------------------------------ chạm Frappe


def _moc(o):
	from vagabond.hach_toan_kho import _moc as doc

	return doc(o)


def _bat(o, ngay):
	from vagabond.hach_toan_kho import ap_dung

	return ap_dung(ngay, _moc(o))


def _dang_soan(doc):
	return doc.get("docstatus") == 0 or getattr(doc, "_action", None) == "submit"


def _cac_nhom(nhom):
	ra = []
	while nhom and nhom not in ra and len(ra) < 10:
		ra.append(nhom)
		nhom = frappe.get_cached_value("Item Group", nhom, "parent_item_group")
	return ra


def _tk_so(cong_ty):
	return {a.account_number: a.name for a in frappe.get_all("Account", filters={"company": cong_ty,
		"account_number": ["in", DT_QUAN_LY], "is_group": 0, "disabled": 0, "root_type": "Income"},
		fields=["name", "account_number"])}


def _khai_rieng(cong_ty, cac_ten):
	"""{(loại, tên): tài khoản} khai ở Món, Nhóm hàng; bỏ tài khoản không ghi doanh thu được."""
	ds = frappe.get_all("Item Default", filters={"parent": ["in", list(cac_ten) or [""]], "company": cong_ty,
		"income_account": ["is", "set"]}, fields=["parent", "parenttype", "income_account"], limit_page_length=0)
	if not ds:
		return {}
	hop = set(frappe.get_all("Account", filters={"name": ["in", [d.income_account for d in ds]], "company": cong_ty,
		"is_group": 0, "disabled": 0, "root_type": "Income"}, pluck="name"))
	return {(d.parenttype, d.parent): d.income_account for d in ds if d.income_account in hop}


def dat_doanh_thu(doc):
	"""Gọi từ HoaDonHangTang.set_missing_values, sau khi lõi đã điền tài khoản mặc định."""
	if not _dang_soan(doc) or (cint(doc.get("is_return")) and doc.get("return_against")):
		return
	moc = _moc(O_DT_TU)
	if not moc:
		return
	try:
		_dat_doanh_thu(doc, moc)
	except Exception as e:
		_nhat_ky(e, "hach_toan_ban: tách doanh thu")


def _dat_doanh_thu(doc, moc):
	from vagabond.hach_toan_kho import ap_dung

	dong = [d for d in doc.get("items") or [] if d.get("item_code") and not d.get("is_fixed_asset")
		and not d.get("enable_deferred_revenue")]
	if not dong:
		return
	bat = ap_dung(doc.get("posting_date"), moc)
	tk_so = _tk_so(doc.company)
	mac_dinh = frappe.get_cached_value("Company", doc.company, "default_income_account") or tk_so.get(DT_HANG_MUA)
	nhom = {d.item_code: _cac_nhom(frappe.get_cached_value("Item", d.item_code, "item_group")) for d in dong} if bat else {}
	rieng = _khai_rieng(doc.company, set(nhom) | {n for v in nhom.values() for n in v}) if bat else {}
	for d in dong:
		cn = nhom.get(d.item_code) or []
		r = rieng.get(("Item", d.item_code)) or next((rieng[("Item Group", n)] for n in cn if ("Item Group", n) in rieng), None)
		tk = chon_tk_dong(d.get("income_account"), bat, r, so_doanh_thu(d.item_code, cn), tk_so, mac_dinh)
		if tk != d.get("income_account"):
			d.income_account = tk


def tk_kenh(cong_ty, pt):
	"""Tài khoản phải thu của đối tác giữ tiền theo hình thức thanh toán; None khi tiền không qua đối tác."""
	from vagabond.can_tru_phi import _tk_cho

	tk = _tk_cho(cong_ty, (pt or "").strip())
	return tk if tk and frappe.get_cached_value("Account", tk, "root_type") == "Asset" else None


def dat_phai_thu(doc, method=None):
	"""Hook before_submit, SAU cấn khoản ứng trước và sau hàng tặng: chốt tài khoản, số tiền đối tác giữ.

	Document.run_before_save_methods chạy before_submit trước db_update nên dư nợ 0 xuống cùng lần ghi."""
	doc.set(O_TK, None)
	doc.set(O_TIEN, 0)
	try:
		tk, so = _xet_phai_thu(doc)
	except Exception as e:
		_nhat_ky(e, "hach_toan_ban: phải thu theo kênh")
		return
	if not (tk and so):
		return
	doc.set(O_TK, tk)
	doc.set(O_TIEN, so)
	doc.outstanding_amount = 0 if cint(doc.get("is_return")) else flt(flt(doc.outstanding_amount) - so, 0)
	doc.set_status()


def _xet_phai_thu(doc):
	if (not doc.get("customer") or doc.get("vgb_tang_so_cai") or doc.get("vgb_phieu_qua") or cint(doc.get("vgb_huy"))
			or any(cint(doc.get(o)) for o in ("is_pos", "is_internal_customer", "is_debit_note", "redeem_loyalty_points"))
			or flt(doc.get("write_off_amount")) or doc.get("is_opening") == "Yes"):
		return None, 0
	if (doc.currency != "VND" or flt(doc.conversion_rate) != 1
			or frappe.get_cached_value("Company", doc.company, "default_currency") != "VND"):
		return None, 0
	if cint(doc.get("is_return")):
		return _xet_tra_hang(doc)
	if not _bat(O_PT_TU, doc.posting_date):
		return None, 0
	if any(flt(d.get("so_tien")) for d in doc.get("vgb_thanh_toan_nhieu") or []):
		return None, 0
	if set(xuat_khong_chan.ds_thieu(doc) or ()) & {"chua_pt", "pt_sai_nguon"}:
		return None, 0  # v1394: chưa chắc ai giữ tiền thì để phải thu khách hàng
	tk = tk_kenh(doc.company, doc.get("vgb_pt_thanh_toan"))
	if not tk or _con_thu_khi_giao(doc):
		return None, 0
	return tk, phan_doi_tac(doc.outstanding_amount, 0, 0)


def _con_thu_khi_giao(doc):
	"""Máy tự điền phương thức theo khoản CỌC mà vận đơn còn thu tiền: không biết đối tác giữ bao nhiêu, để 131."""
	return bool(cint(doc.get("vgb_pt_do_may")) and frappe.db.exists("Van Don", {"hoa_don": doc.name,
		"docstatus": ["<", 2], "tien_thu_ho": [">", 0]}))


def _xet_tra_hang(doc):
	if not doc.get("return_against") or doc.flags.get("vgb_hoan_tien_khach"):
		return None, 0
	goc = frappe.db.get_value(SI, doc.return_against, [O_TK, O_TIEN, "vgb_pt_thanh_toan"], as_dict=True, for_update=True) or {}
	if not goc.get(O_TK) or goc.get("vgb_pt_thanh_toan") not in UNG_DUNG_GIAO:
		return None, 0
	da = frappe.get_all(SI, filters={"return_against": doc.return_against, "is_return": 1, "docstatus": 1,
		"name": ["!=", doc.name]}, pluck=O_TIEN, limit_page_length=0)
	tong = doc.rounded_total if (doc.get("rounding_adjustment") and doc.get("rounded_total")) else doc.grand_total
	return goc[O_TK], phan_doi_tac(0, 1, tong, goc[O_TIEN], sum(flt(x) for x in da))


def doi_so_cai(doc, dong):
	"""Bản đồ sổ cái của hoá đơn có phần đối tác giữ. Tính lại, ghi lại sổ dùng đúng hai ô đã chốt."""
	tk, so = doc.get(O_TK), flt(doc.get(O_TIEN))
	if not (tk and so):
		return dong
	moi = chia_dong_no(dong, doc.debit_to, doc.customer, tk, so)
	if moi is None:
		# Không tìm được dòng để chuyển: giữ 131, lõi tự tính lại dư nợ từ sổ, bỏ dấu cho khớp sổ.
		frappe.log_error("Hoá đơn %s: không chuyển được %s sang %s, giữ phải thu khách." % (doc.name, so, tk),
			"hach_toan_ban: giữ 131")
		doc.db_set({O_TK: None, O_TIEN: 0}, update_modified=False)
		return dong
	return moi


def con_no_ke_ca_doi_tac(si):
	"""Dư nợ như khi chưa tách kênh: phần khách nợ cộng phần đối tác giữ. Cho phép tính tiền thu khi giao."""
	return flt(si.get("outstanding_amount")) + max(0.0, flt(si.get(O_TIEN)))


def _nhat_ky(e, tieu_de):
	from vagabond.loi_csdl import chet_giao_dich

	if chet_giao_dich(e):
		raise e
	frappe.log_error(frappe.get_traceback(), tieu_de)

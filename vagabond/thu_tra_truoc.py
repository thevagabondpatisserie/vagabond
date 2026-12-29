"""Thư báo nhà cung cấp cho phiếu trả trước (v1198, anh Việt chọn 29/12/2026).

Trước bản này chỉ hồ sơ công nợ có thư báo, khoản trả trước thì Thu mua phải tự
chia sẻ uỷ nhiệm chi. Nay phiếu trả trước đi ĐÚNG cửa của hồ sơ
(`ho_so_tt.gui_email_ncc`): cùng luật chỉ gửi khi đã trả, phải có uỷ nhiệm chi,
kèm bản sao kế toán, không gửi lặp. Tệp này chỉ lo ba chỗ khác nhau: đọc phiếu ra
dạng hồ sơ, lời thư, và dấu đã gửi.

Phiếu không có cột "đã gửi thư": dấu là thư trong hàng đợi, hoặc vết "Xếp hàng thư
tới" trên phiếu (hàng đợi bị hệ thống dọn sau khoảng một tháng, vết thì ở lại).
"""

VET_DA_GUI = "Xếp hàng thư tới "


def tieu_de(ten_tiem, ma, thu=0):
	"""Tiêu đề thư cho khoản trả trước. THUẦN."""
	return "%s%s - Thông báo đã chuyển tiền trả trước theo đơn mua hàng (%s)" % ("[GỬI THỬ] " if thu else "", ten_tiem, ma)


def toi_tu_vet(cau):
	"""Địa chỉ nhận đọc lại từ vết trên phiếu. THUẦN."""
	import re

	m = re.match(re.escape(VET_DA_GUI) + r"([^\s,]+)", re.sub(r"<[^>]*>", "", str(cau or "")).strip())
	return m.group(1) if m else ""


# ------------------------------------------------------------- chạm hệ

import frappe  # noqa: E402

PE = "Payment Entry"


def da_gui(ds_ten):
	"""{mã phiếu: {"luc", "toi"}} cho các phiếu đã có thư báo nhà cung cấp (không tính gửi thử)."""
	from vagabond import thu_ncc

	ds_ten = [t for t in ds_ten or [] if t]
	if not ds_ten:
		return {}
	ra = {}
	for r in frappe.get_all("Comment", filters={"reference_doctype": PE, "reference_name": ["in", ds_ten], "comment_type": "Info",
			"content": ["like", VET_DA_GUI + "%"]}, fields=["reference_name", "content", "creation"], order_by="creation", limit_page_length=0):
		ra[r.reference_name] = {"luc": r.creation, "toi": toi_tu_vet(r.content)}
	ma = {thu_ncc.ma_thu(t, "ncc"): t for t in ds_ten}
	for r in frappe.get_all("Email Queue", filters={"reference_doctype": PE, "reference_name": ["in", ds_ten],
			"message_id": ["in", list(ma)]}, fields=["name", "message_id", "creation"], limit_page_length=0):
		if ma[r.message_id] not in ra:
			toi = frappe.get_all("Email Queue Recipient", filters={"parent": r.name}, pluck="recipient", order_by="idx", limit_page_length=0)
			ra[ma[r.message_id]] = {"luc": r.creation, "toi": ", ".join(toi)}
	return ra


class _Phieu(frappe._dict):
	"""Phiếu dưới dạng hồ sơ cho cửa thư. Dấu đã gửi của phiếu nằm ở hàng đợi và vết, không có cột để ghi."""

	def db_set(self, o, gia_tri=None, **_kw):
		self[o] = gia_tri


def cho_thu(ten):
	from vagabond import duyet_chi as dc
	from vagabond import lo_chi_tra_truoc as tt
	from vagabond.ho_so_tt import _noi_dung_ck
	from vagabond.tra_truoc import neo_phieu

	tt.chan_doc_unc(ten)
	d = _Phieu(tt.doc(ten))
	pe = frappe.get_doc(PE, ten)
	ma = dc._bt_cua(pe.get("vgb_chi_ma_gd")) if pe.get("vgb_chi_ma_gd") else ""
	bt = (frappe.db.get_value("Bank Transaction", ma, ["date", "reference_number"], as_dict=True) if ma else None) or {}
	# Khoản chuyển nhiều lần: thư ghi ngày lần cuối và đủ mã, cùng bộ dòng đã ghi sổ.
	bo = dc._dong_mang_ma(ten) if ma else []
	if len(bo) > 1 and ma in bo:
		ds = sorted(frappe.get_all("Bank Transaction", filters={"name": ["in", bo]}, fields=["date", "reference_number"],
			limit_page_length=0), key=lambda r: str(r.date or ""))
		bt = {"date": ds[-1].date, "reference_number": ", ".join(r.reference_number for r in ds if r.reference_number)}
	gui = da_gui([ten]).get(ten) or {}
	d.update(nguoi_tao=pe.owner, ngay_thanh_toan=bt.get("date") or pe.reference_date or pe.posting_date,
		ma_giao_dich=bt.get("reference_number") or "", phuong_thuc="Chuyển khoản", noi_dung_ck=_noi_dung_ck(d),
		don=[frappe.db.get_value("Purchase Order", t, ["name", "transaction_date", "grand_total"], as_dict=True)
			for t in sorted((neo_phieu(pe) or {}).get("don") or [])],
		email_da_gui=1 if gui else 0, email_gui_luc=gui.get("luc"), email_gui_toi=gui.get("toi") or "")
	return d


def ds_unc(ten):
	from vagabond import lo_chi_tra_truoc as tt

	return tt.unc_tho(ten)


def tu_gui(ten):
	"""Gọi SAU khi phiếu đã ghi sổ và đã lưu, ở cả ba đường: máy tự ghi, kế toán bấm
	Xác nhận đã chuyển tiền, kế toán ghi nhận theo lô. Không bao giờ ném lỗi: tiền đã đi,
	sổ đã ghi, thư hỏng thì người lập nhận tin để gửi lại."""
	from vagabond import ho_so_tt as hs

	tin_cu = list(getattr(frappe.local, "message_log", None) or [])
	try:
		from vagabond.tra_truoc import neo_phieu

		# Phiếu chi khác (trả công nợ, hoàn tiền) cũng đi nút Xác nhận: không có thư này.
		if not neo_phieu(frappe.get_doc(PE, ten)):
			return {}
		return hs._tu_gui_thu_bao(cho_thu(ten))
	except Exception as loi:
		frappe.local.message_log = tin_cu
		frappe.log_error(frappe.get_traceback(), "thu_tra_truoc: tu gui %s" % ten)
		return {"gui": 0, "vi_sao": "Gửi thư báo chưa được: %s" % str(loi)[:200]}


def thu_html(doc, dinh=None):
	"""Lời thư cho khoản trả trước. Khác thư công nợ: chưa có hoá đơn nên không nói thanh
	toán hoá đơn, không mời đối chiếu công nợ; nêu đơn mua và xin xác nhận đã nhận tiền."""
	from vagabond import thu_khung as _tk
	from vagabond.ho_so_tt import EMAIL_KE_TOAN, TEN_TIEM, _ngay_vn, _tien

	h = _tk.h
	don = [d for d in doc.don or [] if d]
	bang = _tk.bang([("Đơn mua hàng", "left"), ("Ngày đặt", "left"), ("Giá trị đơn", "right")],
		[[h(d.name), _ngay_vn(d.transaction_date), _tien(d.grand_total) + " đ"] for d in don],
		tong=("Số tiền trả trước lần này", _tien(doc.tong_tien) + " đ"), goc_anh=_tk.goc_anh())
	tra = ["Ngày chuyển tiền: <b>%s</b>" % _ngay_vn(doc.ngay_thanh_toan), "Hình thức: <b>%s</b>" % h(doc.phuong_thuc)]
	if doc.ma_giao_dich:
		tra.append("Mã giao dịch: <b>%s</b>" % h(doc.ma_giao_dich))
	if doc.noi_dung_ck:
		tra.append("Nội dung chuyển khoản: <b>%s</b>" % h(doc.noi_dung_ck))
	tra.append("Mã phiếu bên chúng tôi: <b>%s</b>" % h(doc.name))
	tra += ["Tệp uỷ nhiệm chi: <b>%s</b>" % h(t["fname"]) for t in dinh or []]
	than = (
		_tk.doan("Kính gửi <b>%s</b>," % h(doc.ten_ncc or doc.nha_cung_cap))
		+ _tk.doan("%s xin thông báo đã <b>chuyển tiền trả trước</b> cho quý công ty số tiền <b>%s đ</b> theo đơn mua hàng "
			"dưới đây. Uỷ nhiệm chi được đính kèm thư này." % (TEN_TIEM, _tien(doc.tong_tien)))
		+ bang + _tk.nhan_hoa("Thông tin chuyển tiền") + _tk.o_kem("<br>".join(tra), goc_anh=_tk.goc_anh())
		+ _tk.doan("Kính mong quý công ty phản hồi xác nhận đã nhận được khoản tiền trên. Khi xuất hoá đơn, xin quý công ty "
			"ghi kèm số đơn mua hàng để hai bên trừ đúng khoản đã trả trước.")
		+ _tk.doan("Trân trọng cảm ơn quý công ty đã đồng hành cùng chúng tôi.", cach=0)
	)
	nut = _tk.nut("mailto:%s?subject=%s" % (EMAIL_KE_TOAN, ("Xac nhan da nhan tien - %s" % doc.name).replace(" ", "%20")),
		"Xác nhận đã nhận tiền", goc_anh=_tk.goc_anh())
	return _tk.khung("Thông báo đã chuyển tiền trả trước", than, nut_html=nut, chan="ncc", nhan="Trả trước đơn mua hàng",
		banner="thanh_toan_cong_no")

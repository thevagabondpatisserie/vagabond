# -*- coding: utf-8 -*-
"""Đơn Pancake cà thẻ: đọc mã chuẩn chi Sales ghi trong ghi chú đơn. THUẦN, không chạm Frappe.

Pancake chỉ có một ô "cà thẻ", không nói máy nào và không có ô mã chuẩn chi, nên ERP để trống phương
thức và đơn nằm nháp tới khi có người chọn tay (v1010, anh Việt 24/12/2026). Đo tháng 12/2026: mọi đơn
Pancake cà thẻ đã ghi sổ đều là máy ShinhanBank, và mã ghi sau chữ "mcc" trong ghi chú trùng mã Sales gõ
tay ở mọi đơn dò được. Có bất kỳ chỗ nào mơ hồ thì trả rỗng, để người chọn như cũ.
"""

import re

from vagabond.gia_pancake import _so

PT_THE = "Thẻ - ShinhanBank"

# Các ô tiền của kênh khác: có tiền ở đây nghĩa là đơn trả nhiều đường, máy không quyết.
O_KENH_KHAC = ("cash", "transfer_money", "charged_by_onepay", "charged_by_momo", "charged_by_vnpay", "charged_by_qrpay")
RE_MCC = re.compile(r"(?<![A-Za-z0-9])mcc[\s:.=#-]*([A-Za-z0-9]+)(?![A-Za-z0-9])", re.IGNORECASE)


def ma_trong_ghi_chu(*chu):
	"""Các mã sau chữ mcc, đúng sáu ký tự và có chữ số, không trùng. Mã sai dạng trả None ở vị trí của nó."""
	ra = []
	for c in chu:
		for m in RE_MCC.findall(str(c or "")):
			m = m.upper()
			m = m if len(m) == 6 and re.search(r"\d", m) else None
			if m not in ra:
				ra.append(m)
	return ra


def ma_chuan_chi(o):
	"""Mã chuẩn chi của đơn trả TOÀN BỘ bằng một lần cà thẻ. Không chắc thì rỗng."""
	if not isinstance(o, dict) or o.get("so_don_erp") or o.get("payment_purchase_histories"):
		return ""
	the = _so(o.get("charged_by_card"))
	if the <= 0 or _so(o.get("cod")) > 0 or any(_so(o.get(k)) > 0 for k in O_KENH_KHAC):
		return ""
	if abs(the - _so(o.get("total_price_after_sub_discount"))) > 1:
		return ""
	ma = ma_trong_ghi_chu(o.get("note"), o.get("note_print"))
	return ma[0] if len(ma) == 1 and ma[0] else ""


def chot(pt_cu, ma_cu, do_may, pt_moi, ma_the):
	"""(phương thức, mã, do_may) sau khi áp phép đoán thẻ; None nghĩa là để đường cũ quyết.

	Máy chỉ sửa cái máy đã điền. Đơn máy từng điền thẻ mà nay hết chắc (Sales đổi kênh, xoá mã) thì gỡ cả
	mã: mã thẻ còn sót trên đơn Chuyển khoản sẽ bị hiểu là đã đối soát rồi ghi sổ khi tiền chưa về."""
	pt_cu, ma_cu = str(pt_cu or "").strip(), str(ma_cu or "").strip()
	# Chuyển sang Hàng tặng có thể còn sót cờ máy điền: đơn tặng chờ duyệt không bao giờ bị đổi.
	if pt_cu and (not do_may or pt_cu == "Hàng tặng"):
		return None
	if ma_cu and not pt_cu and not do_may:
		# Người gõ mã trước khi chọn phương thức. Đặt cờ máy ở đây thì nhịp sau sẽ đè mã đó, nên khi đã rõ
		# là thẻ (quầy quẹt, hay ghi chú ghi đúng mã này) thì tờ là của người; ghi chú khác mã thì để người chọn.
		return (PT_THE, ma_cu, 0) if pt_moi == PT_THE or (not pt_moi and ma_cu.upper() == ma_the) else None
	if ma_the and not pt_moi:
		return PT_THE, ma_the, 1
	if do_may and pt_cu == PT_THE:
		return "", "", 0
	return None

# -*- coding: utf-8 -*-
"""v1372: khách đã được mở đọc mà chưa ai trả lời thì tự về lại Chưa trả lời (anh Việt 01/01/2027: "sót tin nhắn của khách").

Đọc xong là rời danh sách vẫn giữ như anh chọn 27/12. Nhưng đọc rồi bận việc khác mà quên bấm Đánh dấu chưa đọc thì không còn gì nhắc:
chuông và số trên trang chủ chỉ đếm khách chưa đọc. Nên sau CHO_PHUT phút chưa ai đáp, máy làm thay nút đó, tối đa LAN_TOI_DA lần cho một
lượt khách nhắn. Câu chỉ để cảm ơn, nhãn dán, tin báo sinh nhật, nhóm chat, khách đã được đáp ở kênh khác, đã lên đơn thì thôi.
"""

import re

CHO_PHUT = 30
LAN_TOI_DA = 2
_BAO_SN = re.compile(r"^\W*hôm nay là sinh nhật của\b", re.I)
CHU_KHACH_KET = frozenset("""dạ da vâng vang ừ uh um uhm ok oke okie okay okela oki okee k cảm cám cam ơn on thanks thank thankyou thanku you tks thks ty thx
	ạ a ah à nha nhé nhe nhen nhoa hen nè em e shop sốp tiệm vagabond the bạn b chị c anh mình m nhiều nhìu lắm rất so much rồi r được đc dc
	haha hihi hehe yes yep chúc ngày vui vẻ tốt lành cả nhà good bye""".split())


def khong_can_dap(ds):
	"""THUẦN: mọi tin khách đang chờ có phải chỉ là câu kết thúc không. ds: [{loai, noi_dung}]. Có dấu hỏi, số, ảnh, tệp hay bất kỳ chữ lạ
	nào thì coi là cần đáp: nhắc thừa một khách đỡ hại hơn bỏ quên một khách."""
	for x in ds:
		chu = str(x.get("noi_dung") or "").strip().lower()
		if x.get("loai") == "Nhãn dán" or _BAO_SN.match(chu):
			continue
		if x.get("loai") not in (None, "", "Chữ") or "?" in chu:
			return False
		if any(tu not in CHU_KHACH_KET for tu in re.findall(r"\w+", chu)):
			return False
	return True


# ------------------------------------------------------------- phần chạm Frappe

import frappe
from frappe.utils import add_to_date, cint, get_datetime, now_datetime


def _can_nhac(H, h):
	from vagabond import gop_kenh

	if H.P.la_nhom(h.ma_khach_kenh):
		return False
	moc = get_datetime(h.khach_nhan_cuoi)
	nhom = gop_kenh.nhom(h.name, h.khach)
	if any(H._tiem_dap_sau(k, moc) for k in nhom):
		return False
	if frappe.db.exists("Vagabond Don Hop Thu", {"hoi_thoai": ["in", nhom], "trang_thai": "Đã lên đơn", "gui_luc": [">=", moc]}):
		return False
	dap = H._tra_loi_cuoi(h.name)
	loc = {"hoi_thoai": h.name, "chieu": "Vào"}
	if dap:
		loc["luc"] = [">", dap]
	return not khong_can_dap(frappe.get_all(H.DT_TIN, filters=loc, fields=["loai", "noi_dung"], order_by="luc desc", limit_page_length=30))


def quet(chi=None):
	"""Lịch 5 phút một lần. chi: chỉ xét các hội thoại này (ca kiểm trên bench). Trả danh sách hội thoại vừa đưa lại."""
	from vagabond import chat_rieng, hop_thu_khach as H

	if chi is None and frappe.flags.get("vagabond_kiem_that"):
		return []
	nay = now_datetime()
	thay = {"rieng": chat_rieng.RIENG, "nay": nay, "han": add_to_date(nay, minutes=-CHO_PHUT), "lan": LAN_TOI_DA, "chi": tuple(chi or ("",))}
	dk = H.t.DK_DA_DOC + """ and h.kenh != %(rieng)s and ifnull(h.luu_tru, 0) = 0 and ifnull(h.khong_nhan, 0) = 0 and h.han_nhan > %(nay)s
		and ifnull(h.quay_lai, 0) < %(lan)s and ifnull(h.doc_luc, h.khach_nhan_cuoi) <= %(han)s"""
	ra = []
	for h in frappe.db.sql("select h.name, h.khach, h.ma_khach_kenh, h.khach_nhan_cuoi from `tab%s` h where " % H.DT_HT + dk
			+ (" and h.name in %(chi)s" if chi is not None else "") + " order by h.khach_nhan_cuoi", thay, as_dict=True):
		if not _can_nhac(H, h):
			continue
		# Khoá rồi xét lại: Sales có thể vừa trả lời, khách có thể vừa nhắn thêm trong lúc đọc.
		x = frappe.db.sql("select h.quay_lai from `tab%s` h where h.name = %%(ten)s and h.khach_nhan_cuoi = %%(moc)s and " % H.DT_HT + dk + " for update",
			dict(thay, ten=h.name, moc=h.khach_nhan_cuoi))
		if x:
			frappe.db.set_value(H.DT_HT, h.name, {"so_chua_doc": 1, "doc_luc": None, "quay_lai": cint(x[0][0]) + 1})
			ra.append(h.name)
		if chi is None:
			frappe.db.commit()
		if x:
			H.bao_man(h.name)
	return ra

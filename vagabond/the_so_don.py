# -*- coding: utf-8 -*-
"""v1085 Khách trả thẻ OnePay cho đơn trong sổ đơn ERP (mã VGB...E..., vagabond/cua_don.py).

Anh Việt 26/12/2026: "Bật luôn cái thẻ qua link nhé". Từ 27/12/2026 đơn chat vào sổ đơn ERP nên không còn phiếu đặt
(onepay_dat) để ghi thẻ. Cùng khuôn với thẻ của đơn web (thanh_toan_web): nhật ký giao dịch nằm ở ô onepay_gd của đơn,
mọi số đọc sau khoá dòng đơn, OnePay báo bao nhiêu lần cũng chỉ cộng tiền một lần.

KHÔNG lập phiếu thu, không bút toán: tiền ghi vào ô charged_by_onepay của đơn, đúng ô Pancake từng ghi. Hoá đơn nháp lấy
phương thức OnePay từ ô đó (ban_hang.PT_KENH) và kế toán chốt như mọi đơn; đối soát bảng kê OnePay theo mã đơn."""

import hmac
import json
import re

import frappe
from frappe.utils import now_datetime

from vagabond import cua_don
from vagabond import so_don_erp_thuan as t

DT = t.DT
O_NK = "onepay_gd"
O_TIEN = "charged_by_onepay"
la_ma_don = t.la_ma


def _doc_khoa(ma):
	"""Khoá dòng đơn rồi mới đọc. Commit trước để lượt đọc sau khoá không dùng ảnh chụp cũ của giao dịch."""
	frappe.db.commit()
	r = frappe.db.sql("select name, %s from `tab%s` where name=%%s for update" % (O_NK, DT), (ma,), as_dict=True)
	return r[0] if r else None


def con_phai_tra(ma, o=None):
	"""Khách còn phải trả: 0 khi đơn đã huỷ, trừ cả khoản quầy đã thu hộ."""
	from vagabond import thu_ho_quay

	o = o or cua_don.doc(ma)
	if not o or o.get("status") in t.DA_HUY:
		return 0.0
	k = thu_ho_quay.da_thu_theo_don([ma]).get(ma)
	return thu_ho_quay.con_sau_quay(o, k) if k else t.so(o.get("con_thu"))


def than_ghi(o, so):
	"""Phần sửa đơn khi thẻ trả thêm `so`. Đơn có ô trả trước Sales gõ tay (lớn hơn tổng các kênh) thì nâng theo, không
	thì khoản thẻ chìm trong số đó và khách vẫn bị báo còn thiếu. THUẦN."""
	than = {O_TIEN: t.so(o.get(O_TIEN)) + so}
	du = t.so(o.get("prepaid")) + so
	if sum(t.so(o.get(k)) for k in t.O_TIEN) + t.tu_ngan_hang(o) + so < du:
		than["prepaid"] = du
	return than


def link_the(ma):
	"""(số còn phải trả, link trang trả thẻ) của một đơn. Không trả thẻ được thì nói rõ vì sao."""
	from vagabond import onepay as op

	o = cua_don.doc(ma)
	if not o or o.get("status") in t.DA_HUY:
		frappe.throw("Đơn %s đã huỷ, không gửi link thẻ." % ma)
	con = con_phai_tra(ma, o)
	if con < 1:
		frappe.throw("Đơn %s đã nhận đủ tiền, không cần gửi link nữa." % ma)
	if con < op.TIEN_TOI_THIEU:
		frappe.throw("Đơn %s chỉ còn thiếu %s, dưới mức tối thiểu 10.000 đ của trả thẻ." % (ma, t.vnd(con)))
	if not op.dung_duoc():
		frappe.throw("Thanh toán thẻ OnePay đang tắt. Bật ở Cài đặt lõi và API, mục Thanh toán thẻ OnePay.")
	return con, op.link_phieu(ma)


def tim_don(ma, k):
	"""Mã trên đường dẫn + khoá -> mã đơn. Sai khoá thì như không có."""
	from vagabond import onepay as op

	ma = re.sub(r"[^A-Z0-9]", "", str(ma or "").upper())
	if not la_ma_don(ma) or not isinstance(k, str) or not re.fullmatch(r"[0-9a-f]{16}", k):
		return None
	if not hmac.compare_digest(op.khoa_phieu(ma), k) or not frappe.db.exists(DT, ma):
		return None
	return ma


def thong_tin_trang(ma, k):
	"""Dữ liệu trang /tra-the, cùng khuôn phiếu công nợ. link_don: trang một link của đơn chat, trả xong khách về đó."""
	from vagabond import don_web, trang_don
	from vagabond import onepay as op

	ma = tim_don(ma, k)
	if not ma:
		return None
	o = cua_don.doc(ma)
	return {"ten": ma, "ma_phieu": ma, "loai": "so_don", "tieu_de": "Đơn đặt bánh", "khach": don_web.viet_tat_ten(o.get("bill_full_name")),
		"tong": t.so(o.get("total_price_after_sub_discount")), "con": con_phai_tra(ma, o), "huy": o.get("status") in t.DA_HUY,
		"dung_duoc": op.dung_duoc(), "link_don": trang_don.link_cua_ma(ma)}


def tao_gd(ma, k, the=None):
	"""Khách bấm Thanh toán bằng thẻ: một giao dịch mới cho SỐ CÒN PHẢI TRẢ đọc ở máy chủ sau khoá dòng đơn."""
	from vagabond import onepay as op

	ma = tim_don(ma, k)
	if not ma:
		frappe.throw("Không tìm thấy đơn đặt bánh.")
	c = op.cau_hinh()
	if not op.dung_duoc(c):
		frappe.throw("Thanh toán thẻ đang tạm ngưng. Quý khách vui lòng nhắn lại trong khung chat để nhận thông tin chuyển khoản.")
	# Trang của đơn có cả hai cách trả: khách vừa chuyển khoản mà nhịp 5 phút chưa ghi thì ghi trước, không mời trả lần hai.
	cua_don.quet_tien([ma])
	r = _doc_khoa(ma)
	o = cua_don.doc(ma)
	if o.get("status") in t.DA_HUY:
		frappe.throw("Đơn này đã huỷ. Quý khách liên hệ The Vagabond để được hỗ trợ.")
	con = con_phai_tra(ma, o)
	if con < 1:
		frappe.throw("Đơn này đã được thanh toán. Trân trọng cảm ơn Quý khách.")
	if con < op.TIEN_TOI_THIEU:
		frappe.throw("Số còn lại dưới 10.000 đ nên không trả bằng thẻ được. Quý khách vui lòng chuyển khoản.")
	nk = op.doc_nhat_ky(r.get(O_NK))
	lan = op.lan_tiep(nk)
	if lan > op.SO_LAN_TOI_DA:
		frappe.throw("Đơn này đã thử thanh toán thẻ quá nhiều lần. Quý khách vui lòng liên hệ The Vagabond.")
	ma_moi, duong = op.ma_gd(ma, lan), op.link_phieu(ma)
	ts = op.tham_so_tra(c, ma_moi, con, ma, duong + "&ve=1", getattr(frappe.local, "request_ip", None), duong,
		card_list=op.card_list_cua(the))
	nk.append({"ma": ma_moi, "so_tien": con, "tao_luc": str(now_datetime())[:19], "trang_thai": "cho"})
	_luu_nk(ma, nk)
	frappe.db.commit()
	return {"url": op.url_tra(c, ts)}


def _luu_nk(ma, nk):
	frappe.db.set_value(DT, ma, O_NK, json.dumps(nk, ensure_ascii=False), update_modified=False)


def _nhan_theo_so_cu(ma, o, con, tien):
	"""Số tối đa nhận từ thẻ. Khách mở cổng thẻ rồi mới bấm Dùng điểm: tiền thẻ về theo số cũ, vừa phần còn thiếu khi CHƯA trừ
	điểm, thì nhận đủ và cua_don.sua trả lại điểm (như chuyển khoản theo mã QR cũ), kể cả khi điểm vừa bù hết phần thiếu. Không
	vừa thì khách đã trả thêm ở chỗ khác: theo số còn thiếu hiện tại, phần dư báo kế toán hoàn. Khoản quầy thu hộ không nằm
	trong ô đã trả của đơn, nên có khoản đó thì điểm không tự trả lại được: cũng theo số hiện tại."""
	from vagabond import diem_don, thu_ho_quay

	diem = t.so(o.get("tien_diem"))
	if diem <= 0 or o.get("status") in t.DA_HUY or thu_ho_quay.da_thu_theo_don([ma]).get(ma) or diem_don._hoa_don_ghi_so(ma):
		return con
	goc = t.so(o.get("total_price_after_sub_discount")) + diem - t.so(o.get("prepaid"))
	return goc if tien <= goc + 0.5 else con


def ghi_nhan_the(ma, kq, nguon):
	"""Ghi một kết quả OnePay đã kiểm chữ ký. Tiền và nhật ký nằm trong MỘT giao dịch dưới khoá dòng đơn, nên trang về, IPN
	và lượt tra cứu tới cùng lúc cũng chỉ cộng một lần. Trả dư (đơn đã huỷ hay đã trả chỗ khác) thì báo kế toán hoàn."""
	from vagabond import onepay as op

	r = _doc_khoa(ma)
	if not r:
		return {"ok": 1, "ly_do": "gd_la", "kq": kq}
	nk = op.doc_nhat_ky(r.get(O_NK))
	gd = op.tim_gd(nk, kq["ma"])
	if gd and not kq["thanh_cong"]:
		if gd.get("trang_thai") == "cho":
			gd.update(trang_thai="that_bai", ma_kq=kq.get("ma_kq"))
			_luu_nk(ma, nk)
		frappe.db.commit()
		return {"ok": 1, "ly_do": "khong_thanh_cong", "kq": kq}
	o = cua_don.doc(ma)
	con = con_phai_tra(ma, o)
	ghi, so, ly_do = op.xet_ghi_nhan(gd, kq, _nhan_theo_so_cu(ma, o, con, t.so(kq.get("so_tien"))))
	if not ghi:
		frappe.db.commit()
		return {"ok": 1, "ly_do": ly_do, "kq": kq}
	du = max(0.0, float(kq.get("so_tien") or 0) - so)
	gd.update(trang_thai="da_ghi", ma_onepay=kq.get("ma_onepay"), the=kq.get("the"), so_ghi=so, du=du,
		ghi_luc=str(now_datetime())[:19], nguon=nguon)
	if so > 0.5:
		cua_don._thu_ngay(cua_don.sua(ma, than_ghi(o, so)))
	_luu_nk(ma, nk)
	if so > 0.5 and con_phai_tra(ma) < 1:
		cua_don.xong_tien(ma, bao=con >= 1)
	if du > 0.5:
		_bao_hoan(ma, o, kq, so, du)
	frappe.db.commit()
	from vagabond import trang_don

	trang_don.quen_tien(ma)
	return {"ok": 1, "ly_do": ly_do, "kq": kq}


def _bao_hoan(ma, o, kq, so, du):
	"""Tin cho kế toán, ghi TRƯỚC commit (trang về là GET, Frappe không tự commit)."""
	from vagabond.kenh_zalo import bao
	from vagabond.loi_csdl import chet_giao_dich

	cau = ("Đơn đã huỷ trước khi tiền thẻ về: kế toán hoàn %s cho khách." if o.get("status") in t.DA_HUY else
		"Khách trả dư %s (đơn đã được trả ở chỗ khác): kế toán hoàn lại cho khách.") % t.vnd(du)
	try:
		bao("thong_bao", "cong_no", "Khách trả thẻ OnePay cho đơn %s, cần hoàn %s" % (ma, t.vnd(du)), [
			"Số tiền khách trả: %s, mã OnePay %s" % (t.vnd(kq.get("so_tien")), kq.get("ma_onepay") or ""),
			"Đã tính cho đơn: %s" % t.vnd(so), cau], khoa="onepay:%s" % kq["ma"], ma_tin="kt_the_onepay")
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.log_error(title="Thẻ OnePay sổ đơn ERP: báo hoàn tiền", message=frappe.get_traceback())

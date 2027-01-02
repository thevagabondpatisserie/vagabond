# -*- coding: utf-8 -*-
"""v1184: khách trả đủ tiền đơn đặt trước thì điện thoại Sales trong ca báo, bấm vào mở đúng đơn.

Anh Việt 29/12/2026 bỏ Lark báo tiền chuyển khoản; phần Sales chọn "Làm đi" cùng ngày.

  - Móc ở cua_don.xong_tien nên chuyển khoản, thẻ, dùng điểm đều báo. Sales tự ghi đã trả thì không báo.
  - Chạy trong việc nền sau khi tiền đã lưu, rồi đọc lại đơn: đơn vừa huỷ hay vừa tăng tiền thì thôi. Báo hỏng không đụng tới tiền.
  - Người nhận như nhac_phan_cong: Sales trong ca, không ai trong ca thì mọi Sales. Ngoài giờ bán chỉ báo người còn trong ca.
  - Không ghi tên khách: màn khoá ai cũng đọc được. Không vào nhóm Zalo.
"""

import frappe

from vagabond import so_don_erp_thuan as t

DUONG = "/quan-ly-don-hang-dat-truoc"
# Điện thoại mất mạng thì hãng giữ tin chừng này phút.
GIU_PHUT = 120
# Hai lượt cùng báo một đơn, cùng số tiền trong chừng này giây thì chỉ lượt đầu rung.
GIU_DAU = 7 * 86400


def chu(ma, da_tra, ngay=""):
	"""THUẦN: (tiêu đề, thân). Tiêu đề iPhone chỉ hiện khoảng 20 chữ nên mã đơn đứng đầu."""
	n = str(ngay or "")[:10].split("-")
	return "%s đủ tiền" % ma, "Khách đã trả đủ %s.%s Bấm để mở đơn." % (t.vnd(da_tra), " Ngày nhận %s/%s." % (n[2], n[1]) if len(n) == 3 else "")


def link(ma, ngay=""):
	"""THUẦN: đường mở đúng đơn. Màn chỉ đọc một khoảng ngày nên gửi kèm ngày nhận."""
	return "%s?mo=%s%s" % (DUONG, ma, "&ngay=" + str(ngay)[:10] if ngay else "")


def link_don_web(ma, ngay, ten_phieu):
	"""THUẦN: đường trong tin báo đơn web. Có mã đơn thì mở thẳng đơn đó ở màn Đơn hàng Madeleine (anh Việt 01/01/2027); chưa có mã thì
	trả đường phiếu đơn web, cửa gửi tin đổi sang màn danh sách."""
	return link(ma, ngay) if str(ma or "").strip() else "/app/vagabond-don-web/%s" % ten_phieu


def nen_bao(o):
	"""THUẦN: đơn còn hiệu lực, có tiền vào và không còn thiếu."""
	return bool(o) and o.get("status") not in t.DA_HUY and t.so(o.get("prepaid")) > 0 and t.so(o.get("con_thu")) <= 0


def xep(ma):
	"""Gọi trong lượt ghi tiền: chỉ xếp việc, lượt đó lùi lại thì không báo."""
	frappe.enqueue("vagabond.bao_du_tien.bao", queue="short", enqueue_after_commit=True, ma=ma)


def bao(ma):
	"""Việc nền. Trả số máy đã nhận."""
	from vagabond import chuong_chat, cua_don, thong_bao
	from vagabond.zalo_tro_ly import _lan_dau

	o = cua_don.doc(ma)
	if not nen_bao(o):
		return 0
	nay = frappe.utils.now_datetime()
	sales, trong_ca = chuong_chat._sales(), chuong_chat._dang_lam(nay)
	if not chuong_chat.GIO_TU <= nay.hour < chuong_chat.GIO_DEN:
		sales = [u for u in sales if u in trong_ca]
	nguoi = chuong_chat.chon_nguoi(sales, trong_ca, set())
	if not nguoi or not _lan_dau("vgb_bao_du_tien:%s:%d" % (ma, t.so(o.get("prepaid"))), GIU_DAU):
		return 0
	ngay = str(frappe.db.get_value(cua_don.DT, ma, "giao_luc") or "")[:10]
	tieu_de, than = chu(ma, o.get("prepaid"), ngay)
	return sum((thong_bao.gui(u, tieu_de, than, link(ma, ngay), "du-tien-" + ma, giu_phut=GIU_PHUT) or {}).get("gui") or 0 for u in nguoi)

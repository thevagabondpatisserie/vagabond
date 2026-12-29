# -*- coding: utf-8 -*-
"""v1072 (anh Việt 26/12/2026): khách đã xem tin tiệm gửi, trên Chat tư vấn khách.

Chỉ kênh có báo mới biết: Instagram, Messenger (nguồn Meta), WhatsApp, Zalo OA. Kênh qua Pancake không có.
Sự kiện: {kenh, ma_kenh, ma_khach, ma_tin: [mã tin đã xem], moc_ms: giờ xem,
toi_ms: giờ của tin cuối đã xem (chỉ Messenger, có thể lùi nhiều ngày so với giờ xem)}.
Lưu MỘT mốc trên hội thoại (khach_xem_luc): mọi tin tiệm gửi từ mốc trở về trước là khách đã xem.
"""

import time

from vagabond import hop_thu_thuan as t, kenh_sonneto as SO


def _so(x):
	try:
		return int(x or 0)
	except (TypeError, ValueError):
		return 0


def _sk(kenh, ma_kenh, ma_khach, ma_tin, moc_ms, toi_ms=0):
	return {"kenh": kenh, "ma_kenh": str(ma_kenh or ""), "ma_khach": str(ma_khach or ""),
		"ma_tin": [str(x) for x in ma_tin or [] if x], "moc_ms": _so(moc_ms), "toi_ms": _so(toi_ms)}


def _du(ds):
	return [x for x in ds if x["ma_kenh"] and x["ma_khach"] and (x["ma_tin"] or x["toi_ms"] > 0 or x["moc_ms"] > 0 and SO.goc(x["kenh"]) != "facebook")]


def doc_meta(goi, bang_so=None):
	"""Instagram báo read.mid, Messenger báo read.watermark (mọi tin tới mốc đó). THUẦN."""
	goi = goi if isinstance(goi, dict) else {}
	nen = {"page": "facebook", "instagram": "instagram"}.get(goi.get("object"))
	ra = []
	for e in (goi.get("entry") or []) if nen else []:
		kenh = SO.kenh_cua(nen, e.get("id"), bang_so)
		for m in (e.get("messaging") or []) + (e.get("standby") or []):
			r = m.get("read")
			if not isinstance(r, dict):
				continue
			ma_kenh = e.get("id") or (m.get("recipient") or {}).get("id")
			ra.append(_sk(kenh, ma_kenh, (m.get("sender") or {}).get("id"), [r.get("mid")], m.get("timestamp"), r.get("watermark")))
	return _du(ra)


def doc_whatsapp(goi):
	"""statuses có status "read", giờ tính bằng giây. THUẦN."""
	ra = []
	for e in (goi or {}).get("entry") or []:
		for ch in e.get("changes") or []:
			v = ch.get("value") or {}
			for s in v.get("statuses") or []:
				if s.get("status") == "read":
					ra.append(_sk("whatsapp", (v.get("metadata") or {}).get("phone_number_id"), s.get("recipient_id"), [s.get("id")],
						_so(s.get("timestamp")) * 1000))
	return _du(ra)


def doc_zalo(goi):
	"""Sự kiện user_seen_message, message.msg_ids là các tin vừa xem. THUẦN."""
	goi = goi if isinstance(goi, dict) else {}
	if goi.get("event_name") != "user_seen_message":
		return []
	msg = goi.get("message") or {}
	return _du([_sk("zalo", (goi.get("recipient") or {}).get("id"), (goi.get("sender") or {}).get("id"),
		msg.get("msg_ids") or [msg.get("msg_id")], goi.get("timestamp"))])


def ghi(sk):
	"""Ghi mốc khách đã xem, chỉ tiến không lùi (sự kiện tới ngược thứ tự). Trả tên hội thoại vừa ghi hoặc ""."""
	import frappe

	from vagabond import hop_thu_khach as H

	c = H.cd()
	if not H.nhan_bat(c, sk["kenh"]) or (sk["kenh"] in H.P.KENH and H.P.qua_pancake(c, sk["kenh"])):
		return ""
	ht = frappe.db.get_value(H.DT_HT, {"khoa": t.khoa_hoi_thoai(sk["kenh"], sk["ma_kenh"], sk["ma_khach"])}, "name")
	if not ht:
		return ""
	luc = None
	if sk["ma_tin"]:
		cac = frappe.get_all(H.DT_TIN, filters={"hoi_thoai": ht, "chieu": "Ra", "ma_tin": ["in", [t.khoa_tin(sk["kenh"], x) for x in sk["ma_tin"]]]},
			pluck="luc", order_by="luc desc", limit_page_length=1)
		luc = cac[0] if cac else None
	if not luc and sk["toi_ms"] > 0:
		# Messenger: đây là giờ của TIN, khách mở lại chat sau vài ngày thì mốc lùi vài ngày là đúng. Quá 30 ngày thì
		# H._luc đổi thành giờ hiện tại, nên bỏ.
		if abs(time.time() * 1000 - sk["toi_ms"]) < 29 * 86400000:
			luc = H._luc(sk["toi_ms"])
	elif not luc and abs(time.time() * 1000 - sk["moc_ms"]) < 86400000:
		# Chưa có mã tin đó (khách đang mở chat, xem ngay lúc mình còn chờ kênh trả mã): lấy giờ xem.
		# Mốc lệch quá một ngày thì bỏ: H._luc đổi mốc lạ thành giờ hiện tại, sẽ báo đã xem oan.
		luc = H._luc(sk["moc_ms"])
	if not luc:
		return ""
	frappe.db.sql("update `tab%s` set khach_xem_luc = %%s where name = %%s and (khach_xem_luc is null or khach_xem_luc < %%s)" % H.DT_HT, (luc, ht, luc))
	return ht


def nhan(doc, goi):
	"""doc: phép đọc của kênh. Giao dịch riêng, SAU khi tin của gói đã lưu: gói lạ hay ghi hỏng ở đây không được
	làm mất tin khách, cũng không được làm cửa nhận trả lỗi (kênh sẽ bắn lại hoặc tắt webhook)."""
	import frappe

	try:
		ds = doc(goi)
		for sk in ds:
			ghi(sk)
		if ds:
			frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Chat tư vấn khách: ghi khách đã xem", message=frappe.get_traceback())


def cho_app(cac_ht):
	"""{hội thoại: giờ khách xem gần nhất} cho khung chat; mỗi kênh một mốc riêng."""
	import frappe

	from vagabond import hop_thu_khach as H

	return {x.name: str(x.khach_xem_luc) for x in frappe.get_all(H.DT_HT, filters={"name": ["in", cac_ht], "khach_xem_luc": ["is", "set"]},
		fields=["name", "khach_xem_luc"], limit_page_length=0)}

# -*- coding: utf-8 -*-
"""v1072 (anh Việt 26/12/2026): đọc sự kiện khách đã xem của từng kênh và đặt chữ ở đúng tin. Mã đều giả."""

import json
import os
import subprocess

from vagabond import da_xem as d
from vagabond import hop_thu_thuan as t
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _sk(kenh, ma, moc, toi=0):
	return {"kenh": kenh, "ma_kenh": "TRANG1", "ma_khach": "KHACH1", "ma_tin": ma, "moc_ms": moc, "toi_ms": toi}


def _meta(vat, doc, nga="messaging"):
	return {"object": vat, "entry": [{"id": "TRANG1", nga: [{"sender": {"id": "KHACH1"}, "recipient": {"id": "TRANG1"}, "timestamp": 1800000000000, "read": doc}]}]}


@ca("v1072 đã xem: Instagram theo mã tin, Messenger theo mốc, cả ngả standby; không thành tin khách")
def _():
	la("Instagram", d.doc_meta(_meta("instagram", {"mid": "m1"})), [_sk("instagram", ["m1"], 1800000000000)])
	la("Instagram Pancake còn giữ", d.doc_meta(_meta("instagram", {"mid": "m1"}, "standby")), [_sk("instagram", ["m1"], 1800000000000)])
	la("Messenger", d.doc_meta(_meta("page", {"watermark": 1799999999000})), [_sk("facebook", [], 1800000000000, 1799999999000)])
	la("Messenger thiếu mốc tin thì không đoán", d.doc_meta(_meta("page", {"watermark": 0})), [])
	la("cửa tin không nhận nhầm", t.doc_meta(_meta("instagram", {"mid": "m1"})), [])
	la("tin thường, gói lạ", [d.doc_meta(x) for x in (None, [], {}, _meta("khac", {"mid": "m1"}), _meta("page", None))], [[]] * 5)
	dung("Trang xin sự kiện đã xem", "message_reads" in t.TRUONG_TRANG.split(","))


@ca("v1072 đã xem: WhatsApp chỉ lấy trạng thái đã đọc, giờ là giây; Zalo OA lấy mọi mã tin vừa xem")
def _():
	def wa(*tt):
		return {"entry": [{"changes": [{"value": {"metadata": {"phone_number_id": "TRANG1"}, "statuses": [
			{"id": "w%d" % i, "status": x, "timestamp": "1800000000", "recipient_id": "KHACH1"} for i, x in enumerate(tt)]}}]}]}
	la("WhatsApp", d.doc_whatsapp(wa("sent", "delivered", "read", "failed")), [_sk("whatsapp", ["w2"], 1800000000000)])
	la("WhatsApp gói rỗng", (d.doc_whatsapp(None), d.doc_whatsapp({})), ([], []))
	z = {"event_name": "user_seen_message", "sender": {"id": "KHACH1"}, "recipient": {"id": "TRANG1"}, "message": {"msg_ids": ["z1", "z2"]}, "timestamp": "1800000000000"}
	la("Zalo OA", d.doc_zalo(z), [_sk("zalo", ["z1", "z2"], 1800000000000)])
	la("Zalo sự kiện khác", d.doc_zalo(dict(z, event_name="user_received_message")), [])
	la("cửa tin Zalo không nhận nhầm", t.doc_zalo(z), [])


@ca("v1072 đã xem: chữ đứng ở tin cuối khách đã xem của từng kênh, bỏ tin lỗi và tin khách")
def _():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "da_xem_1072.js")], capture_output=True, text=True, timeout=60)
	la("không lỗi", (r.returncode, r.stderr[-300:]), (0, ""))
	la("từng trường hợp", json.loads(r.stdout), {"dung": ["A2"], "quaLoi": ["A2"], "hai": ["A3", "B1"], "truoc": [], "khong": [], "la": []})

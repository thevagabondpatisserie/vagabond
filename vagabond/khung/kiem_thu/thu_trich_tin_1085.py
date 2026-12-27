# -*- coding: utf-8 -*-
"""v1085 (anh Việt 27/12/2026): khách bấm Trả lời một tin cũ thì app hiện khung trích tin đó. Khuôn đính kèm replied_message
đọc từ Pancake thật (Zalo cá nhân, Facebook, Instagram cùng dạng); tên, mã, chữ ở đây đều bịa."""

import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la
from vagabond.khung.kiem_thu.thu_pancake_tin_964 import KHACH, TRANG, _ht, _m

gia_lap()

from vagabond import hop_thu_khach as H, hop_thu_thuan as t, pancake_tin_thuan as P, trich_tin as X  # noqa: E402


def _goc(ma="g1", chu="Bánh sinh nhật 16cm", tu=TRANG, tep=(), **k):
	return dict({"type": "replied_message", "id": ma, "message": "<div>%s</div>" % chu, "from": {"id": tu, "name": "Lan Thử"}, "attachments": list(tep)}, **k)


def _doc(m, kenh="facebook", ht=None, trang=TRANG):
	return P.doc_tin(kenh, trang, ht or _ht(), [m], 0)


@ca("v1085 Pancake: tin khách trả lời mang tin gốc (mã, bên nhắn, chữ), vẫn là MỘT tin chữ")
def _chu():
	ra = _doc(_m("a", "lấy cái này nha", attachments=[_goc()]))
	la("một tin chữ", [(x["ma_tin"], x["loai"], x["noi_dung"]) for x in ra], [("a", "Chữ", "lấy cái này nha")])
	la("trích", ra[0]["trich"], {"goc": "facebook:g1", "chieu": "Ra", "chu": "Bánh sinh nhật 16cm"})
	la("trả lời tin của chính khách", _doc(_m("a", "ờ", attachments=[_goc(tu=KHACH)]))[0]["trich"]["chieu"], "Vào")
	la("tin thường không có trích", _doc(_m("a", "chào"))[0]["trich"], {})
	la("đính kèm hỏng không làm đổ", _doc(_m("a", "chào", attachments=[{"type": "replied_message"}]))[0]["trich"], {})


@ca("v1085 Pancake: trích ảnh có ảnh nhỏ và số ảnh; ảnh khách gửi kèm vẫn là tin riêng; nhãn dán trả lời tin cũ không mất, không lấy tin gốc làm nội dung")
def _anh():
	anh = [{"type": "photo", "url": "https://anh.vi-du/%d.jpg" % i} for i in (1, 2)]
	ra = _doc(_m("a", "đặt hai bánh này", attachments=[_goc(chu="", tep=anh), {"type": "photo", "url": "https://anh.vi-du/moi.jpg"}]))
	la("trích ảnh", ra[0]["trich"], {"goc": "facebook:g1", "chieu": "Ra", "anh": "https://anh.vi-du/1.jpg", "so_anh": 2})
	la("chữ, rồi đúng ảnh mới", [(x["loai"], x["tep"]) for x in ra], [("Chữ", ""), ("Ảnh", "https://anh.vi-du/moi.jpg")])
	ra = _doc(_m("a", "", attachments=[_goc()]))
	la("chỉ có tin gốc", [(x["ma_tin"], x["loai"], x["noi_dung"], x["trich"]["goc"]) for x in ra], [("a", "Khác", "[Tin khác]", "facebook:g1")])
	la("link lạ không thành ảnh", _doc(_m("a", "x", attachments=[_goc(chu="", tep=[{"type": "photo", "url": "javascript:alert(1)"}])]))[0]["trich"], {"goc": "facebook:g1", "chieu": "Ra", "so_anh": 1})


@ca("v1085 Pancake: trả lời story có trích story; nhóm Zalo ghi tên người nhắn tin gốc, tin tiệm thì không")
def _story():
	ra = _doc(_m("a", "còn không ạ", attachments=[{"type": "instagram_story_reply", "story_link": {"url": "https://anh.vi-du/st.jpg"}}]), "instagram")
	la("story", ra[0]["trich"], {"chieu": "Ra", "chu": X.CHU_STORY, "anh": "https://anh.vi-du/st.jpg"})
	TR = "pzl_800000000000000001"
	nh = {"id": "pzl_g_%s_77777" % TR[4:], "type": "INBOX", "from": {"id": "pzl_g_77777", "name": "Nhóm Thử", "is_group": True}}
	la("khách trong nhóm", _doc(_m("a", "ok", tu="pzl_u_9", attachments=[_goc(tu="pzl_u_8")]), "zalo_cn", nh, TR)[0]["trich"]["ten"], "Lan Thử")
	r = _doc(_m("a", "ok", tu="pzl_u_9", attachments=[_goc(tu="pzl_u_" + TR[4:])]), "zalo_cn", nh, TR)[0]["trich"]
	la("tin tiệm nhắn trong nhóm", (r["chieu"], "ten" in r), ("Ra", False))


@ca("v1085 Meta, Zalo OA, WhatsApp chỉ cho mã tin gốc: ghi mã cùng khoá với dòng tin đã lưu; story có ảnh; chuyển tiếp không phải trả lời")
def _kenh_thang():
	def meta(msg, vat="page"):
		return t.doc_meta({"object": vat, "entry": [{"id": "T", "messaging": [{"sender": {"id": "K"}, "recipient": {"id": "T"}, "timestamp": 1, "message": dict({"mid": "m2"}, **msg)}]}]})
	la("messenger", meta({"text": "ừ", "reply_to": {"mid": "m1"}})[0]["trich"], {"goc": "facebook:m1"})
	dai = "x" * 200
	la("mã Instagram dài dùng cùng khoá băm", meta({"text": "ừ", "reply_to": {"mid": dai}}, "instagram")[0]["trich"], {"goc": t.khoa_tin("instagram", dai)})
	la("story", meta({"text": "đẹp", "reply_to": {"story": {"url": "https://anh.vi-du/s.jpg", "id": "1"}}}, "instagram")[0]["trich"]["chu"], X.CHU_STORY)
	hai = meta({"reply_to": {"mid": "m1"}, "attachments": [{"type": "image", "payload": {"url": "https://a.b/1"}}, {"type": "image", "payload": {"url": "https://a.b/2"}}]})
	la("hai ảnh: trích ở ảnh đầu", [bool(x["trich"]) for x in hai], [True, False])
	la("không trả lời", meta({"text": "chào"})[0]["trich"], {})
	za = {"event_name": "user_send_text", "sender": {"id": "K"}, "recipient": {"id": "O"}, "timestamp": "1", "message": {"msg_id": "z2", "text": "ok", "quote_msg_id": "z1"}}
	la("zalo oa", t.doc_zalo(za)[0]["trich"], {"goc": "zalo:z1"})

	def wa(**k):
		return t.doc_whatsapp({"entry": [{"changes": [{"value": {"metadata": {"phone_number_id": "P"}, "messages": [dict({"id": "w2", "from": "84900000000", "timestamp": "1", "type": "text", "text": {"body": "ok"}}, **k)]}}]}]})[0]["trich"]
	la("whatsapp", (wa(context={"id": "w1"}), wa(context={"forwarded": True}), wa()), ({"goc": "whatsapp:w1"}, {}, {}))


@ca("v1085 mở hội thoại: lấy chữ, ảnh, bên nhắn từ dòng tin đã lưu bằng một câu hỏi; tin gốc không còn thì ghi Tin trước đó")
def _gan():
	hoi = []
	kho = [Doi({"name": "T1", "ma_tin": "facebook:m1", "chieu": "Ra", "loai": "Chữ", "noi_dung": "Dạ còn ạ", "tep": "", "nguoi_gui": ""}),
		Doi({"name": "T2", "ma_tin": "facebook:m3", "chieu": "Vào", "loai": "Ảnh", "noi_dung": "[Ảnh]", "tep": "https://a.b/i.jpg", "nguoi_gui": ""})]

	def lay(dt, filters=None, **k):
		hoi.append(filters)
		return [r for r in kho if r.ma_tin in filters["ma_tin"][1]]
	ds = [Doi({"name": n, "trich": json.dumps(x) if x else None}) for n, x in (("a", {"goc": "facebook:m1"}), ("b", {"goc": "facebook:m3"}), ("c", {"goc": "facebook:mat"}), ("d", None),
		("e", {"goc": "facebook:mat", "chu": "chữ Pancake gửi", "chieu": "Vào"}))] + [Doi({"name": "f", "trich": "{hỏng"})]
	import frappe
	with um.patch.object(frappe, "get_all", lay, create=True):
		X.gan(ds)
		X.gan([Doi({"name": "z", "trich": None})])
	la("một câu hỏi", len(hoi), 1)
	la("trích", [x["trich"] and (x["trich"]["tin"], x["trich"]["chieu"], x["trich"]["chu"], x["trich"]["anh"]) for x in ds],
		[("T1", "Ra", "Dạ còn ạ", ""), ("T2", "Vào", "Ảnh", "https://a.b/i.jpg"), ("", "", "Tin trước đó", ""), None, ("", "Vào", "chữ Pancake gửi", ""), None])


@ca("v1085 ghi tin: ô trich lưu cùng tin mới; tin đã có chỉ bù ô trich còn trống, không ghi tin lần hai, tin không trích thì không động")
def _ghi():
	db = um.Mock(exists=lambda *a, **k: True)
	with um.patch.object(H.frappe, "db", db, create=True), um.patch.object(H, "cd", lambda: Doi({})), um.patch.object(H, "nhan_bat", lambda c, k: True), \
			um.patch.object(P, "qua_pancake", lambda c, k: True):
		x = _doc(_m("a", "ừ", attachments=[_goc()]))[0]
		la("không ghi lần hai", H.ghi_tin(x, "Pancake"), "")
		(dt, loc, o, v), k = db.set_value.call_args
		la("chỉ dòng còn trống", (loc, o, json.loads(v)["goc"], k["update_modified"]), ({"ma_tin": "facebook:a", "trich": ["is", "not set"]}, "trich", "facebook:g1", False))
		db.set_value.reset_mock()
		H.ghi_tin(_doc(_m("b", "chào"))[0], "Pancake")
		dung("tin thường không động", not db.set_value.called)


@ca("v1085 màn thật: khung trích trong bong bóng, thoát ký tự, bấm cuộn tới tin gốc, không mở Lưu làm câu mẫu")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "trich_tin_1085.js")], capture_output=True, text=True, timeout=60)
	la("node", r.stderr[-600:], "")
	la("mọi điều", [k for k, v in json.loads(r.stdout or '{"rong":0}').items() if v is not True], [])
